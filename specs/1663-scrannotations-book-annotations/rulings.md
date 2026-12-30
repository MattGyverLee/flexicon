# Issue #1663 -- lex-lead ruling

## Question

Should `ScrAnnotationsOperations` resolve per-book scripture annotation
containers from `IScripture.BookAnnotationsOS` (matched on `CanonicalNum`)
instead of `IScrBook.FootnotesOS`?

## Diagnosis

- Same LCM split as #1661: inline footnotes live on `book.FootnotesOS`;
  translator/consultant note containers are `IScrBookAnnotations` on
  `TranslatedScriptureOA.BookAnnotationsOS`.
- `Create` called `book.FootnotesOS.Add(IScrBookAnnotations)` → `TypeError`
  on every call.
- `GetForBook` read `book.FootnotesOS[0]`, so it could not return containers
  stored in the correct collection.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- no signature change; behaviour only. |
| **Scope** | `ScrAnnotationsOperations` `Create` / `GetForBook` + private helpers. |
| **Tests** | Offline source ratchet; optional live read/create on FLEx runner. |
| **Live** | **REQUIRED** on FLEx for write-path proof; cron VM: FAIL: unverified (no CLR). |
| **Docs** | One-line CHANGELOG + FUNCTION_REFERENCE for Create/GetForBook. |

**Verdict: APPROVED -- implement #1663.**