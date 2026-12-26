"""Worker integration with the installed codecs and real files (Spec 13.3)."""

import logging
import os
import subprocess
import time
from pathlib import Path
from threading import Event
from unittest.mock import patch

import pytest
from PIL import Image

from app.config.defaults import Settings
from app.core.encoder import Encoder
from app.core.file_ops import SourceFile
from app.core.planner import OutputPlanner
from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.external import win_file_times
from app.workers.events import TaskStatus
from app.workers.pool_manager import WorkerPool
from app.workers.task import ConversionTask


def make_source(root: Path, name: str = "image.png") -> Path:
    path = root / name
    image = Image.new("RGB", (512, 256), "red")
    image.paste("blue", (0, 0, 175, 156))
    image.save(path)
    return path


def test_worker_warning_real_batch_continues(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """FR-20, SO-3: a creation-time warning survives conversion and event delivery."""
    source = make_source(tmp_path)
    root = tmp_path / "out"
    pool = WorkerPool(root, tmp_path)
    before = source.read_bytes()
    tasks = [ConversionTask(source, root / f"{index}.png", Settings()) for index in range(2)]
    original = win_file_times.set_creation_time

    def deny_first(path: Path, ns: int) -> None:
        if path.name == "0.png":
            raise PermissionError("Test creation time denied")
        original(path, ns)

    with caplog.at_level(logging.WARNING), patch.object(win_file_times, "set_creation_time", deny_first):
        pool.submit_batch(tasks)
        summary = pool.finished.get(timeout=30)
    assert summary.converted == 2 and summary.failed == summary.unprocessed == 0
    assert summary.size == 2 * len(before)
    events = [pool.progress.get_nowait() for _ in range(4)]
    assert [row.index for row in events] == [1, 1, 2, 2]
    assert events[1].status == TaskStatus.CONVERTED and not events[3].warnings
    assert any("0.png" in warning and warning in caplog.text for warning in events[1].warnings)
    assert all(task.output.read_bytes() == before for task in tasks)


def test_worker_failure_and_skip_do_not_block_next_file(tmp_path: Path) -> None:
    """FR-35, FR-89: one invalid input and a skip leave the next row runnable."""
    root = tmp_path / "out"
    root.mkdir()
    existing = root / "keep.png"
    existing.write_bytes(b"keep")
    source = make_source(tmp_path)
    bad = tmp_path / "broken.png"
    bad.write_bytes(b"invalid")
    pool = WorkerPool(root, tmp_path)
    pool.submit_batch([
        ConversionTask(bad, root / "bad.png", Settings()),
        ConversionTask(source, existing, Settings(), "Existing output"),
        ConversionTask(source, root / "ok.png", Settings()),
    ])
    result = pool.finished.get(timeout=30)
    assert (result.failed, result.skipped, result.converted, result.unprocessed) == (1, 1, 1, 0)
    assert existing.read_bytes() == b"keep" and not (root / "bad.png").exists()
    assert (root / "ok.png").read_bytes() == source.read_bytes()
    assert pool.console.get_nowait()
    events = [pool.progress.get_nowait() for _ in range(5)]
    assert events[1].status == TaskStatus.FAILED and events[1].reason
    assert events[2].status == TaskStatus.SKIPPED and events[2].reason
    assert pool.progress.empty()


def test_pool_cancel_real_process_cleans_and_restarts(tmp_path: Path) -> None:
    """FR-39, FR-90: kill a live encode, preserve completed work and restart."""
    root = tmp_path / "out"
    source = make_source(tmp_path)
    pool = WorkerPool(root, tmp_path)
    tasks = [ConversionTask(source, root / f"{i}.png", Settings()) for i in range(5)]
    active = Event()
    launch = subprocess.Popen
    processes = []
    normal = Encoder.encode_to_temp

    def observe(args, **kwargs):
        process = launch(args, **kwargs)
        if "lavfi" in args:
            processes.append(process)
            active.set()
        return process

    def slow_second(encoder, path, temp, settings):
        if temp.name.startswith("1."):
            temp.write_bytes(b"partial")
            encoder.runner.run(["-nostdin", "-re", "-f", "lavfi", "-i", "color=s=64x64",
                                "-t", "30", "-f", "null", "-"])
        else:
            normal(encoder, path, temp, settings)

    with patch.object(Encoder, "encode_to_temp", slow_second), patch(
        "app.core.external.ffmpeg_runner.subprocess.Popen", side_effect=observe
    ):
        pool.submit_batch(tasks)
        try:
            assert active.wait(10)
            with pytest.raises(RuntimeError):
                pool.submit_batch(tasks)
        finally:
            start = time.monotonic()
            pool.cancel()
        result = pool.finished.get(timeout=5)
        assert time.monotonic() - start < 5
    assert all(process.poll() is not None for process in processes)
    assert (result.converted, result.unprocessed, result.failed) == (1, 4, 0)
    assert list(root.iterdir()) == [tasks[0].output]
    assert not list((tmp_path / "pending").glob("*.jsonl"))
    pool.submit_batch(tasks[1:2])
    assert pool.finished.get(timeout=15).converted == 1


def test_pool_gpu_limit_only_for_hardware(tmp_path: Path) -> None:
    """FR-30, FR-32: preserve sequential default and apply the runtime session limit."""
    pool = WorkerPool(tmp_path, tmp_path, gpu_available=True, gpu_limit=2)
    count = min(5, os.cpu_count() or 1)
    for fmt, quality, expected in [("PNG", 75, count), ("AVIF", 75, min(2, count)), ("AVIF", 100, count)]:
        settings = Settings(output_format=fmt, quality=quality, worker_count=count)
        task = ConversionTask(tmp_path / "a.png", tmp_path / "b.png", settings)
        assert pool.effective_count((task,)) == expected
    assert pool.effective_count(()) == 1
    pool.submit_batch([])
    assert pool.finished.get(timeout=5).total == 0
    with pytest.raises(ValueError):
        WorkerPool(tmp_path, tmp_path, gpu_limit=0)


@pytest.mark.parametrize("hardware", [False, True])
def test_parallel_decoded_hashes_equal(tmp_path: Path, hardware: bool, caplog: pytest.LogCaptureFixture) -> None:
    """FR-30 through FR-32: compare repeated N=2,3 runs to N=1 (Spec 13.3)."""
    runner = FfmpegRunner()
    if hardware and not Encoder(runner).detect():
        pytest.skip("NVENC device required for parallel hardware comparison")
    if (os.cpu_count() or 1) < 3:
        pytest.skip("Parallel gate needs at least three logical processors")
    source = make_source(tmp_path)
    formats = ["AVIF"] * 4 if hardware else ["JPEG", "PNG", "WebP", "AVIF"]
    sources = [source]
    for number, mode in enumerate(("L", "RGB", "RGBA"), 1):
        path = tmp_path / f"sample {number}.png"
        image = Image.linear_gradient("L").resize((512, 256)).convert(mode)
        if mode == "RGBA":
            image.putalpha(Image.linear_gradient("L").resize(image.size))
        image.save(path)
        sources.append(path)
    baseline = []
    for run, count in enumerate((1, 2, 3, 2, 3)):
        root = tmp_path / str(run)
        pool = WorkerPool(root, tmp_path, gpu_available=hardware)
        tasks = [
            ConversionTask(sources[i], root / f"{i}.{fmt.lower()}",
                           Settings(output_format=fmt, worker_count=count))
            for i, fmt in enumerate(formats)
        ]
        pool.submit_batch(tasks)
        result = pool.finished.get(timeout=120)
        if hardware:
            # A successful software retry must not masquerade as an NVENC pass.
            assert not any("Retrying" in entry.message for entry in caplog.records)
        assert result.converted == len(tasks) and result.failed == 0
        hashes = []
        for task in tasks:
            decoded = runner.run(["-v", "error", "-i", task.output, "-f", "md5", "-"])
            assert decoded.returncode == 0 and decoded.stdout.startswith(b"MD5=")
            hashes.append(decoded.stdout)
        if run == 0:
            baseline = hashes
        assert hashes == baseline


def test_batch_uses_planner_and_protects_late_files(tmp_path: Path) -> None:
    """FR-35, FR-72: execute the resolved names and preserve a late collision."""
    root = tmp_path / "output"
    root.mkdir()
    source = tmp_path / "source"
    source.mkdir()
    batch = []
    for name in ("a.png", "b.png", "c.png"):
        make_source(source, name)
        batch.append(SourceFile(source, Path(name)))
    existing = root / "a.png"
    existing.write_bytes(b"existing")
    settings = Settings(output_format="PNG", existing_file_policy="Rename")
    plan = OutputPlanner.plan(batch, settings, root)
    assert plan[0].result == "rename"
    late = plan[1].output
    late.write_bytes(b"late")
    pool = WorkerPool(root, tmp_path)
    pool.submit_batch(ConversionTask.from_row(row, settings) for row in plan)
    result = pool.finished.get(timeout=30)
    assert (result.converted, result.failed, result.total) == (2, 1, 3)
    assert existing.read_bytes() == b"existing" and late.read_bytes() == b"late"
    assert set(root.iterdir()) == {existing, *(row.output for row in plan)}
    assert not list(root.rglob("*.ffpart.*"))


def test_journal_setup_failure_reports_all_and_allows_reuse(tmp_path: Path) -> None:
    """FR-89: a broken path must never leave the manager waiting forever."""
    pool = WorkerPool(tmp_path / "out", tmp_path)
    task = ConversionTask(make_source(tmp_path), tmp_path / "out" / "photo.png", Settings())
    with patch("app.workers.pool_manager.OutputJournal", side_effect=OSError("Unavailable drive")):
        pool.submit_batch([task])
        assert pool.finished.get(timeout=5).failed == 1
        assert pool.progress.get_nowait().status == TaskStatus.FAILED
    pool.submit_batch([task])
    assert pool.finished.get(timeout=15).converted == 1
