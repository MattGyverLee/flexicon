#
#   test_issue1517_flexproject_import_pyi_ratchet.py
#
#   Source ratchet for FLExProject.pyi Operations import paths (issue #1517).
#
#   Copyright 2026
#

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYI = REPO / "flexicon" / "code" / "FLExProject.pyi"
CODE = REPO / "flexicon" / "code"


def _read_pyi():
    return PYI.read_text(encoding="utf-8")


def test_pyi_imports_allomorph_from_lexicon():
    src = _read_pyi()
    assert "from .Lexicon.AllomorphOperations import AllomorphOperations" in src
    assert "Grammar.AllomorphOperations" not in src


def test_pyi_imports_media_from_shared():
    src = _read_pyi()
    assert "from .Shared.MediaOperations import MediaOperations" in src
    assert "TextsWords.MediaOperations" not in src


def test_pyi_imports_filter_from_shared():
    src = _read_pyi()
    assert "from .Shared.FilterOperations import FilterOperations" in src
    assert "TextsWords.FilterOperations" not in src


def test_imported_stub_modules_exist():
    paths = (
        CODE / "Lexicon" / "AllomorphOperations.py",
        CODE / "Shared" / "MediaOperations.py",
        CODE / "Shared" / "FilterOperations.py",
    )
    for path in paths:
        assert path.is_file(), f"missing runtime module {path.relative_to(REPO)}"