#
#   test_issue997_ws_store_live.py
#
#   Live verification for issue #997 on target_sandbox: stored-but-inactive
#   writing systems are visible to ExistsInStore / GetAllInStore and sync
#   export when include_stored_inactive=True.
#
#   Invocation:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/operations/test_issue997_ws_store_live.py \
#         tests/operations/test_issue250_defects123_ws_activation_live.py \
#         -m requires_live_project -q
#
#   Platform: Python.NET / FieldWorks 9+
#   Copyright 2026
#

import pytest

from flexicon import cast_to_concrete

pytestmark = pytest.mark.requires_live_project

TEST_PREFIX = "TEST_997_"
FR_TAG = "fr"
FR_NAME_TEXT = f"{TEST_PREFIX}nom_francais"
EN_NAME_TEXT = f"{TEST_PREFIX}english_name"
CONF_FR_TEXT = f"{TEST_PREFIX}conf_fr"
CONF_EN_TEXT = f"{TEST_PREFIX}conf_en"
PERSON_FR_TEXT = f"{TEST_PREFIX}person_fr"
PERSON_EN_TEXT = f"{TEST_PREFIX}person_en"
SENSE_GLOSS_FR_TEXT = f"{TEST_PREFIX}sense_gloss_fr"
SENSE_GLOSS_EN_TEXT = f"{TEST_PREFIX}sense_gloss_en"


def _log(msg):
    print(f"[INFO] {msg}")


def _make_store_present_inactive_fr(project):
    """Return fr handle after ensuring fr is in the store but not active."""
    ws_ops = project.WritingSystems
    if not ws_ops.ExistsInStore(FR_TAG):
        ws = ws_ops.Create(FR_TAG, "French", is_vernacular=False)
    else:
        ws = ws_ops._GetWSByTag(FR_TAG)
    lp = project.lp
    current = lp.CurrentAnalysisWritingSystems
    if current.Contains(ws):
        current.Remove(ws)
    assert ws_ops.ExistsInStore(FR_TAG) is True, (
        "Precondition: fr must exist in the LDML store."
    )
    assert ws_ops.Exists(FR_TAG) is False, (
        "Precondition: fr must be inactive (not in active union)."
    )
    return ws.Handle


