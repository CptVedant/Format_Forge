from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image

from app.core.exif_utils import ExifReader


def test_exif_reader_nested_capture_date_wins(tmp_path: Path) -> None:
    """FR-17: read the Exif subdirectory on a Unicode path."""
    path = tmp_path / "été (写真).jpg"
    metadata = Image.Exif()
    metadata[0x8769] = {0x9003: "2024:02:29 12:34:56"}
    Image.new("RGB", (2, 2)).save(path, exif=metadata)

    assert ExifReader.get_date_taken(path) == datetime(2024, 2, 29, 12, 34, 56)


@pytest.mark.parametrize("date", [None, "2023:02:29 12:34:56", "invalid"])
def test_exif_reader_missing_or_malformed_uses_creation(tmp_path: Path, date: str | None) -> None:
    """FR-17: ignore top-level dates and fall back to the file creation time."""
    path = tmp_path / "sample.jpg"
    metadata = Image.Exif()
    metadata[0x9003] = "1990:01:01 00:00:00"
    if date is not None:
        metadata[0x8769] = {0x9003: date}
    Image.new("RGB", (2, 2)).save(path, exif=metadata)
    status = path.stat()

    assert ExifReader.get_date_taken(path) == datetime.fromtimestamp(
        getattr(status, "st_birthtime", status.st_ctime)
    )


def test_exif_reader_missing_source_raises(tmp_path: Path) -> None:
    """FR-17: report the missing source when even file status is unavailable."""
    with pytest.raises(FileNotFoundError):
        ExifReader.get_date_taken(tmp_path / "missing.jpg")


def test_camera_fields_missing_tag_no_fabrication(tmp_path: Path) -> None:
    """FR-15: unrelated EXIF and file times cannot supply a missing capture date."""
    from app.core.exif_utils import camera_fields, camera_exif

    source = tmp_path / "partial.jpg"
    tags = Image.Exif()
    tags[271] = "Example"
    tags[274] = 6
    tags[315] = "Other field"
    Image.new("RGB", (24, 16)).save(source, exif=tags)
    fields = camera_fields(source)
    assert fields == {271: "Example"}
    reopened = Image.Exif()
    reopened.load(camera_exif(fields))
    assert dict(reopened) == fields
