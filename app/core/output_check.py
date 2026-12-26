"""Verified publication and recovery for Windows image outputs (FR-34, SO-4)."""

import json
import logging
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from threading import Lock
from typing import BinaryIO
from uuid import uuid4

from PIL import Image, UnidentifiedImageError, PngImagePlugin

from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.exif_utils import camera_exif, camera_fields
from app.core.file_ops import is_inside_root, needs_pillow_decode

_logger = logging.getLogger(__name__)


class OutputError(Exception):
    """An output failed verification (FR-36, FR-78)."""


def orientation(path: Path) -> int:
    """SO-5: inspect EXIF before any pixel transformations."""
    try:
        with Image.open(path) as image:
            return image.getexif().get(274, 1)
    except UnidentifiedImageError:
        # FFmpeg also supports inputs without a Pillow plugin.
        return 1


def _png_camera(data: bytes, payload: bytes) -> bytes:
    """SO-5: replace EXIF without resampling the compressed IDAT pixels."""
    output = BytesIO()
    output.write(data[:8])
    offset = 8
    while offset < len(data):
        end = offset + 12 + int.from_bytes(data[offset:offset + 4], "big")
        kind = data[offset + 4:offset + 8]
        if kind != b"eXIf":
            output.write(data[offset:end])
        if kind == b"IHDR" and payload:
            PngImagePlugin.putchunk(output, b"eXIf", payload)
        offset = end
    return output.getvalue()


def _webp_camera(data: bytes, payload: bytes, size: tuple[int, int]) -> bytes:
    """FR-15: mark the EXIF feature in VP8X and preserve the encoded frame."""
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("Invalid WebP header")
    body = bytearray(data[12:])
    if body[:4] == b"VP8X":
        body[8] |= 8
    elif body[:4] in (b"VP8 ", b"VP8L"):
        alpha = body[:4] == b"VP8L" and body[12] & 16
        canvas = b"".join((axis - 1).to_bytes(3, "little") for axis in size)
        body[:0] = b"VP8X" + (10).to_bytes(4, "little") + bytes([24 if alpha else 8, 0, 0, 0]) + canvas
    else:
        raise ValueError("Unsupported WebP container")
    body.extend(b"EXIF" + len(payload).to_bytes(4, "little") + payload)
    if len(payload) % 2:
        body.append(0)
    return b"RIFF" + (len(body) + 4).to_bytes(4, "little") + b"WEBP" + body


def copy_camera_fields(source: Path, temp: Path, fmt: str) -> None:
    """FR-15, FR-100: one metadata pass on the reserved output before verification."""
    fields = camera_fields(source)
    if not fields and fmt != "PNG":
        return
    try:
        with Image.open(temp) as image:
            size = image.size
            existing = image.getexif()
            if not fields and 274 not in existing:
                return
            if fmt != "PNG" and image.info.get("exif"):
                return  # Never add a second conflicting EXIF block.
        payload = camera_exif(fields) if fields else b""
        data = temp.read_bytes()
        if fmt == "PNG":
            updated = _png_camera(data, payload[6:])
        elif fmt == "JPEG" and data.startswith(b"\xff\xd8"):
            updated = data[:2] + b"\xff\xe1" + (len(payload) + 2).to_bytes(2, "big") + payload + data[2:]
        elif fmt == "WebP":
            updated = _webp_camera(data, payload[6:], size)
        else:
            return
        with Image.open(BytesIO(updated)) as candidate:
            tags = candidate.getexif()
            if candidate.size != size or 274 in tags:
                raise ValueError("Unexpected orientation after metadata copy")
            for tag, value in fields.items():
                directory = tags.get_ifd(34665) if tag == 36867 else tags
                if directory.get(tag) != value:
                    raise ValueError(f"EXIF field {tag} did not survive copying")
    except (OSError, ValueError, SyntaxError, IndexError, OverflowError, TypeError) as exc:
        _logger.warning("Metadata unavailable for %s: %s", source, exc)
        return
    temp.write_bytes(updated)


class OutputVerifier:
    """Every conversion must pass all four checks (FR-77, FR-78)."""

    def __init__(self, runner: FfmpegRunner) -> None:
        self.runner = runner

    @staticmethod
    def check_exit_and_size(code: int, path: Path) -> bool:
        return code == 0 and path.is_file() and path.stat().st_size > 0

    def decode_ok(self, path: Path) -> bool:
        if needs_pillow_decode(path):
            with Image.open(path) as image:
                image.load()
                return True
        result = self.runner.run([
            "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
            "-i", path.resolve(), "-map", "0:v", "-abort_on", "empty_output", "-f", "null", "-",
        ])
        return result.returncode == 0 and not result.stderr

    def dimensions(self, path: Path) -> tuple[int, int]:
        """Read stored dimensions from the first video stream (FR-78)."""
        if needs_pillow_decode(path):
            with Image.open(path) as image:
                return image.size
        for stream in self.runner.probe(path).get("streams", []):
            if stream.get("codec_type") == "video":
                width, height = stream.get("width"), stream.get("height")
                if width and height:
                    return width, height
        raise OutputError(f"Cannot read the dimensions of {path.name}. Check the image.")

    def displayed_dimensions(self, path: Path) -> tuple[int, int]:
        """SO-5: report dimensions along the displayed axes."""
        width, height = self.dimensions(path)
        return (height, width) if orientation(path) in (5, 6, 7, 8) else (width, height)

    def dimensions_match(self, source: Path, output: Path) -> bool:
        return self.dimensions(output) == self.displayed_dimensions(source) and orientation(output) == 1

    def verify(self, source: Path, output: Path, code: int) -> None:
        if not self.check_exit_and_size(code, output):
            raise OutputError("No complete output was produced. Check available space.")
        if not self.decode_ok(output):
            raise OutputError("The converted image could not be decoded. Try a different format.")
        if not self.dimensions_match(source, output):
            raise OutputError("The converted image has unexpected dimensions or rotation.")


