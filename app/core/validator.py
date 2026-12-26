"""Validate batch settings before conversion (FR-41, FR-42)."""

import os
from pathlib import Path
from typing import get_args

from app.config.defaults import ExistingFilePolicy, OutputFormat, Settings
from app.core.naming import NamingPattern


class InputValidator:
    """Raise a field-specific ValueError for invalid settings."""

    @classmethod
    def validate_settings(cls, settings: Settings) -> None:
        """FR-41, FR-42: check the entire job before planning any output."""
        if settings.output_format is not None and settings.output_format not in get_args(OutputFormat):
            raise ValueError("Output format must be JPEG, PNG, WebP, AVIF or rename only.")
        if settings.existing_file_policy not in get_args(ExistingFilePolicy):
            raise ValueError("Existing file policy must be Skip, Rename or Ask.")
        cls.validate_worker_count(settings.worker_count)
        cls.validate_quality(settings.quality)
        cls.validate_effort(settings.compression_effort)
        cls.validate_background(settings.jpeg_background)
        if not isinstance(settings.naming_pattern, str):
            raise ValueError("Enter a naming pattern.")
        cls.validate_naming_pattern(settings.naming_pattern)

    @staticmethod
    def validate_quality(value: object) -> None:
        """FR-13: quality is an integer from 1 through 100."""
        InputValidator._validate_integer(value, "Quality", 1, 100)

    @staticmethod
    def validate_effort(value: object) -> None:
        """FR-74: PNG compression effort is an integer from 0 through 9."""
        InputValidator._validate_integer(value, "PNG compression effort", 0, 9)

    @staticmethod
    def validate_worker_count(value: object) -> None:
        """FR-33: worker count cannot exceed the logical CPU count."""
        InputValidator._validate_integer(value, "Worker count", 1, os.cpu_count() or 1)

    @staticmethod
    def validate_source_folder(source: Path) -> None:
        """FR-41: the source must be an existing folder."""
        if not source.is_dir():
            raise ValueError(f"Source folder must be an existing folder: {source}")

    @staticmethod
    def validate_output_folder(output: Path, source: Path) -> None:
        """FR-38, FR-59: check the destination without creating directories."""
        try:
            destination = output.resolve()
            source_root = source.resolve()
            if destination.is_relative_to(source_root):
                raise ValueError(f"Output folder {output} must be outside source folder {source}.")
            for candidate in (destination, *destination.parents):
                if candidate.exists():
                    if not candidate.is_dir():
                        raise ValueError(f"Output folder {output} is blocked by the file {candidate}.")
                    return
        except (OSError, RuntimeError) as exc:
            raise ValueError(f"Output folder could not be checked: {output}") from exc
        raise ValueError(f"Choose an output folder on an available drive: {output}")

    @staticmethod
    def validate_naming_pattern(text: str) -> bool:
        """FR-44: check the naming tokens and characters."""
        NamingPattern.parse(text)
        return True

    @staticmethod
    def validate_background(value: object) -> None:
        """FR-75: JPEG background must be White or Black."""
        if value not in ("White", "Black"):
            raise ValueError("JPEG background must be White or Black.")

    @staticmethod
    def _validate_integer(value: object, field: str, minimum: int, maximum: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or not minimum <= value <= maximum:
            raise ValueError(f"{field} must be a whole number from {minimum} to {maximum}.")
