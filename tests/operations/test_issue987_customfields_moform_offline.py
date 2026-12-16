#
#   test_issue987_customfields_moform_offline.py
#
#   Offline regression for issue #987: CustomFields value methods must
#   find fields declared on MoForm when given a concrete allomorph.
#
#   Copyright 2026
#

from types import SimpleNamespace
from unittest.mock import MagicMock

from flexicon.code.System.CustomFieldOperations import CustomFieldOperations

STEM_ALLO_ID = 21
MOFORM_ID = 42
FIELD_ID = 5035500
FIELD_LABEL = "Allomorph Comment"


def _make_ops(*, stem_fields=(), moform_fields=(FIELD_ID,)):
    """Build CustomFieldOperations with a fake metadata cache."""
    inner = MagicMock()
    inner.GetIsCustomField.return_value = True

    project = MagicMock()
    project.project = inner

    mdc = MagicMock()

    def get_fields(class_id, _inherit, _filter):
        if class_id == STEM_ALLO_ID:
            return list(stem_fields)
        if class_id == MOFORM_ID:
            return list(moform_fields)
        return []

    mdc.GetFields.side_effect = get_fields

    def get_base(class_id):
        if class_id == STEM_ALLO_ID:
            return MOFORM_ID
        return class_id

    mdc.GetBaseClsId.side_effect = get_base
    mdc.GetFieldLabel.side_effect = lambda flid: {
        FIELD_ID: FIELD_LABEL,
        9999: FIELD_LABEL,
    }.get(flid, f"field-{flid}")
    mdc.GetClassId.side_effect = lambda name: {"MoStemAllomorph": STEM_ALLO_ID, "MoForm": MOFORM_ID}[name]

    inner.MetaDataCacheAccessor = object()
    ops = CustomFieldOperations(project)

    return ops, project, mdc


class TestIssue987FindFieldHierarchy:
    def test_find_field_on_concrete_class_is_unchanged(self, monkeypatch):
        ops, _, mdc = _make_ops(
            stem_fields=(9999,),
            moform_fields=(FIELD_ID,),
        )
        monkeypatch.setattr(
            "flexicon.code.System.CustomFieldOperations.IFwMetaDataCacheManaged",
            lambda _a: mdc,
        )

        assert ops.FindField("MoStemAllomorph", FIELD_LABEL) == 9999

    def test_find_field_on_concrete_class_does_not_see_base_fields(self, monkeypatch):
        ops, _, mdc = _make_ops(stem_fields=(), moform_fields=(FIELD_ID,))
        monkeypatch.setattr(
            "flexicon.code.System.CustomFieldOperations.IFwMetaDataCacheManaged",
            lambda _a: mdc,
        )

        assert ops.FindField("MoStemAllomorph", FIELD_LABEL) is None

    def test_find_field_for_object_walks_to_moform(self, monkeypatch):
        ops, _, mdc = _make_ops(stem_fields=(), moform_fields=(FIELD_ID,))
        monkeypatch.setattr(
            "flexicon.code.System.CustomFieldOperations.IFwMetaDataCacheManaged",
            lambda _a: mdc,
        )

        assert ops._FindFieldForObject("MoStemAllomorph", FIELD_LABEL) == FIELD_ID

    def test_get_value_uses_moform_field_on_stem_allomorph(self, monkeypatch):
        ops, project, mdc = _make_ops()
        monkeypatch.setattr(
            "flexicon.code.System.CustomFieldOperations.IFwMetaDataCacheManaged",
            lambda _a: mdc,
        )
        allo = SimpleNamespace(Hvo=100, ClassName="MoStemAllomorph")
        project.Object.return_value = allo
        project.GetCustomFieldValue.return_value = "annotated"

        value = ops.GetValue(allo, FIELD_LABEL)

        assert value == "annotated"
        project.GetCustomFieldValue.assert_called_once_with(allo, FIELD_ID, None)
