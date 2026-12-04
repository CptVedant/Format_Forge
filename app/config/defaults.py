"""Application and per-batch defaults."""

from dataclasses import dataclass, field
from typing import Literal

from app.config.appearance import AppearanceSettings

OutputFormat = Literal["JPEG", "PNG", "AVIF", "WebP"]
JpegBackground = Literal["White", "Black"]
ExistingFilePolicy = Literal["Skip", "Rename", "Ask"]

DEFAULT_QUALITY = 75
DEFAULT_COMPRESSION_EFFORT = 6
DEFAULT_NAMING_PATTERN = "{Filename}"
DEFAULT_JPEG_BACKGROUND: JpegBackground = "White"


@dataclass
class Settings:
    """Hold the launch and per-batch settings (FR-13, FR-30, FR-61, FR-83)."""

    output_format: OutputFormat | None = None
    quality: int = DEFAULT_QUALITY
    compression_effort: int = DEFAULT_COMPRESSION_EFFORT
    naming_pattern: str = DEFAULT_NAMING_PATTERN
    jpeg_background: JpegBackground = DEFAULT_JPEG_BACKGROUND
    worker_count: int = 1
    existing_file_policy: ExistingFilePolicy = "Skip"
    appearance: AppearanceSettings = field(default_factory=AppearanceSettings)

    @property
    def multi_core(self) -> bool:
        """Derive operating mode from the single worker-count control (FR-30)."""
        return self.worker_count > 1
