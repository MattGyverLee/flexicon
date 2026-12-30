# Issue #1657 -- lex-lead ruling

## Question

Should `ExampleOperations.GetLiteralTranslation` / `SetLiteralTranslation`
call the class-local `__WSHandle` helper (analysis WS default) instead of the
missing `__WSHandleAnalysis` name used on sibling Lexicon Operations classes?

## Diagnosis

- Both public methods invoked `self.__WSHandleAnalysis(wsHandle)` at the top
  of the body.
- `ExampleOperations` defines `__WSHandle` and `__WSHandleVern` only; the
  analysis-default logic in `__WSHandle` matches `__WSHandleAnalysis` elsewhere.
- Every call raised `AttributeError` before LCM access (documented xfail in
  `test_lexicon_brackets_live.py`, batch-11 live notes).

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- no signature change; fix WS resolution only. |
| **Scope** | `GetLiteralTranslation` and `SetLiteralTranslation` only. |
| **Tests** | Offline source ratchet + dedicated live round-trip; remove stale xfail. |
| **Live** | **REQUIRED** on a FLEx-capable runner; cron VM records FAIL: unverified if no CLR. |
| **Docs** | One-line CHANGELOG Fixed + FUNCTION_REFERENCE entries for both methods. |

**Verdict: APPROVED -- implement #1657.**