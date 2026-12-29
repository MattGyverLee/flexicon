# Issue #1634 -- lex-lead ruling

## Question

Should `SemanticDomainOperations` expose `SetOcmCodes` and `SetLouwNidaCodes`
matching the existing scalar getters and the `Duplicate` / sync export paths?

## Diagnosis

- `GetOcmCodes` / `GetLouwNidaCodes` return `domain.<Field> or ""` (#353 / #1631
  family).
- `Duplicate` and `GetSyncableProperties` already assign/export the same scalar
  `String` members; generic `ApplySyncableProperties` applies plain `str` values
  via `setattr`.
- No public setters force callers onto raw `ICmSemanticDomain` property writes.
- Umbrella: #352 scalar-field audit (`OcmCodes`, `LouwNidaCodes`).

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- add `SetOcmCodes(domain_or_hvo, codes)` and `SetLouwNidaCodes(domain_or_hvo, codes)`. |
| **Validation** | `_EnsureWriteEnabled`, `_ValidateParam` on domain and codes (allow empty `str` to clear). |
| **Write** | `domain.OcmCodes = codes or ""` (and Louw-Nida sibling) inside `_TransactionCM`. |
| **`.pyi`** | Add both setters returning `None`. |
| **Live** | **REQUIRED** -- `target_sandbox`, create domain, set codes, re-read via getters. |
| **Docs** | Minimal `CHANGELOG`, `FUNCTION_REFERENCE` entries only. |

**Verdict: APPROVED -- implement #1634.**