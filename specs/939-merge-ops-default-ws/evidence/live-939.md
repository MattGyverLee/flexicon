# Live LCM evidence -- #939 / #928 (MergeOperations default-writing-system paths)

**Date:** 2026-12-14. **Base:** origin/main `69cb1807` (after #950) plus the fix-939 work.
**Projects:** `sena3_sandbox` (source) and `target_sandbox` (target). Both are fresh tempdir
restores of `tests/fixtures/Sena 3 2026-06-09 1645.fwbackup` and
`tests/fixtures/Target 2026-07-06 0218.fwbackup`, deleted after the run. No real project was
opened for writing.

Writing systems: Sena 3 `en, pt, seh, seh-fonipa-x-etic` (default analysis `pt`, default
vernacular `seh`); Target `en, etu` (default analysis `en`, default vernacular `etu`).

## Command

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/test_hierarchical_importer_live.py tests/operations/test_issue891_merge_ops_ws_live.py tests/operations/test_issue939_merge_ops_default_ws_live.py -m requires_live_project -q -s -p no:randomly
```

`tests/live_status.json`: `"run_mode": "live"`.

## Result

`8 passed in 15.08s`. PASS.

All values below were re-read from the LCM after the write: per writing-system handle through the
Operations getters, or as raw `ITsString` text where the `***` placeholder had to be seen.

### #939 tests (`tests/operations/test_issue939_merge_ops_default_ws_live.py`)

| Test | Pre-state (target) | Post-state (target, re-read) | Source |
|------|--------------------|------------------------------|--------|
| 1. `update_object(fields=["gloss"])` | gloss `{en: None, etu: None}` | `{en: TEST_939_house, etu: None}`; `casa` nowhere | `{en: TEST_939_house, pt: TEST_939_casa}` (default analysis `pt`) |
| 2. `create_object` LexEntry, source has `seh` + `en` | -- | lexeme form `{en: TEST_939_house, etu: None}`; `nyumba` nowhere | `{en: TEST_939_house, seh: TEST_939_nyumba}` |
| 3. `create_object`, `seh`-only, not needed | 0 entries | returned `None`; 0 entries (no raise) | `{seh: TEST_939_only_seh}` |
| 4. `create_object`, `seh`-only, `needed_by_others=True` | -- | raw lexeme form `{en: None, etu: '***'}`; Sena text nowhere | `{seh: TEST_939_needed_seh}` |
| 5. `create_object` Etymology | -- | form `{en: TEST_939_telephone, etu: None}`, gloss `{en: TEST_939_far voice, etu: None}` | form/gloss in `en` and `pt` |

Before the fix, test 1 wrote the Portuguese gloss into Target's English slot, test 2 put
`nyumba` (`seh`) under Target's `etu`, and test 3 created an entry with `seh` text in `etu`.

### Regression: #950 HierarchicalImporter (`tests/test_hierarchical_importer_live.py`)

The source entry is `gw` (`03830f0e-...`): lexeme form `{seh: gw}`, one sense with gloss
`{en: play, pt: jogar}`, and one example whose text is `seh` only.

| Read back from the LCM | Target post-state |
|------------------------|-------------------|
| New entries | 1 (`bb9ef7ff-...`), 0 errors, 1 skipped |
| Lexeme form | `{etu: '***'}` (kept because its sense has an `en` gloss; was `{etu: gw}` before this fix) |
| Sense | 1, owner = the new entry; gloss `{en: play}` (`pt` dropped with a WARNING, since Target has no `pt`) |
| Example | 0: its text is `seh` only and nothing relies on it, so it is skipped (was created with the `seh` text under `etu`) |

This resolves the "Open finding" in `specs/932-hierarchical-importer-owners/evidence/live-import-owned.md`.

### Regression: #891 (`tests/operations/test_issue891_merge_ops_ws_live.py`)

Both tests pass unchanged (each alternative lands in its own writing system; `pt`/`seh` are dropped
with a WARNING when Target lacks them).

## Seen during the run, not part of this change

The #950 import logs `Transaction 'Set allomorph morph type': exception TypeError ... rollback not
performed` and `Could not copy MorphTypeRA via GetSyncableProperties: 'str' value cannot be
converted to SIL.LCModel.IMoMorphType`. That is `copy_properties` handing a morph-type name to
`SetMorphType` on the lexeme form. The path is untouched here, the value is not written, and the
test still passes. It should be filed separately.
