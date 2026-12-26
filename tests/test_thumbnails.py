"""Background thumbnail checks (FR-54, FR-56, Spec 3.6)."""

from pathlib import Path
from threading import Event
from unittest.mock import patch

import pytest
from PIL import Image

from app.core.thumbnails import ThumbnailLoader


@pytest.fixture
def loader() -> ThumbnailLoader:
    instance = ThumbnailLoader(edge=64, capacity=2)
    yield instance
    instance.close()


def test_thumbnail_orientation_and_memory_only(tmp_path: Path, loader: ThumbnailLoader) -> None:
    """FR-54, FR-56: display the oriented frame without creating sidecars."""
    path = tmp_path / "旅行 (portrait).data"
    tags = Image.Exif()
    tags[274] = 6
    Image.new("RGB", (256, 128), "red").save(path, format="JPEG", exif=tags)
    original = path.read_bytes()
    loader.request(path)
    result = loader.results.get(timeout=5)
    assert result.path == path and result.format == "JPEG" and not result.placeholder
    assert result.image.size == (32, 64)
    assert path.read_bytes() == original and list(tmp_path.iterdir()) == [path]


def test_thumbnail_placeholder_does_not_exclude_file(tmp_path: Path, loader: ThumbnailLoader) -> None:
    """FR-56, SO-6: unsupported and unreadable files still get a tile."""
    path = tmp_path / "fixture.xyz"
    path.write_bytes(b"no decoder")
    loader.request(path)
    result = loader.results.get(timeout=5)
    assert result.placeholder and result.path == path and result.format == "XYZ"
    assert result.image.size == (64, 64) and path.read_bytes() == b"no decoder"
    path.unlink()
    loader.request(path)
    assert loader.results.get(timeout=5).placeholder


def test_thumbnail_cache_invalidation_and_eviction(tmp_path: Path, loader: ThumbnailLoader) -> None:
    """FR-56: repeated imports reuse an unchanged file and notice replacements."""
    paths = [tmp_path / f"{n}.png" for n in range(3)]
    for path in paths:
        Image.new("RGB", (32, 32), "red").save(path)

    def get(path: Path):
        loader.request(path)
        return loader.results.get(timeout=5)

    with patch.object(loader, "_read", wraps=loader._read) as reads:
        first = get(paths[0])
        assert get(paths[0]) is first
        Image.new("RGB", (20, 10), "blue").save(paths[0])
        assert get(paths[0]).image.size == (20, 10)
        get(paths[1])
        get(paths[2])
        get(paths[0])
        assert reads.call_count == 5


def test_thumbnail_two_threads_deduplicate_and_close(tmp_path: Path) -> None:
    """Spec 3.6, FR-56: two blocked readers cannot stall the requesting thread."""
    loader = ThumbnailLoader()
    paths = [tmp_path / f"{n}.png" for n in range(3)]
    for path in paths:
        Image.new("RGB", (4, 4)).save(path)
    started = {path: Event() for path in paths}
    release = Event()
    read = loader._read

    def pause(path: Path):
        started[path].set()
        release.wait(5)
        return read(path)

    with patch.object(loader, "_read", side_effect=pause) as calls:
        try:
            for path in paths:
                loader.request(path)
                loader.request(path)
            assert started[paths[0]].wait(3) and started[paths[1]].wait(3)
            assert not started[paths[2]].is_set()
        finally:
            release.set()
            loader.close()
        assert 2 <= calls.call_count <= 3
    assert loader.results.empty() and not loader._cache
    with pytest.raises(RuntimeError):
        loader.request(paths[0])
