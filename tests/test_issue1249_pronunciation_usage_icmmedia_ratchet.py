#
#   test_issue1249_pronunciation_usage_icmmedia_ratchet.py
#
#   Pins post-#828 ICmMedia typing for pronunciation media helpers in
#   docs/operations/PRONUNCIATION_OPERATIONS_USAGE.md (issue #1249).
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_USAGE = _REPO_ROOT / "docs" / "operations" / "PRONUNCIATION_OPERATIONS_USAGE.md"

_REQUIRED_FRAGMENTS = (
    ("issue #828 reference", "issue #828"),
    ("GetMediaFiles returns ICmMedia", "List of `ICmMedia`"),
    ("AddMediaFile returns ICmMedia", "**Returns:** `ICmMedia`"),
    ("method summary GetMediaFiles", "| `GetMediaFiles(pron)` | Get media file list | List of ICmMedia |"),
    ("method summary AddMediaFile", "| `AddMediaFile(pron, path)` | Add audio/video file | ICmMedia |"),
    ("MediaFileRA path example", "MediaFileRA.InternalPath"),
)

_BANNED_IN_SUMMARY = (
    "| `GetMediaFiles(pron)` | Get media file list | List of ICmFile |",
    "| `AddMediaFile(pron, path)` | Add audio/video file | ICmFile |",
)


def test_pronunciation_usage_doc_icmmedia_contract():
    text = _USAGE.read_text(encoding="utf-8")
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in text]
    assert not missing, (
        "docs/operations/PRONUNCIATION_OPERATIONS_USAGE.md is missing required "
        f"#828 ICmMedia fragments: {missing}"
    )
    for banned in _BANNED_IN_SUMMARY:
        assert banned not in text, (
            "docs/operations/PRONUNCIATION_OPERATIONS_USAGE.md still documents "
            f"pre-#828 media typing: {banned!r}"
        )