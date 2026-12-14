#
#   test_issue970_apply_syncable_live.py
#
#   Live verification for #970: pronunciation CVPattern/Tone and notebook
#   record Title keep their writing system through GetSyncableProperties /
#   ApplySyncableProperties (same class as #957).
#
#   Projects: sena3_sandbox and target_sandbox ONLY (fresh tempdir copies
#   of the .fwbackup fixtures) -- never the in-place Sena 3 or Target.
#
#   Invocation:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue970_apply_syncable_live.py \
#         -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_970_"


def _ws_handles(project):
    return {ws.Id: ws.Handle for ws in project.WritingSystems.GetAll()}


def _concrete(project, obj):
    from flexicon.code.lcm_casting import cast_to_concrete

    return cast_to_concrete(project.Object(str(obj.Guid)))


def _ts(tss):
    """(text, ws handle) read straight from an LCM ITsString."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    if tss is None:
        return (None, None)
    tss = ITsString(tss)
    if not tss.Text:
        return (tss.Text, None)
    return (tss.Text, tss.get_Properties(0).GetIntPropValues(1, 0)[0])


class Test970ApplySyncableLive:
    @pytest.mark.live_phase("PronunciationOperations", "modify")
    def test_pronunciation_cvpattern_tone_keep_writing_system(
        self, sena3_sandbox, target_sandbox,
    ):
        """Sena 3 'seh' CVPattern/Tone mapped to Target 'etu' via ws_map."""
        from SIL.LCModel.Core.Text import TsStringUtils

        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_h, tgt_h = _ws_handles(src_project), _ws_handles(tgt_project)
        ws_map = {"seh": "etu"}
        cv_text, tone_text = f"{TEST_PREFIX}CVC", f"{TEST_PREFIX}HL"

        src_entry = src_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}src")
        tgt_entry = tgt_project.LexEntry.Create(lexeme_form=f"{TEST_PREFIX}tgt")
        src_pron = src_project.Pronunciations.Create(src_entry, f"{TEST_PREFIX}ipa")
        tgt_pron = tgt_project.Pronunciations.Create(tgt_entry, f"{TEST_PREFIX}ipa")
        try:
            with src_project.Pronunciations._TransactionCM("test setup"):
                src_pron.CVPattern = TsStringUtils.MakeString(cv_text, src_h["seh"])
                src_pron.Tone = TsStringUtils.MakeString(tone_text, src_h["seh"])

            props = src_project.Pronunciations.GetSyncableProperties(src_pron)
            print(f"\n[INFO] #970 pronunciation source props: {props}")
            assert props["CVPattern"] == {"seh": cv_text}
            assert props["Tone"] == {"seh": tone_text}

            def _read_pron(project, pron):
                p = _concrete(project, pron)
                return {"CVPattern": _ts(p.CVPattern), "Tone": _ts(p.Tone)}

            pre = _read_pron(tgt_project, tgt_pron)
            print(f"[INFO] #970 pronunciation pre-state (text, ws handle): {pre}")

            tgt_project.Pronunciations.ApplySyncableProperties(
                tgt_pron,
                {"CVPattern": props["CVPattern"], "Tone": props["Tone"]},
                ws_map=ws_map,
            )

            post = _read_pron(tgt_project, tgt_pron)
            print(f"[INFO] #970 pronunciation post-state (text, ws handle): {post}")
            print(f"[INFO] Target handles: etu={tgt_h['etu']} en={tgt_h['en']}")
            assert post["CVPattern"] == (cv_text, tgt_h["etu"])
            assert post["Tone"] == (tone_text, tgt_h["etu"])

            readback = tgt_project.Pronunciations.GetSyncableProperties(
                _concrete(tgt_project, tgt_pron),
            )
            assert readback["CVPattern"] == {"etu": cv_text}
            assert readback["Tone"] == {"etu": tone_text}
        finally:
            tgt_project.LexEntry.Delete(tgt_entry)
            src_project.LexEntry.Delete(src_entry)

    @pytest.mark.live_phase("DataNotebookOperations", "modify")
    def test_notebook_title_keeps_writing_system(self, sena3_sandbox, target_sandbox):
        """Sena 3 'seh' notebook Title mapped to Target 'etu' via ws_map."""
        src_project, tgt_project = sena3_sandbox, target_sandbox
        src_h, tgt_h = _ws_handles(src_project), _ws_handles(tgt_project)
        ws_map = {"seh": "etu"}
        title = f"{TEST_PREFIX}notebook title"

        src_rec = src_project.DataNotebook.Create(f"{TEST_PREFIX}placeholder")
        tgt_rec = tgt_project.DataNotebook.Create(f"{TEST_PREFIX}placeholder")
        try:
            with src_project.DataNotebook._TransactionCM("test setup"):
                src_project.DataNotebook.SetTitle(src_rec, title, src_h["seh"])

            props = src_project.DataNotebook.GetSyncableProperties(src_rec)
            print(f"\n[INFO] #970 notebook source props Title={props['Title']}")
            assert props["Title"] == {"seh": title}

            def _read_title(project, rec):
                r = _concrete(project, rec)
                return _ts(r.Title)

            pre = _read_title(tgt_project, tgt_rec)
            print(f"[INFO] #970 notebook title pre-state (text, ws handle): {pre}")

            tgt_project.DataNotebook.ApplySyncableProperties(
                tgt_rec, {"Title": props["Title"]}, ws_map=ws_map,
            )

            post = _read_title(tgt_project, tgt_rec)
            print(f"[INFO] #970 notebook title post-state (text, ws handle): {post}")
            assert post == (title, tgt_h["etu"])

            readback = tgt_project.DataNotebook.GetSyncableProperties(
                _concrete(tgt_project, tgt_rec),
            )
            assert readback["Title"] == {"etu": title}
        finally:
            src_project.DataNotebook.Delete(src_rec)
            tgt_project.DataNotebook.Delete(tgt_rec)