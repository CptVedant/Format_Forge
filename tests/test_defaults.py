from app.config.defaults import Settings


def test_settings_launch_uses_rename_only_and_sequential_defaults() -> None:
    """FR-13, FR-30, FR-61, FR-66, FR-75, FR-83: select safe launch values."""
    settings = Settings()

    assert settings.output_format is None
    assert settings.quality == 75
    assert settings.naming_pattern == "{Filename}"
    assert settings.jpeg_background == "White"
    assert settings.existing_file_policy == "Skip"
    assert settings.worker_count == 1
    assert settings.multi_core is False
    settings.worker_count = 2
    assert settings.multi_core is True


def test_settings_appearance_defaults_are_independent() -> None:
    """FR-97: each set of settings has its own appearance preferences."""
    settings = Settings()
    settings.appearance.theme = "Dark"

    assert Settings().appearance.theme == "System"
