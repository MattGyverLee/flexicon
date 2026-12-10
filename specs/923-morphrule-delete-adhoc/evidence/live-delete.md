# Live verification: issue #923 MorphRuleOperations.Delete (ad hoc prohibitions)

Command (PowerShell: `$env:FLEXLIBS_REQUIRE_LIVE = "1"` first):

    FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue923_morphrule_delete_adhoc_live.py -m requires_live_project -q -s

run_mode: live (tests/live_status.json)
Project: tempdir copy of Target 2026-07-06 0218.fwbackup (target_sandbox); real Target untouched.

Pre/post state, re-queried via GetAllAdhocCoProhibitions() after Delete:

| ClassName (read back) | pre count | post count | hvo present after |
|-----------------------|-----------|------------|-------------------|
| MoAdhocProhibGr       | 1         | 0          | no                |
| MoMorphAdhocProhib    | 1         | 0          | no                |
| MoAlloAdhocProhib     | 1         | 0          | no                |

Negative control: with the old names restored in Delete, MoMorphAdhocProhib and
MoAlloAdhocProhib FAIL (nothing deleted); MoAdhocProhibGr passes.

Result: PASS (3 passed)
