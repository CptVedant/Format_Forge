"""Copy file timestamps after successful conversion (FR-20, SO-3)."""

import logging
import os
from pathlib import Path

from app.core.external import win_file_times

_logger = logging.getLogger(__name__)


class TimestampCopier:
    """Report nonfatal timestamp problems to the conversion worker."""

    @staticmethod
    def copy_times(source: Path, output: Path) -> tuple[str, ...]:
        """Log each warning and return the same messages for Status (FR-20, SO-3)."""
        try:
            original = source.stat()
        except OSError as exc:
            message = f"Could not read source timestamps for {source}: {exc}"
            _logger.warning("%s", message)
            return (message,)

        warnings = []
        try:
            os.utime(output, ns=(output.stat().st_atime_ns, original.st_mtime_ns))
        except OSError as exc:
            warnings.append(f"Could not copy modified time to {output}: {exc}")

        creation_ns = getattr(original, "st_birthtime_ns", original.st_ctime_ns)
        try:
            win_file_times.set_creation_time(output, creation_ns)
        except (OSError, ValueError) as exc:
            warnings.append(f"Could not copy creation time to {output}: {exc}")

        for message in warnings:
            _logger.warning("%s", message)
        return tuple(warnings)
