"""Output plan acceptance cases (FR-19, FR-35, FR-40, FR-70 through FR-72)."""

import os
from pathlib import Path

import pytest

from app.config.defaults import Settings
from app.core.file_ops import SourceFile
from app.core.planner import OutputPlanner


def test_plan_future_subfolder_reserved(tmp_path):
    """FR-19, FR-35: a planned folder must not also become a file."""
    batch = [SourceFile(tmp_path / "in", Path(name)) for name in ("album.png/a.jpg", "album.jpg")]
    settings = Settings(output_format="PNG", existing_file_policy="Rename")
    rows = OutputPlanner.plan(batch, settings, tmp_path / "out")
    assert rows[-1].output.name == "album_1.png"
    assert rows[-1].result == "rename"


@pytest.mark.skipif(os.name != "nt", reason="Windows junction")
def test_plan_junction_escape_rejected(tmp_path):
    """FR-40: resolve existing junctions before listing the destination."""
    import _winapi

    out = tmp_path / "out"
    out.mkdir()
    other = tmp_path / "outside"
    other.mkdir()
    _winapi.CreateJunction(str(other), str(out / "album"))
    item = SourceFile(tmp_path / "in", Path("album/pic.jpg"))
    with pytest.raises(ValueError, match="Unsafe output folder"):
        OutputPlanner.plan([item], Settings(), out)


def test_plan_repeated_calls_identical(tmp_path):
    """FR-72, FR-80: preview and both full plans share folder-first order."""
    root = tmp_path / "source"
    destination = tmp_path / "out"
    batch = [SourceFile(root, Path(name)) for name in ("z.JPG", "a/b.jpg", "a/A.png", "b/c.png")]
    settings = Settings(naming_pattern="{Number}_{Filename}")
    rows = OutputPlanner.plan(batch, settings, destination)
    assert rows == OutputPlanner.plan(reversed(batch), settings, destination)
    assert rows == OutputPlanner.plan(batch, settings, destination)
    assert [row.output.relative_to(destination) for row in rows] == [
        Path(name) for name in ("a/001_A.png", "a/002_b.jpg", "b/001_c.png", "001_z.JPG")
    ]
    assert not destination.exists()


def test_plan_four_digit_index_widens(tmp_path):
    """FR-71: 999 and 1000 remain distinct."""
    batch = [SourceFile(tmp_path / "in", Path(f"{n:04}.png")) for n in range(1000)]
    rows = OutputPlanner.plan(batch, Settings(naming_pattern="{Number}"), tmp_path / "out")
    assert [row.output.name for row in rows[-2:]] == ["999.png", "1000.png"]


@pytest.mark.parametrize("policy, result", [("Skip", "skip"), ("Ask", "ask"), ("Rename", "rename")])
def test_plan_disk_and_batch_conflicts_reserved(tmp_path, policy, result):
    """FR-35, FR-70: missing metadata remains visible on collision."""
    folder = tmp_path / "out"
    folder.mkdir()
    (folder / "UNKNOWN_1.jpg").touch()
    batch = [SourceFile(tmp_path / "in", Path(name)) for name in ("a.png", "b.png")]
    settings = Settings(output_format="JPEG", naming_pattern="{Rating}", existing_file_policy=policy)
    first, second = OutputPlanner.plan(batch, settings, folder)
    assert first.result == "flagged" and first.output.name == "unknown.jpg"
    assert second.flagged and second.collision and second.result == result
    assert second.missing_fields == ("Rating",)
    assert second.output.name == ("unknown_2.jpg" if policy == "Rename" else "unknown.jpg")
    assert list(folder.iterdir()) == [folder / "UNKNOWN_1.jpg"]
    first.output.touch()
    assert OutputPlanner.plan(batch, settings, folder)[0].result == result


@pytest.mark.parametrize("name", ["../bad.jpg", "a/../../bad.jpg", "C:/bad.jpg", "/bad.jpg"])
def test_plan_unsafe_path_rejected(tmp_path, name):
    """FR-40: reject untrusted batch paths before inspecting the target."""
    with pytest.raises(ValueError):
        OutputPlanner.plan([SourceFile(tmp_path / "in", Path(name))], Settings(), tmp_path / "out")


def test_plan_date_fallback_matches_reader(tmp_path):
    """FR-17: use source creation time for images without a camera timestamp."""
    from app.core.exif_utils import ExifReader

    item = SourceFile(tmp_path / "in", Path("photo007.png"))
    item.root.mkdir()
    item.path.touch()
    year = ExifReader.get_date_taken(item.path).year
    settings = Settings(output_format="WebP", naming_pattern="{Year (four digits)}-{Filename (last number)}")
    row, = OutputPlanner.plan([item], settings, tmp_path / "out")
    assert row.output.name == f"{year}-007.webp"
