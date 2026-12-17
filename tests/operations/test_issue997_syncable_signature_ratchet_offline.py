#
#   test_issue997_syncable_signature_ratchet_offline.py
#
#   Issue #997 QC: every Operations GetSyncableProperties override must
#   accept include_stored_inactive and must not call WritingSystems.GetAll()
#   directly in the method body (use _WritingSystemsForSyncExport or
#   GetMultiStringDict instead).
#
#   Platform: Python 3
#   Copyright 2026
#

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
CODE = REPO / "flexicon" / "code"


def _operations_py_files():
    paths = list(CODE.rglob("*Operations.py"))
    base = CODE / "Lists" / "possibility_item_base.py"
    if base not in paths:
        paths.append(base)
    return sorted(paths)


def _iter_gsp_methods(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        if not node.name.endswith("Operations"):
            continue
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == "GetSyncableProperties":
                yield path, node.name, item


def _calls_writing_systems_getall(func_node: ast.FunctionDef, source: str, rel_path: str):
    lines = source.splitlines()
    hits = []
    for child in ast.walk(func_node):
        if not isinstance(child, ast.Call):
            continue
        func = child.func
        if not isinstance(func, ast.Attribute) or func.attr != "GetAll":
            continue
        if not isinstance(func.value, ast.Attribute):
            continue
        if func.value.attr != "WritingSystems":
            continue
        line = lines[child.lineno - 1].strip()
        if line.startswith("#"):
            continue
        hits.append(f"{rel_path}:{child.lineno}: {line}")
    return hits


class TestIssue997GetSyncablePropertiesSignatureRatchet:
    def test_every_override_accepts_include_stored_inactive(self):
        missing = []
        for path in _operations_py_files():
            rel = str(path.relative_to(REPO))
            for class_name, func in (
                (cn, fn) for _p, cn, fn in _iter_gsp_methods(path)
            ):
                arg_names = [a.arg for a in func.args.args]
                if "include_stored_inactive" not in arg_names:
                    missing.append(f"{rel}::{class_name}")
        assert not missing, (
            "GetSyncableProperties missing include_stored_inactive: "
            + ", ".join(sorted(missing))
        )

    def test_no_direct_writing_systems_getall_in_gsp_body(self):
        violations = []
        for path in _operations_py_files():
            rel = str(path.relative_to(REPO))
            text = path.read_text(encoding="utf-8")
            for class_name, func in (
                (cn, fn) for _p, cn, fn in _iter_gsp_methods(path)
            ):
                violations.extend(_calls_writing_systems_getall(func, text, rel))
        assert not violations, (
            "GetSyncableProperties must not call WritingSystems.GetAll() "
            "directly:\n" + "\n".join(violations)
        )
