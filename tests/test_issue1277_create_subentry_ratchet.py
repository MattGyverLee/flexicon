#
#   test_issue1277_create_subentry_ratchet.py
#
#   Source ratchet for #1277 -- no flexicon/pythonnet import (Linux CI).
#
#   Copyright 2026
#

import ast
from pathlib import Path

OPS_PATH = (
    Path(__file__).resolve().parents[1]
    / "flexicon"
    / "code"
    / "Reversal"
    / "ReversalIndexEntryOperations.py"
)


def _create_subentry_fn():
    module = ast.parse(OPS_PATH.read_text(encoding="utf-8"))
    for node in module.body:
        if isinstance(node, ast.ClassDef) and node.name == "ReversalIndexEntryOperations":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == "CreateSubentry":
                    return item
    raise AssertionError("CreateSubentry not found on ReversalIndexEntryOperations")


def test_create_subentry_attaches_via_subentries_os():
    fn = _create_subentry_fn()
    src = ast.unparse(fn)
    compact = src.replace(" ", "")
    assert "SubentriesOS.Add" in compact
    assert "index.EntriesOC" not in compact