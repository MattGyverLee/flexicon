#
#   test_issue1261_media_icmmedia_path_live.py
#
#   Live verification for issue #1261: Media.GetInternalPath accepts ICmMedia
#   returned from Pronunciations.AddMediaFile (#828).
#
#   Copyright 2026
#

import struct
import wave

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_1261_"


def _write_wav(path):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(struct.pack("<8h", *range(8)))
    return str(path)


def test_get_internal_path_accepts_owned_icmmedia(target_sandbox, tmp_path):
    entry = target_sandbox.LexEntry.Create(f"{TEST_PREFIX}entry")
    try:
        pron = target_sandbox.Pronunciations.Create(entry, f"{TEST_PREFIX}p")
        wav = _write_wav(tmp_path / f"{TEST_PREFIX}.wav")
        owned = target_sandbox.Pronunciations.AddMediaFile(pron, wav)
        assert owned.ClassName == "CmMedia"
        catalog = owned.MediaFileRA
        path_catalog = target_sandbox.Media.GetInternalPath(catalog)
        path_owned = target_sandbox.Media.GetInternalPath(owned)
        assert path_owned == path_catalog
        assert path_owned
        print(
            f"[EVIDENCE-1261] internal_path={path_owned!r} "
            f"owned_hvo={owned.Hvo} catalog_hvo={catalog.Hvo}"
        )
        target_sandbox.Pronunciations.Delete(pron)
    finally:
        target_sandbox.LexEntry.Delete(entry)