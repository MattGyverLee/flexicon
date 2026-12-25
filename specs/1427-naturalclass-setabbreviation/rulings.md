# Issue #1427 -- lex-lead ruling

## Question

Should `NaturalClassOperations` grow a public `SetAbbreviation` matching its
docstrings and sibling Operations classes?

## Diagnosis

- Docstrings and the `Duplicate` example reference `SetAbbreviation`; runtime
  had only `GetAbbreviation` and internal `__SetNameAndAbbreviation`.
- `tests/docstring_example_baseline.json` already flagged the missing method.
- `POSOperations` / `PhonFeatureOperations` set abbreviations with the same
  write-guard and empty-string validation pattern.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- add `SetAbbreviation(nc_or_hvo, abbr, wsHandle=None)`. |
| **Validation** | Reject empty/whitespace abbreviations (`FP_ParameterError`), same as POS. |
| **`.pyi`** | Align public method set with runtime; drop phantom `GetGUID`. |
| **Live** | **REQUIRED** -- `target_sandbox`, read abbreviation back after write. |
| **Scope** | No change to `Create`/`__SetNameAndAbbreviation`; docs-only baseline row removed. |

**Verdict: APPROVED -- implement #1427.**