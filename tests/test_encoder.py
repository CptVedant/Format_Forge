"""Real file conversions and native mappings (FR-09 through FR-15, FR-100)."""

import subprocess
from concurrent.futures import CancelledError
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image, ImageOps

from app.config.defaults import Settings
from app.core.encoder import Encoder, codec_options
from app.core.output_check import OutputError, OutputJournal


@pytest.fixture
def photo(tmp_path: Path) -> Path:
    source = tmp_path / "旅行 (photo).jpg"
    image = Image.new("RGB", (128, 64), "red")
    image.paste("blue", (0, 0, 64, 64))
    tags = Image.Exif()
    tags[274] = 6
    tags[271] = "Test camera"
    tags[272] = "Model B"
    tags[34665] = {36867: "2024:08:11 19:30:45"}
    image.save(source, exif=tags, quality=98)
    return source


@pytest.mark.parametrize("fmt,extension", [("JPEG", "jpg"), ("PNG", "png"), ("WebP", "webp"), ("AVIF", "avif")])
def test_convert_oriented_file_verified(photo: Path, fmt: str, extension: str) -> None:
    """FR-15, FR-78, FR-100, SO-5: inspect pixels and metadata after reopening."""
    root = photo.parent / "out"
    target = root / f"portrait.{extension}"
    original = photo.read_bytes()
    encoder = Encoder()
    args = encoder.build_command(photo, target, Settings(output_format=fmt))
    assert args[args.index("-map_metadata") + 1] == "0"
    encoder.convert(photo, target, Settings(output_format=fmt), OutputJournal(root, photo.parent))
    assert photo.read_bytes() == original
    with Image.open(target) as result:
        assert encoder.verifier.displayed_dimensions(photo) == (64, 128)
        assert result.size == (64, 128)
        assert 274 not in result.getexif()
        assert ImageOps.exif_transpose(result).size == result.size
        assert result.convert("RGB").getpixel((20, 20))[2] > 200
        assert result.convert("RGB").getpixel((20, 100))[0] > 200
        if fmt != "AVIF":
            assert result.getexif()[271] == "Test camera"
            assert result.getexif()[272] == "Model B"
            assert result.getexif().get_ifd(34665)[36867] == "2024:08:11 19:30:45"
        else:
            assert "Model=Model B" in args
            assert "Make=Test camera" in args
            assert "DateTimeOriginal=2024:08:11 19:30:45" in args
    assert list(root.iterdir()) == [target]


@pytest.mark.parametrize("tag", range(1, 9))
def test_convert_all_orientations_correct_pixels(photo: Path, tag: int) -> None:
    """SO-5, FR-78: all rotations and reflections must match displayed pixels."""
    source = photo.with_suffix(".png")
    with Image.open(photo) as image:
        tags = image.getexif()
        tags[274] = tag
        image.save(source, exif=tags)
    root = photo.parent / "out"
    target = root / "converted.png"
    Encoder().convert(source, target, Settings(output_format="PNG"), OutputJournal(root, photo.parent))
    with Image.open(source) as original, Image.open(target) as result:
        expected = ImageOps.exif_transpose(original)
        assert expected.size == result.size
        assert result.tobytes() == expected.tobytes()
        assert 274 not in result.getexif()


def test_orient_before_resize_correct_size(photo: Path) -> None:
    """SO-5: resizing a rotated photo uses its displayed axes."""
    target = photo.with_suffix(".webp")
    encoder = Encoder()
    args = encoder.build_command(photo, target, Settings(output_format="WebP"), size=(32, 64))
    assert encoder.runner.run(args).returncode == 0
    with Image.open(target) as result:
        assert result.size == (32, 64)
        assert result.getpixel((10, 10))[2] > 200
        assert result.getpixel((10, 50))[0] > 200


def test_copy_rename_only_identical(photo: Path) -> None:
    """FR-34: rename-only preserves orientation and all original bytes."""
    target = photo.parent / "out" / "copy.jpg"
    Encoder().convert(photo, target, Settings(), OutputJournal(target.parent, photo.parent))
    assert target.read_bytes() == photo.read_bytes()


def test_gpu_failure_retries_once_on_cpu(photo: Path) -> None:
    """FR-12: simulate a device failure and exercise the real software retry."""
    encoder = Encoder()
    encoder.gpu_available = True
    run = encoder.runner.run

    def fail_gpu(args, **kwargs):
        if "av1_nvenc" in args:
            return subprocess.CompletedProcess(args, 1, b"", b"No capable devices found")
        return run(args, **kwargs)

    target = photo.parent / "out" / "retry.avif"
    with patch.object(encoder.runner, "run", side_effect=fail_gpu) as calls:
        encoder.convert(photo, target, Settings(output_format="AVIF"), OutputJournal(target.parent, photo.parent))
    codecs = [call.args[0] for call in calls.call_args_list if "-c:v" in call.args[0]]
    assert [args[args.index("-c:v") + 1] for args in codecs] == ["av1_nvenc", "libsvtav1"]
    assert target.is_file()


def test_mapping_quality_boundaries_valid() -> None:
    """FR-13, FR-74: check both endpoints and avoid automatic GPU CQ."""
    for quality in (0, 101):
        with pytest.raises(ValueError):
            codec_options(Settings(output_format="JPEG", quality=quality))
    for quality, scale in [(1, "31"), (100, "2")]:
        args = codec_options(Settings(output_format="JPEG", quality=quality))
        assert args[args.index("-q:v") + 1] == scale
    assert "-lossless" in codec_options(Settings(output_format="WebP", quality=100))
    assert "lossless=1" in codec_options(Settings(output_format="AVIF", quality=100), True)
    for effort in (0, 9):
        assert codec_options(Settings(output_format="PNG", compression_effort=effort))[-1] == str(effort)


