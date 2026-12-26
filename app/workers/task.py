"""Capture the choices for a resolved plan before scheduling (FR-41, FR-72)."""

from dataclasses import dataclass, replace
from pathlib import Path

from app.config.defaults import Settings
from app.core.planner import PlanRow
from app.core.validator import InputValidator


@dataclass(frozen=True)
class ConversionTask:
    """FR-72: keep the planned output and a snapshot of the conversion settings."""

    source: Path
    output: Path
    settings: Settings
    skip_reason: str = ""

    @classmethod
    def from_row(cls, row: PlanRow, settings: Settings) -> "ConversionTask":
        """FR-35: the controller must resolve Ask before starting a batch."""
        if row.result == "ask":
            raise ValueError(f"Choose how to handle the existing file: {row.output}")
        reason = "Output already exists." if row.result == "skip" else ""
        return cls(row.source, row.output, settings, reason)

    def __post_init__(self) -> None:
        """FR-41: isolate a submitted conversion from later edits in Options."""
        options = self.settings
        InputValidator.validate_worker_count(options.worker_count)
        if options.output_format == "PNG":
            InputValidator.validate_effort(options.compression_effort)
        elif options.output_format is not None:
            InputValidator.validate_quality(options.quality)
        if options.output_format == "JPEG":
            InputValidator.validate_background(options.jpeg_background)
        object.__setattr__(self, "settings", replace(options))
