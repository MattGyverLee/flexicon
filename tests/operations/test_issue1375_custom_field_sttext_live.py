#
#   test_issue1375_custom_field_sttext_live.py
#
#   Live gate for issue #1375: write OwningAtomic StText custom-field values.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

_OWNER_OPS = {
    "LexEntry": "LexEntry",
    "LexSense": "LexSense",
    "LexExampleSentence": "Example",
    "MoForm": "Allomorph",
}


def _read_paragraph_texts(project, obj, field_id):
    """Read multiparagraph StText from the LCM (independent of #1371 GetValue)."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    from flexicon.code.Shared.object_resolution import concrete

    hvo = obj.Hvo
    owned = project.project.DomainDataByFlid.get_ObjectProp(hvo, field_id)
    if not owned:
        return []
    sttext = concrete(owned)
    if not hasattr(sttext, "ParagraphsOS"):
        return None
    lines = []
    for para in sttext.ParagraphsOS:
        para_obj = concrete(para)
        contents = para_obj.Contents
        if contents:
            lines.append(ITsString(contents).Text or "")
        else:
            lines.append("")
    return lines


def _find_owning_atomic_field(project, owner_class):
    from SIL.LCModel.Core.Cellar import CellarPropertyType

    cf = project.CustomFields
    ops = getattr(project, _OWNER_OPS[owner_class])
    for flid, label in cf.GetAllFields(owner_class):
        if cf.GetFieldType(flid) != CellarPropertyType.OwningAtomic:
            continue
        for obj in ops.GetAll():
            return flid, label, obj
    return None


def test_set_value_multiparagraph_custom_field_roundtrip(target_sandbox):
    project = target_sandbox
    if not project.writeEnabled:
        pytest.skip("target_sandbox not write-enabled")

    found = None
    for owner_class in _OWNER_OPS:
        found = _find_owning_atomic_field(project, owner_class)
        if found:
            break
    if not found:
        pytest.skip("No OwningAtomic StText custom field on Target sandbox")

    field_id, label, obj = found
    cf = project.CustomFields
    before = _read_paragraph_texts(project, obj, field_id)
    assert before is not None, "OwningAtomic field is not multiparagraph StText"

    marker_a = "TEST_1375_para_a"
    marker_b = "TEST_1375_para_b"
    payload = [marker_a, marker_b]
    try:
        cf.SetValue(obj, label, payload)
        project.Save()
        after = _read_paragraph_texts(project, obj, field_id)
        assert after == payload
    finally:
        try:
            if before:
                cf.SetValue(obj, label, before)
            else:
                cf.SetValue(obj, label, [])
            project.Save()
        except Exception:
            pass