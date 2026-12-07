# Live check: VariantOperations reference-sequence apply bracket

- **Change:** `VariantOperations.__ApplyEntryRefReferenceSequence` now wraps
  its `Clear`/`Add` writes in `_TransactionCM`. It joins the caller's
  `ApplySyncableProperties` bracket when nested.
- **Command:** `$env:FLEXLIBS_REQUIRE_LIVE = "1"`;
  `python -m pytest tests/operations/test_variant_ref_rs_apply_bracket_live.py -m requires_live_project -v`
- **Project:** `target_sandbox` (tempdir copy of the Target .fwbackup).
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **Pre-state (read from LCM):** new variant ref `VariantEntryTypesRS` = `[first type]`.
- **Applied:** `{"variant_entry_types_rs": [second, first]}`.
- **Post-state (re-queried via `Object(hvo)` + `cast_to_concrete`):**
  `VariantEntryTypesRS` = `[second type, first type]`.
- **Result:** `1 passed` (2026-12-07 15:49).

The existing #884 live gate skips on Target (no entry refs), and the #886/#888
live gates fail in their own setup on `main` (`LcmCache` has no
`VernacularWs`), so none of them reached this helper before this test.
