# Live evidence: #989 (Duplicate copies untyped translations)

Date: 2026-12-16. Branch `fix-988-990-989`.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue989_duplicate_untyped_translation_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` only. `tests/live_status.json`: `"run_mode": "live"`.

Result: **1 passed in 1.94s**.

## Values read back from the LCM (duplicate re-fetched by HVO)

| Step | Result |
|------|--------|
| Source example with untyped translation | One translation, `TypeRA` None, text `TEST_989_gloss` |
| After `Duplicate(..., deep=True)` | One translation on duplicate, `TypeRA` None, same gloss text |