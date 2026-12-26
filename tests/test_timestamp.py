import logging
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from app.core.external import win_file_times
from app.core.timestamp import TimestampCopier


def test_timestamp_copier_creation_failure_warns_and_keeps_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture,
) -> None:
    """FR-20, SO-3: log and return the warning without failing conversion."""
    source = tmp_path / "photo.jpg"
    output = tmp_path / "converted.webp"
    source.write_bytes(b"source")
    output.write_bytes(b"converted")
    os.utime(source, (1600000000, 1600000000))

    def deny_creation(path: Path, creation_ns: int) -> None:
        raise PermissionError("Access denied")

    monkeypatch.setattr(win_file_times, "set_creation_time", deny_creation)
    with caplog.at_level(logging.WARNING):
        warnings = TimestampCopier.copy_times(source, output)

    assert warnings == (caplog.records[0].getMessage(),)
    assert "creation time" in warnings[0] and str(output) in warnings[0]
    assert output.stat().st_mtime_ns == source.stat().st_mtime_ns
    assert output.read_bytes() == b"converted"
    assert source.read_bytes() == b"source"


@pytest.mark.skipif(os.name != "nt", reason="Windows timestamp integration")
def test_timestamp_copier_real_files_copy_both_times(tmp_path: Path) -> None:
    """FR-20: verify timestamps on a real converted file."""
    source = tmp_path / "entrée.jpg"
    source.touch()
    win_file_times.set_creation_time(source, 1_600_000_000_123_456_700)
    os.utime(source, (1600000000, 1650000000))
    output = tmp_path / "結果.webp"
    output.touch()
    before = source.stat()

    assert TimestampCopier.copy_times(source, output) == ()

    after = output.stat()
    assert after.st_mtime_ns == before.st_mtime_ns
    assert getattr(after, "st_birthtime_ns", after.st_ctime_ns) == getattr(
        before, "st_birthtime_ns", before.st_ctime_ns
    )


@pytest.mark.skipif(os.name != "nt", reason="Windows timestamp integration")
def test_timestamp_copier_cross_drive(tmp_path: Path) -> None:
    """FR-20: copy timestamps between the temporary and workspace drives."""
    if tmp_path.drive.lower() == Path.cwd().drive.lower():
        pytest.skip("Test requires a second drive.")
    source = tmp_path / "source.png"
    source.touch()
    win_file_times.set_creation_time(source, 1_600_000_000_123_456_700)
    with TemporaryDirectory(dir=Path.cwd()) as folder:
        output = Path(folder) / "copy.png"
        output.touch()
        assert TimestampCopier.copy_times(source, output) == ()
        info = output.stat()
        assert getattr(info, "st_birthtime_ns", info.st_ctime_ns) == 1_600_000_000_123_456_700
        assert info.st_mtime_ns == source.stat().st_mtime_ns
