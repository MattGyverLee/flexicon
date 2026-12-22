#
#   test_issue1313_function_reference_allomorph_audio_abstract_phone_offline.py
#
#   Offline ratchet for #1313: FUNCTION_REFERENCE documents
#   AllomorphOperations form-audio, IsAbstract, and PhoneEnvRC helpers.
#
#   Platform: Python 3
#
#   Copyright 2026
#

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_FUNCTION_REFERENCE = _REPO_ROOT / "docs" / "FUNCTION_REFERENCE.md"

_SECTION_START = "## Phase 11: Allomorphs, Media, Persons & Agents"
_SECTION_END = "### MediaOperations"

_REQUIRED = (
    "Form audio",
    "GetFormAudio",
    "SetFormAudio",
    "project.GetAudioPath",
    "project.SetAudioPath",
    "project.IsAudioWritingSystem",
    "GetIsAbstract",
    "SetIsAbstract",
    "IMoForm.IsAbstract",
    "Phonological environments",
    "PhoneEnvRC",
    "IPhEnvironment",
    "GetPhoneEnv",
    "AddPhoneEnv",
    "RemovePhoneEnv",
)


def _allomorph_section(text: str) -> str:
    start = text.index(_SECTION_START)
    end = text.index(_SECTION_END, start)
    block = text[start:end]
    allo_start = block.index("### AllomorphOperations")
    return block[allo_start:]


def test_function_reference_allomorph_audio_abstract_phone_1313_contract():
    text = _FUNCTION_REFERENCE.read_text(encoding="utf-8")
    section = _allomorph_section(text)
    missing = [frag for frag in _REQUIRED if frag not in section]
    assert not missing, (
        "FUNCTION_REFERENCE AllomorphOperations section missing "
        f"#1313 fragments: {missing}"
    )