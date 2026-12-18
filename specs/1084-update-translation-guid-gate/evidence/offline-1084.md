# Offline verification -- issue #1084

**Command:**

```
python3 -m unittest tests.test_issue1084_update_translation_guid_gate_offline -v
```

**run_mode:** mock (cloud agent; no `FLEXLIBS_REQUIRE_LIVE`, no `clr`)

**Result:** PASS 3/3 AST ratchet. Behavioural suite
`flexicon/sync/tests/test_merge_ops_update_translation_guid_gate.py`: **FAIL: unverified**
on cloud VM (flexicon import requires FieldWorks mocks).