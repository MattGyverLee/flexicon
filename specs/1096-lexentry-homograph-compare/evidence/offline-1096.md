# Issue #1096 -- offline evidence

**Command:**

```bash
python3 -m unittest tests.test_issue1096_lexentry_homograph_compare_offline -v
```

FieldWorks present: additionally run `flexicon/sync/tests/test_merge_ops_lexentry_homograph_compare_1096.py` and `test_diff_lexentry_homograph_not_modified_1096.py`.

**run_mode:** n/a (no LCM session on cloud agent)

**Pre-state:** CompareTo reported MODIFIED when only `HomographNumber` differed on LexEntry ops while merge could not apply the field.

**Post-state:** `compareto_has_merge_actionable_differences` ignores `MERGE_NOT_COPIED` for non-Variant ops; behavioural tests assert diff/merge gates skip homograph-only pairs.

**Result:** PASS (cloud agent, 2026-12-18)

**Live LCM:** FAIL: unverified (no FieldWorks / `clr` on cloud VM)