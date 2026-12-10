# Live verification: issue #892 (HierarchicalImporter construction and lookup)

Command (PowerShell equivalent: `$env:FLEXLIBS_REQUIRE_LIVE = "1"`):

    FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_hierarchical_importer_live.py -m requires_live_project -q

run_mode (tests/live_status.json): "live"

Projects: tempdir sandboxes only. Sena 3 (source) and Target (destination),
both restored from .fwbackup. No real project was written.

## test_construct_and_dry_run_resolves_real_entry
- Pre-state: first LexEntry from Sena 3 sandbox; `_exists_in_target(guid)` False
  (target.Object(guid) raised FP_ParameterError, mapped to "not present").
- Action: HierarchicalImporter(sena3, target) then import_with_dependencies(dry_run=True).
- Post-state (re-queried): num_errors 0, num_skipped 1, entry still absent from target.
- PASS

## test_missing_guid_reports_error
- Unknown GUID in the source -> exactly one SyncError with operation "resolve".
- PASS (this required a fix found live: FLExProject.Object raises
  FP_ParameterError for unknown GUIDs, it does not return None)

## Result
2 passed.

## NOT verified live (known blocker)
The non-dry-run create path. Live run failed in MergeOperations.create_object:
"Object creation failed: 'IMoMorphType' object has no attribute 'strip'"
(an IMoMorphType is passed where LexEntryOperations.Create expects a string).
That is in merge_ops.py, out of scope here; tracked in #932. The write path of
HierarchicalImporter therefore remains `FAIL: unverified`.
