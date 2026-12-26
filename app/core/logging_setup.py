"""Rotating application diagnostics (FR-46, Spec 8.4)."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.config.config_manager import get_runtime_dir


def setup_logging(directory: Path | None = None) -> Path:
    """Install one shared application handler before starting any workers."""
    path = (directory or get_runtime_dir()) / "FormatForge.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("app")
    handler = RotatingFileHandler(path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    for previous in list(logger.handlers):
        if isinstance(previous, RotatingFileHandler):
            logger.removeHandler(previous)
            previous.close()
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    return path
