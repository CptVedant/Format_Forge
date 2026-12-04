import pytest

from app.config.appearance import Accent, AppearanceSettings


def test_appearance_new_settings_use_defaults() -> None:
    """FR-92 through FR-95: new settings use the specified defaults."""
    settings = AppearanceSettings()

    assert settings.theme == "System"
    assert settings.accent == "Terracotta"
    assert settings.motion == "Follow system"
    assert settings.text_size == "Standard"


def test_appearance_reset_restores_all_defaults() -> None:
    """FR-96: reset all settings on the existing instance."""
    settings = AppearanceSettings("Dark", "Teal", "Reduced", "Large")

    settings.reset()

    assert settings == AppearanceSettings()


@pytest.mark.parametrize(
    ("accent", "light", "dark"),
    [
        ("Terracotta", "#FAF6F0", "#1E1B18"),
        ("Blue", "#F4F7FB", "#0E1624"),
        ("Indigo", "#F5F5FC", "#111022"),
        ("Teal", "#F2F9F8", "#0C1C1B"),
    ],
)
def test_appearance_palette_resolves_all_modes(accent: Accent, light: str, dark: str) -> None:
    """FR-92, FR-93, FR-102: each full palette supports all theme modes."""
    system = AppearanceSettings.palette(accent, "System")

    assert system["bg_main"] == (light, dark)
    assert AppearanceSettings.palette(accent, "Light")["bg_main"] == light
    assert AppearanceSettings.palette(accent, "Dark")["bg_main"] == dark
    system.clear()
    assert len(AppearanceSettings.palette(accent, "System")) == 7
