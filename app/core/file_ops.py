"""Recursive image import and output path checks (FR-07, FR-40, FR-53)."""

import os
import stat
from dataclasses import dataclass
from pathlib import Path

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


class FileScanner:
    def __init__(self, runner: FfmpegRunner | None = None) -> None:
        self.runner = runner or FfmpegRunner()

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
                if not _linked(path) and path.is_file() and self.runner.can_decode(path):
                    batch.append(SourceFile(root, path.relative_to(root)))
        return batch


def _linked(path: Path) -> bool:
    status = path.lstat()
    return stat.S_ISLNK(status.st_mode) or bool(
        getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


class FileRenamer:
    """Reserve planned names alongside existing directory entries."""

    def __init__(self, folder: Path, subdirectories: set[str] | None = None) -> None:
        self.taken = set(subdirectories or ())
        if folder.exists():
            self.taken.update(entry.name.casefold() for entry in folder.iterdir())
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
