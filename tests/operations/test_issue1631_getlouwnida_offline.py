#
#   test_issue1631_getlouwnida_offline.py
#
#   Offline regression for issue #1631: GetLouwNidaCodes scalar getter.
#
#   Copyright 2026
#

import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SEM_DOM_OPS = (
    REPO_ROOT / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.py"
)
SEM_DOM_PYI = (
    REPO_ROOT / "flexicon" / "code" / "Lexicon" / "SemanticDomainOperations.pyi"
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


class TestGetLouwNidaCodesOffline:
    def test_get_louwnida_codes_implemented(self):
        source = SEM_DOM_OPS.read_text(encoding="utf-8")
        body = _method_body(source, "GetLouwNidaCodes")
        assert body
        assert "LouwNidaCodes or" in body
        assert '_Resolve(domain_or_hvo, "CmSemanticDomain")' in body

    def test_pyi_returns_str(self):
        pyi = SEM_DOM_PYI.read_text(encoding="utf-8")
        assert "def GetLouwNidaCodes(self, domain_or_hvo: Any) -> str:" in pyi