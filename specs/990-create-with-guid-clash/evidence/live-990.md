# Live evidence: #990 (_CreateWithGuid / _CreateOwnedWithGuid GUID clash)

Date: 2026-12-16. Branch `fix-990`.

## Commands

```
python -m pytest -m "not requires_live_project" -q
```

Result: **3640 passed** (offline gate).

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue990_create_with_guid_live.py -m requires_live_project -q -s
```

Fixture: `target_sandbox` only. `tests/live_status.json`: `"run_mode": "live"`.

Result: **2 passed in 2.23s**.

## Values read back from the LCM

### `IFsFeatStruc` via `InflectionFeatureOperations._CreateWithGuid`

| Step | GUID / HVO read back |
|------|----------------------|
| `Object(a0985990-...0001)` before any create | Not present (lookup fails) |
| First `Create(..., guid=a0985990-0000-4000-8000-000000000001)` | `a0985990-0000-4000-8000-000000000001` |
| Second create with same requested GUID, attached on a second stem | `Object(second.Hvo).Guid` is non-zero and not the requested GUID |
| `Object(a0985990-...0001)` after second create | Resolves to first object (same HVO as `first`) |

### `ILexEntry` via `LexEntryOperations.Create` (`_CreateOwnedWithGuid`)

| Step | GUID / HVO read back |
|------|----------------------|
| First `LexEntry.Create(..., guid=a0985990-0000-4000-8000-000000000002)` | `a0985990-0000-4000-8000-000000000002`, HVO 10442 |
| Second `LexEntry.Create` with same requested GUID | Re-read `Object(second.Hvo).Guid` = `69ea1269-9d42-44d7-9d74-f038fc3cc856` |
| `Object(a0985990-...0002)` after second create | HVO 10442 (first entry, not second) |

## Verdict

[PASS] GUID clash handling verified live for `_CreateWithGuid` (`IFsFeatStruc`) and `_CreateOwnedWithGuid` (`ILexEntry` via public `Create`).