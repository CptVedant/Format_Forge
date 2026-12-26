"""Controller contracts and worker parity (Spec 6 and 13.4, FR-50)."""

import logging
from concurrent.futures import CancelledError
from logging.handlers import RotatingFileHandler
from pathlib import Path
from threading import Event, get_ident
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from PIL import Image

from app.config.defaults import Settings
from app.config.presets import Preset
from app.core.controller import AppController, DiskSpaceWarning
from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.file_ops import SourceFile


@pytest.fixture
def controller(tmp_path: Path):
    instance = AppController(tmp_path / "runtime")
    try:
        yield instance
    finally:
        instance.close()


@pytest.fixture
def batch(tmp_path: Path) -> tuple[SourceFile, ...]:
    root = tmp_path / "旅行 (My Photos)"
    album = root / "nested"
    album.mkdir(parents=True)
    files = []
    for name in ("main.png", "nested/b.png", "nested/A.png"):
        file = SourceFile(root, Path(name))
        Image.new("RGBA", (80, 64), (200, 10, 10, 128)).save(file.path)
        files.append(file)
    return tuple(files)


def test_startup_detect_missing_and_default(controller: AppController) -> None:
    """FR-09, FR-29, FR-61: communicate missing tools and allow a clean session."""
    logger = logging.getLogger("app")
    level = logger.level
    old = list(logger.handlers)
    for handler in old:
        logger.removeHandler(handler)
    try:
        with patch("app.core.controller.shutil.which", return_value=None), patch(
            "app.core.controller.Encoder.detect"
        ) as detect:
            status = controller.startup().result(timeout=5)
            assert not status.gpu_available and len(status.missing) == 2
            assert "Install.bat" in status.message and "ffprobe" in status.message
            assert controller.config.settings == Settings()
            detect.assert_not_called()
        with patch("app.core.controller.shutil.which", return_value="ok"), patch(
            "app.core.controller.Encoder.detect", return_value=True
        ):
            assert controller.detect_encoder().gpu_available
    finally:
        for handler in list(logger.handlers):
            if isinstance(handler, RotatingFileHandler):
                logger.removeHandler(handler)
                handler.close()
        for handler in old:
            logger.addHandler(handler)
        logger.setLevel(level)


def test_import_mixed_inputs_in_background(controller: AppController, batch: tuple[SourceFile, ...]) -> None:
    """FR-52, FR-53, FR-56, FR-58, FR-76: decode once and queue previews."""
    root = batch[0].root
    (root / "bad.txt").write_text("Not an image")
    caller = get_ident()
    scan = controller._scanner.scan_inputs

    def off_thread(paths):
        assert get_ident() != caller
        return scan(paths)

    with patch.object(controller._scanner, "scan_inputs", side_effect=off_thread):
        imported = controller.import_paths([root, batch[0].path]).result(timeout=30)
    assert set(imported.files) == set(batch)
    assert imported.suggested_destination == root.with_name(root.name + " - Converted")
    assert imported.transparent
    assert imported.sizes == tuple(item.path.stat().st_size for item in imported.files)
    assert {controller.thumbnails.results.get(timeout=5).path for _ in batch} == {item.path for item in batch}
    one = controller.import_paths([batch[0].path]).result(timeout=15)
    assert one.files == batch[:1]


def test_plan_no_writes_or_processes(controller, batch, tmp_path):
    """FR-22, FR-59, FR-70: no config, directories or subprocesses during planning."""
    root = tmp_path / "new"
    options = Settings(output_format="JPEG", naming_pattern="{Number}-{Rating}")
    snapshot = set(tmp_path.rglob("*"))
    with patch.object(FfmpegRunner, "run", side_effect=AssertionError("Unexpected process")):
        preview = controller.preview(batch, options, root).result(timeout=5)
        dry = controller.start_dry_run(batch, options, root)
    assert preview == dry and all(row.flagged for row in dry)
    assert [row.output.name for row in dry] == ["001-unknown.jpg", "002-unknown.jpg", "001-unknown.jpg"]
    assert set(tmp_path.rglob("*")) == snapshot


@pytest.mark.parametrize("policy", ["Skip", "Rename", "Ask"])
def test_preview_dry_run_worker_parity(controller, batch, tmp_path, policy):
    """FR-35, FR-72: compare actual paths for all policies with missing fields."""
    root = tmp_path / "new"
    root.mkdir()
    original = root / "001-unknown.png"
    original.write_bytes(b"keep")
    settings = Settings(output_format="PNG", naming_pattern="{Number}-{Rating}", existing_file_policy=policy)
    choices = {}
    if policy == "Ask":
        unresolved = controller.start_dry_run(batch, settings, root)
        prompt, = [row for row in unresolved if row.result == "ask"]
        with pytest.raises(ValueError, match="existing file"):
            controller.start_run(batch, settings, root).result(timeout=10)
        assert not (root / "nested").exists()
        choices[prompt.source] = "Rename"
    preview = controller.preview(batch, settings, root, decisions=choices).result(timeout=5)
    dry = controller.start_dry_run(batch, settings, root, decisions=choices)
    assert dry == preview and not (root / "nested").exists()
    run = controller.start_run(batch, settings, root, decisions=choices, expected=dry).result(timeout=10)
    summary = run.finished.get(timeout=30)
    assert summary.failed == 0 and summary.skipped == int(policy == "Skip")
    assert summary.converted + summary.skipped == 3
    assert original.read_bytes() == b"keep"
    assert set(root.rglob("*.png")) == {original, *(row.output for row in dry)}
    assert all(row.output.parent == root / row.subfolder for row in dry)


