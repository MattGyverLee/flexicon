# Live evidence: #988 (translation factory Create(owner, type))

Date: 2026-12-16. Branch `fix-988-990-989`.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue988_translation_create_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` only. `tests/live_status.json`: `"run_mode": "live"`.

Result: **1 passed in 1.96s**.

## Values read back from the LCM (example re-fetched by HVO)

| Step | Result |
|------|--------|
| After `SetTranslation(example, "TEST_988_gloss")` | One translation on example; `TypeRA` None; text `TEST_988_gloss`; `Owner` is the example |