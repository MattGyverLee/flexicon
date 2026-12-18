# #1082 offline verification

**Command:**

```bash
python3 -m unittest tests.test_issue1082_compareto_guid_only_offline -v
```

**Result:** PASS (3/3 AST ratchet)

**run_mode:** n/a (no flex_plugin session; cloud agent has no `clr`)

**Behavioural sync tests** (`flexicon/sync/tests/test_*_1082.py`): not collected — `import clr` missing on cloud VM (FAIL: unverified, same as prior cron runs).