## Problem

`docs/FUNCTION_REFERENCE.md` documents `AllomorphOperations` form and morph-type helpers in Phase 11
but has **no** entries for `GetInflectionClasses`, `AddInflectionClass`, or `RemoveInflectionClass`.
Integrators therefore miss issue **#830**: `InflectionClassesRC` exists only on **`IMoAffixForm`**
(affix allomorphs / affix process); stem allomorphs use `project.MSA.SetInflectionClass` on the
MSA's `InflectionClassRA`. That contract is already in `MIGRATION_GUIDE.md` #830 and Category 8 of
`API_ISSUES_CATEGORIZED.md`.

## Scope (this slice)

- Extend Phase 11 `AllomorphOperations` in `FUNCTION_REFERENCE.md` with the #830 contract note and
  the three inflection-class method entries (affix vs stem behaviour summary).
- Offline ratchet test pinning the required phrases.

## Out of scope

- Operations code changes, `MIGRATION_GUIDE` / `API_ISSUES` edits, `CHANGELOG`, live LCM.

Part of documentation hygiene for **#830** (wrong element type on stem allomorphs; code fixed in 4.13.1).