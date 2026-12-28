# Issue #1545 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bb21669f`

## Triage (cron)

- Open **P0**/**P1**/**P2** **bug** issues without an open PR: **none** (no open `bug` issues).
- Open **P2** enhancements without PR (#1274–#1276): capability work, out of scope for this slice.
- **#1543** (ScrBook FUNCTION_REFERENCE): open PR **#1544** — sibling slice, not selected.
- Self-filed **P3 #1545**: `FUNCTION_REFERENCE.md` has no `ScrDraftOperations` catalog for shipped `project.ScrDrafts`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy. **#984** (upstream-watch bot) ignored.

## RULING (binding)

1. Add `### ScrDraftOperations` under **Recent Additions (Post-v2.0)** with catalog rows for
   `GetAll`, `Create` (``SavedVersion`` / ``ImportedVersion`` and deprecated type labels),
   `Delete`, `Find`, `GetDescription` / `SetDescription`, and `GetBooks`; document scalar
   `Description` per #352 and `ArchivedDraftsOC` / `IScrDraftFactory`.
2. Use the public accessor **`project.ScrDrafts`** (plural), matching `FLExProject.ScrDrafts`.
3. Offline ratchet: `tests/test_issue1545_function_reference_scrdraft_offline.py`.
4. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Other Scripture catalogs; Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1545_function_reference_scrdraft_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)