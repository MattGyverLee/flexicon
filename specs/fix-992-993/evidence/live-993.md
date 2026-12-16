# Live evidence: #993 inflectable / type writes

Command: `pytest tests/operations/test_issue993_inflectable_feature_writes_live.py -m requires_live_project` with `FLEXLIBS_REQUIRE_LIVE=1`.

Project: target_sandbox. run_mode: live. 2 tests.

- POS `AddInflectableFeature` + `MakeFeatStruc` on stem MSA (`MsFeaturesOA` readback).
- `TypeCreate` + `TypeAddFeature` — `TypeGetFeatures` gains child HVO.

Result: **PASS** (3 passed with #992 in one run, 2.58s).