# Issue #1540 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` (fresh pull)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug label queue empty; #1538 has PR #1539)
- Self-filed **P2 #1540**: `ScrNoteOperations` missing from `flexicon` top-level `__init__` / `__all__` (#257 scripture export follow-up to #1536)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Eager-import `ScrNoteOperations` from `flexicon.code.Scripture.ScrNoteOperations` in
   `flexicon/__init__.py` and add to runtime `__all__`.
2. Mirror the same import and `__all__` entry in `flexicon/__init__.pyi`.
3. Offline ratchet: `tests/test_issue1540_scrnote_export_ratchet.py`.
4. Minimal `CHANGELOG.md` entry under 4.14.0 **Added**.

**Out of scope:** Exporting `ScrAnnotationsOperations`; live LCM (import-only change).

## Verification plan

- `python3 -m pytest tests/test_issue1540_scrnote_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q`
- Live LCM: N/A (no Operations write path touched)