#
#   test_issue1045_ststyle_sync_live.py
#
#   Live StStyle copy/sync (#1045) on Target sandbox.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project


@pytest.mark.requires_live_project
def test_issue1045_copy_user_style_preserves_name(target_sandbox):
    """Copy a user style when LCM exposes IStStyleFactory."""
    project = target_sandbox
    ops = project.StStyles
    template = ops.FindByName("Normal")
    if template is None:
        pytest.skip("Normal style not in Target")
    name = "TEST_1045_UserStyle"
    existing = ops.FindByName(name)
    if existing is not None:
        pytest.skip("prior TEST_1045 style still present")
    try:
        created = ops.CopyFromStyle(template, name=name)
    except Exception as exc:
        if "IStStyleFactory" in str(exc):
            pytest.skip("IStStyleFactory unavailable on this LCM build")
        raise
    try:
        assert ops.FindByName(name) is not None
        props = ops.GetSyncableProperties(created)
        assert props["Name"] == name
    finally:
        if hasattr(created, "Delete"):
            try:
                created.Delete()
            except Exception:
                pass