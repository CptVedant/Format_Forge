"""Immutable messages for the Status tab (FR-84 through FR-91)."""

from dataclasses import dataclass
from enum import Enum


class TaskStatus(str, Enum):
    CONVERTING = "converting"
    CONVERTED = "converted"
    SKIPPED = "skipped"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class ProgressEvent:
    """Use a one-based plan index even when files finish out of order."""

    index: int
    filename: str
    status: TaskStatus
    reason: str = ""
    size: int = 0
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class BatchSummary:
    """FR-88, FR-90: count unfinished work separately from skips and failures."""

    total: int
    converted: int
    skipped: int
    failed: int
    unprocessed: int
    size: int
