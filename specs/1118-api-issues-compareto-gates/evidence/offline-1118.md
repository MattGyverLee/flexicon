# Issue #1118 -- offline verification

## Commands

```
python -m pytest tests/test_issue1118_api_issues_compareto_gates_offline.py -q
python -m pytest -m "not requires_live_project" tests/test_issue1118_api_issues_compareto_gates_offline.py -q
```

## Result

- `run_mode`: N/A (docs-only ratchet)
- PASS: unittest ratchet asserts #941 section documents #1076, #1084, #1082 CompareTo gate bullet

## Live

N/A per lex-lead ruling (documentation only).