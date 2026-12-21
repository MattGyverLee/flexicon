## Problem

The 4.14.0 `[Unreleased]` / `CHANGELOG.md` entries and `docs/API_ISSUES_CATEGORIZED.md`
document **#953** (HierarchicalImporter relinks imported senses to POS, MSAs, and
semantic domains), but `docs/MIGRATION_GUIDE.md` has no integrator-facing section
explaining the behaviour change or what custom importer callers should expect.

## Observed

`docs/MIGRATION_GUIDE.md` ends with the #954 `MergeOperations` error-type section.
There is no mention of #953, #962 sibling validation, or dependency ownership edges.

## Expected

A 4.14.0 behaviour-change section describing:

- Post-create relinking of senses to imported (or GUID-matched) POS and domains
- Shared MSA across senses that shared a source MSA
- Sub-POS / sub-domain owner chains via `DependencyResolver` OWNERSHIP edges
- What is **not** copied (inflection class, slots, features)

## Priority

**P3** — documentation hygiene; runtime behaviour already shipped and live-verified
(`specs/962-953-954-importer-links/evidence/`).

## Related

#953, #962, #954, #972, #973