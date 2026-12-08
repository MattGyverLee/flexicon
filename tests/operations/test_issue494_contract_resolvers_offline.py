#
#   test_issue494_contract_resolvers_offline.py
#
#   Offline ratchet for issue #494 contract-only resolver docstrings.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def _read(rel_path: str) -> str:
    return (REPO_ROOT / rel_path).read_text(encoding="utf-8")


def test_issue494_featstruc_operand_docstring_promises_no_cast():
    text = _read("flexicon/code/BaseOperations.py")
    start = text.index("def __ResolveFeatStrucOperand(")
    block = text[start : text.index("\n    @staticmethod", start)]
    assert "intentionally does **not** cast" in block
    assert "issue #494" in block


