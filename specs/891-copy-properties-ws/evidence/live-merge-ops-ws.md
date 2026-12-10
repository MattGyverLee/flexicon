# Live verification evidence -- issue #891

`MergeOperations.copy_properties` wrote every writing-system alternative of
a multistring into the target's default writing system. The fix resolves
each source writing-system Id to the target project's own handle with
`BaseOperations._resolve_ws_handle` and passes it to the getter and setter.
An alternative whose writing system the target lacks is dropped with a
WARNING.

## Projects

`sena3_sandbox` and `target_sandbox` only: fresh tempdir copies of
`tests/fixtures/Sena 3 2018-09-11 1145.fwbackup` and
`tests/fixtures/Target 2026-07-06 0218.fwbackup`. The real Sena 3 and Target
projects were not written. No writing system was activated or created.

Inventory (read back live):

| Project | Writing systems (handle) | Default analysis WS |
|---------|--------------------------|---------------------|
| Sena 3  | en 999000001, pt 999000004, seh 999000005, seh-fonipa-x-etic 999000006 | pt |
| Target  | en 999000001, etu 999000002 | en |

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue891_merge_ops_ws_live.py -m requires_live_project -q -s
```

(Bash-tool equivalent used: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest
tests/operations/test_issue891_merge_ops_ws_live.py -m requires_live_project
-q -s -p no:cacheprovider`.)

## `run_mode`

`tests/live_status.json` -> `"run_mode": "live"` after the final (fixed)
run, with `MergeOperations.modify` status `pass` for both tests.

## Test 1 -- two alternatives, within Sena 3 (default analysis `pt`)

Source sense Gloss (from `GetSyncableProperties`):
`{'en': 'TEST_891_house', 'pt': 'TEST_891_casa'}`.
Target: a new blank sense in the same sandbox. Values read back from the
LCM with `Senses.GetGloss(sense, handle)` for every active writing system.

| | en | pt | seh | seh-fonipa-x-etic |
|-|----|----|-----|-------------------|
| Pre-state | None | None | None | None |
| Post-state, original code | **None** | TEST_891_casa | None | None |
| Post-state, fixed code | TEST_891_house | TEST_891_casa | None | None |

On the original code both alternatives went to the default (`pt`); the
`en` alternative was written there and then overwritten, so it was lost.

## Test 2 -- Sena 3 -> Target (cross-project, missing writing systems)

Source sense Gloss:
`{'en': 'TEST_891_house', 'pt': 'TEST_891_casa', 'seh': 'TEST_891_nyumba'}`.
Target lacks `pt` and `seh`; its default analysis WS is `en`.

| | en | etu |
|-|----|-----|
| Pre-state | None | None |
| Post-state, original code | **TEST_891_nyumba** | None |
| Post-state, fixed code | TEST_891_house | None |

On the original code Target's English gloss ended up holding the Sena
text. Fixed code logged (WARNING, `flexicon.sync.merge_ops`):

```
copy_properties: dropping Gloss alt for writing system 'pt' on ILexSense Hvo=10444 -- target project has no such writing system. Call WritingSystemOperations.Ensure('pt', ...) on the target first if this text should be kept.
copy_properties: dropping Gloss alt for writing system 'seh' on ILexSense Hvo=10444 -- target project has no such writing system. Call WritingSystemOperations.Ensure('seh', ...) on the target first if this text should be kept.
```

## Result

- Original code (`git show HEAD:flexicon/sync/merge_ops.py`, swapped in
  temporarily): `2 failed in 17.01s`
  - test 1: `AssertionError: assert None == 'TEST_891_house'`
  - test 2: `AssertionError: assert 'TEST_891_nyumba' == 'TEST_891_house'`
- Fixed code: **`2 passed in 16.11s`** -- PASS

## Not covered live

- Two writing systems shared by different projects: Target shares only
  `en` with Sena 3, and activating another would mean `Ensure()`, which can
  write the machine-wide writing-system store. Two-alternative routing is
  proved within Sena 3, and the cross-project handle mapping with `en`.
- The ambiguous-Id raise: FieldWorks normalizes BCP-47 case on creation,
  so two distinct active Ids that normalize together cannot be built live
  (same limit as #267). Covered offline in
  `flexicon/sync/tests/test_merge_ops_writing_systems.py`.
