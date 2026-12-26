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
    source.write_bytes(b"fixture")
    source.chmod(stat.S_IREAD)
    runner = FfmpegRunner()
    monkeypatch.setattr(runner, "can_decode", lambda path: True)
    try:
        assert [item.path for item in FileScanner(runner).scan(tmp_path)] == [source]
        assert source.read_bytes() == b"fixture"
        assert not source.stat().st_mode & stat.S_IWRITE
    finally:
        source.chmod(stat.S_IWRITE | stat.S_IREAD)


def test_scan_nested_images_sorted(tmp_path, monkeypatch):
    """FR-53: nested inputs keep their folder even with duplicate names."""
    album = tmp_path / "旅行"
    album.mkdir()
    for path in (album / "b.png", album / "A.png", tmp_path / "b.png", tmp_path / "notes.txt"):
        path.touch()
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
