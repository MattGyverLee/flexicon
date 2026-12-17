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
from types import SimpleNamespace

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


def test_interleaved_apply_then_take_is_deterministic():
    """Apply on two threads, then Take on the first; second thread keeps its remap."""
    ops = t985._ops(used=[G3, G4])
    a_applied = threading.Event()
    b_applied = threading.Event()
    outcomes = {}
    errors = []

    def _thread_a():
        try:
            ex = t985._example()
            t985._apply(ops, ex, t985._row(G3, "thread-a"))
            a_applied.set()
            assert b_applied.wait(timeout=5.0)
            taken = ops.TakeLastTranslationGuidReplacements()
            outcomes["a_taken"] = taken
            outcomes["b_after_a_take"] = dict(ops.GetLastTranslationGuidReplacements())
        except Exception as exc:
            errors.append(exc)

    def _thread_b():
        try:
            assert a_applied.wait(timeout=5.0)
            ex = t985._example()
            t985._apply(ops, ex, t985._row(G4, "thread-b"))
            outcomes["b_remapped"] = dict(ops.GetLastTranslationGuidReplacements())
            b_applied.set()
        except Exception as exc:
            errors.append(exc)

    threads = [
        threading.Thread(target=_thread_a),
        threading.Thread(target=_thread_b),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors
    assert G3.lower() in outcomes["a_taken"]
    assert G4.lower() in outcomes["b_remapped"]
    assert G4.lower() in outcomes["b_after_a_take"]
    assert outcomes["b_after_a_take"] == outcomes["b_remapped"]


def test_merge_update_discards_stale_remap_on_real_example_ops():
    from flexicon.sync.merge_ops import MergeOperations

    ops = t985._ops(used=[G3])
    merger = MergeOperations(ops.project)
    ex_a = t985._example()
    ex_b = t985._example()
    t985._apply(ops, ex_a, t985._row(G3, "owned"))
    t985._apply(ops, ex_b, t985._row(G3, "clash"))
    stale = dict(ops.GetLastTranslationGuidReplacements())
    assert len(stale) == 1

    source_ops = SimpleNamespace(CompareTo=lambda *a, **k: (False, {}))
    merger._last_update_translation_guid_replacements = {"leftover": "leftover"}

    changed = merger.update_object(ex_b, ex_b, source_ops, ops)

    assert not changed
    assert merger.GetLastUpdateTranslationGuidReplacements() == {}
    assert ops.GetLastTranslationGuidReplacements() == {}