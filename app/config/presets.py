"""Built-in and user-defined preset choices (FR-61 through FR-65)."""

from collections.abc import Mapping
from dataclasses import dataclass

from app.config.defaults import (
    DEFAULT_NAMING_PATTERN,
    JpegBackground,
    OutputFormat,
)


@dataclass(frozen=True)
class Preset:
    """Represent only the output choices covered by a preset (FR-62)."""

    output_format: OutputFormat | None
    quality: int | None = None
    compression_effort: int | None = None
    naming_pattern: str = DEFAULT_NAMING_PATTERN
    jpeg_background: JpegBackground | None = None


DEFAULT_PRESET_NAME = "Default"
_RENAME_ONLY = Preset(output_format=None)
FORMAT_DEFAULTS = {
    "WebP": Preset(output_format="WebP", quality=75),
    "JPEG": Preset(output_format="JPEG", quality=85),
    "AVIF": Preset(output_format="AVIF", quality=50),
    "PNG": Preset(output_format="PNG", compression_effort=6),
}
_BUILTIN_PRESETS = {
    DEFAULT_PRESET_NAME: FORMAT_DEFAULTS["WebP"],
    "Renaming batch picture": _RENAME_ONLY,
    "Pic for web": Preset(output_format="WebP", quality=80),
    "High compression": Preset(output_format="AVIF", quality=45),
    "Moderate compression": Preset(output_format="WebP", quality=70),
}
_BUILTIN_NAME_KEYS = {name.casefold() for name in _BUILTIN_PRESETS}


class PresetStore:
    """Keep built-in choices and editable saved presets (FR-61, FR-64)."""

    def __init__(self, saved: Mapping[str, Preset] | None = None) -> None:
        self._saved: dict[str, tuple[str, Preset]] = {}
        if saved is not None:
            for name, preset in saved.items():
                self.add(name, preset)

    def builtin(self) -> dict[str, Preset]:
        """Return the built-in choices, including the launch alias (FR-61)."""
        return _BUILTIN_PRESETS.copy()

    def saved(self) -> dict[str, Preset]:
        """Return saved choices under their original display names (FR-65)."""
        return dict(self._saved.values())

    def add(self, name: str, preset: Preset) -> None:
        """Save a new name or raise an error for a duplicate (FR-64)."""
        name = name.strip()
        if not name:
            raise ValueError("Enter a preset name.")
        key = name.casefold()
        if key in _BUILTIN_NAME_KEYS or key in self._saved:
            raise ValueError("A preset with that name already exists.")
        self._saved[key] = (name, preset)

    def delete(self, name: str) -> None:
        """Remove a saved preset and protect built-in choices (FR-64)."""
        key = name.strip().casefold()
        if key in _BUILTIN_NAME_KEYS:
            raise ValueError("Built-in presets cannot be deleted.")
        self._saved.pop(key, None)
