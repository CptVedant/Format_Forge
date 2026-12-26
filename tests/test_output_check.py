"""Real-file recovery and verification boundaries (FR-34, FR-36, FR-40, FR-78)."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image

from app.config.defaults import Settings
from app.core.encoder import Encoder
from app.core.output_check import OutputError, OutputJournal


def test_reserve_logs_before_creation(tmp_path: Path) -> None:
    """SO-4: the run must persist its intended path before touching output."""
    journal = OutputJournal(tmp_path, tmp_path)
    original = Path.touch

    def inspect(path: Path, **kwargs) -> None:
        record = next(journal.directory.glob("*.jsonl"))
        with record.open("rb") as stream:
            stream.seek(1)  # Byte zero is locked by the active run.
            assert json.loads(stream.readline())["path"] == str(path)
        assert not path.exists()
        original(path, **kwargs)

    with patch.object(Path, "touch", inspect):
        with journal.reserve(tmp_path / "photo.jpg") as part:
            assert part.name.startswith("photo.") and part.name.endswith(".ffpart.jpg")
            assert journal.recover() == []
            assert part.exists()
    assert not part.exists()


def test_recovery_real_crash_removes_only_abandoned(tmp_path: Path) -> None:
    """SO-4: a dead owner releases its lock. Leave active and unrelated files alone."""
    script = """
import os, sys
from pathlib import Path
from app.core.output_check import OutputJournal
root = Path(sys.argv[1])
with OutputJournal(root, root).reserve(root / 'photo.jpg') as part:
    part.write_bytes(b'partial')
    os._exit(41)
"""
    child = subprocess.run([sys.executable, "-c", script, str(tmp_path)], timeout=15)
    assert child.returncode == 41
    abandoned, = tmp_path.glob("*.ffpart.jpg")
    journal = OutputJournal(tmp_path, tmp_path)
    unrelated = tmp_path / ("photo." + "a" * 32 + ".ffpart.jpg")
    unrelated.write_bytes(b"unrelated")
    with journal.reserve(tmp_path / "active.jpg") as active:
        assert not abandoned.exists() and active.exists()
        assert unrelated.read_bytes() == b"unrelated"
        assert journal.recover() == []


def test_recovery_intent_only_keeps_unowned(tmp_path: Path) -> None:
    """SO-4: crash before creation must tolerate a missing file or later reuse."""
    journal = OutputJournal(tmp_path, tmp_path)
    journal.directory.mkdir()
    for digit in ("a", "b"):
        token = digit * 32
        path = tmp_path / f"input.{token}.ffpart.jpg"
        record = journal.directory / f"{token}.jsonl"
        record.write_text(" " + json.dumps({"root": str(journal.root), "path": str(path)}) + "\n")
    path.write_bytes(b"other owner")
    assert journal.recover() == []
    assert path.read_bytes() == b"other owner"
    assert list(journal.directory.iterdir()) == [record]


def test_output_replaced_temp_preserved(tmp_path: Path) -> None:
    """SO-4: a different file at the logged path does not belong to the run."""
    journal = OutputJournal(tmp_path, tmp_path)
    replacement = tmp_path / "foreign.jpg"
    replacement.write_bytes(b"mine")
    with pytest.raises(OutputError):
        with journal.reserve(tmp_path / "photo.jpg") as part:
            replacement.replace(part)
    assert journal.recover() == []
    assert part.read_bytes() == b"mine"


def test_output_late_collision_preserved(tmp_path: Path) -> None:
    """FR-34, FR-35: a new file after planning still wins."""
    source = tmp_path / "photo.png"
    Image.new("RGB", (4, 4)).save(source)
    target = tmp_path / "out" / "converted.png"
    encoder = Encoder()
    encode = encoder.encode_to_temp

    def collide(*args):
        encode(*args)
        target.write_bytes(b"existing")

    with patch.object(encoder, "encode_to_temp", side_effect=collide):
        with pytest.raises(FileExistsError):
            encoder.convert(source, target, Settings(), OutputJournal(target.parent, tmp_path))
    assert target.read_bytes() == b"existing"
    assert list(target.parent.iterdir()) == [target]


def test_output_invalid_files_rejected(tmp_path: Path) -> None:
    """FR-36, FR-78: check size, exit status, corruption and dimensions."""
    verifier = Encoder().verifier
    source = tmp_path / "input.png"
    Image.new("RGB", (64, 64)).save(source)
    output = tmp_path / "out.png"
    output.touch()
    with pytest.raises(OutputError):
        verifier.verify(source, output, 0)
    output.write_bytes(b"bad")
    with pytest.raises(OutputError):
        verifier.verify(source, output, 0)
    Image.new("RGB", (64, 63)).save(output)
    for code in (0, 1):
        with pytest.raises(OutputError):
            verifier.verify(source, output, code)


def test_output_escape_rejected(tmp_path: Path) -> None:
    """FR-40: reject sibling destinations before creating folders."""
    journal = OutputJournal(tmp_path / "out", tmp_path)
    with pytest.raises(OutputError):
        with journal.reserve(tmp_path / "outside" / "a.jpg"):
            pytest.fail("Outside output reserved")
    assert not (tmp_path / "outside").exists()


def test_replaced_after_verification_never_published(tmp_path: Path) -> None:
    """SO-4, FR-40: a replacement cannot be promoted as verified output."""
    encoder = Encoder()
    target = tmp_path / "out" / "test.png"

    def replace(source: Path, temp: Path, settings: Settings) -> None:
        other = tmp_path / "unrelated.png"
        other.write_bytes(b"unrelated")
        other.replace(temp)

    with patch.object(encoder, "encode_to_temp", side_effect=replace):
        with pytest.raises(OutputError):
            encoder.convert(tmp_path / "source.png", target, Settings(), OutputJournal(target.parent, tmp_path))
    assert not target.exists()
    remaining, = target.parent.iterdir()
    assert remaining.read_bytes() == b"unrelated"


def test_journal_parallel_new_folder_safe(tmp_path: Path) -> None:
    """FR-40, FR-59: concurrent first writes share checked directory creation."""
    from concurrent.futures import ThreadPoolExecutor

    journal = OutputJournal(tmp_path / "new", tmp_path)

    def reserve(index: int) -> None:
        target = journal.root / str(index // 3) / f"{index}.png"
        with journal.reserve(target) as part:
            part.write_bytes(b"test")
            journal.check_owned(part)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(reserve, range(90)))
    assert not any(item.is_file() for item in journal.root.rglob("*"))
