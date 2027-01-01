#
#   test_issue1693_scrnote_type_offline.py
#
#   Offline ratchet for issue #1693: ScrNote Create assigns AnnotationTypeRA;
#   GetType reads it back as a normalized slug.
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / "flexicon" / "code" / "Scripture" / "ScrNoteOperations.py"


def test_create_assigns_annotation_type_ra():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def Create(")
    end = text.index("\n    @OperationsMethod\n    def Delete", start)
    block = text[start:end]
    assert "AnnotationTypeRA" in block
    assert "__FindAnnotationDefnForType(type)" in block
    assert 'f"Note type \'{type}\' not found' in block


def test_gettype_reads_annotation_type_ra_not_hardcoded_note():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def GetType(")
    end = text.index("\n    @OperationsMethod\n    def Resolve", start)
    block = text[start:end]
    assert "AnnotationTypeRA" in block
    assert "__TypeSlug(self.__DefnName(note.AnnotationTypeRA))" in block
    assert 'return "note"' not in block


def test_issue1693_live_gate_module_exists():
    live = REPO / "tests" / "operations" / "test_issue1693_scrnote_type_live.py"
    assert live.is_file()
    body = live.read_text(encoding="utf-8")
    assert "requires_live_project" in body
    assert "GetType" in body
    assert "Create" in body

def test_create_resolves_type_before_creating_note():
    text = PY.read_text(encoding="utf-8")
    start = text.index("def Create(")
    end = text.index("\n    @OperationsMethod\n    def Delete", start)
    block = text[start:end]
    # Unknown token fails before the factory/transaction creates anything.
    assert block.index("__FindAnnotationDefnForType(type)") < block.index(
        "_TransactionCM"
    )
    # Legacy untyped tokens stay backward compatible (no raise).
    assert '__TypeSlug(str(type)) != "note"' in block


def test_scrannotations_create_type_deprecated_not_silently_dropped():
    path = REPO / "flexicon" / "code" / "Scripture" / "ScrAnnotationsOperations.py"
    text = path.read_text(encoding="utf-8")
    assert "def Create(self, book_or_hvo, type=None):" in text
    assert "DeprecationWarning" in text
    assert "no AnnotationTypeRA" in text


def test_no_create_type_parameter_silently_unused():
    """Class fence (#1693): every Create* type-ish parameter is read.

    Enumerates Operations Create methods from source; a type-ish
    parameter never referenced in the body is a silently dropped
    documented parameter (the ScrNote/ScrAnnotations shape).
    """
    import ast

    code = REPO / "flexicon" / "code"
    offenders = []
    for path in sorted(code.rglob("*Operations.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            if not node.name.startswith("Create"):
                continue
            params = [a.arg for a in node.args.args + node.args.kwonlyargs]
            typeish = [p for p in params if "type" in p.lower()]
            used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
            offenders += [
                f"{path.relative_to(REPO)}:{node.name}({p})"
                for p in typeish
                if p not in used
            ]
    assert offenders == []
