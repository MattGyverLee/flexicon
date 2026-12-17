#
#   test_issue1050_translation_guid_cross_thread_offline.py
#
#   #1050: GetLastTranslationGuidReplacements is visible only on the apply thread.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import sys
import threading

import pytest

from tests.operations import test_issue985_986_translations_offline as t985

G3 = t985.G3


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def test_get_last_from_non_apply_thread_returns_empty():
    ops = t985._ops(used=[G3])
    example = t985._example()
    cross_thread = {}

    def _reader():
        cross_thread["remap"] = ops.GetLastTranslationGuidReplacements()

    t985._apply(ops, example, t985._row(G3, "vernacular-a"))
    assert ops.GetLastTranslationGuidReplacements()

    reader = threading.Thread(target=_reader)
    reader.start()
    reader.join()
    assert cross_thread["remap"] == {}