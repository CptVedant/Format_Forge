"""Read capture dates for naming (FR-17)."""

import logging
from datetime import datetime
from pathlib import Path

from PIL import Image

_EXIF_IFD = 0x8769
_DATE_TIME_ORIGINAL = 0x9003


class ExifReader:
    """Read the camera's local capture date without changing the source."""

    @staticmethod
    def get_date_taken(path: Path) -> datetime:
        """Return DateTimeOriginal or the Windows creation date (FR-17)."""
        try:
            with Image.open(path) as image:
                fields = image.getexif().get_ifd(_EXIF_IFD)
                value = fields.get(_DATE_TIME_ORIGINAL)
                if isinstance(value, bytes):
                    value = value.decode("ascii")
                if isinstance(value, str):
                    return datetime.strptime(value.rstrip("\x00 "), "%Y:%m:%d %H:%M:%S")
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            # Unsupported images and malformed dates still have file timestamps.
            pass

        status = path.stat()
        # Windows Python 3.11 exposes creation time through st_ctime.
        return datetime.fromtimestamp(getattr(status, "st_birthtime", status.st_ctime))


def camera_fields(source: Path) -> dict[int, str]:
    """FR-15: select only the approved v1 camera fields from the source."""
    try:
        with Image.open(source) as image:
            tags = image.getexif()
            values = {271: tags.get(271), 272: tags.get(272)}
            values[_DATE_TIME_ORIGINAL] = tags.get_ifd(_EXIF_IFD).get(_DATE_TIME_ORIGINAL)
            result = {}
            for key, value in values.items():
                if isinstance(value, bytes):
                    value = value.decode("ascii")
                if isinstance(value, str):
                    value = value.rstrip("\x00 ")
                    if value and "\x00" not in value and len(value) <= 1024 and value.isascii():
                        result[key] = value
            return result
    except (OSError, ValueError, SyntaxError, TypeError, Image.DecompressionBombError) as exc:
        logging.getLogger(__name__).warning("Could not read camera fields for %s: %s", source, exc)
        return {}


def camera_exif(fields: dict[int, str]) -> bytes:
    """FR-100: DateTimeOriginal belongs in the Exif subdirectory."""
    tags = Image.Exif()
    for key, value in fields.items():
        if key == _DATE_TIME_ORIGINAL:
            tags[_EXIF_IFD] = {key: value}
        else:
            tags[key] = value
    return tags.tobytes()
