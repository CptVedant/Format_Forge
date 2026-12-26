import os
import stat
from pathlib import Path

import pytest

from app.core.external.win_file_times import set_creation_time

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows FILETIME integration")
CREATED = 1_600_000_000_123_456_700


@pytest.mark.parametrize("long_path", [False, True])
def test_set_creation_time_unicode_preserves_modified(tmp_path: Path, long_path: bool) -> None:
    """FR-20, FR-45: exercise real Windows paths and full FILETIME precision."""
    folder = tmp_path
    if long_path:
        while len(str(folder)) < 260:
            folder /= "photos-été-2026"
        folder.mkdir(parents=True)
    output = folder / "庭 (1).png"
    output.touch()
    before = output.stat()
    set_creation_time(output, CREATED)
    after = output.stat()
    assert getattr(after, "st_birthtime_ns", after.st_ctime_ns) == CREATED
    assert after.st_mtime_ns == before.st_mtime_ns


def test_set_creation_time_read_only_preserves_attributes(tmp_path: Path) -> None:
    """FR-20: exercise read-only output without clearing its protection."""
    output = tmp_path / "readonly.png"
    output.touch()
    output.chmod(stat.S_IREAD)
    try:
        try:
            set_creation_time(output, CREATED)
        except PermissionError:
            assert output.exists()
        else:
            info = output.stat()
            assert getattr(info, "st_birthtime_ns", info.st_ctime_ns) == CREATED
        assert output.stat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
    finally:
        output.chmod(stat.S_IWRITE)


def test_set_creation_time_missing_output_raises(tmp_path: Path) -> None:
    """FR-20: opening a missing output must never create it."""
    path = tmp_path / "missing.png"
    with pytest.raises(FileNotFoundError):
        set_creation_time(path, CREATED)
    assert not path.exists()
