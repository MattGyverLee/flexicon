#
#   test_issue1274_1275_custom_field_create_live.py
#
#   Live gate for issues #1274/#1275: create list-backed, multiparagraph,
#   date, number, and multi-WS custom fields through flexicon alone on a
#   throwaway sandbox copy, then read/write/clear values and verify the
#   shape round-trips. Schema creation needs undoable=True (no open
#   UnitOfWork), hence target_sandbox_undoable; the sandbox is discarded,
#   so created fields never leak into a real project.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

PREFIX = "TEST_1274_"


def _first_entry(project):
    entries = list(project.LexEntry.GetAll())
    if entries:
        return entries[0]
    return project.LexEntry.Create(lexeme_form=f"{PREFIX}entry")


def test_create_multiparagraph_field_and_roundtrip_value(target_sandbox_undoable):
    project = target_sandbox_undoable
    cf = project.CustomFields

    flid = cf.CreateField("LexEntry", f"{PREFIX}Notes", "Multiparagraph")
    assert flid
    shape = cf.GetFieldShape(flid)
    assert shape["destinationClassName"] == "StText"
    assert shape["listRootId"] == ""

    entry = _first_entry(project)
    # Absent StText is created on first write; existing paragraphs replace.
    cf.SetValue(entry, f"{PREFIX}Notes", ["para one", "para two"])
    assert cf.GetValue(entry, f"{PREFIX}Notes") == ["para one", "para two"]
    cf.SetValue(entry, f"{PREFIX}Notes", ["replaced"])
    assert cf.GetValue(entry, f"{PREFIX}Notes") == ["replaced"]
    cf.ClearValue(entry, f"{PREFIX}Notes")
    assert cf.GetValue(entry, f"{PREFIX}Notes") == []


def test_create_scalar_fields_and_roundtrip_values(target_sandbox_undoable):
    project = target_sandbox_undoable
    cf = project.CustomFields
    entry = _first_entry(project)

    cf.CreateField("LexEntry", f"{PREFIX}Count", "Integer")
    cf.SetValue(entry, f"{PREFIX}Count", 42)
    assert cf.GetValue(entry, f"{PREFIX}Count") == 42
    cf.ClearValue(entry, f"{PREFIX}Count")
    assert cf.GetValue(entry, f"{PREFIX}Count") == 0

    cf.CreateField("LexEntry", f"{PREFIX}When", "GenDate")
    cf.SetValue(entry, f"{PREFIX}When", "2026-12-27")
    value = cf.GetValue(entry, f"{PREFIX}When")
    assert (value.Year, value.Month, value.Day) == (2026, 12, 27)
    cf.ClearValue(entry, f"{PREFIX}When")
    assert cf.GetValue(entry, f"{PREFIX}When").IsEmpty

    flid = cf.CreateField(
        "LexEntry", f"{PREFIX}Gloss", "MultiUnicode", ws_type="all"
    )
    assert cf.GetFieldShape(flid)["wsSelector"] == -5  # kwsAnalVerns
    cf.SetValue(entry, f"{PREFIX}Gloss", "gloss text")
    text = cf.GetValue(entry, f"{PREFIX}Gloss")
    assert getattr(text, "Text", text) == "gloss text"


def test_create_list_backed_field_from_harvested_shape(target_sandbox_undoable):
    """Replicate an existing list field's shape onto another owner class."""
    project = target_sandbox_undoable
    cf = project.CustomFields

    source = None
    for owner in ("LexEntry", "LexSense", "LexExampleSentence", "MoForm"):
        for flid, _label in cf.GetAllFields(owner):
            if cf.IsListType(flid):
                source = (owner, flid, cf.GetFieldShape(flid))
                break
        if source:
            break
    if not source:
        pytest.skip("No list-backed custom field in sandbox to harvest shape from")

    _owner, _flid, shape = source
    assert shape["listRootId"], "list field must expose its list-root Guid"
    field_type = (
        "ReferenceCollection"
        if "Collection" in str(shape["fieldType"])
        else "ReferenceAtom"
    )
    new_flid = cf.CreateField(
        "LexEntry",
        f"{PREFIX}Region",
        field_type,
        destination_class=shape["destinationClassId"],
        list_root=shape["listRootId"],
    )
    new_shape = cf.GetFieldShape(new_flid)
    assert new_shape["destinationClassId"] == shape["destinationClassId"]
    assert new_shape["listRootId"] == shape["listRootId"]