class TestIssue997WsStoreLive:
    @pytest.mark.live_phase("WritingSystemOperations", "read")
    def test_store_inactive_fr_sync_export(self, target_sandbox):
        from SIL.LCModel.Core.Text import TsStringUtils

        project = target_sandbox
        pre_active = {ws.Id for ws in project.WritingSystems.GetAll()}
        _log(f"pre_GetAll_ids={sorted(pre_active)}")
        assert pre_active == {"en", "etu"}, (
            f"Precondition: Target sandbox active union must be {{en, etu}}, got {pre_active}"
        )

        fr_handle = _make_store_present_inactive_fr(project)
        _log(
            f"pre_ExistsInStore_{FR_TAG}={project.WritingSystems.ExistsInStore(FR_TAG)} "
            f"pre_Exists_{FR_TAG}={project.WritingSystems.Exists(FR_TAG)}"
        )

        en_ws = next(ws for ws in project.WritingSystems.GetAll() if ws.Id == "en")
        sd = project.SemanticDomains.Create(
            f"{TEST_PREFIX}Domain",
            "997.1",
        )
        sd.Name.set_String(
            en_ws.Handle,
            TsStringUtils.MakeString(EN_NAME_TEXT, en_ws.Handle),
        )
        sd.Name.set_String(
            fr_handle,
            TsStringUtils.MakeString(FR_NAME_TEXT, fr_handle),
        )

        reread = cast_to_concrete(project.project.ServiceLocator.GetObject(sd.Hvo))
        post_active = {ws.Id for ws in project.WritingSystems.GetAll()}
        _log(f"post_GetAll_ids={sorted(post_active)}")
        assert project.WritingSystems.ExistsInStore(FR_TAG) is True
        assert FR_TAG not in post_active

        default_props = project.SemanticDomains.GetSyncableProperties(reread)
        _log(f"post_SD_GetSyncableProperties_default_Name={default_props.get('Name')}")
        assert FR_TAG not in default_props.get("Name", {})
        assert default_props["Name"].get("en") == EN_NAME_TEXT

        full_props = project.SemanticDomains.GetSyncableProperties(
            reread, include_stored_inactive=True
        )
        _log(
            f"post_SD_GetSyncableProperties_include_stored_inactive_Name="
            f"{full_props.get('Name')}"
        )
        assert full_props["Name"].get(FR_TAG) == FR_NAME_TEXT
        assert full_props["Name"].get("en") == EN_NAME_TEXT

        multi_default = project.GetMultiStringDict(reread.Name)
        multi_full = project.GetMultiStringDict(
            reread.Name, include_stored_inactive=True
        )
        _log(f"post_GetMultiStringDict_default={multi_default}")
        _log(f"post_GetMultiStringDict_include_stored_inactive={multi_full}")
        assert FR_TAG not in multi_default
        assert multi_full.get(FR_TAG) == FR_NAME_TEXT

        conf = project.Confidence.Create(f"{TEST_PREFIX}Confidence", en_ws.Handle)
        conf.Name.set_String(
            en_ws.Handle,
            TsStringUtils.MakeString(CONF_EN_TEXT, en_ws.Handle),
        )
        conf.Name.set_String(
            fr_handle,
            TsStringUtils.MakeString(CONF_FR_TEXT, fr_handle),
        )
        conf_reread = cast_to_concrete(
            project.project.ServiceLocator.GetObject(conf.Hvo)
        )
        conf_default = project.Confidence.GetSyncableProperties(conf_reread)
        conf_full = project.Confidence.GetSyncableProperties(
            conf_reread, include_stored_inactive=True
        )
        _log(f"post_Confidence_GSP_default_Name={conf_default.get('Name')}")
        _log(f"post_Confidence_GSP_include_stored_inactive_Name={conf_full.get('Name')}")
        assert str(fr_handle) not in (conf_default.get("Name") or {})
        assert conf_full["Name"][str(fr_handle)] == CONF_FR_TEXT

        person = project.Person.Create(PERSON_EN_TEXT, en_ws.Handle)
        person.Name.set_String(
            en_ws.Handle,
            TsStringUtils.MakeString(PERSON_EN_TEXT, en_ws.Handle),
        )
        person.Name.set_String(
            fr_handle,
            TsStringUtils.MakeString(PERSON_FR_TEXT, fr_handle),
        )
        person_reread = cast_to_concrete(
            project.project.ServiceLocator.GetObject(person.Hvo)
        )
        person_default = project.Person.GetSyncableProperties(person_reread)
        person_full = project.Person.GetSyncableProperties(
            person_reread, include_stored_inactive=True
        )
        _log(f"post_Person_GSP_default_Name={person_default.get('Name')}")
        _log(
            f"post_Person_GSP_include_stored_inactive_Name="
            f"{person_full.get('Name')}"
        )
        assert isinstance(person_default["Name"], str)
        assert person_default["Name"] == PERSON_EN_TEXT
        assert person_full["Name"].get(FR_TAG) == PERSON_FR_TEXT
        assert person_full["Name"].get("en") == PERSON_EN_TEXT

        entry = project.LexEntry.Create(
            f"{TEST_PREFIX}lemma", morph_type_name="Stem", create_blank_sense=True
        )
        sense = cast_to_concrete(entry.SensesOS[0])
        pos = list(project.POS.GetAll())[0]
        msa = project.MSA.CreateStem(sense, pos)
        assert msa is not None and sense.MorphoSyntaxAnalysisRA is not None, (
            "Precondition: stem MSA must be attached to the sense."
        )
        sense.Gloss.set_String(
            en_ws.Handle,
            TsStringUtils.MakeString(SENSE_GLOSS_EN_TEXT, en_ws.Handle),
        )
        sense.Gloss.set_String(
            fr_handle,
            TsStringUtils.MakeString(SENSE_GLOSS_FR_TEXT, fr_handle),
        )
        sense_reread = cast_to_concrete(
            project.project.ServiceLocator.GetObject(sense.Hvo)
        )
        sense_default = project.Senses.GetSyncableProperties(sense_reread)
        sense_full = project.Senses.GetSyncableProperties(
            sense_reread, include_stored_inactive=True
        )
        _log(f"post_Sense_on_MSA_GSP_default_Gloss={sense_default.get('Gloss')}")
        _log(
            f"post_Sense_on_MSA_GSP_include_stored_inactive_Gloss="
            f"{sense_full.get('Gloss')}"
        )
        assert FR_TAG not in sense_default.get("Gloss", {})
        assert sense_default["Gloss"].get("en") == SENSE_GLOSS_EN_TEXT
        assert sense_full["Gloss"].get(FR_TAG) == SENSE_GLOSS_FR_TEXT
        assert sense_full["Gloss"].get("en") == SENSE_GLOSS_EN_TEXT
