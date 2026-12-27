import pytest

from app.config.presets import DEFAULT_PRESET_NAME, Preset, PresetStore


def test_preset_store_builtins_use_approved_values() -> None:
    """FR-61, FR-62, OD-6: launch rename-only and keep the approved values."""
    builtins = PresetStore().builtin()

    assert builtins[DEFAULT_PRESET_NAME] == Preset("WebP", quality=75)
    assert builtins["Renaming batch picture"] == Preset(None)
    assert builtins["Pic for web"] == Preset("WebP", quality=80)
    assert builtins["High compression"] == Preset("AVIF", quality=45)
    assert builtins["Moderate compression"] == Preset("WebP", quality=70)


def test_preset_store_duplicate_name_preserves_original() -> None:
    """FR-64: duplicate names cannot replace a saved or built-in preset."""
    store = PresetStore()
    original = Preset("JPEG", quality=75, jpeg_background="White")
    store.add(" Photos ", original)

    with pytest.raises(ValueError, match="already exists"):
        store.add("photos", Preset("PNG", compression_effort=9))
    with pytest.raises(ValueError, match="already exists"):
        store.add("Default", original)
    assert store.saved() == {"Photos": original}


def test_preset_store_delete_protects_builtins() -> None:
    """FR-64: delete a saved preset and protect built-in names."""
    store = PresetStore({"Custom": Preset(None)})
    store.delete("custom")

    assert store.saved() == {}
    with pytest.raises(ValueError, match="cannot be deleted"):
        store.delete("Default")
