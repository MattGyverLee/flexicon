# Issue #1661 -- lex-lead ruling

## Question

Should `ScrNoteOperations` resolve per-book scripture note containers from
`IScripture.BookAnnotationsOS` (matched on `CanonicalNum`) instead of
`IScrBook.FootnotesOS`?

## Diagnosis

- LCM stores inline footnotes on `book.FootnotesOS` (`IScrFootnote`).
  Translator/consultant notes use `IScrBookAnnotations` entries on
  `TranslatedScriptureOA.BookAnnotationsOS`.
- `Create` factory-created `IScrBookAnnotations` and called
  `book.FootnotesOS.Add(...)`, which raises `TypeError` on every call (known
  since 4.9.0).
- `Find` / `GetAll` read `book.FootnotesOS[0]`, so they could never list notes
  stored in the correct collection.

## Ruling

| Item | Decision |
|------|----------|
| **API** | **GO** -- no signature change; behaviour only. |
| **Scope** | `ScrNoteOperations` `Create` / `Find` / `GetAll` + shared private helpers. |
| **Tests** | Offline source ratchet; re-enable live gate in `test_issue504` (was xfail). |
| **Live** | **REQUIRED** on FLEx runner (`test_issue504_scrnote_paragraph_resolver_cast_live.py`); cron VM: FAIL: unverified (no CLR). |
| **Docs** | One-line CHANGELOG + FUNCTION_REFERENCE; remove stale known-issue bullet. |

**Verdict: APPROVED -- implement #1661.**