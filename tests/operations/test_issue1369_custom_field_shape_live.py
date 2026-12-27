#
#   test_issue1369_custom_field_shape_live.py
#
#   Live gate for issue #1369: read custom-field shape without raw MDC.
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


def test_get_field_shape_round_trip_on_first_custom_field(readonly_project):
    project = readonly_project
    cf = project.CustomFields
    for owner in ("LexEntry", "LexSense", "LexExampleSentence", "MoForm"):
        for flid, _label in cf.GetAllFields(owner):
            shape = cf.GetFieldShape(flid)
            assert shape["fieldType"] == cf.GetFieldType(flid)
            assert "writingSystem" in shape
            assert isinstance(shape["listRootClassId"], int)
            assert isinstance(shape["destinationClassId"], int)
            assert isinstance(shape["destinationClassName"], str)
            if cf.IsListType(flid):
                assert shape["destinationClassId"] != 0 or shape["listRootClassId"] != 0
            return
    pytest.skip("No custom fields in fixture project to exercise GetFieldShape")