#
#   test_issue1228_migration_831_audio_api_offline.py
#
#   Offline ratchet for #1228: #831 example audio (no 4.14.0 dedicated API).
#
#   Platform: Python 3.8+
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_MIGRATION_GUIDE = _REPO_ROOT / "docs" / "MIGRATION_GUIDE.md"
_EXAMPLE_OPS = _REPO_ROOT / "flexicon" / "code" / "Lexicon" / "ExampleOperations.py"

_REQUIRED_FRAGMENTS = (
    ("no dedicated API", "no dedicated example-audio Operations API in 4.14.0"),
    ("setexample route", "SetExample"),
    ("withdrawal reference", "_EXAMPLE_MEDIA_WITHDRAWN"),
)

_FORBIDDEN = (
    "Purpose-built audio methods are planned for 4.14.0",
)


def test_migration_guide_831_no_false_audio_api_promise():
    text = _MIGRATION_GUIDE.read_text(encoding="utf-8")
    for frag in _FORBIDDEN:
        assert frag not in text, (
            f"docs/MIGRATION_GUIDE.md must not contain stale promise: {frag!r} (#1228)"
        )
    section_start = text.find("## Deprecation: `Examples` media methods are withdrawn")
    assert section_start != -1, "missing #831 migration section"
    section = text[section_start : section_start + 2200]
    missing = [label for label, frag in _REQUIRED_FRAGMENTS if frag not in section]
    assert not missing, (
        "docs/MIGRATION_GUIDE.md #831 section is missing required #1228 fragments: "
        f"{missing}"
    )


def test_example_media_withdrawn_constant_no_false_audio_api_promise():
    text = _EXAMPLE_OPS.read_text(encoding="utf-8")
    assert "Dedicated audio methods are planned for 4.14.0" not in text
    assert "No dedicated audio methods" in text
    assert "ship in 4.14.0" in text