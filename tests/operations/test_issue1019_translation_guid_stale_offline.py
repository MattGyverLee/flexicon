#
#   test_issue1019_translation_guid_stale_offline.py
#
#   #1019: translation Guid remap dict must not leak across applies on the
#   shared project.Examples operations instance.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import sys

import pytest

from tests.operations import test_issue985_986_translations_offline as t985

G1 = t985.G1
G3 = t985.G3


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def test_second_apply_does_not_leave_prior_remap_on_ops():
    ops = t985._ops(used=[G3])
    target_a = t985._example()
    target_b = t985._example()
    t985._apply(ops, target_a, t985._row(G3, "clash on a"))
    assert ops.GetLastTranslationGuidReplacements()

    t985._apply(ops, target_b, t985._row(G1, "no clash on b"))
    assert ops.GetLastTranslationGuidReplacements() == {}
