"""Load and save local JSON configuration (FR-43, FR-65, FR-97)."""

import json
import os
import sys
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryFile
from typing import TypeVar, cast, get_args

from app.config.appearance import Accent, AppearanceSettings, Motion, TextSize, Theme
from app.config.defaults import JpegBackground, OutputFormat, Settings
from app.config.presets import Preset, PresetStore
from app.core.validator import InputValidator

T = TypeVar("T", bound=str)


def get_app_dir() -> Path:
    """Return the executable directory or, in development, the project root."""
    if "__compiled__" in globals():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def get_runtime_dir() -> Path:
    """Choose a writable directory for configuration and logs (Spec 8.4)."""
    app_dir = get_app_dir()
    try:
        with TemporaryFile(dir=app_dir):
            return app_dir
    except OSError as exc:
        appdata = os.environ.get("APPDATA")
        if not appdata:
            raise OSError("The application folder is read-only and APPDATA is unset.") from exc
        fallback = Path(appdata) / "FormatForge"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def _choice(value: object, allowed: tuple[str, ...], default: T) -> T:
    if isinstance(value, str) and value in allowed:
        return cast(T, value)
    return default


def _in_range(value: object, minimum: int, maximum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and minimum <= value <= maximum


class ConfigManager:
    """Persist appearance and saved presets while resetting batch choices on launch."""

    def __init__(
        self,
        validate_naming_pattern: Callable[[str], bool] = InputValidator.validate_naming_pattern,
        path: Path | None = None,
    ) -> None:
        self.path = path if path is not None else get_runtime_dir() / "settings.json"
        self.settings = Settings()
        self.presets = PresetStore()
        self._validate_naming_pattern = validate_naming_pattern

    def load(self) -> Settings:
        """Load independent preferences and fall back safely on invalid JSON (FR-43)."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            data = {}
        if not isinstance(data, dict):
            data = {}

        self.settings = Settings()
        self.presets = PresetStore()
        appearance = data.get("appearance")
        if isinstance(appearance, dict):
            defaults = self.settings.appearance
            self.settings.appearance = AppearanceSettings(
                theme=_choice(appearance.get("theme"), get_args(Theme), defaults.theme),
                accent=_choice(appearance.get("accent"), get_args(Accent), defaults.accent),
                motion=_choice(appearance.get("motion"), get_args(Motion), defaults.motion),
                text_size=_choice(appearance.get("text_size"), get_args(TextSize), defaults.text_size),
            )

        presets = data.get("presets")
        if isinstance(presets, dict):
            for name, values in presets.items():
                preset = self._read_preset(values)
                if preset is not None:
                    try:
                        self.presets.add(name, preset)
                    except ValueError:
                        continue
        return self.settings

    def save(self) -> None:
        """Atomically save appearance and presets together (FR-65, FR-97)."""
        data = {
            "appearance": asdict(self.settings.appearance),
            "presets": {name: asdict(preset) for name, preset in self.presets.saved().items()},
        }
        temporary_path: Path | None = None
        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix="settings-",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary_path = Path(file.name)
                json.dump(data, file, indent=2, ensure_ascii=False)
                file.write("\n")
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def reset_defaults(self) -> Settings:
        """Restore default settings while retaining the user's saved presets."""
        self.settings = Settings()
        return self.settings

    def _read_preset(self, values: object) -> Preset | None:
        if not isinstance(values, dict) or "output_format" not in values:
            return None
        output_format = values["output_format"]
        quality = values.get("quality")
        effort = values.get("compression_effort")
        naming_pattern = values.get("naming_pattern")
        background = values.get("jpeg_background")
        if output_format is not None and output_format not in get_args(OutputFormat):
            return None
        if not isinstance(naming_pattern, str):
            return None
        try:
            if not self._validate_naming_pattern(naming_pattern):
                return None
        except ValueError:
            return None
        if output_format in ("JPEG", "AVIF", "WebP") and not _in_range(quality, 1, 100):
            return None
        if output_format in (None, "PNG") and quality is not None:
            return None
        if output_format == "PNG" and not _in_range(effort, 0, 9):
            return None
        if output_format != "PNG" and effort is not None:
            return None
        if output_format == "JPEG" and background not in get_args(JpegBackground):
            return None
        if output_format != "JPEG" and background is not None:
            return None
        return Preset(output_format, quality, effort, naming_pattern, background)
