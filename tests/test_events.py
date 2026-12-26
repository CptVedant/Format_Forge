"""Worker event boundaries (FR-84, FR-88)."""

from dataclasses import FrozenInstanceError

import pytest

from app.workers.events import ProgressEvent, TaskStatus


def test_progress_warning_immutable_and_distinct() -> None:
    """FR-20: a warning must remain attached to a successful file."""
    event = ProgressEvent(2, "photo.png", TaskStatus.CONVERTED, warnings=("Check timestamp.",))
    assert event.reason == "" and event.warnings == ("Check timestamp.",)
    with pytest.raises(FrozenInstanceError):
        event.index = 3
