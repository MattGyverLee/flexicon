# Issue #1124 -- offline evidence

## Command

```
python -m pytest tests/test_issue1124_api_issues_1080_lexeme_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (no `tests/live_status.json` -- docs-only change).

## Result

PASS: ratchet asserts #941 / #952 section documents #1080 lexeme-form `begin_per_object_translation_guid_capture`.

## Live

N/A per lex-lead ruling (documentation only).