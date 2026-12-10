import pytest

from app.core.naming import FieldRegistry, NamingPattern


def test_naming_pattern_render_numbers_and_missing_values() -> None:
    """FR-67, FR-70, FR-71: resolve fields and widen large sequence numbers."""
    pattern = NamingPattern.parse("{Filename}-{Number}")

    assert pattern.tokens() == ("Filename", "Number")
    assert pattern.render({"Filename": "Photo", "Number": 1}) == "Photo-001"
    assert pattern.render({"Filename": "Photo", "Number": 1000}) == "Photo-1000"
    assert pattern.render({"Number": 1}) == "unknown-001"


@pytest.mark.parametrize("text", ["", "{Bogus}", "{Filename", "a/b", "NUL.txt", "lpt¹", "a."])
def test_naming_pattern_rejects_invalid_windows_names(text: str) -> None:
    """FR-44: invalid tokens, syntax and Windows names are rejected."""
    with pytest.raises(ValueError):
        NamingPattern.parse(text)


def test_naming_pattern_rejects_reserved_rendered_name() -> None:
    """FR-44: context values cannot introduce a reserved device name."""
    with pytest.raises(ValueError, match="reserved"):
        NamingPattern.parse("{Filename}").render({"Filename": "CON"})


def test_naming_pattern_catalog_keeps_specialised_fields_visible() -> None:
    """FR-69, FR-70, OD-9: catalogued values remain usable when metadata is missing."""
    assert "Categories" in FieldRegistry.groups()["Extra"]
    pattern = NamingPattern.parse("{Filename}-{Year (four digits)}-{Frame count}-{Rating}")
    context = {"Filename": "unknown", "Year (four digits)": 2026, "Rating": 0}

    assert pattern.render(context) == "unknown-2026-unknown-0"
    assert pattern.missing_fields(context) == ("Frame count",)


def test_naming_pattern_all_catalogued_fields_parse() -> None:
    """FR-68, FR-69: every picker field uses syntax accepted by the parser."""
    for fields in FieldRegistry.groups().values():
        for field in fields:
            assert NamingPattern.parse("{" + field + "}").tokens() == (field,)
