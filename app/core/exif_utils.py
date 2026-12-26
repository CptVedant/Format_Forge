"""Read capture dates for naming (FR-17)."""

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
