## Problem

`docs/FUNCTION_REFERENCE.md` documents `DiscourseOperations` chart helpers in Phase 9 but has **no**
`ConstChartClauseMarkerOperations` section. Integrators looking up discourse APIs therefore miss the
`project.ConstChartClauseMarkers` surface entirely, including issue **#832**: `DependentClausesRS`
holds `IConstChartRow` (not clause markers), and add/insert methods do not set row `ClauseType` or
dependent-clause group flags (documented in `MIGRATION_GUIDE.md` #832 and `API_ISSUES_CATEGORIZED.md`
Category 8).

## Scope (this slice)

- Add a minimal `ConstChartClauseMarkerOperations` subsection under Phase 9 with the #832 contract
  and the dependent-clause method entries.
- Offline ratchet test pinning the required phrases in `FUNCTION_REFERENCE.md`.

## Out of scope

- New Operations APIs, `MIGRATION_GUIDE` / `API_ISSUES` edits (covered by #1226 / #1239 / open #1281),
  live LCM.

Part of documentation hygiene for **#832** (wrong element type / missing row-field helper).