def _identity(path: Path) -> list[int]:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or not info.st_ino:
        raise OutputError("Temporary output ownership could not be verified.")
    return [info.st_dev, info.st_ino, getattr(info, "st_birthtime_ns", info.st_ctime_ns)]


def _record(log: BinaryIO, entry: dict) -> None:
    log.write(json.dumps(entry).encode("utf8") + b"\n")
    log.flush()
    os.fsync(log.fileno())


def _lock(log: BinaryIO) -> None:
    """Lock the reserved first byte until close, including across processes."""
    if os.name == "nt":
        import msvcrt

        log.seek(0)
        msvcrt.locking(log.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(log, fcntl.LOCK_EX | fcntl.LOCK_NB)


class OutputJournal:
    """One durable run-log entry per in-flight file, independent of log rotation."""

    def __init__(self, root: Path, directory: Path) -> None:
        self.root = root.resolve()
        self.directory = directory.resolve() / "pending"
        self._startup = Lock()
        self._recovered = False
        self._owners: dict[Path, list[int]] = {}

    def check(self, path: Path) -> None:
        if ".." in path.parts or not is_inside_root(path, self.root) or path.resolve() != path.absolute():
            raise OutputError(f"Unsafe output path: {path}")

    def check_owned(self, path: Path) -> None:
        """FR-40, SO-4: verify ownership again at the publication boundary."""
        self.check(path)
        if self._owners.get(path) != _identity(path):
            raise OutputError("The temporary output was replaced. Publication stopped.")

    @contextmanager
    def reserve(self, target: Path) -> Iterator[Path]:
        """SO-4: persist intent before exclusive creation, then record identity."""
        target = target.absolute()
        # Windows can resolve a missing parent inconsistently during mkdir.
        # Serialize setup only. Encodes and verification remain parallel.
        with self._startup:
            self.check(target)
            if target.exists() or target.is_symlink():
                raise FileExistsError(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            self.check(target)
            self.directory.mkdir(parents=True, exist_ok=True)
            if not self._recovered:
                self.recover()
                self._recovered = True
        token = uuid4().hex
        temp = target.with_name(f"{target.stem}.{token}.ffpart{target.suffix}")
        self.check(temp)
        journal = self.directory / f"{token}.jsonl"
        complete = False
        try:
            with journal.open("x+b") as log:
                _lock(log)
                log.write(b" ")
                _record(log, {"root": str(self.root), "path": str(temp)})
                temp.touch(exist_ok=False)
                identity = _identity(temp)
                _record(log, {"owned": identity})
                self._owners[temp] = identity
                try:
                    yield temp
                finally:
                    self._owners.pop(temp, None)
                    if temp.exists():
                        self._abandon(log, temp, identity)
                    complete = True
        finally:
            if complete:
                try:
                    journal.unlink(missing_ok=True)
                except OSError as exc:
                    _logger.warning("Could not retire run log %s: %s", journal, exc)

    def _abandon(self, log: BinaryIO, path: Path, identity: list[int]) -> None:
        self.check(path)
        if _identity(path) != identity:
            raise OutputError("Temporary file changed ownership. Cleanup stopped.")
        _record(log, {"abandoned": True})
        path.unlink()

    def recover(self) -> list[Path]:
        """SO-4: only an unlocked, owned entry can be marked abandoned."""
        removed = []
        for journal in self.directory.glob("*.jsonl"):
            try:
                if journal.is_symlink() or not journal.is_file() or len(journal.stem) != 32:
                    continue
                with journal.open("r+b") as log:
                    _lock(log)
                    log.seek(1)
                    entries = [json.loads(line) for line in log]
                    if not entries or entries[0]["root"] != str(self.root):
                        continue
                    path = Path(entries[0]["path"])
                    self.check(path)
                    if not path.stem.endswith(f".{journal.stem}.ffpart"):
                        continue
                    if path.exists():
                        self._abandon(log, path, entries[1]["owned"])
                        removed.append(path)
                journal.unlink(missing_ok=True)
            except (OSError, ValueError, KeyError, IndexError, TypeError, OutputError) as exc:
                _logger.warning("Recovery skipped %s: %s", journal, exc)
        return removed
