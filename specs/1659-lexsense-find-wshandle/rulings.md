# Issue #1659 -- lex-lead ruling

## Question

Should `LexSenseOperations.Find` resolve `wsHandle` via `__WSHandleAnalysis`
(the analysis-default helper this class already defines) instead of the
nonexistent `__WSHandle`?

## Diagnosis

- `Find` docstring: defaults to analysis WS when `wsHandle` is omitted.
- `GetGloss` / `SetGloss` on the same class call `__WSHandleAnalysis`.
- `Find` alone calls `__WSHandle`, which is not defined on
  `LexSenseOperations` -- every call raises `AttributeError`.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- signature unchanged; one-line WS helper fix. |
| **Scope** | `Find` only. |
| **Tests** | Offline source ratchet on `Find` body; optional live `Find` round-trip on `target_sandbox`. |
| **Live** | **REQUIRED** on FLEx-capable runner; cron VM may record FAIL: unverified. |
| **Docs** | One-line CHANGELOG Fixed entry; FUNCTION_REFERENCE note only if behavior contract changes (none). |

**Verdict: APPROVED -- implement #1659.**