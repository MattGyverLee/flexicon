## Problem

The `[Unreleased]` **#941 / #952** Fixed entry lists `HomographNumber` under a blanket "Not copied" sub-bullet. That overgeneralizes `merge_ops.NOT_COPIED` (#941):

- **LexEntry** merges correctly skip copying source homograph scalars (target project numbering).
- **Variant** (`ILexEntryRef`) sync payloads intentionally include the owning entry's `HomographNumber` (#1037).
- On `main`, merge apply still drops `HomographNumber` for every ops type via global `NOT_COPIED` (tracked as #1086 / #1098 rollup).

Readers infer homograph never participates in variant sync merge, which contradicts #1037 and obscures the #1086 defect.

## Expected

The #941 changelog sub-bullet distinguishes LexEntry-only skip from variant owning-entry homograph in sync payloads, and points at the merge-path fix issues without implying direct `ApplySyncableProperties` is broken.

## Priority

**P3** — documentation / release-note accuracy; no runtime behaviour change in this fix.

## Related

#941, #1037, #1086, #1098, #826