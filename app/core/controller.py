"""GUI-independent batch orchestration (Spec 6.1–6.7, FR-50)."""

import shutil
import subprocess
from collections.abc import Iterable, Mapping
from concurrent.futures import CancelledError, Future, ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
from app.core.naming import FieldRegistry
from threading import Event, Lock

from app.config.config_manager import ConfigManager, get_runtime_dir
from app.config.defaults import Settings
from app.config.presets import Preset
from app.core.encoder import Encoder
from app.core.gpu_pixels import FORMATS, detect_gpu
from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.file_ops import FileScanner, SourceFile, is_inside_root
from app.core.logging_setup import setup_logging
from app.core.planner import OutputPlanner, PlanRow
from app.core.thumbnails import ThumbnailLoader
from app.core.transparency import has_transparency
from app.core.validator import InputValidator
from app.workers.pool_manager import WorkerPool
from app.workers.task import ConversionTask


@dataclass(frozen=True)
class StartupStatus:
    """FR-09, FR-10 and FR-29: display tool availability separately from GPU support."""

    missing: tuple[str, ...]
    gpu_available: bool
    gpu_name: str = ""
    pixel_device: str = ""

    def supports_gpu(self, fmt, quality):
        if fmt in FORMATS:
            return bool(self.pixel_device)
        return self.gpu_available and fmt == "AVIF" and quality < 100

    @property
    def message(self) -> str:
        if self.missing:
            return f"Missing {', '.join(self.missing)}. Run Install.bat and restart FormatForge."
        return "GPU acceleration available" if self.gpu_available or self.pixel_device else "Using CPU"


@dataclass(frozen=True)
class ImportBatch:
    """FR-53, FR-55, FR-58 and FR-75: file information for the input and output tabs."""

    files: tuple[SourceFile, ...]
    sizes: tuple[int, ...]
    suggested_destination: Path | None
    transparent: bool


class DiskSpaceWarning(Exception):
    """FR-37: let the caller review the estimate and explicitly continue."""

    def __init__(self, folder: Path, required: int, free: int) -> None:
        self.folder = folder
        self.required = required
        self.free = free
        super().__init__(
            f"Output folder {folder} has {free:,} bytes free. "
            f"The estimated output needs {required:,} bytes. Choose another drive or confirm to continue."
        )


