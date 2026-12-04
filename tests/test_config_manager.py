import json
from pathlib import Path

import pytest

from app.config import config_manager
from app.config.config_manager import ConfigManager
from app.config.defaults import Settings
from app.config.presets import Preset


def _test_pattern_validator(pattern: str) -> bool:
    return pattern in {"{Filename}", "{Filename}-web"}


def test_config_manager_round_trip_persists_appearance_and_presets(tmp_path: Path) -> None:
    """FR-61, FR-65, FR-97: launch Default and retain independent preferences."""
    path = tmp_path / "settings.json"
    manager = ConfigManager(_test_pattern_validator, path)
    manager.settings.appearance.theme = "Dark"
    manager.settings.output_format = "AVIF"
    manager.settings.worker_count = 3
    manager.presets.add("Fête", Preset("WebP", quality=80, naming_pattern="{Filename}-web"))
    manager.save()

    restarted = ConfigManager(_test_pattern_validator, path)
    settings = restarted.load()

    assert settings.appearance.theme == "Dark"
    assert settings.output_format is None
    assert settings.worker_count == 1
    assert restarted.presets.saved() == manager.presets.saved()
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("raw", ["invalid JSON", "[]", '"string"', "null"])
def test_config_manager_invalid_file_returns_default_settings(tmp_path: Path, raw: str) -> None:
    """FR-43: malformed JSON or a non-object yields defaults."""
    path = tmp_path / "settings.json"
    path.write_text(raw, encoding="utf-8")

    assert ConfigManager(_test_pattern_validator, path).load() == Settings()


def test_config_manager_invalid_values_keep_valid_neighbors(tmp_path: Path) -> None:
    """FR-43, FR-65: validate choices and saved presets independently."""
    path = tmp_path / "settings.json"
    png = {"output_format": "PNG", "compression_effort": 0, "naming_pattern": "{Filename}"}
    webp = {"output_format": "WebP", "quality": 100, "naming_pattern": "{Filename}"}
    path.write_text(
        json.dumps({
            "appearance": {"theme": "Dark", "accent": ["Teal"], "text_size": "tiny"},
            "presets": {
                "PNG": png,
                "WebP": webp,
                "Zero": {**webp, "quality": 0},
                "Boolean": {**webp, "quality": True},
                "Overflow": {**webp, "quality": 101},
                "Bad effort": {**png, "compression_effort": 10},
                "Unknown pattern": {**webp, "naming_pattern": "{Unknown}"},
                "Default": png,
            },
        }),
        encoding="utf-8",
    )
    manager = ConfigManager(_test_pattern_validator, path)

    appearance = manager.load().appearance

    assert appearance.theme == "Dark"
    assert appearance.accent == "Terracotta"
    assert appearance.text_size == "Standard"
    assert manager.presets.saved() == {
        "PNG": Preset("PNG", compression_effort=0),
        "WebP": Preset("WebP", quality=100),
    }


def test_config_manager_read_only_app_directory_uses_appdata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Spec 8.4: fall back to the user configuration folder if needed."""
    app = tmp_path / "unwritable"
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(config_manager, "get_app_dir", lambda: app)

    manager = ConfigManager(_test_pattern_validator)

    assert manager.path == tmp_path / "FormatForge" / "settings.json"
    assert manager.load() == Settings()
    manager.save()
    assert manager.path.is_file()


def test_config_manager_reset_keeps_saved_presets(tmp_path: Path) -> None:
    """FR-64, FR-96: resetting settings restores defaults and keeps user presets."""
    manager = ConfigManager(_test_pattern_validator, tmp_path / "settings.json")
    manager.settings.appearance.theme = "Dark"
    manager.presets.add("Keep", Preset(None))

    assert manager.reset_defaults() == Settings()
    assert manager.presets.saved() == {"Keep": Preset(None)}


def test_config_manager_validates_presets_with_production_parser(tmp_path: Path) -> None:
    """FR-43, FR-65: loading presets uses the same registered tokens as the app."""
    path = tmp_path / "settings.json"
    manager = ConfigManager(path=path)
    manager.presets.add("Valid", Preset(None, naming_pattern="{Filename}-{Frame count}"))
    manager.presets.add("Invalid", Preset(None, naming_pattern="{Unknown}"))
    manager.save()

    manager.load()

    assert set(manager.presets.saved()) == {"Valid"}
