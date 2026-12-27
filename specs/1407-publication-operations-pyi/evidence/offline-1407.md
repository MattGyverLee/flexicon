# Offline evidence -- issue #1407

**Command:**

```
python3 -m pytest tests/test_issue1407_publication_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**Result:** PASS (2 passed)

**run_mode:** N/A (no live_status.json; typing-only slice)

**Pre-state:** `PublicationOperations.pyi` listed phantom `GetGUID` and generic CRUD/`__getattr__`; runtime class defines seventeen publication helpers not reflected in the stub.

**Post-state:** Stub public method set matches `PublicationOperations.py` AST; `GetGUID` absent from stub.

**Live LCM:** N/A per lex-lead ruling (typing-only).

**Verdict:** PASS offline