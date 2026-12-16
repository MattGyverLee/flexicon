# Live evidence: #990 (_CreateWithGuid / _CreateOwnedWithGuid GUID clash)

Date: 2026-12-16. Branch `fix/990-owned-guid-clash`.

## Command

```
export FLEXLIBS_REQUIRE_LIVE=1
python -m pytest tests/operations/test_issue990_create_with_guid_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` only. `tests/live_status.json`: `"run_mode": "live"` (required for PASS).

## Values read back from the LCM

### `_CreateWithGuid` (IFsFeatStrucFactory)

| Step | Result |
|------|--------|
| `_CreateWithGuid(..., guid=a0985990-...0001)` first call | Object has requested GUID |
| Second call with same GUID | New object GUID differs; `Object(requested)` still resolves to first object |

### `_CreateOwnedWithGuid` (LexEntry.Create / ILexEntryFactory)

| Step | Result |
|------|--------|
| `LexEntry.Create(..., guid=a0985990-...0002)` first call | Entry has requested GUID |
| Second `Create` with same GUID | Second entry GUID differs; `Object(requested)` still resolves to first entry |

## Result

**[FAIL]: unverified** -- FieldWorks / LCM not available on this cloud agent; live pytest not executed here. Re-run the command above on a machine with Target sandbox fixtures and set `run_mode` to `live` before merge.