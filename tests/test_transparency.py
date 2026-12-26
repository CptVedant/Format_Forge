"""Transparency handling with real encodes (FR-75 and FR-76)."""

from pathlib import Path

import pytest
from PIL import Image

from app.config.defaults import Settings
from app.core.encoder import Encoder
from app.core.output_check import OutputJournal
from app.core.transparency import has_transparency


@pytest.mark.parametrize("background,expected", [("White", 255), ("Black", 0)])
def test_jpeg_alpha_composited(tmp_path: Path, background: str, expected: int) -> None:
    """FR-75: hidden red must never leak through a transparent corner."""
    source = tmp_path / "a.png"
    image = Image.new("RGBA", (128, 64), (255, 0, 0, 0))
    image.paste((255, 0, 0, 255), (64, 0, 128, 64))
    image.save(source)
    assert has_transparency(source)
    target = tmp_path / "out" / "a.jpg"
    settings = Settings(output_format="JPEG", jpeg_background=background)
    Encoder().convert(source, target, settings, OutputJournal(target.parent, tmp_path))
    with Image.open(target) as result:
        assert all(abs(value - expected) < 5 for value in result.getpixel((5, 5)))
        assert result.getpixel((100, 5))[0] > 240


@pytest.mark.parametrize("mode", ["RGB", "RGBA"])
def test_transparency_opaque_skips_filter(tmp_path: Path, mode: str) -> None:
    """FR-76: an opaque alpha channel counts as opaque."""
    source = tmp_path / "opaque.png"
    Image.new(mode, (16, 16), "red").save(source)
    assert not has_transparency(source)
    assert "-filter:v:0" not in Encoder.build_command(source, tmp_path / "a.jpg", Settings(output_format="JPEG"))


def test_avif_mask_rotated_and_preserved(tmp_path: Path) -> None:
    """FR-76, SO-5: rotate the AVIF alpha plane together with its colour."""
    source = tmp_path / "mask.png"
    image = Image.new("RGBA", (256, 128), (0, 255, 0, 255))
    image.paste((255, 0, 0, 32), (0, 0, 128, 128))
    tags = Image.Exif()
    tags[274] = 6
    image.save(source, exif=tags)
    target = tmp_path / "out" / "mask.avif"
    Encoder().convert(source, target, Settings(output_format="AVIF"), OutputJournal(target.parent, tmp_path))
    with Image.open(target) as result:
        assert result.size == (128, 256)
        assert result.getpixel((10, 10))[3] == 32
        assert result.getpixel((10, 200))[3] == 255
