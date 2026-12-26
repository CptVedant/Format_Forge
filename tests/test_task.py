"""Planner-to-worker contract (FR-35, FR-41 and FR-72)."""

from pathlib import Path

import pytest

from app.config.defaults import Settings
from app.core.planner import PlanRow
from app.workers.task import ConversionTask


def test_task_from_row_freezes_planned_choices() -> None:
    """FR-72: a subsequent UI change must leave this run alone."""
    row = PlanRow(Path("a.png"), Path("."), Path("a_1.jpg"), True, "rename", ())
    settings = Settings(output_format="JPEG", quality=90)
    task = ConversionTask.from_row(row, settings)
    settings.quality = 20
    assert task.settings.quality == 90
    assert task.output == row.output


def test_task_ask_blocks_until_resolved() -> None:
    """FR-35: do not start a run with unanswered collisions."""
    row = PlanRow(Path("a.png"), Path("."), Path("a.jpg"), True, "ask", ())
    with pytest.raises(ValueError, match="a.jpg"):
        ConversionTask.from_row(row, Settings())
