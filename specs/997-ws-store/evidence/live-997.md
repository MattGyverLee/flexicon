# Issue #997 -- live evidence

**Command:**

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue997_ws_store_live.py -m requires_live_project -q
```

**run_mode:** `live` (from `tests/live_status.json`, `2026-12-17T06:24:42Z`)

**Pre-state (after `_make_store_present_inactive_fr`, re-read from LCM):**

- `project.WritingSystems.ExistsInStore("fr")` -> `True`
- `project.WritingSystems.Exists("fr")` -> `False`
- `"fr"` not in `{ws.Id for ws in project.WritingSystems.GetAll()}` -> `{"en", "etu"}` on Target sandbox

**Writes:**

- Semantic domain `TEST_997_Domain` / `997.1` with `Name` in `en`: `TEST_997_english_name`
- Same `Name` in inactive `fr` handle: `TEST_997_nom_francais`

**Post-state (re-query via `cast_to_concrete(GetObject(sd.Hvo))`):**

- `ExistsInStore("fr")` -> `True`
- `GetSyncableProperties(reread)["Name"]` -> `{"en": "TEST_997_english_name"}` (no `fr` key)
- `GetSyncableProperties(reread, include_stored_inactive=True)["Name"]` -> includes `{"fr": "TEST_997_nom_francais", "en": "TEST_997_english_name"}`

**[PASS]** Live verification completed on `target_sandbox`.