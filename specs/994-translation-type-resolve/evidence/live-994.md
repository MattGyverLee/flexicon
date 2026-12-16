# Issue #994 live verification

## Status: FAIL (unverified)

**Blocker:** `target_sandbox` fixture requires `tests/fixtures/Target*.fwbackup`; this worktree has none (only `resources/__flexlibs_testing.fwbackup`). With `FLEXLIBS_REQUIRE_LIVE=1`, the live test errors at fixture setup rather than exercising the LCM.

## Offline (PASS)

```text
python -m pytest tests/operations/test_issue985_986_translations_offline.py -m "not requires_live_project" -q
16 passed in 0.73s
```

## Live (not run -- blocked)

```text
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue985_986_translations_live.py -m requires_live_project -q -s
```

Expected once `tests/fixtures/Target*.fwbackup` is present: unknown `TypeRA` keeps text with `TypeRA` cleared; `strict_translation_types=True` restores the #991 raise.

## Behaviour under test

- Default: resolve translation type by `TypeRA` GUID, then `TypeName` / `TypeAbbrev`, else warn and apply untyped.
- `strict_translation_types=True`: absent type raises `FP_ParameterError` (whole apply rejected before write).