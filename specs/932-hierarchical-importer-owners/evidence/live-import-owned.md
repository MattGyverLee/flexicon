# Live LCM evidence -- #926 / #932 (HierarchicalImporter creates owned objects under their owner)

**Date:** 2026-12-14. **Base:** origin/main `d50b8dba` (after #944, #945) plus the uncommitted fix-932 work.
**Projects:** `sena3_sandbox` (source, read only) and `target_sandbox` (target). Both are fresh tempdir
restores of `tests/fixtures/Sena 3 2026-06-09 1645.fwbackup` and `tests/fixtures/Target 2026-07-06 0218.fwbackup`,
deleted after the test. No real project was opened for writing.

## Command

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/test_hierarchical_importer_live.py -m requires_live_project -q -s
```

`tests/live_status.json`: `"run_mode": "live"`; `HierarchicalImporter.add` status `pass`, last_verified 2026-12-14.

## Result

`1 passed`. PASS.

Source entry: `gw` (`03830f0e-f6ea-4022-9293-9b1700f8b954`), the first Sena 3 entry with an example
sentence whose owned tree has every value `Create()` requires.

| Read back from the LCM | Pre-state (target) | Post-state (target) | Source |
|------------------------|--------------------|---------------------|--------|
| Lexical entries | 0 | 1 (`93e4b83a-6e41-4a12-9da0-4f81314b4b5a`, lexeme form `gw`) | -- |
| Senses / subsenses on that entry | -- | 1 / 0 | 1 / 0 |
| Examples | -- | 1 | 1 |
| Alternate forms (no duplicate lexeme form) | -- | 0 | 0 |
| Pronunciations | -- | 0 | 0 |
| Sense `92b62276-...` `.Owner` | -- | `93e4b83a-...` (the new entry) | -- |
| Example `1850f8a3-...` `.Owner` | -- | `92b62276-...` (the new sense) | -- |
| Sense gloss alternatives | -- | `{en: play}` | `{en: play, pt: jogar}` |
| Example text alternatives | -- | `{etu: kugwa bola; kugwa makarta}` | not read back per WS (Sena 3 default vernacular is `seh`) |

The run recorded 4 changes (LexEntry, MoForm lexeme form mapped onto the new entry's own
`LexemeFormOA`, LexSense, LexExampleSentence) and 0 errors. The `pt` gloss is dropped because
Target has no `pt` writing system (logged at WARNING, #891 policy).

## Runs that failed before this pass (kept for the record)

1. **As first written:** only the entry was created, 0 errors. Root cause: `FLExProject.Object()`
   returns a bare `ICmObject`, so `DependencyResolver` found no `SensesOS` etc. on the root and the
   owned tree was never discovered. Fixed in the code (`cast_to_concrete` on GUID lookups, the
   `Owner` fallback and `DependencyResolver._get_from_source`); offline regression
   `TestObjectLookupIsCast` fails without the fix.
2. **Picker chose a degenerate entry** (`bubu bubu`): its example has no text in any writing system
   and no translation. The importer refused it per object with "source object has no example text
   in the default writing system" -- intended behaviour, since `ExampleOperations.Create` requires
   text. The test's picker now requires a copyable tree.
3. **Gloss assertion compared default writing systems** (Sena 3 `pt` "jogar" vs Target `en` "play").
   The data was right; the assertion now compares alternative by alternative.

## Open finding (not fixed)

The example text landed under Target's `etu`, while Sena 3's default vernacular is `seh` (the source example's per-WS alternatives were not read back): `Create()` writes
the source's default-writing-system text into the target's default writing system, and
`copy_properties` cannot move it because Target has no `seh`. Same applies to lexeme forms and glosses
whenever the target lacks the source's writing system.
