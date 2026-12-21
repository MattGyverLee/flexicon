## Problem

`[Unreleased]` in `CHANGELOG.md` (4.14.0) documents many sync fixes but omits the merged **ILexEntryRef** owner-entry sync stack on `main`:

- **#884** — reference-sequence fields on variant refs
- **#886 / #888** — owning-entry **LexemeForm** / **CitationForm**
- **#1029–#1035** — owning-entry **Comment**, **Bibliography**, **LiteralMeaning**, **SummaryDefinition**, **Restrictions**
- **#1037** — owning-entry **HomographNumber**
- **#1039** — owning-entry **DoNotPublishInRC** / **DoNotShowMainEntryInRC**
- **#1041** — owning-entry **ImportResidue**

Runtime behaviour shipped in #884–#1042; release notes do not mention it.

## Expected

One coherent **Fixed** entry under `[Unreleased]` summarizing `VariantOperations` owner-entry delegation for sync, citing the issue range without duplicating per-slice paragraphs.

## Priority

**P3** — documentation / release hygiene only.

## Related

#826, #884, #886, #888, #1029, #1031, #1033, #1035, #1037, #1039, #1041