# Issue #1631 -- lex-lead ruling

**Date:** 2026-12-29  
**Branch:** cursor/issue-1631

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1627/#1629 have open PRs; #1548 ready-for-human)
- **Filed and selected P2 #1631** -- missing `GetLouwNidaCodes` wrapper for scalar
  `LouwNidaCodes` on `ICmSemanticDomain` (parity with `GetOcmCodes`, umbrella #352)

## RULING (binding)

1. **Scope:** Add `SemanticDomainOperations.GetLouwNidaCodes(domain_or_hvo) -> str`
   only; no sync/Duplicate changes (#1629 owns that slice).
2. **Contract:** Same pattern as `GetOcmCodes`: resolve HVO, read
   `domain.LouwNidaCodes or ""` (scalar String, no WS loop).
3. **Typing:** `.pyi` `-> str`; R5 `_LCM_MEMBER_SHAPES` entry for `LouwNidaCodes`.
4. **Out of scope:** `SetLouwNidaCodes`, `GetOcmCodes` pyi fix (#1627 PR), GSP/Duplicate
   (#1629 PR).

## Verification plan

- Offline:
  `python -m pytest tests/operations/test_issue1631_getlouwnida_offline.py tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Live (FieldWorks runner):
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1631_getlouwnida_live.py -m requires_live_project -q`