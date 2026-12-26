"""Two-thread, memory-only preview generation (FR-54, FR-56, Spec 3.6)."""

import logging
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from queue import Empty, Queue
from threading import Lock

from PIL import Image, ImageOps

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ThumbnailResult:
    """FR-54: keep the original path and format available even for a placeholder."""

    path: Path
    format: str
    image: Image.Image
    placeholder: bool = False


class ThumbnailLoader:
    """FR-56: keep thumbnail requests independent of the conversion pool."""

    def __init__(self, edge: int = 192, capacity: int = 256) -> None:
        if not 1 <= edge <= 512 or capacity < 1:
            raise ValueError("Use a thumbnail edge of 1–512 and a positive cache capacity.")
        self.edge = edge
        self.capacity = capacity
        self.results: Queue[ThumbnailResult] = Queue()
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="thumbnail")
        self._lock = Lock()
        self._pending: set[Path] = set()
        self._cache: OrderedDict[Path, tuple[tuple[int, int, int], ThumbnailResult]] = OrderedDict()
        self._closed = False

    def request(self, path: Path) -> None:
        """FR-56: schedule even the freshness check off the caller's thread."""
        with self._lock:
            if self._closed:
                raise RuntimeError("Thumbnail loader is closed.")
            if path in self._pending:
                return
            self._pending.add(path)
            self._executor.submit(self._load, path)

    def _read(self, path: Path) -> ThumbnailResult:
        with Image.open(path) as image:
            fmt = image.format or path.suffix.lstrip(".").upper()
            image.thumbnail((self.edge, self.edge), Image.Resampling.LANCZOS)
            preview = ImageOps.exif_transpose(image).convert("RGBA")
            return ThumbnailResult(path, fmt, preview)

    def _load(self, path: Path) -> None:
        signature = None
        try:
            info = path.stat()
            signature = (info.st_ino, info.st_mtime_ns, info.st_size)
            with self._lock:
                cached = self._cache.get(path)
            result = cached[1] if cached and cached[0] == signature else self._read(path)
        except Exception as exc:
            # A failed preview must never change eligibility in the input batch.
            _logger.warning("Thumbnail unavailable for %s: %s", path, exc)
            neutral = Image.new("RGBA", (self.edge, self.edge), "#808080")
            result = ThumbnailResult(path, path.suffix.lstrip(".").upper(), neutral, True)
        with self._lock:
            self._pending.discard(path)
            if self._closed:
                return
            if signature is not None:
                self._cache[path] = (signature, result)
                self._cache.move_to_end(path)
                if len(self._cache) > self.capacity:
                    self._cache.popitem(last=False)
            self.results.put(result)

    def close(self) -> None:
        """Spec 3.6: stop pending requests and release cached and queued images."""
        with self._lock:
            self._closed = True
            self._cache.clear()
            self._pending.clear()
        self._executor.shutdown(wait=True, cancel_futures=True)
        while True:
            try:
                self.results.get_nowait()
            except Empty:
                return
