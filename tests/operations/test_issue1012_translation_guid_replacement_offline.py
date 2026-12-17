#
#   test_issue1012_translation_guid_replacement_offline.py
#
#   #1012: GetLastTranslationGuidReplacements exposes payload->assigned
#   translation Guid maps when create rows are regenerated (#1008).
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


def test_get_last_replacements_empty_when_no_regeneration():
    ops = t985._ops()
    target = t985._example(t985._trans(G1, "keep"))
    t985._apply(ops, target, t985._row(G1, "updated"))
    assert ops.GetLastTranslationGuidReplacements() == {}


def test_get_last_replacements_reports_project_wide_clash():
    ops = t985._ops(used=[G3])
    target = t985._example()
    t985._apply(ops, target, t985._row(G3, "clash"))
    remap = ops.GetLastTranslationGuidReplacements()
    assert G3 in remap
    assigned = remap[G3]
    assert assigned.lower() != G3
    rows = t985._rows(target)
    assert any(r[0] == assigned for r in rows)


def test_remap_resets_each_apply():
    ops = t985._ops(used=[G3])
    target = t985._example()
    t985._apply(ops, target, t985._row(G3, "once"))
    first = ops.GetLastTranslationGuidReplacements()
    t985._apply(ops, target, t985._row(G1, "ok"))
    assert ops.GetLastTranslationGuidReplacements() == {}
    assert first  # first apply did replace


def test_malformed_guid_maps_raw_key():
    bad = "not-a-guid"
    ops = t985._ops()
    target = t985._example()
    t985._apply(ops, target, t985._row(bad))
    remap = ops.GetLastTranslationGuidReplacements()
    assert bad in remap
    assert remap[bad] in {r[0] for r in t985._rows(target)}


def test_take_last_clears_ops_state():
    ops = t985._ops(used=[G3])
    target = t985._example()
    t985._apply(ops, target, t985._row(G3, "clash"))
    taken = ops.TakeLastTranslationGuidReplacements()
    assert G3 in taken
    assert ops.GetLastTranslationGuidReplacements() == {}
    assert ops.TakeLastTranslationGuidReplacements() == {}
