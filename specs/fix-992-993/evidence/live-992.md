# Live evidence: #992 DeleteValue

Command: `pytest tests/operations/test_issue992_infl_deletevalue_hvo_live.py -m requires_live_project` with `FLEXLIBS_REQUIRE_LIVE=1`.

Project: target_sandbox. run_mode: live.

Result: **PASS** — unreferenced value removed, keep value remains (LCM HVO set).