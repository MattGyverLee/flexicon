# Issue #1429 -- lex-lead ruling

## Question

Should `PhonemeOperations` expose public `GetGuid` as its docstrings already claim?

## Diagnosis

- `Duplicate` examples and **See Also** reference `GetGuid`; runtime had no such method.
- `tests/docstring_example_baseline.json` flagged `phonemeOps.GetGuid` as unknown.
- Sibling Operations (`PronunciationOperations`, `LexEntryOperations`) implement the same
  `_Resolve` → `.Guid` read pattern.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- add `GetGuid(phoneme_or_hvo)` returning `phoneme.Guid`. |
| **`.pyi`** | Sync public method set with runtime; drop phantom `GetGUID` / `SetName`. |
| **Live** | **REQUIRED** -- `target_sandbox`, read GUID after `Create` and confirm `Duplicate` yields a new GUID. |
| **Scope** | Read-only helper only; no CRUD semantic changes. |

**Verdict: APPROVED -- implement #1429.**