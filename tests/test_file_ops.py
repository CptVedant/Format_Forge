"""Recursive image discovery and containment (FR-07, FR-40, FR-53)."""

import shutil
import stat
from pathlib import Path

import pytest
from PIL import Image

from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.file_ops import FileScanner, is_inside_root


def test_scan_long_read_only_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """FR-21, FR-53: preserve a read-only source beyond MAX_PATH."""
    album = tmp_path.joinpath(*(["旅行" * 20] * 7))
    album.mkdir(parents=True)
    source = album / "photo.png"
    Image.new("RGB", (3, 3)).save(source)
    original = source.read_bytes()
    source.chmod(stat.S_IREAD)
    runner = FfmpegRunner()
    monkeypatch.setattr(runner, "can_decode", lambda path: True)
    try:
        assert [item.path for item in FileScanner(runner).scan(tmp_path)] == [source]
        assert source.read_bytes() == original
        assert not source.stat().st_mode & stat.S_IWRITE
    finally:
        source.chmod(stat.S_IWRITE | stat.S_IREAD)


def test_scan_nested_images_sorted(tmp_path, monkeypatch):
    """FR-53: nested inputs keep their folder even with duplicate names."""
    album = tmp_path / "旅行"
    album.mkdir()
    for path in (album / "b.png", album / "A.png", tmp_path / "b.png", tmp_path / "notes.txt"):
        Image.new("RGB", (3, 3)).save(path, format="PNG")
    runner = FfmpegRunner()
    monkeypatch.setattr(runner, "can_decode", lambda path: path.suffix == ".png")
    assert [item.relative for item in FileScanner(runner).scan(tmp_path)] == [
        Path("b.png"), Path("旅行/A.png"), Path("旅行/b.png"),
    ]


def test_scan_real_decoder_checks_content(tmp_path):
    """FR-07: ignore invalid images and accept images without standard extensions."""
    binary = Path("ffmpeg/bin/ffmpeg.exe")
    executable = binary.resolve() if binary.exists() else shutil.which("ffmpeg")
    if not executable:
        pytest.skip("FFmpeg required for image discovery integration")
    path = tmp_path / "旅行 100%.data"
    Image.new("RGB", (5, 5)).save(path, format="PNG")
    tiff = tmp_path / "seek.tiff"
    Image.new("RGB", (50, 50)).save(tiff)
    (tmp_path / "bad.jpg").write_bytes(b"bad image")
    (tmp_path / "empty").touch()
    assert [item.path for item in FileScanner(FfmpegRunner(executable)).scan(tmp_path)] == [tiff, path]


def test_inside_root_traversal_rejected(tmp_path):
    """FR-40: reject siblings with shared prefixes and the root itself."""
    root = tmp_path / "out"
    assert is_inside_root(root / "旅行" / "a.jpg", root)
    assert not is_inside_root(root / ".." / "outside" / "a.jpg", root)
    assert not is_inside_root(root, root)


@pytest.mark.parametrize("suffix", [".HEIC", ".heif", ".HeIf"])
def test_heif_excluded_from_both_import_routes(tmp_path, suffix, monkeypatch):
    source = tmp_path / ("portrait" + suffix)
    Image.new("RGB", (8, 8)).save(source, format="PNG")
    scanner = FileScanner()
    monkeypatch.setattr(scanner.runner, "can_decode", lambda path: pytest.fail("unexpected probe"))
    assert scanner.scan_inputs([source]) == []
    assert scanner.scan(tmp_path) == []


def test_unsupported_content_with_supported_name(tmp_path, monkeypatch):
    source = tmp_path / "disguised.jpg"
    Image.new("RGB", (8, 8)).save(source, format="PPM")
    scanner = FileScanner()
    monkeypatch.setattr(scanner.runner, "can_decode", lambda path: True)
    assert not scanner.accepts(source)


def test_scan_deferred_and_excluded_inputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """SO-6: reject v2 and vector paths even when a decoder accepts their contents."""
    for extension in ("cr2", "CR3", "arw", "nef", "jxl", "jxr", "hdp", "svg", "cdr"):
        Image.new("RGB", (10, 10)).save(tmp_path / ("sample." + extension), format="PNG")
    scanner = FileScanner()
    monkeypatch.setattr(scanner.runner, "can_decode", lambda path: True)
    assert scanner.scan(tmp_path) == []
    assert scanner.scan_inputs(tmp_path.iterdir()) == []


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "GIF", "BMP", "TIFF", "WEBP", "AVIF"])
def test_v1_pillow_formats_import(tmp_path: Path, fmt: str) -> None:
    """SO-6: exercise the v1 raster set through actual input discovery."""
    path = tmp_path / ("fixture." + fmt.lower())
    Image.new("RGB", (96, 64), "orange").save(path, format=fmt)
    assert FileScanner().scan_inputs([path])[0].path == path


def test_invalid_heic_is_ignored(tmp_path: Path) -> None:
    """SO-6: a truncated HEIC alone cannot qualify as an image."""
    path = tmp_path / "bad.heic"
    path.write_bytes(b"bad file")
    assert not FileScanner().scan_inputs([path])
