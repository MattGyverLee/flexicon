#
#   test_issue1371_custom_field_sttext_live.py
#
#   Live gate for issue #1371: read OwningAtomic StText custom-field values.
#
#   Copyright 2026
#

import pytest

from SIL.LCModel.Core.Cellar import CellarPropertyType

pytestmark = pytest.mark.requires_live_project


_OWNER_OPS = {
    "LexEntry": "LexEntry",
    "LexSense": "LexSense",
    "LexExampleSentence": "Example",
    "MoForm": "Allomorph",
}


def test_get_value_on_owning_atomic_sttext_custom_field(sena3_sandbox):
    project = sena3_sandbox
    cf = project.CustomFields
    for owner_class, ops_name in _OWNER_OPS.items():
        ops = getattr(project, ops_name)
        for flid, label in cf.GetAllFields(owner_class):
            if cf.GetFieldType(flid) != CellarPropertyType.OwningAtomic:
                continue
            for obj in ops.GetAll():
                value = cf.GetValue(obj, label)
                assert isinstance(value, list), (
                    f"Expected list for OwningAtomic field {label!r}, got {type(value)}"
                )
                for line in value:
                    assert isinstance(line, str)
                return
    pytest.skip("No OwningAtomic StText custom field with data in Sena 3 sandbox")