def test_destination_cache_refresh_and_late_change(controller, batch, tmp_path):
    """FR-35, FR-72: do not silently change a reviewed plan on a late collision."""
    root = tmp_path / "out"
    settings = Settings(existing_file_policy="Rename")
    initial = controller.build_plan(batch, settings, root)
    first = initial[0].output
    first.parent.mkdir(parents=True)
    first.write_bytes(b"late")
    assert controller.build_plan(batch, settings, root) == initial
    with pytest.raises(ValueError, match="plan changed"):
        controller.start_run(batch, settings, root, expected=initial).result(timeout=10)
    refreshed = controller.start_dry_run(batch, settings, root)
    assert refreshed[0].result == "rename" and first.read_bytes() == b"late"
    assert controller.build_plan(batch, settings, tmp_path / "other")[0].result == "ready"


def test_space_warning_blocks_until_confirmed(controller, batch, tmp_path):
    """FR-37, FR-59: estimate on the nearest existing parent and allow explicit retry."""
    root = tmp_path / "new" / "converted"
    with patch("app.core.controller.shutil.disk_usage", return_value=SimpleNamespace(free=1)) as usage:
        with pytest.raises(DiskSpaceWarning) as raised:
            controller.start_run(batch, Settings(), root).result(timeout=5)
        usage.assert_called_once_with(tmp_path)
        assert raised.value.required == sum(item.path.stat().st_size for item in batch)
        assert not root.parent.exists()
        pool = controller.start_run(batch, Settings(), root, allow_low_space=True).result(timeout=10)
    assert pool.finished.get(timeout=20).converted == 3


def test_invalid_batch_blocks_before_writes(controller, batch, tmp_path):
    """FR-38, FR-40, FR-42: reject empty, missing, traversal and nested outputs."""
    output = tmp_path / "out"
    for invalid in ((), [SourceFile(batch[0].root, Path("gone.jpg"))],
                    [SourceFile(batch[0].root, Path("../bad.png"))]):
        with pytest.raises(ValueError):
            controller.start_run(invalid, Settings(), output).result(timeout=5)
    for folder in (batch[0].root, batch[0].root / "output"):
        with pytest.raises(ValueError) as error:
            controller.start_run(batch, Settings(), folder).result(timeout=5)
        assert str(folder) in str(error.value) and str(batch[0].root) in str(error.value)
    assert not output.exists()


@pytest.mark.parametrize("invalid,field", [
    ({"worker_count": 0}, "Worker"), ({"quality": 0}, "Quality"),
    ({"compression_effort": 10}, "effort"), ({"jpeg_background": "Blue"}, "background"),
    ({"output_format": "GIF"}, "format"), ({"existing_file_policy": "Replace"}, "policy"),
    ({"naming_pattern": "../bad"}, "naming"),
])
def test_invalid_setting_names_field(controller, batch, tmp_path, invalid, field):
    """FR-41 through FR-44: validate even a non-colliding input."""
    with pytest.raises(ValueError) as error:
        controller.start_run(batch, Settings(**invalid), tmp_path / "out").result(timeout=5)
    assert field.lower() in str(error.value).lower()
    assert not (tmp_path / "out").exists()


def test_cancel_during_preflight_blocks_dispatch(controller, batch, tmp_path):
    """FR-39: cancel before creating any destination and reject concurrent starts."""
    ready, resume = Event(), Event()
    destination = tmp_path / "out"

    def pause(folder):
        ready.set()
        assert resume.wait(5)
        return SimpleNamespace(free=2**30)

    with patch("app.core.controller.shutil.disk_usage", side_effect=pause):
        settings = Settings()
        future = controller.start_run(batch, settings, destination)
        try:
            assert ready.wait(3)
            with pytest.raises(RuntimeError):
                controller.start_run(batch, settings, destination)
            controller.cancel()
        finally:
            resume.set()
        with pytest.raises(CancelledError):
            future.result(timeout=5)
    assert not destination.exists()
    assert controller.start_run(batch, settings, destination).result(timeout=5).finished.get(timeout=20).converted == 3


def test_preset_preserves_policy_and_worker_count(controller: AppController) -> None:
    """FR-62, FR-63: output-only presets leave batch and conflict choices alone."""
    settings = Settings(existing_file_policy="Rename", output_format="PNG", naming_pattern="edited")
    applied = controller.apply_preset(settings, Preset("WebP", quality=80))
    assert applied.quality == 80 and applied.output_format == "WebP"
    assert applied.existing_file_policy == "Rename" and applied.worker_count == settings.worker_count
    assert settings.output_format == "PNG"


