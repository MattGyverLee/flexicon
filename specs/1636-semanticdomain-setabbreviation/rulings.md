# Issue #1636 -- lex-lead ruling

## Question

Should `SemanticDomainOperations` grow a public `SetAbbreviation` matching
`GetAbbreviation` and sibling multistring setters (`SetName`, `SetDescription`)?

## Diagnosis

- Runtime exposes `GetAbbreviation`; `Duplicate` and sync export copy
  `Abbreviation`, but callers updating domain numbers after duplicate/create
  must use raw LCM `set_String`.
- `POSOperations`, `AnthropologyOperations`, and `TranslationTypeOperations`
  already use the write-guard + transaction + `Abbreviation.set_String` pattern.
- No open PR or issue covers this gap (#1634 is scalar OCM/Louw-Nida setters only).

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- add `SetAbbreviation(domain_or_hvo, abbreviation, wsHandle=None)`. |
| **Validation** | `_EnsureWriteEnabled`, null params only (same as `SetDescription`; empty string allowed to clear). |
| **`.pyi`** | Add stub; keep public method set aligned with runtime. |
| **Live** | **REQUIRED** -- `target_sandbox`, read abbreviation back after write. |
| **Scope** | No change to `GetNumber` / `Find` behaviour; docs + ratchet tests only. |

**Verdict: APPROVED -- implement #1636.**