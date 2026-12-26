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


@pytest.mark.parametrize("suffix", [".HEIC", ".heif"])
def test_heif_input_preserves_camera_and_orientation(tmp_path: Path, suffix: str) -> None:
    """FR-15, FR-56, FR-100, SO-6: import, preview, copy and convert actual HEVC."""
    from app.config.defaults import Settings
    from app.core.encoder import Encoder
    from app.core.exif_utils import camera_fields
    from app.core.output_check import OutputJournal
    from app.core.thumbnails import ThumbnailLoader

    folder = tmp_path / "photos"
    folder.mkdir()
    source = folder / ("portrait" + suffix)
    tags = Image.Exif()
    tags[274] = 6
    tags[271] = "Test camera"
    tags[272] = "Model B"
    tags[34665] = {36867: "2024:08:11 19:30:45"}
    image = Image.new("RGB", (128, 64), "red")
    image.paste("blue", (0, 0, 64, 64))
    image.save(source, format="HEIF", exif=tags.tobytes())
    original = source.read_bytes()
    assert [item.path for item in FileScanner().scan(folder)] == [source]
    assert FileScanner().scan_inputs([source])[0].path == source
    loader = ThumbnailLoader()
    try:
        loader.request(source)
        preview = loader.results.get(timeout=5)
        assert not preview.placeholder and preview.image.size == (64, 128)
    finally:
        loader.close()
    root = tmp_path / "converted"
    journal = OutputJournal(root, tmp_path)
    encoder = Encoder()
    copy = root / ("original" + suffix)
    encoder.convert(source, copy, Settings(), journal)
    assert copy.read_bytes() == original
    for fmt, ext in (("JPEG", "jpg"), ("PNG", "png"), ("WebP", "webp"), ("AVIF", "avif")):
        target = root / ("result." + ext)
        encoder.convert(source, target, Settings(output_format=fmt), journal)
        with Image.open(target) as decoded:
            assert decoded.size == (64, 128)
            assert 274 not in decoded.getexif()
            assert decoded.convert("RGB").getpixel((20, 20))[2] > 200
        if fmt != "AVIF":
            assert camera_fields(target) == {271: "Test camera", 272: "Model B", 36867: "2024:08:11 19:30:45"}
    assert source.read_bytes() == original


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
