"""Bounded image conversion with per-run process ownership (FR-30 through FR-33)."""

import logging
from collections import Counter
from collections.abc import Iterable
from concurrent.futures import CancelledError, ThreadPoolExecutor
from pathlib import Path
from queue import Queue
from subprocess import TimeoutExpired
from threading import Lock, Thread

from app.core.encoder import Encoder
from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.output_check import OutputError, OutputJournal
from app.core.validator import InputValidator
from app.workers.events import BatchSummary, ProgressEvent, TaskStatus
from app.workers.task import ConversionTask

_logger = logging.getLogger(__name__)


class WorkerPool:
    """One controller-owned pool. Each new batch gets a fresh cancellation scope."""

    def __init__(self, root: Path, directory: Path, *, gpu_available: bool = False,
                 pixel_gpu: bool = False, gpu_limit: int = 3) -> None:
        if type(gpu_limit) is not int or gpu_limit < 1:
            raise ValueError("The GPU session limit must be a positive integer.")
        self.root = root
        self.directory = directory
        self.gpu_available = gpu_available
        self.pixel_gpu = pixel_gpu
        self.gpu_limit = gpu_limit
        self.progress: Queue[ProgressEvent] = Queue()
        self.finished: Queue[BatchSummary] = Queue()
        self.console: Queue[str] = Queue()
        self._lock = Lock()
        self._runner: FfmpegRunner | None = None
        self._manager: Thread | None = None

    @property
    def running(self) -> bool:
        """FR-84: a batch stays active through verified publication and cleanup."""
        with self._lock:
            return self._runner is not None

    def effective_count(self, tasks: tuple[ConversionTask, ...]) -> int:
        """FR-30, FR-32: allow sequential batches and cap active NVENC only."""
        count = tasks[0].settings.worker_count if tasks else 1
        InputValidator.validate_worker_count(count)
        if any(task.settings.worker_count != count for task in tasks):
            raise ValueError("Use one worker count for the whole batch.")
        if self.gpu_available and any(
            task.settings.output_format == "AVIF" and task.settings.quality < 100
            and not task.skip_reason for task in tasks
        ):
            count = min(count, self.gpu_limit)
        # Limit simultaneous host and device buffers for large RGBA frames.
        if self.pixel_gpu:
            count = min(count, 2)
        return count

    def submit_batch(self, tasks: Iterable[ConversionTask]) -> None:
        """FR-84: return immediately. The finished queue signals complete cleanup."""
        batch = tuple(tasks)
        count = self.effective_count(batch)
        with self._lock:
            if self._runner is not None:
                raise RuntimeError("A conversion batch is already running.")
            runner = FfmpegRunner(console=self.console)
            encoder = Encoder(runner)
            encoder.gpu_available = self.gpu_available
            encoder.pixel_gpu = self.pixel_gpu
            self._runner = runner
            thread = Thread(target=self._run, args=(batch, count, encoder), name="batch-manager")
            try:
                thread.start()
                self._manager = thread
            except RuntimeError:
                self._runner = None
                raise

    def wait(self) -> None:
        """FR-39: at shutdown, wait for the journal and processes to finish."""
        with self._lock:
            thread = self._manager
        if thread is not None:
            thread.join()

    def cancel(self) -> None:
        """FR-39: only stop processes owned by this conversion batch."""
        with self._lock:
            if self._runner is not None:
                self._runner.terminate_all()

    def _run(self, batch: tuple[ConversionTask, ...], count: int, encoder: Encoder) -> None:
        """FR-31: use at most one in-flight task per thread, with no pending futures."""
        try:
            journal = OutputJournal(self.root, self.directory)
        except (OSError, RuntimeError) as exc:
            _logger.exception("Could not initialize the output journal")
            for index, task in enumerate(batch, 1):
                self.progress.put(ProgressEvent(index, task.source.name, TaskStatus.FAILED, str(exc)))
            with self._lock:
                self._runner = None
                self.finished.put(BatchSummary(len(batch), 0, 0, len(batch), 0, 0))
            return
        pending = iter(enumerate(batch, 1))
        totals: Counter[TaskStatus] = Counter()
        size = 0
        lock = Lock()

        def consume() -> None:
            nonlocal size
            while True:
                with lock:
                    item = next(pending, None)
                if item is None:
                    return
                index, task = item
                event = self._convert(index, task, encoder, journal)
                with lock:
                    totals[event.status] += 1
                    size += event.size
                    self.progress.put(event)

        with ThreadPoolExecutor(max_workers=count, thread_name_prefix="conversion") as executor:
            workers = [executor.submit(consume) for _ in range(min(count, len(batch)))]
            for worker in workers:
                worker.result()
        summary = BatchSummary(
            len(batch), totals[TaskStatus.CONVERTED], totals[TaskStatus.SKIPPED],
            totals[TaskStatus.FAILED], totals[TaskStatus.CANCELLED], size,
        )
        with self._lock:
            self._runner = None
            self.finished.put(summary)

    def _convert(self, index: int, task: ConversionTask, encoder: Encoder,
                 journal: OutputJournal) -> ProgressEvent:
        """FR-20, FR-89: warnings belong to successful files, failures stay isolated."""
        name = task.source.name
        try:
            encoder.runner.check_cancelled()
            if task.skip_reason:
                return ProgressEvent(index, name, TaskStatus.SKIPPED, task.skip_reason)
            self.progress.put(ProgressEvent(index, name, TaskStatus.CONVERTING))
            warnings = encoder.convert(task.source, task.output, task.settings, journal)
            try:
                size = task.output.stat().st_size
            except OSError as exc:
                size = 0
                warnings += (f"Could not read the final size of {task.output}: {exc}",)
                _logger.warning("%s", warnings[-1])
            return ProgressEvent(index, name, TaskStatus.CONVERTED, size=size, warnings=warnings)
        except CancelledError:
            return ProgressEvent(index, name, TaskStatus.CANCELLED, "Conversion cancelled.")
        except FileExistsError:
            reason = "The output already exists. Choose another name."
        except TimeoutExpired:
            reason = "Conversion took too long. Try this file separately."
        except OutputError as exc:
            reason = str(exc)
        except OSError as exc:
            _logger.exception("File operation failed for %s", task.source)
            reason = str(exc)
        except Exception:
            _logger.exception("Unexpected conversion error for %s", task.source)
            reason = "Conversion failed. Check the individual file and log."
        _logger.error("%s: %s", task.source, reason)
        return ProgressEvent(index, name, TaskStatus.FAILED, reason)
