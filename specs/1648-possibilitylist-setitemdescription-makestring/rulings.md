# Issue #1648 -- lex-lead ruling

## Question

Should `PossibilityListOperations.SetItemDescription` wrap user text with
`TsStringUtils.MakeString` before `IMultiString.set_String`?

## Diagnosis

- `SetItemName` and `SetItemAbbreviation` on the same class already use
  `MakeString`.
- `PossibilityItemOperations.SetDescription` (base used by Publications,
  Agents, etc.) uses `MakeString`.
- `SetItemDescription` is the outlier: raw `str` into `set_String`.
- Write-path B2 sweep flagged this site as high severity
  (`specs/_archive/closed/write-path-transactions/reviews/cycle1-explore-b2sweep.md`).

## Ruling

| Item | Decision |
|------|----------|
| **Fix** | **GO** -- one-line `MakeString(description or "", wsHandle)` before `set_String`. |
| **`.pyi`** | No signature change. |
| **Tests** | Offline ratchet on method body; live round-trip on `target_sandbox`. |
| **Live** | **REQUIRED** -- `SetItemDescription` then `GetItemDescription` readback. |
| **Scope** | Only `PossibilityListOperations.SetItemDescription`. |

**Verdict: APPROVED -- implement #1648.**