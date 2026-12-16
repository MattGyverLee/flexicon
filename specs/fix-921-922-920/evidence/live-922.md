# Live evidence: #922 _Resolve migration (target_sandbox subset)

Per owner authorization, live runs used **target_sandbox only** (not sena3_sandbox).

## Command

```powershell
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue658_note_duplicate_hvo_live.py tests/operations/test_issue618_resolver_type_check_live.py::TestResolversWriteSafetyTargetSandbox::test_chart_rename_roundtrip_and_str_arg_changes_nothing tests/operations/test_449_wrapper_write_paths_live.py::TestReorderWithWrapperItemsLive tests/operations/test_449_wrapper_write_paths_live.py::TestPhonologicalRuleWrapperWriteLive -m requires_live_project -q
```

run_mode: live. **5 passed** in 2.86s.

Note: Full files also contain sena3_sandbox cases; not run under target-only gate.