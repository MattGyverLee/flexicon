# Offline evidence -- issue #1587

**Command:**

```text
python3 -m pytest tests/test_issue1587_variant_getvariantcount_pyi_ratchet.py -m "not requires_live_project" -q
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

**`tests/live_status.json` `run_mode`:** mock (offline gate only)

**Pre-state:** `VariantOperations.pyi` annotated `GetVariantCount` as `-> Any`.

**Post-state:** stub reads `-> int`; ratchet asserts `int`.

**Result:** PASS (offline). Live LCM: N/A (typing-only per lex-lead ruling).