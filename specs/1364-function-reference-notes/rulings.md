# Issue #1364 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0**/**P1**/**P2** **bug** issues without an open PR: **none** (no open `bug` issues).
- Open **P2** enhancements without PR (#1274–#1279): out of scope for this automation slice
  (capability additions, not catalog/docs).
- Filed and selected **P3 #1364** (new): `FUNCTION_REFERENCE` has no `NoteOperations`
  catalog for shipped `project.Notes`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy. **#984** (upstream-watch bot) ignored.

## RULING (binding)

1. Add `### NoteOperations` under **Phase 11** with catalog rows for owner-scoped
   CRUD, content/metadata, threading (`GetReplies` / `AddReply`), utilities, and
   sync export/compare; document `LangProject.AnnotationsOC` + `BeginObjectRA` and
   Scripture `ResponsesOS` reply attachment.
2. Use the public accessor **`project.Notes`** (plural), matching `FLExProject.Notes`.
3. Offline ratchet: `tests/test_issue1364_function_reference_notes_offline.py`.
4. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Operations code; `MIGRATION_GUIDE` / `API_ISSUES`; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1364_function_reference_notes_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)