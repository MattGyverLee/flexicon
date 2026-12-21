# Issue #1110 — offline evidence

## Command

```
python -m pytest tests/test_issue1110_changelog_941_ws_map_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (docs-only; no `requires_live_project` tests)

## Result

PASS (1/1 unittest via `python3 -m unittest tests.test_issue1110_changelog_941_ws_map_offline -v`)

## Notes

Live LCM verification not applicable per lex-lead ruling.