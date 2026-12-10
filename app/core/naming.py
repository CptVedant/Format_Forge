"""Parse and render Windows-safe filename patterns (FR-44, FR-66 through FR-71)."""

import re
from collections.abc import Mapping
from dataclasses import dataclass

_TOKEN = re.compile(r"\{([^{}]+)\}")
_FORBIDDEN = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])", re.IGNORECASE)


def _check_filename(value: str) -> None:
    if not value or value.endswith((" ", ".")) or _FORBIDDEN.search(value):
        raise ValueError("Naming pattern must produce a valid Windows filename.")
    if _DEVICE.fullmatch(value.partition(".")[0].rstrip()):
        raise ValueError("Naming pattern cannot use a reserved Windows device name.")


class FieldRegistry:
    """Resolve naming fields from the file context (FR-69, FR-70)."""

    _groups = {
        "File": (
            "Filename", "Filename (with extension)", "Filename (last number)",
            "Folder", "Folder name", "Accessed date", "Creation date", "Modified date", "Type",
        ),
        "Numbering": ("Number",),
        "Date format variables": (
            "Year (four digits)", "Year (two digits)", "Month (number)", "Month (full name)",
            "Month (abbreviated name)", "Day", "Hour (24-hour)", "Hour (12-hour)", "Minute",
            "Second", "Weekday (full name)", "Weekday (abbreviated name)",
            "Timestamp (hyphen)", "Timestamp (underscore)",
        ),
        "Extra": (
            "Create date", "Modify date", "Current date", "Check status", "Rating",
            "Numeric rating", "Colour label", "Numeric colour label", "Categories",
            "Frame index", "Frame count",
        ),
    }
    _fields = frozenset(field for group in _groups.values() for field in group)

    @classmethod
    def groups(cls) -> dict[str, tuple[str, ...]]:
        """Return all picker fields grouped as in SRS Appendix B (FR-68, FR-69)."""
        return cls._groups.copy()

    @classmethod
    def contains(cls, name: str) -> bool:
        return name in cls._fields

    @staticmethod
    def resolve(name: str, file_context: Mapping[str, str | int | None]) -> str:
        value = file_context.get(name)
        if value is None or value == "":
            return "unknown"
        if name == "Number" and isinstance(value, int):
            return f"{value:03d}"
        return str(value)


@dataclass(frozen=True)
class NamingPattern:
    """A validated template whose tokens are substituted once at render time."""

    text: str

    @classmethod
    def parse(cls, text: str) -> "NamingPattern":
        """Check token names and Windows filename rules (FR-44)."""
        if not isinstance(text, str):
            raise ValueError("Enter a naming pattern.")
        literals = _TOKEN.sub("", text)
        if "{" in literals or "}" in literals:
            raise ValueError("Put each naming field inside a pair of braces.")
        pattern = cls(text)
        for name in pattern.tokens():
            if not FieldRegistry.contains(name):
                raise ValueError(f"Unknown naming field: {name}.")
        _check_filename(_TOKEN.sub("field", text))
        return pattern

    def tokens(self) -> tuple[str, ...]:
        """Return field names in the order they occur in the pattern."""
        return tuple(_TOKEN.findall(self.text))

    def missing_fields(self, file_context: Mapping[str, str | int | None]) -> tuple[str, ...]:
        """Identify fields without a value so Dry run can flag them (FR-70)."""
        return tuple(name for name in dict.fromkeys(self.tokens()) if file_context.get(name) in (None, ""))

    def render(self, file_context: Mapping[str, str | int | None]) -> str:
        """Substitute file values and check the resulting name (FR-44, FR-70)."""
        result = _TOKEN.sub(lambda match: FieldRegistry.resolve(match[1], file_context), self.text)
        _check_filename(result)
        return result
