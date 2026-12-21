# Issue #1086 -- offline evidence

**Command:** `python3 -m unittest tests.test_issue1086_variant_homograph_merge_offline -v`

**run_mode:** n/a (AST / source ratchet; no LCM session)

**Pre-state:** `NOT_COPIED` blocked every `HomographNumber` in `_apply_syncable`.

**Post-state (source):** `_merge_skips_not_copied_key` exempts `VariantOperations`; merge test asserts apply receives homograph.

**Result:** PASS (cloud agent, 2026-12-18)

**Live LCM:** FAIL: unverified (no FieldWorks / `clr` on cloud VM)