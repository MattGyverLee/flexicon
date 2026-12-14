# Live evidence: issue #949 diff and field-match writing systems

## Command

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue949_diff_field_ws_live.py -m requires_live_project -q
```

## run_mode

`tests/live_status.json` → `"run_mode": "live"` (timestamp 2026-12-14T21:13:09Z)

## Projects

- `sena3_sandbox` (tempdir copy of Sena 3 `.fwbackup`)
- `target_sandbox` (tempdir copy of Target `.fwbackup`)

## Pre/post state

Fixture `mirrored_gloss_pair` creates paired senses on both sandboxes with the same English (`en`) gloss text while default analysis writing systems differ (Sena 3 `pt`, Target `en`). Diff test uses `_GlossOnlyOps` (no `CompareTo`) to force the multistring fallback path.

- **Diff:** `_compare_objects` → `is_modified=False`, `details={}` when per-WS gloss dicts match on shared `en`.
- **Field match:** `FieldMatchStrategy(key_fields=["gloss"], writing_system="en")` returns the target sense GUID among a decoy.

## Result

```
2 passed in 21.41s
```

**PASS**