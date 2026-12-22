# Offline verification -- issue #1299

**Command:**

```
python -m pytest tests/test_issue1299_function_reference_msa_owning_change_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live_session.json for doc-only ratchet)

**Result:** PASS (1 test)

Live LCM: N/A per lex-lead ruling.