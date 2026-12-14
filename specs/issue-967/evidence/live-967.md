# Live evidence: issue #967 (adhoc prohibition Name/Description)

Command (PowerShell):

    $env:FLEXLIBS_REQUIRE_LIVE = "1"
    python -m pytest tests/operations/test_issue967_adhoc_prohibition_name_live.py tests/operations/test_issue935_create_adhoc_prohibition_live.py -m requires_live_project -q

run_mode (tests/live_status.json): live  
Result: 8 passed in 23.19s

Fixtures: `target_sandbox` (issue #967 tests only); #935 regression also used `sena3_sandbox` for morph/allo member round-trips. No `target_project` / `sena3_project`.

## Issue #967 (read back from LCM after writes)

| Kind | Class | Pre GetName | Post SetName + re-query GetName | Pre GetDescription | Post SetDescription + re-query |
|------|-------|-------------|--------------------------------|--------------------|--------------------------------|
| Morpheme | MoMorphAdhocProhib | `""` | `""` (no-op; no `Name` on type) | `""` | `""` |
| Allomorph | MoAlloAdhocProhib | `""` | `""` | `""` | `""` |
| Grammatical | MoAdhocProhibGr | `TEST_967_gr` (create) | `TEST_967_renamed` via `SetName` + `Object(hvo)` | `TEST_967_desc` | `TEST_967_redesc` via `SetDescription` + `Object(hvo)` |

Grammatical LCM direct read (`cast_to_concrete(Object(hvo)).Name/Description.get_String(ws).Text`) matched `GetName`/`GetDescription` after rename.

PASS