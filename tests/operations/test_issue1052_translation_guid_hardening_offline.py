#
#   test_issue1052_translation_guid_hardening_offline.py
#
#   Ratchet for #1052: live #1046 uses import_with_dependencies (not private
#   finalize); thread/offline regressions live beside #1047 tests.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pathlib


def test_live_1046_exercises_import_with_dependencies_not_finalize_shortcut():
    path = pathlib.Path(__file__).resolve().parent / "test_issue1046_1047_translation_guid_live.py"
    source = path.read_text(encoding="utf-8")
    assert "import_with_dependencies" in source
    assert "_finalize_translation_guid_replacements" not in source
    assert "print(" not in source