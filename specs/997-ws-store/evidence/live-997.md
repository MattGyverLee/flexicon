# Issue #997 -- live evidence

**Offline command:**

```powershell
python -m pytest -m "not requires_live_project" -q
```

**Offline result:** 3685 passed `[PASS]`

**Live command:**

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue997_ws_store_live.py tests/operations/test_issue250_defects123_ws_activation_live.py -m requires_live_project -q
```

**run_mode:** `live` (from `tests/live_status.json`)

**Machine-logged pre/post values (test_issue997_ws_store_live.py):**

```
[INFO] pre_GetAll_ids=['en', 'etu']
[INFO] pre_ExistsInStore_fr=True pre_Exists_fr=False
[INFO] post_GetAll_ids=['en', 'etu']
[INFO] post_SD_GetSyncableProperties_default_Name={'en': 'TEST_997_english_name'}
[INFO] post_SD_GetSyncableProperties_include_stored_inactive_Name={'en': 'TEST_997_english_name', 'fr': 'TEST_997_nom_francais'}
[INFO] post_GetMultiStringDict_default={'en': 'TEST_997_english_name'}
[INFO] post_GetMultiStringDict_include_stored_inactive={'en': 'TEST_997_english_name', 'fr': 'TEST_997_nom_francais'}
[INFO] post_Confidence_GSP_default_Name={'999000001': 'TEST_997_conf_en', '999000002': ''}
[INFO] post_Confidence_GSP_include_stored_inactive_Name={'999000001': 'TEST_997_conf_en', '999000002': '', '999000003': 'TEST_997_conf_fr'}
[INFO] post_Person_GSP_default_Name=TEST_997_person_en
[INFO] post_Person_GSP_include_stored_inactive_Name={'en': 'TEST_997_person_en', 'fr': 'TEST_997_person_fr'}
[INFO] post_Sense_on_MSA_GSP_default_Gloss={'en': 'TEST_997_sense_gloss_en'}
[INFO] post_Sense_on_MSA_GSP_include_stored_inactive_Gloss={'en': 'TEST_997_sense_gloss_en', 'fr': 'TEST_997_sense_gloss_fr'}
```

**Live result:** 6 passed (997 + #250 regression) `[PASS]`
