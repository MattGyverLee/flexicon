# Live evidence: #987 MoForm custom field on MoStemAllomorph

## Command

```powershell
cd C:\Users\thoua\.paseo\worktrees\2yrnx8yu\fix-987-971
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue987_customfields_moform_live.py -m requires_live_project -q -s
```

## run_mode

`tests/live_status.json`: `"run_mode": "live"`.

## Project

`target_sandbox` only. Ephemeral MoForm String field `TEST_987_AllomorphNote` added via `AddCustomField` on the sandbox copy (discarded on teardown).

## Readback

- `FindField("MoStemAllomorph", label)` → `None`; `_FindFieldForObject` → field id.
- After `SetValue` on stem allomorph: `GetValue` → `TEST_987_moform_value` (ITsString.Text).

## Result

**[PASS]** 1 passed (batched with #971: 2 passed in 2.26s).