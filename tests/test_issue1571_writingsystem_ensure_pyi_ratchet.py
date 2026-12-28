#
#   test_issue1571_writingsystem_ensure_pyi_ratchet.py
#
#   Source ratchet for WritingSystemOperations.Ensure return type (#1571).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "System" / "WritingSystemOperations.pyi"
PY = REPO / "flexicon" / "code" / "System" / "WritingSystemOperations.py"


def test_ensure_pyi_returns_tuple_any_bool():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def Ensure(\n"
        "        self, language_tag: str, name: str, is_vernacular: bool = True\n"
        "    ) -> Tuple[Any, bool]: ..."
        in pyi
    ), "Ensure stub must annotate Tuple[Any, bool] (#1571)"


def test_ensure_runtime_documents_tuple_return():
    py = PY.read_text(encoding="utf-8")
    block = py.split("def Ensure(self, language_tag, name, is_vernacular=True):", 1)[
        1
    ]
    block = block.split("\n    @OperationsMethod", 1)[0]
    assert "tuple[IWritingSystemDefinition, bool]" in block
    assert "return existing_ws, False" in block
    assert "return ws, created" in block