# Issue #1417 -- lex-lead ruling

## Classification

- **Kind:** typing / static-analysis bug (phantom API on `.pyi`)
- **Priority:** P2 (workaround: read `LocationOperations.py`; no runtime failure)
- **Live LCM:** N/A -- stub-only; no Operations write path touched

## Diagnosis

`LocationOperations.pyi` was generated from an obsolete generic template. It
advertises `GetGUID` and a catch-all `__getattr__`, but the runtime class
exposes `GetGuid` and location-specific helpers (alias, coordinates,
elevation, region hierarchy, sublocations, sync `CompareTo`, geo lookup,
duplicate, metadata, etc.).

## Resolution

- Replace the stub with explicit signatures for every public method on
  `LocationOperations.py`.
- Add an offline AST ratchet so `.py` and `.pyi` public method sets stay
  aligned and `GetGUID` cannot return.

## Verification

- Offline: `python -m pytest tests/test_issue1417_location_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)