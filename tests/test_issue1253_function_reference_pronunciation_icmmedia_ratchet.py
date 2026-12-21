#
#   test_issue1253_function_reference_pronunciation_icmmedia_ratchet.py
#
#   Pins post-#828 ICmMedia typing for pronunciation media helpers in
#   docs/FUNCTION_REFERENCE.md (issue #1253).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "### PronunciationOperations"
_SECTION_END = "### VariantOperations"

_REQUIRED_FRAGMENTS = (
    ("issue #828 intro", "issue **#828**"),
    ("GetMediaFiles ICmMedia return", "**Returns:** list of **`ICmMedia`**"),
    ("AddMediaFile ICmMedia return", "**Returns:** **`ICmMedia`**"),
    ("RemoveMediaFile acceptors", "referenced by `MediaFileRA`"),
    ("MIGRATION_GUIDE pointer", "MIGRATION_GUIDE.md"),
)

_BANNED_IN_SECTION = (
    "list conversion\n\n#### `project.Pronunciations.GetMediaCount",
)


def _pronunciation_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    return text[start:end]


def test_function_reference_pronunciation_icmmedia_contract():
    text = _REFERENCE.read_text(encoding="utf-8")
    section = _pronunciation_section(text)
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/FUNCTION_REFERENCE.md PronunciationOperations section is missing "
        f"required #828 ICmMedia fragments: {missing}"
    )
    for banned in _BANNED_IN_SECTION:
        assert banned not in section, (
            "docs/FUNCTION_REFERENCE.md restored pre-#828 untyped GetMediaFiles "
            f"row: {banned!r}"
        )