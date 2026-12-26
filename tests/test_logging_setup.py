"""Diagnostic rotation and real commands (FR-46)."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.core.external.ffmpeg_runner import FfmpegRunner
from app.core.logging_setup import setup_logging


def test_logging_rotates_and_records_failure(tmp_path: Path) -> None:
    """FR-46: preserve the command, exit and diagnostic even after rotation."""
    logger = logging.getLogger("app")
    original = logger.level
    old = list(logger.handlers)
    for item in old:
        logger.removeHandler(item)
    try:
        path = setup_logging(tmp_path)
        setup_logging(tmp_path)
        handler, = logger.handlers
        assert isinstance(handler, RotatingFileHandler)
        handler.maxBytes = 128
        logger.info("initial")
        result = FfmpegRunner().run(["-v", "error", "-i", tmp_path / "missing file.png"])
        content = path.read_text(encoding="utf8")
        assert result.returncode != 0
        assert f"exit={result.returncode}" in content
        assert "missing file.png" in content and "ffmpeg" in content
        assert "initial" in Path(str(path) + ".1").read_text()
    finally:
        for item in list(logger.handlers):
            logger.removeHandler(item)
            item.close()
        for item in old:
            logger.addHandler(item)
        logger.setLevel(original)
