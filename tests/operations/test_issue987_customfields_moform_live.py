#
#   test_issue987_customfields_moform_live.py
#
#   Live #987: CustomFields Get/Set on MoStemAllomorph must resolve fields
#   declared on MoForm (target_sandbox ONLY).
#
#   Copyright 2026
#

import pytest

from flexicon.code.lcm_casting import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_987_"
SANDBOX_FIELD = "TEST_987_AllomorphNote"


def _ensure_moform_string_field(project):
    """MoForm-level String field on this sandbox copy (ephemeral schema)."""
    from System import Guid
    from SIL.LCModel.Core.Cellar import CellarPropertyType
    from SIL.LCModel.Infrastructure import IFwMetaDataCacheManaged

    cf = project.CustomFields
    field_id = cf.FindField("MoForm", SANDBOX_FIELD)
    if field_id is not None:
        return SANDBOX_FIELD, field_id

    mdc = IFwMetaDataCacheManaged(project.project.MetaDataCacheAccessor)
    field_id = mdc.AddCustomField(
        "MoForm",
        SANDBOX_FIELD,
        CellarPropertyType.String,
        0,
        "",
        0,
        Guid.Empty,
    )
    return SANDBOX_FIELD, field_id


def _stem_allomorph(project, label):
    from SIL.LCModel import MoMorphTypeTags

    entry = project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}{label}")
    morph_type = cast_to_concrete(project.Object(MoMorphTypeTags.kguidMorphStem))
    allo = project.Allomorphs.Create(entry, f"{TEST_PREFIX}{label}", morph_type)
    return entry, cast_to_concrete(allo)


@pytest.mark.live_phase("CustomFieldOperations", "modify")
def test_moform_declared_field_set_get_on_stem_allomorph(target_sandbox):
    project = target_sandbox
    label, field_id = _ensure_moform_string_field(project)
    cf = project.CustomFields

    assert cf.FindField("MoStemAllomorph", label) is None
    assert cf._FindFieldForObject("MoStemAllomorph", label) == field_id

    entry, allo = _stem_allomorph(project, "stem")
    try:
        marker = f"{TEST_PREFIX}moform_value"
        cf.SetValue(allo, label, marker)
        reread = cf.GetValue(allo, label)
        text = getattr(reread, "Text", reread)
        print(f"\n#987 MoForm field {label!r} on stem: set={marker!r} get={text!r}")
        assert text == marker
    finally:
        project.LexEntry.Delete(entry)