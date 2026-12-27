# Issue #1280 -- lex-lead ruling

## Question

Should blank/whitespace-only paragraph creation be unconditional, or opt-in?

## Diagnosis

- #242 fixed whitespace **preservation** but left an emptiness guard on
  `Create`, `SetText`, and `InsertAt`.
- GramTrans needs faithful reproduction of genuinely blank source paragraphs;
  raw LCM fallback exists only because `Create` rejects empty content.
- Accidental empty paragraphs remain a foot-gun for interactive callers.

## Ruling

| Item | Decision |
|------|----------|
| **API** | Add `allow_blank=False` kwarg on `ParagraphOperations.Create` only (this slice). |
| **SetText / InsertAt** | Out of scope; follow-up if GramTrans needs them. |
| **Live LCM** | REQUIRED: create `""` and `"   \t  "` with `allow_blank=True`, read back via `GetText`. |
| **Docs** | `CHANGELOG.md` under `[Unreleased]` only; no `MIGRATION_GUIDE` / `FUNCTION_REFERENCE` in this slice. |

**Verdict: APPROVED -- implement #1280 as scoped.**