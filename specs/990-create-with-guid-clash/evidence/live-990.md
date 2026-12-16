# Live evidence: #990 (_CreateWithGuid GUID clash)

Date: 2026-12-16. Branch `fix-988-990-989`.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue990_create_with_guid_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` only. `tests/live_status.json`: `"run_mode": "live"`.

Result: **1 passed in 1.89s**.

## Values read back from the LCM

| Step | Result |
|------|--------|
| `_CreateWithGuid(..., guid=a0985990-...0001)` first call | Object has requested GUID |
| Second call with same GUID | New object GUID differs; `Object(requested)` still resolves to first object |