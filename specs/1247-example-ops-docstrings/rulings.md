# Issue #1247 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1247-example-ops-docstrings` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** labeled bugs without an open PR: **none**
- Open **P3** without an open PR: **#1247** (filed this run -- `ExampleOperations`
  class/`Create` docstrings still describe withdrawn example media API after #831)

All other trusted open bugs already have open PRs. Issue #984 (upstream-watch,
`app/github-actions`) ignored per automation policy.

## RULING (binding)

1. **Scope:** Docstrings on `ExampleOperations` class and `Create` only. Do not
   change `_EXAMPLE_MEDIA_WITHDRAWN` (tracked as #1241 / PR #1242) or method
   bodies.
2. Replace misleading "associated media files" / "add media separately" text with
   the #831 contract: no `MediaFilesOS`; example audio is the audio writing-system
   alternative via `SetExample(..., wsHandle=...)`; the five media methods are
   withdrawn (removed in 5.0).
3. Add `tests/test_issue1247_example_ops_docstrings_ratchet.py` banning restored
   media-collection workflow language at module/class docstring level.
4. **Live LCM:** N/A (docstrings only). Offline gate:
   `python -m pytest tests/test_issue1247_example_ops_docstrings_ratchet.py -m "not requires_live_project" -q`

## Verdict

**GO** -- minimal docstring correction plus ratchet.