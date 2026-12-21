# Issue #1120 -- offline verification

## Commands

```
python -m pytest tests/test_issue1120_api_issues_homograph_not_copied_offline.py -q
python -m pytest -m "not requires_live_project" tests/test_issue1120_api_issues_homograph_not_copied_offline.py -q
```

## Result

- `run_mode`: N/A (docs-only ratchet)
- PASS: unittest ratchet asserts #941 section documents HomographNumber NOT_COPIED semantics

## Live

N/A per lex-lead ruling (documentation only).