def test_cancel_partial_cleanup_preserves_source(photo: Path) -> None:
    """FR-39: cancellation removes only the temporary and never retries."""
    root = photo.parent / "out"
    encoder = Encoder()
    encoder.gpu_available = True
    encoder.runner.terminate_all()
    original = photo.read_bytes()
    with pytest.raises(CancelledError):
        encoder.convert(photo, root / "a.avif", Settings(output_format="AVIF"),
                        OutputJournal(root, photo.parent))
    assert photo.read_bytes() == original
    assert not root.exists()  # Cancel was already set before reservation.


def test_encoder_detect_unavailable_cpu_selected() -> None:
    """FR-09, FR-11: a listed encoder alone does not prove the device works."""
    encoder = Encoder()
    with patch.object(encoder.runner, "run") as run:
        run.return_value = subprocess.CompletedProcess([], 1, b"", b"device unavailable")
        assert not encoder.detect()
        assert "av1_nvenc" in run.call_args.args[0]
        assert "libsvtav1" in codec_options(Settings(output_format="AVIF"), encoder.gpu_available)


@pytest.mark.parametrize("fmt", ["PNG", "WebP", "AVIF"])
def test_maximum_encoder_real_decode(tmp_path: Path, fmt: str) -> None:
    """FR-13, FR-74: explicit lossless mode preserves the codec input."""
    source = tmp_path / "gradient.png"
    image = Image.new("RGB", (257, 129))
    image.putdata([(x % 256, y % 256, x * y % 256) for y in range(129) for x in range(257)])
    image.save(source)
    target = tmp_path / "out" / ("image." + fmt.lower())
    settings = Settings(output_format=fmt, quality=100, compression_effort=9)
    encoder = Encoder()
    encoder.convert(source, target, settings, OutputJournal(target.parent, tmp_path))
    with Image.open(target) as result:
        assert result.size == image.size
        assert result.convert("RGB").tobytes() == image.tobytes()


def test_encoder_failure_cleanup_and_retry_message(photo: Path) -> None:
    """FR-34, FR-47: leave no partial file after a drive-full error."""
    root = photo.parent / "out"
    encoder = Encoder()
    journal = OutputJournal(root, photo.parent)
    failure = subprocess.CompletedProcess([], 1, b"", b"No space left on device")
    with patch.object(encoder.runner, "run", return_value=failure):
        with pytest.raises(OutputError, match="full"):
            encoder.convert(photo, root / "out.jpg", Settings(output_format="JPEG"), journal)
    assert list(root.iterdir()) == []
    assert list(journal.directory.iterdir()) == []


def test_detect_hardware_and_retry_real_file(tmp_path: Path) -> None:
    """FR-09, FR-12: exercise the installed device or its CPU fallback."""
    encoder = Encoder()
    detected = encoder.detect()
    source = tmp_path / "frame.png"
    Image.new("RGB", (512, 256), "blue").save(source)
    target = tmp_path / "out" / "tested.avif"
    with patch.object(encoder.runner, "run", wraps=encoder.runner.run) as calls:
        encoder.convert(source, target, Settings(output_format="AVIF"), OutputJournal(target.parent, tmp_path))
    command = calls.call_args_list[0].args[0]
    assert ("av1_nvenc" in command) == detected
    with Image.open(target) as result:
        assert result.convert("RGB").getpixel((0, 0))[2] > 200


def test_webp_preset_quality_changes_decoded_image(tmp_path: Path) -> None:
    """FR-13: the converter must apply the selected level, not only accept the option."""
    image = Image.new("RGB", (257, 129))
    image.putdata([(x % 256, y % 256, (x * y) % 256) for y in range(129) for x in range(257)])
    source = tmp_path / "sample.png"
    image.save(source)
    root = tmp_path / "results"
    encoder = Encoder()
    journal = OutputJournal(root, tmp_path)
    pixels = []
    for level in (70, 75, 80):
        target = root / f"{level}.webp"
        encoder.convert(source, target, Settings(output_format="WebP", quality=level), journal)
        with Image.open(target) as result:
            pixels.append(result.convert("RGB").tobytes())
    assert len(set(pixels)) == 3


def test_cpu_avif_100_preserves_rgba_even_on_gpu_machine(tmp_path: Path) -> None:
    """FR-13: test the real application route at maximum quality with alpha."""
    source = tmp_path / "mask.png"
    image = Image.new("RGBA", (128, 128), (15, 149, 207, 193))
    image.paste((200, 21, 7, 37), (0, 0, 60, 80))
    image.save(source)
    target = tmp_path / "out" / "mask.avif"
    encoder = Encoder()
    encoder.gpu_available = True
    with patch.object(encoder.runner, "run", wraps=encoder.runner.run) as calls:
        encoder.convert(source, target, Settings(output_format="AVIF", quality=100),
                        OutputJournal(target.parent, tmp_path))
    assert all("av1_nvenc" not in call.args[0] for call in calls.call_args_list)
    with Image.open(target) as result:
        assert result.convert("RGBA").tobytes() == image.tobytes()
