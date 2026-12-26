"""Inspect actual pixels before selecting the JPEG background (FR-75, FR-76)."""

from pathlib import Path

from PIL import Image, UnidentifiedImageError


def has_transparency(path: Path) -> bool:
    """An opaque alpha plane needs no compositing, even for palette inputs."""
    try:
        with Image.open(path) as image:
            if not image.has_transparency_data:
                return False
            alpha = image.convert("RGBA").getchannel("A")
            return alpha.getextrema()[0] < 255
    except UnidentifiedImageError:
        # Allow FFmpeg to handle sources without a Pillow decoder.
        return False


def jpeg_filter(background: str) -> str:
    """Use the oriented frame itself to size the solid background (FR-75)."""
    return (
        "format=rgba,split[fg][bg];"
        f"[bg]drawbox=color={background.lower()}:t=fill:replace=1[base];"
        "[base][fg]overlay=format=rgb"
    )
