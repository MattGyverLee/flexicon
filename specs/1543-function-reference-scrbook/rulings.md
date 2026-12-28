# Issue #1543 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bb21669f`

## Triage (cron)

- Open **P0**/**P1**/**P2** **bug** issues without an open PR: **none** (no open `bug` issues).
- Open **P2** enhancements without PR (#1274–#1276): capability work, out of scope for this slice.
- Self-filed **P3 #1543**: `FUNCTION_REFERENCE.md` has no `ScrBookOperations` catalog for shipped `project.ScrBooks`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy. **#984** (upstream-watch bot) ignored.

## RULING (binding)

1. Add `### ScrBookOperations` under **Recent Additions (Post-v2.0)** with catalog rows for
   `GetAll`, `Create`, `Delete`, `Find`, `FindByName`, `GetCanonicalNum`, `GetTitle` /
   `SetTitle`, and `GetSections`; document `IScrBook.Name` (not `Title`) per #352.
2. Use the public accessor **`project.ScrBooks`** (plural), matching `FLExProject.ScrBooks`.
3. Offline ratchet: `tests/test_issue1543_function_reference_scrbook_offline.py`.
4. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Other Scripture catalogs; Operations code; live LCM (docs-only).

## Verification plan

- `python3 -m pytest tests/test_issue1543_function_reference_scrbook_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)