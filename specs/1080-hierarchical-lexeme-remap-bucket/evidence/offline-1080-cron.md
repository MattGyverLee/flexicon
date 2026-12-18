# Issue #1080 -- offline evidence (cron)

**Command:**

```
python -m pytest flexicon/sync/tests/test_hierarchical_lexeme_remap_bucket_1080.py tests/test_issue1080_hierarchical_lexeme_remap_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (cloud agent; `tests/live_status.json` not consulted)

**Pre-state:** `MergeOperations._last_update_translation_guid_replacements` held prior remaps; lexeme-form `copy_properties` no-op left bucket unchanged.

**Post-state (behaviour):** `begin_per_object_translation_guid_capture` clears bucket; no-op copy leaves `GetLastUpdateTranslationGuidReplacements()` empty.

**Result:** **PASS** AST ratchet 2/2 (`python3 -c` driver; no `clr` on cloud agent).

**Live:** **FAIL: unverified** (no FieldWorks / `FLEXLIBS_REQUIRE_LIVE=1` not run).