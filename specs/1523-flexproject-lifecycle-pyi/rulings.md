# Issue #1523 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1523 (P2) -- `FLExProject.pyi` phantom `CloseProject(save=)` and missing write-path lifecycle APIs

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (bug label queue empty)
- Open **P2** bugs without an open PR: **none** (trusted typing slices paired with open PRs through #1521)
- Self-filed **#1523** (no open PR mentions lifecycle / `CloseProject(save=)`)

## RULING (binding)

1. Extend `flexicon/code/FLExProject.pyi` with the runtime write-path lifecycle surface only:
   `Cache`, `CurrentDepth`, `PeerSchemaGuard`, `SetPeerSchemaGuard`,
   `HasOpenSessionTask`, `GetService`, `GetFactory`, `Transaction`, `SaveChanges`,
   `RefreshFromDisk`, `SyncForeignChanges`, `AbortSession`, `UndoableOperation`,
   `Undo`, and `Redo`.
2. Fix `CloseProject` to match runtime (`def CloseProject(self) -> None`); remove the
   fictional `save` keyword.
3. Extend `OpenProject` with `undoable`, `strict_transactions`, `ui`, and `progress`
   parameters matching the runtime signature.
4. Offline ratchet: `tests/test_issue1523_flexproject_lifecycle_pyi_ratchet.py`.
5. Minimal `[Unreleased]` CHANGELOG bullet under **Fixed**.
6. **Out of scope:** discourse/const-chart accessors (#1519), default WS accessors
   (#1521), import-path corrections (#1517), and any runtime behaviour change.
7. **Live LCM:** N/A (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1523_flexproject_lifecycle_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)