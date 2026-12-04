from pathlib import Path

import pytest

from app.core.validator import InputValidator


def test_input_validator_accepts_integer_boundaries(monkeypatch: pytest.MonkeyPatch) -> None:
    """FR-13, FR-33, FR-74: accept both bounds and a single worker."""
    monkeypatch.setattr("app.core.validator.os.cpu_count", lambda: 4)

    InputValidator.validate_quality(1)
    InputValidator.validate_quality(100)
    InputValidator.validate_effort(0)
    InputValidator.validate_effort(9)
    InputValidator.validate_worker_count(1)
    InputValidator.validate_worker_count(4)
    InputValidator.validate_background("White")
    InputValidator.validate_background("Black")


@pytest.mark.parametrize("value", [0, 101, True, 1.0, "50"])
def test_input_validator_rejects_invalid_quality(value: object) -> None:
    """FR-13, FR-42: identify invalid quality values and the allowed range."""
    with pytest.raises(ValueError, match="Quality.*1 to 100"):
        InputValidator.validate_quality(value)


def test_input_validator_rejects_invalid_effort_workers_and_background(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FR-33, FR-42, FR-74, FR-75: report the relevant field."""
    monkeypatch.setattr("app.core.validator.os.cpu_count", lambda: 4)

    with pytest.raises(ValueError, match="effort.*0 to 9"):
        InputValidator.validate_effort(10)
    with pytest.raises(ValueError, match="Worker count.*1 to 4"):
        InputValidator.validate_worker_count(5)
    with pytest.raises(ValueError, match="White or Black"):
        InputValidator.validate_background("Blue")


def test_input_validator_checks_paths_without_creating_output(tmp_path: Path) -> None:
    """FR-38, FR-45, FR-59: accept a missing sibling and reject source descendants."""
    source = tmp_path / "Photos (été)"
    source.mkdir()
    destination = tmp_path / "Converted" / "Batch"
    InputValidator.validate_source_folder(source)
    InputValidator.validate_output_folder(destination, source)

    assert not destination.parent.exists()
    for output in (source, source / "Nested"):
        with pytest.raises(ValueError, match="outside source folder"):
            InputValidator.validate_output_folder(output, source)

    blocker = tmp_path / "file"
    blocker.touch()
    with pytest.raises(ValueError, match="blocked by the file"):
        InputValidator.validate_output_folder(blocker / "Batch", source)
