#
#   test_issue1573_inflection_closed_feature_pyi_ratchet.py
#
#   Source ratchet for InflectionFeatureOperations.CreateClosedFeatureWithValues
#   return type (#1573).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "Grammar" / "InflectionFeatureOperations.pyi"
PY = REPO / "flexicon" / "code" / "Grammar" / "InflectionFeatureOperations.py"


def test_create_closed_feature_with_values_pyi_returns_tuple():
    pyi = PYI.read_text(encoding="utf-8")
    assert (
        "def CreateClosedFeatureWithValues(\n"
        "        self,\n"
        "        name: str,\n"
        "        abbreviation: str,\n"
        "        values: Any,\n"
        "        catalogSourceId: Any = None,\n"
        "    ) -> Tuple[Any, List[Any]]: ..."
        in pyi
    ), (
        "CreateClosedFeatureWithValues stub must annotate "
        "Tuple[Any, List[Any]] (#1573)"
    )
    tail = pyi.split("CreateClosedFeatureWithValues", 1)[1].split("...", 1)[0]
    assert "-> Any" not in tail.split("-> Tuple", 1)[0], (
        "CreateClosedFeatureWithValues must not use bare -> Any return"
    )


def test_create_closed_feature_with_values_runtime_documents_tuple_return():
    py = PY.read_text(encoding="utf-8")
    block = py.split(
        "def CreateClosedFeatureWithValues(\n"
        "        self, name, abbreviation, values, catalogSourceId=None\n"
        "    ):",
        1,
    )[1]
    block = block.split("\n    @OperationsMethod", 1)[0]
    assert "tuple[IFsClosedFeature, list[IFsSymFeatVal]]" in block
    assert "return feature, created_values" in block