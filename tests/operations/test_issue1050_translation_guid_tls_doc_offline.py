#
#   test_issue1050_translation_guid_tls_doc_offline.py
#
#   #1050: document thread-local GetLastTranslationGuidReplacements semantics.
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


def test_getlast_from_other_thread_returns_empty_dict():
    """Cross-thread GetLast reads another thread's TLS bucket (empty)."""
    ops = t985._ops(used=[G3])
    example = t985._example()
    ready = threading.Event()
    cross_thread = {}

    def _apply_on_worker():
        t985._apply(ops, example, t985._row(G3, "worker"))
        ready.set()

    worker = threading.Thread(target=_apply_on_worker)
    worker.start()
    ready.wait(timeout=5)
    worker.join(timeout=5)

    cross_thread["main"] = dict(ops.GetLastTranslationGuidReplacements())

    def _read_on_worker(bucket):
        bucket["worker"] = dict(ops.GetLastTranslationGuidReplacements())

    reader = threading.Thread(target=_read_on_worker, args=(cross_thread,))
    reader.start()
    reader.join(timeout=5)

    assert G3.lower() in cross_thread["main"]
    assert cross_thread["worker"] == {}


def test_getlast_on_apply_thread_sees_remap():
    ops = t985._ops(used=[G3])
    example = t985._example()
    t985._apply(ops, example, t985._row(G3, "same-thread"))
    remap = ops.GetLastTranslationGuidReplacements()
    assert G3.lower() in remap