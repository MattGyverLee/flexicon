# Issue #1094 -- offline evidence

## Command

```bash
python3 -m unittest tests.test_issue1094_changelog_4140_offline -v
```

## run_mode

N/A (docs-only; no `tests/live_status.json` gate).

## Result

PASS (unittest green on cloud agent).

## Pre-state (main)

- `[Unreleased]` **Fixed** had #1074 and #1082 only; no #1076 or #1084.
- `[Unreleased]` **Added** #1012 bullet repeated merge paragraphs and an orphan
  ``payload ``Guid`` fragment.

## Post-state

- **Fixed** documents #1076 and #1084 in order after #1074 / #1082.
- **Added** #1012 is a single bullet without duplicate markers.