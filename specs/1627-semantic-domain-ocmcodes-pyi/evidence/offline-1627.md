# Offline evidence -- issue #1627

## Command

```
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## run_mode

`tests/live_status.json` not written (typing-only; no `requires_live_project` collection). Session is mock/offline by construction.

## Pre-state

- `SemanticDomainOperations.pyi`: `GetOcmCodes(...) -> List[str]`
- R5: `OcmCodes` absent from `_LCM_MEMBER_SHAPES` (wrong stub did not fail ratchet)

## Post-state

- Stub: `GetOcmCodes(...) -> str`
- R5: `OcmCodes` mapped to `("str", True)`; ratchet asserts `GetOcmCodes` stub matches evident `str` returns

## Result

PASS (1593 tests in ratchet module after change)

Live LCM: N/A per lex-lead ruling.