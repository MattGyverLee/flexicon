#
#   test_issue1047_translation_guid_thread_offline.py
#
#   #1047: per-thread translation Guid remap state on shared ExampleOperations.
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
G4 = "aaaaaaaa-0000-0000-0000-000000000004"


@pytest.fixture(autouse=True)
def _needs_lcm():
    if "SIL.LCModel" not in sys.modules:
        pytest.skip("Requires SIL.LCModel (FieldWorks installed)")


def test_concurrent_applies_keep_separate_remap_state():
    ops = t985._ops(used=[G3, G4])
    gate = threading.Barrier(2)
    remaps = {}
    errors = []

    def _apply_clash(tag, clash_guid):
        try:
            gate.wait()
            example = t985._example()
            t985._apply(ops, example, t985._row(clash_guid, f"text-{tag}"))
            remaps[tag] = dict(ops.GetLastTranslationGuidReplacements())
        except Exception as exc:
            errors.append(exc)

    threads = [
        threading.Thread(target=_apply_clash, args=("a", G3)),
        threading.Thread(target=_apply_clash, args=("b", G4)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors
    assert G3.lower() in remaps["a"]
    assert G4.lower() in remaps["b"]
    assert remaps["a"] != remaps["b"]
