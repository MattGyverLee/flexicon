#
#   test_issue1251_pronunciation_summary_icmmedia_ratchet.py
#
#   Pins post-#828 ICmMedia typing for pronunciation media helpers in
#   docs/operations/PRONUNCIATION_OPERATIONS_SUMMARY.md (issue #1251).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SUMMARY = _REPO_ROOT / "docs" / "operations" / "PRONUNCIATION_OPERATIONS_SUMMARY.md"

_REQUIRED_FRAGMENTS = (
    ("issue #828 reference", "issue #828"),
    ("MediaFilesOS holds ICmMedia", "MediaFilesOS` holds `ICmMedia`"),
    ("ICmMediaFactory import sample", "ICmMediaFactory"),
    ("GetMediaFiles ICmMedia bullet", "Get `ICmMedia` list"),
    ("AddMediaFile returns ICmMedia", "returns `ICmMedia`"),
    ("verification ICmMediaFactory", "ICmMediaFactory (media on `MediaFilesOS`"),
)

_BANNED = (
    "Uses ICmFile objects from LCM",
    "ICmFileFactory",
)


def test_pronunciation_summary_doc_icmmedia_contract():
    text = _SUMMARY.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/operations/PRONUNCIATION_OPERATIONS_SUMMARY.md is missing required "
        f"#828 ICmMedia fragments: {missing}"
    )
    for banned in _BANNED:
        assert banned not in text, (
            "docs/operations/PRONUNCIATION_OPERATIONS_SUMMARY.md still documents "
            f"pre-#828 media typing: {banned!r}"
        )