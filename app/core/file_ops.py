"""Recursive image import and output path checks (FR-07, FR-40, FR-53)."""

import os
import stat
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.validator import InputValidator


@dataclass(frozen=True)
class SourceFile:
    root: Path
    relative: Path

    @property
    def path(self) -> Path:
        return self.root / self.relative


def is_inside_root(path: Path, root: Path) -> bool:
    """Check the resolved child, including existing links and junctions."""
    try:
        base = root.resolve()
        target = path.resolve()
        return target != base and target.is_relative_to(base)
    except (OSError, RuntimeError, ValueError):
        return False


def _raise_scan_error(error: OSError) -> None:
    raise error


# SO-6: restrict Pillow to the seven v1 decoders, including for renamed files.
INPUT_FORMATS = ("JPEG", "PNG", "GIF", "BMP", "TIFF", "WEBP", "AVIF")
INPUT_PATTERNS = ("*.jpg", "*.jpeg", "*.jpe", "*.jfif", "*.png", "*.gif", "*.bmp",
                  "*.tif", "*.tiff", "*.webp", "*.avif")
DEFERRED_INPUTS = frozenset({
    ".heic", ".heif", ".heics", ".heifs", ".hif", ".cr2", ".cr3", ".nef", ".arw", ".raw", ".dng", ".jxl", ".jxr", ".hdp", ".wdp",
    ".svg", ".svgz", ".cdr", ".eps", ".ps", ".orf", ".raf", ".rw2", ".pef", ".srw",
})


def needs_pillow_decode(path: Path) -> bool:
    """SO-6: use Pillow to select the first frame of a GIF."""
    try:
        with Image.open(path) as image:
            return image.format == "GIF"
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return False


class FileScanner:
    def __init__(self, runner: FfmpegRunner | None = None) -> None:
        self.runner = runner or FfmpegRunner()

    def accepts(self, path: Path) -> bool:
        """FR-07, SO-6: verify actual image contents before accepting a v1 input."""
        if path.suffix.casefold() in DEFERRED_INPUTS:
            return False
        try:
            with Image.open(path, formats=INPUT_FORMATS) as image:
                image.load()
                if image.format == "GIF":
                    return True
        except (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError):
            return False
        return self.runner.can_decode(path)

    def scan_inputs(self, paths: Iterable[Path]) -> list[SourceFile]:
        """FR-52, FR-53: import individual files and folders once per path."""
        batch: dict[Path, SourceFile] = {}
        # A dropped file can also be part of a dropped folder. Scan outer
        # folders first so the same file always retains its relative path.
        folders = set()
        files = []
        for path in paths:
            if _linked(path):
                continue
            if path.is_dir():
                folders.add(path.resolve())
            elif path.is_file():
                files.append(path.resolve())
        roots = []
        for folder in sorted(folders, key=lambda item: (len(item.parts), item)):
            if any(folder.is_relative_to(root) for root in roots):
                continue
            roots.append(folder)
            for item in self.scan(folder):
                batch[item.path] = item
        for path in files:
            if path not in batch and self.accepts(path):
                batch[path] = SourceFile(path.parent, Path(path.name))
        return list(batch.values())

    def scan(self, root: Path) -> list[SourceFile]:
        """Import real files only. Avoid junction cycles on Windows 3.11 too."""
        InputValidator.validate_source_folder(root)
        root = root.resolve()
        batch = []
        for folder, directories, files in os.walk(root, onerror=_raise_scan_error):
            parent = Path(folder)
            directories[:] = sorted(
                (name for name in directories if not _linked(parent / name)),
                key=str.casefold,
            )
            for name in sorted(files, key=str.casefold):
                path = parent / name
                if not _linked(path) and path.is_file() and self.accepts(path):
                    batch.append(SourceFile(root, path.relative_to(root)))
        return batch


def _linked(path: Path) -> bool:
    status = path.lstat()
    return stat.S_ISLNK(status.st_mode) or bool(
        getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


class FileRenamer:
    """Reserve planned names alongside existing directory entries."""

    def __init__(self, folder: Path, subdirectories: set[str] | None = None, *,
                 listings: dict[Path, frozenset[str]] | None = None) -> None:
        self.taken = set(subdirectories or ())
        if listings is not None and folder in listings:
            self.taken.update(listings[folder])
        else:
            if folder.exists() and not folder.is_dir():
                raise ValueError(f"Output subfolder is blocked by an existing file: {folder}")
            names = frozenset(entry.name.casefold() for entry in folder.iterdir()) if folder.exists() else frozenset()
            if listings is not None:
                listings[folder] = names
            self.taken.update(names)
        self.next_suffix: dict[str, int] = {}

    def reserve(self, name: str, policy: str) -> tuple[str, str]:
        key = name.casefold()
        if key not in self.taken:
            self.taken.add(key)
            return name, "ready"
        if policy == "Skip":
            return name, "skip"
        if policy == "Ask":
            return name, "ask"
        if policy != "Rename":
            raise ValueError(f"Unknown collision policy: {policy}")
        index = self.next_suffix.get(key, 1)
        original = Path(name)
        while True:
            candidate = f"{original.stem}_{index}{original.suffix}"
            index += 1
            if candidate.casefold() not in self.taken:
                self.next_suffix[key] = index
                self.taken.add(candidate.casefold())
                return candidate, "rename"
