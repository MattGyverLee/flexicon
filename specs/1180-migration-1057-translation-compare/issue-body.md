## Problem

`docs/MIGRATION_GUIDE.md` documents 4.14.0 `Transaction()` and `MergeOperations`
exception typing, but never tells integrators how to treat **translation-row
Guid-only drift** when they call `ExampleOperations.CompareTo` or walk compare
payloads by hand.

**#995 / #1007** added `CompareToDifferences.guid_only_keys` so
``for name, (a, b) in differences.items()`` stays safe while sync paths can
ignore cosmetic `TranslationsOC` identity drift.

**#1057 / #1048** made that logic public as
``flexicon.code.Shared.compare_to.translation_rows_equal_modulo_guid`` (and
``compareto_has_substantive_differences``), which ``flexicon.sync`` now uses
instead of reaching into `ExampleOperations` private helpers.

Callers upgrading custom merge/diff scripts still have no migration pointer for
when to filter `guid_only_keys` vs when to call the shared row comparator.

## Expected

Append a 4.14.0 section at the bottom of `MIGRATION_GUIDE.md` with before/after
examples for manual CompareTo iteration and optional row-level checks, plus an
offline ratchet so the section cannot disappear silently.

## Priority

**P3** — documentation only; no runtime behaviour change.

## Related

#995, #1007, #1048, #1057, #1082, #1148