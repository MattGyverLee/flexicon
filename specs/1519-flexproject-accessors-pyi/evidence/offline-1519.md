# Issue #1519 offline evidence

**Command:**

```
python -m pytest tests/test_issue1519_flexproject_accessors_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (live LCM N/A -- typing-only slice per lex-lead ruling)

**Pre-state:** `FLExProject.pyi` lacked property declarations for the #1519 accessor set.

**Post-state:** Ratchet asserts each pinned accessor exists on the stub with the expected `*Operations` return annotation.

**Result:** PASS (2 passed)