class AppController:
    """FR-50: expose backend work to the GUI without importing widgets."""

    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory
        self.config: ConfigManager | None = None
        self.thumbnails = ThumbnailLoader()
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="controller")
        self._probe = FfmpegRunner()
        self._scanner = FileScanner()
        self._gpu = False
        self._pool: WorkerPool | None = None
        self._lock = Lock()
        self._planning = Lock()
        self._pending: Future[WorkerPool] | None = None
        self._stop = Event()
        self._closed = False
        self._destination: Path | None = None
        self._listings: dict[Path, frozenset[str]] = {}

    def startup(self) -> Future[StartupStatus]:
        """Spec 6.1: load settings and test the tools outside the UI thread."""
        return self._executor.submit(self._startup)

    def _startup(self) -> StartupStatus:
        directory = self.directory or get_runtime_dir()
        setup_logging(directory)
        self.config = ConfigManager(path=directory / "settings.json")
        self.config.load()
        return self.detect_encoder()

    def detect_encoder(self) -> StartupStatus:
        """FR-09, FR-29: check both tools before attempting a hardware frame."""
        missing = tuple(
            Path(tool).stem for tool in (self._probe.executable, self._probe.probe_executable)
            if not shutil.which(str(tool))
        )
        try:
            self._gpu = not missing and Encoder(self._probe).detect()
        except OSError as exc:
            raise OSError("Cannot start FFmpeg. Run Install.bat and check file permissions.") from exc
        name = ""
        utility = shutil.which("nvidia-smi.exe")
        if utility:
            try:
                result = subprocess.run(
                    [utility, "--query-gpu=name", "--format=csv,noheader"],
                    capture_output=True, timeout=3, check=True,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                name = ", ".join(result.stdout.decode(errors="replace").splitlines())
            except (OSError, subprocess.SubprocessError):
                pass
        device = detect_gpu() if not missing else None
        return StartupStatus(missing, self._gpu, name, device.name if device else "")

    def import_paths(self, paths: Iterable[Path]) -> Future[ImportBatch]:
        """FR-52, FR-53: picker and drop inputs use one background scan."""
        return self._executor.submit(self._import, tuple(paths))

    def _import(self, paths: tuple[Path, ...]) -> ImportBatch:
        files = tuple(self._scanner.scan_inputs(paths))
        sizes = []
        transparent = False
        for item in files:
            self.thumbnails.request(item.path)
            sizes.append(item.path.stat().st_size)
            if not transparent:
                try:
                    transparent = has_transparency(item.path)
                except (OSError, ValueError):
                    # A preview failure must not exclude a decodable input.
                    continue
        destination = None
        if files:
            root = files[0].root
            if root.name:
                destination = root.with_name(root.name + " - Converted")
        return ImportBatch(files, tuple(sizes), destination, transparent)

    @staticmethod
    def apply_preset(settings: Settings, preset: Preset) -> Settings:
        """FR-62, FR-63: replace only output choices, including rename-only."""
        defaults = Settings()
        result = replace(
            settings, output_format=preset.output_format, naming_pattern=preset.naming_pattern,
            quality=defaults.quality if preset.quality is None else preset.quality,
            compression_effort=(defaults.compression_effort if preset.compression_effort is None
                                else preset.compression_effort),
            jpeg_background=defaults.jpeg_background if preset.jpeg_background is None else preset.jpeg_background,
        )
        InputValidator.validate_settings(result)
        return result

    def build_plan(self, batch: Iterable[SourceFile], settings: Settings, destination: Path,
                   *, decisions: Mapping[Path, str] | None = None, refresh: bool = False) -> list[PlanRow]:
        """FR-66, FR-72: plan all rows before selecting the first preview."""
        files = tuple(batch)
        if not files:
            raise ValueError("Add at least one image before planning a batch.")
        if not isinstance(destination, (str, Path)) or not str(destination).strip():
            raise ValueError("Choose an output folder.")
        InputValidator.validate_settings(settings)
        root = Path(destination).absolute()
        for item in files:
            if not is_inside_root(item.path, item.root) or not item.path.is_file():
                raise ValueError(f"Source file is missing or outside its folder: {item.path}")
        with self._planning:
            if refresh or self._destination != root or (self._pool and self._pool.running):
                self._listings.clear()
                self._destination = root
            return OutputPlanner.plan(files, settings, root, decisions=decisions, listings=self._listings)

    def start_dry_run(self, batch: Iterable[SourceFile], settings: Settings, destination: Path,
                      *, decisions: Mapping[Path, str] | None = None) -> list[PlanRow]:
        """FR-22, FR-23: refresh the destination without writing or launching a process."""
        return self.build_plan(batch, settings, destination, decisions=decisions, refresh=True)

    def preview(self, batch: Iterable[SourceFile], settings: Settings, destination: Path,
                *, decisions: Mapping[Path, str] | None = None) -> Future[list[PlanRow]]:
        """Spec 6.3: run metadata and directory lookups off the event loop."""
        return self._executor.submit(self.build_plan, tuple(batch), replace(settings), destination,
                                     decisions=dict(decisions or {}))

    @staticmethod
    def naming_fields():
        return FieldRegistry.groups()

    def dry_run_async(self, batch, settings, destination, *, decisions=None):
        return self._executor.submit(self.start_dry_run, tuple(batch), replace(settings),
                                     destination, decisions=dict(decisions or {}))

    def start_run(self, batch: Iterable[SourceFile], settings: Settings, destination: Path, *,
                  decisions: Mapping[Path, str] | None = None, allow_low_space: bool = False,
                  expected: Iterable[PlanRow] | None = None, use_gpu: bool = True) -> Future[WorkerPool]:
        """Spec 6.5: snapshot the request and return a handle to preflight and dispatch."""
        files = tuple(batch)
        options = replace(settings)
        answers = dict(decisions or {})
        shown = tuple(expected) if expected is not None else None
        with self._lock:
            if self._closed:
                raise RuntimeError("The controller is closed.")
            if self._pending is not None and not self._pending.done():
                raise RuntimeError("A conversion is already starting.")
            if self._pool is not None and self._pool.running:
                raise RuntimeError("A conversion is already running.")
            self._stop = Event()
            self._pending = self._executor.submit(
                self._launch, files, options, destination, answers, allow_low_space, shown, self._stop, use_gpu,
            )
            return self._pending

    def _launch(self, files: tuple[SourceFile, ...], settings: Settings, destination: Path,
                answers: dict[Path, str], confirmed: bool, shown: tuple[PlanRow, ...] | None,
                stop: Event, use_gpu: bool) -> WorkerPool:
        if stop.is_set():
            raise CancelledError()
        rows = self.start_dry_run(files, settings, destination, decisions=answers)
        if shown is None and answers:
            raise ValueError("Review the resolved Dry run before converting with Ask decisions.")
        if shown is not None and tuple(rows) != shown:
            raise ValueError("The plan changed. Review the updated Dry run before converting.")
        tasks = [ConversionTask.from_row(row, settings) for row in rows]
        root = Path(destination).absolute()
        folders = set()
        estimate = 0
        for task in tasks:
            if stop.is_set():
                raise CancelledError()
            if task.skip_reason:
                continue
            if not is_inside_root(task.output, root) or task.output.resolve() != task.output.absolute():
                raise ValueError(f"Unsafe output path: {task.output}")
            folders.add(task.output.parent)
            estimate += task.source.stat().st_size

        if folders:
            # FR-37: source bytes are an estimate. A new target uses its nearest existing drive.
            anchor = next(folder for folder in (root, *root.parents) if folder.exists())
            try:
                free = shutil.disk_usage(anchor).free
            except OSError as exc:
                raise ValueError(f"Cannot check free space for output folder {root}. Check the drive.") from exc
            if estimate > free and not confirmed:
                raise DiskSpaceWarning(root, estimate, free)
        if stop.is_set():
            raise CancelledError()
        pool = WorkerPool(root, self.directory or get_runtime_dir(), gpu_available=use_gpu and self._gpu,
                          pixel_gpu=use_gpu and settings.output_format in FORMATS and detect_gpu() is not None)
        for folder in folders:
            if stop.is_set():
                raise CancelledError()
            if folder != root and not is_inside_root(folder, root):
                raise ValueError(f"Unsafe output folder: {folder}")
            try:
                folder.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                raise ValueError(f"Cannot create output folder {folder}. Choose a writable location.") from exc
        with self._planning:
            self._listings.clear()
        with self._lock:
            if stop.is_set():
                raise CancelledError()
            pool.submit_batch(tasks)
            self._pool = pool
        return pool

    def cancel(self) -> None:
        """FR-39: cancel preflight or the active batch without stopping imports."""
        with self._lock:
            self._stop.set()
            if self._pending is not None:
                self._pending.cancel()
            if self._pool is not None:
                self._pool.cancel()

    def close(self) -> None:
        """Spec 3.6: release the controller's background work at shutdown."""
        with self._lock:
            self._closed = True
        self.cancel()
        self._scanner.runner.terminate_all()
        self._probe.terminate_all()
        self._executor.shutdown(wait=True, cancel_futures=True)
        if self._pool is not None:
            self._pool.wait()
        self.thumbnails.close()
