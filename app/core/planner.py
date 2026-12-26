"""Shared, read-only output plan for preview, Dry run and conversion (FR-72)."""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Literal

from app.config.defaults import Settings
from app.core.exif_utils import ExifReader
from app.core.file_ops import FileRenamer, SourceFile, is_inside_root
from app.core.naming import NamingPattern
from app.core.validator import InputValidator

_EXTENSIONS = {"JPEG": ".jpg", "PNG": ".png", "AVIF": ".avif", "WebP": ".webp"}
_DATE_FORMATS = {
    "Year (four digits)": "%Y", "Year (two digits)": "%y",
    "Month (number)": "%m", "Month (full name)": "%B", "Month (abbreviated name)": "%b",
    "Day": "%d", "Hour (24-hour)": "%H", "Hour (12-hour)": "%I",
    "Minute": "%M", "Second": "%S", "Weekday (full name)": "%A",
    "Weekday (abbreviated name)": "%a", "Timestamp (hyphen)": "%Y-%m-%d-%H-%M-%S",
    "Timestamp (underscore)": "%Y_%m_%d_%H_%M_%S",
}


@dataclass(frozen=True)
class PlanRow:
    source: Path
    subfolder: Path
    output: Path
    collision: bool
    result: Literal["ready", "skip", "rename", "ask", "flagged"]
    missing_fields: tuple[str, ...]
    # FR-35: an unchanged conflict name can refer to a replaced file.
    reviewed_identity: tuple[int, int, int, int] | None = None

    @property
    def flagged(self) -> bool:
        return bool(self.missing_fields)


def _context(path: Path, number: int, tokens: set[str], today: date) -> dict[str, str | int]:
    numbers = re.findall(r"[0-9]+", path.stem)
    values: dict[str, str | int] = {
        "Number": number,
        "Filename": path.stem,
        "Filename (with extension)": path.name,
        "Folder": path.parent.name,
        "Folder name": path.parent.name,
        "Type": path.suffix.lstrip("."),
        "Current date": today.isoformat(),
    }
    if numbers:
        values["Filename (last number)"] = numbers[-1]
    if tokens.intersection(_DATE_FORMATS):
        taken = ExifReader.get_date_taken(path)
        for token in tokens.intersection(_DATE_FORMATS):
            values[token] = taken.strftime(_DATE_FORMATS[token])
    if tokens.intersection({"Accessed date", "Creation date", "Modified date", "Create date", "Modify date"}):
        status = path.stat()
        created = getattr(status, "st_birthtime", status.st_ctime)
        for field, timestamp in (
            ("Accessed date", status.st_atime), ("Creation date", created),
            ("Modified date", status.st_mtime), ("Create date", created),
            ("Modify date", status.st_mtime),
        ):
            values[field] = datetime.fromtimestamp(timestamp).date().isoformat()
    return values


def _order(item: SourceFile) -> tuple[bool, str, str, str]:
    relative = item.relative
    return (
        relative.parent == Path("."), str(relative.parent).casefold(),
        relative.name.casefold(), str(relative),
    )


class OutputPlanner:
    @staticmethod
    def plan(batch: Iterable[SourceFile], settings: Settings, destination: Path, *,
             decisions: Mapping[Path, str] | None = None,
             listings: dict[Path, frozenset[str]] | None = None) -> list[PlanRow]:
        """Plan the entire batch before selecting the first row for preview."""
        extension = _EXTENSIONS.get(settings.output_format) if settings.output_format else None
        pattern = NamingPattern.parse(settings.naming_pattern)
        tokens = set(pattern.tokens())
        today = date.today()
        rows = []
        folders: dict[Path, FileRenamer] = {}
        counters: dict[Path, int] = {}
        roots: set[Path] = set()
        ordered = sorted(batch, key=_order)
        # A mirrored directory can collide with a file before it exists on disk.
        children: dict[Path, set[str]] = {}
        for item in ordered:
            relative = item.relative
            if relative.anchor or ".." in relative.parts or not relative.name:
                raise ValueError(f"Invalid relative source path: {relative}")
            parent = destination
            for part in relative.parent.parts:
                children.setdefault(parent, set()).add(part.casefold())
                parent = parent / part
        for item in ordered:
            if item.root not in roots:
                InputValidator.validate_output_folder(destination, item.root)
                roots.add(item.root)
            relative = item.relative
            folder = destination / relative.parent
            if folder not in folders:
                if folder != destination and not is_inside_root(folder, destination):
                    raise ValueError(f"Unsafe output folder: {folder}")
                folders[folder] = FileRenamer(folder, children.get(folder), listings=listings)
            source_folder = item.path.parent
            counters[source_folder] = counters.get(source_folder, 0) + 1
            context = _context(item.path, counters[source_folder], tokens, today)
            missing = pattern.missing_fields(context)
            name = pattern.render(context) + (extension or item.path.suffix)
            policy = settings.existing_file_policy
            if policy == "Ask" and decisions and item.path in decisions:
                policy = decisions[item.path]
                if policy not in ("Skip", "Rename"):
                    raise ValueError(f"Choose Skip or Rename for {item.path}.")
            original = folder / name
            name, action = folders[folder].reserve(name, policy)
            output = folder / name
            if not is_inside_root(output, destination):
                raise ValueError(f"Unsafe output path: {output}")
            collision = action != "ready"
            if missing and not collision:
                action = "flagged"
            identity = None
            if collision and original.exists():
                info = original.lstat()
                identity = (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
            rows.append(PlanRow(item.path, relative.parent, output, collision, action, missing, identity))
        return rows
