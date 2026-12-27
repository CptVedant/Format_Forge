"""Real OpenCL conversions must succeed without an invisible software retry."""

from unittest.mock import patch
from concurrent.futures import CancelledError, ThreadPoolExecutor

import pytest
from PIL import Image, ImageOps

from app.config.defaults import Settings
from app.core.encoder import Encoder
from app.core.gpu_pixels import GpuError, detect_gpu
from app.core.controller import StartupStatus


def test_independent_devices():
    status = StartupStatus((), False, pixel_device="GPU")
    for fmt in ("JPEG", "PNG", "WebP"):
        assert status.supports_gpu(fmt, 100)
        assert not StartupStatus((), True).supports_gpu(fmt, 75)
    assert not status.supports_gpu("AVIF", 75)
    assert not status.supports_gpu("Original", 75)


@pytest.mark.parametrize("fmt,quality", [("JPEG", 95), ("WebP", 85), ("WebP", 100), ("PNG", 75)])
def test_gpu_pixels(tmp_path, fmt, quality):
    if detect_gpu() is None:
        pytest.skip("No working OpenCL GPU")
    source = tmp_path / "source.png"
    target = tmp_path / ("out." + fmt.lower())
    photo = Image.new("RGBA", (129, 65), (255, 0, 0, 255))
    photo.paste((0, 0, 255, 128), (0, 0, 63, 65))
    tags = Image.Exif()
    tags[274] = 6
    tags[271] = "Camera"
    photo.save(source, exif=tags)
    encoder = Encoder()
    encoder.pixel_gpu = True
    with patch.object(encoder, "retry_on_cpu", side_effect=AssertionError("Unexpected fallback")):
        encoder.encode_to_temp(source, target, Settings(output_format=fmt, quality=quality))
    with Image.open(target) as decoded, Image.open(source) as original:
        assert decoded.size == (65, 129)
        assert decoded.getexif()[271] == "Camera"
        pixels = decoded.convert("RGBA")
        if fmt == "PNG" or quality == 100:
            assert pixels.tobytes() == ImageOps.exif_transpose(original).tobytes()
        assert pixels.getpixel((32, 100))[0] > 210
        if fmt == "JPEG":
            assert abs(pixels.getpixel((32, 20))[0] - 127) < 10
        else:
            assert pixels.getpixel((32, 20))[3] == 128


def test_concurrent_images(tmp_path):
    if detect_gpu() is None:
        pytest.skip("No working OpenCL GPU")
    source = tmp_path / "texture.png"
    photo = Image.effect_noise((513, 257), 90).convert("RGB")
    photo.save(source)
    encoder = Encoder()
    encoder.pixel_gpu = True

    def convert(fmt):
        target = tmp_path / ("batch." + fmt.lower())
        encoder.encode_to_temp(source, target, Settings(output_format=fmt))
        with Image.open(target) as result:
            result.load()
            assert result.size == photo.size
            if fmt == "PNG":
                assert result.convert("RGB").tobytes() == photo.tobytes()

    with patch.object(encoder, "retry_on_cpu", side_effect=AssertionError("Unexpected fallback")):
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(convert, ["PNG", "JPEG", "WebP"]))


def test_retry_and_cancel(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (16, 16), "blue").save(source)
    target = tmp_path / "out.png"
    encoder = Encoder()
    encoder.pixel_gpu = True
    settings = Settings(output_format="PNG")
    with patch("app.core.encoder.prepare_image", side_effect=GpuError()) as prepare:
        encoder.encode_to_temp(source, target, settings)
        prepare.assert_called_once()
        encoder.pixel_gpu = False
        encoder.encode_to_temp(source, target, settings)
        prepare.assert_called_once()
    encoder.pixel_gpu = True
    with patch("app.core.encoder.prepare_image", side_effect=CancelledError()), patch.object(encoder, "retry_on_cpu") as retry:
        with pytest.raises(CancelledError):
            encoder.encode_to_temp(source, target, settings)
        retry.assert_not_called()
