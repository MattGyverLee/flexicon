# Issue #1126 -- offline evidence

## Command

```
python -m pytest tests/test_issue1126_api_issues_spec_guid_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (no `tests/live_status.json` -- docs-only change).

## Result

PASS: ratchet asserts #955 / #956 / #957 section documents C4 `SpecGuid` (#998, #1026, #1068).

## Live

N/A per lex-lead ruling (documentation only).