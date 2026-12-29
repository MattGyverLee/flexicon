#
#   test_issue1629_semanticdomain_louwnida_sync_offline.py
#
#   Offline regression for issue #1629: LouwNidaCodes scalar field in
#   SemanticDomain sync export and Duplicate (sibling of OcmCodes).
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SEM_DOM_OPS = (
    REPO_ROOT / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"
)


def _method_body(source: str, def_name: str) -> str:
    lines = source.splitlines()
    start = None
    indent = None
    for i, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith(f"def {def_name}("):
            start = i + 1
            indent = len(line) - len(stripped)
            break
    if start is None:
        return ""
    body: list[str] = []
    for line in lines[start:]:
        stripped = line.lstrip()
        if not stripped:
            body.append(line)
            continue
        current_indent = len(line) - len(stripped)
        if current_indent <= indent and (
            stripped.startswith("def ")
            or stripped.startswith("class ")
            or stripped.startswith("@")
        ):
            break
        body.append(line)
    return "\n".join(body)


class TestSemanticDomainLouwNidaSyncOffline:
    def test_louwnida_exported_in_get_syncable_properties(self):
        source = SEM_DOM_OPS.read_text(encoding="utf-8")
        body = _method_body(source, "GetSyncableProperties")
        assert 'props["LouwNidaCodes"]' in body
        assert "item.LouwNidaCodes or" in body
        assert 'hasattr(item, "LouwNidaCodes")' not in body

    def test_louwnida_copied_in_duplicate(self):
        source = SEM_DOM_OPS.read_text(encoding="utf-8")
        body = _method_body(source, "Duplicate")
        assert "duplicate.LouwNidaCodes" in body
        assert "source.LouwNidaCodes" in body