def test_preview_numbering_to_1000_job(controller, tmp_path):
    """FR-71, FR-72: compare preview and worker paths on both sides of 999."""
    source = tmp_path / "src"
    output = tmp_path / "out"
    source.mkdir()
    output.mkdir()
    exemplar = source / "0001.png"
    Image.new("RGB", (16, 12), "purple").save(exemplar)
    files = []
    for number in range(1, 1001):
        relative = Path(f"{number:04d}.png")
        if number > 1:
            (source / relative).hardlink_to(exemplar)
        files.append(SourceFile(source, relative))
        if number < 999:
            (output / f"{number:03d}.png").touch()
    options = Settings(naming_pattern="{Number}")
    preview = controller.preview(files, options, output).result(timeout=30)
    dry = controller.start_dry_run(files, options, output)
    assert dry == preview
    assert [row.output.name for row in dry[-2:]] == ["999.png", "1000.png"]
    worker = controller.start_run(files, options, output, expected=dry).result(timeout=30)
    summary = worker.finished.get(timeout=30)
    assert (summary.converted, summary.skipped, summary.failed) == (2, 998, 0)
    assert all(row.output.read_bytes() == exemplar.read_bytes() for row in dry[-2:])


def test_import_overlap_preserves_outer_structure(controller, batch):
    """FR-19, FR-52: drop order must not flatten paths or cause duplicate probes."""
    with patch.object(controller._scanner.runner, "can_decode", return_value=True) as decoder:
        loaded = controller.import_paths([batch[1].path, batch[1].path.parent, batch[0].root]).result(5)
    assert set(loaded.files) == set(batch)
    assert decoder.call_count == len(batch)


def test_reject_blocked_subfolder_before_creating_siblings(controller, batch, tmp_path):
    """FR-40, FR-59: reject a file blocking a mirrored folder in preflight."""
    output = tmp_path / "out"
    output.mkdir()
    blocker = output / batch[1].relative.parent
    blocker.write_bytes(b"existing")
    with pytest.raises(ValueError, match="blocked"):
        controller.start_run(batch, Settings(), output).result(5)
    assert list(output.iterdir()) == [blocker] and blocker.read_bytes() == b"existing"


def test_ask_skip_and_no_work_avoid_disk_warning(controller, batch, tmp_path):
    """FR-35, FR-37: a fully skipped batch reserves no output bytes."""
    output = tmp_path / "out"
    options = Settings(existing_file_policy="Ask")
    output.mkdir()
    original = output / batch[0].relative
    original.write_bytes(b"keep")
    answers = {batch[0].path: "Skip"}
    with patch("app.core.controller.shutil.disk_usage", side_effect=AssertionError("All skipped")):
        reviewed = controller.start_dry_run(batch[:1], options, output, decisions=answers)
        worker = controller.start_run(batch[:1], options, output, decisions=answers, expected=reviewed).result(5)
    assert worker.finished.get(timeout=5).skipped == 1
    assert original.read_bytes() == b"keep"


def test_invalid_answer_rejected_even_without_a_collision(controller, batch, tmp_path):
    """FR-35, FR-41: reject a supplied Replace policy before scheduling."""
    options = Settings(existing_file_policy="Ask")
    with pytest.raises(ValueError, match="Skip"):
        controller.start_dry_run(batch, options, tmp_path / "out", decisions={batch[0].path: "Replace"})


def test_controller_shuts_down_active_run(controller, batch, tmp_path):
    """FR-39: close must wait for cancellation cleanup before returning."""
    output = tmp_path / "out"
    entered = Event()
    ready = Event()
    from app.core.encoder import Encoder

    def pause(encoder, source, temp, settings):
        entered.set()
        assert ready.wait(5)
        encoder.runner.check_cancelled()

    with patch.object(Encoder, "encode_to_temp", pause):
        worker = controller.start_run(batch, Settings(), output).result(10)
        assert entered.wait(5)
        controller.cancel()
        ready.set()
        controller.close()
    assert not worker.running
    assert worker.finished.get_nowait().unprocessed == len(batch)
    assert not list(output.rglob("*.*"))
    with pytest.raises(RuntimeError):
        controller.start_run(batch, Settings(), output)


def test_replaced_collision_forces_second_review(controller, batch, tmp_path):
    """FR-35, FR-72: an unchanged Skip name cannot mask a replaced file."""
    target = tmp_path / "destination"
    target.mkdir()
    existing = target / batch[0].relative
    existing.write_bytes(b"first")
    dry = controller.start_dry_run(batch[:1], Settings(), target)
    existing.write_bytes(b"different contents")
    with pytest.raises(ValueError, match="plan changed"):
        controller.start_run(batch[:1], Settings(), target, expected=dry).result(10)
    assert existing.read_bytes() == b"different contents"
