# Issue #1429 offline evidence

**Command:** `python -m pytest tests/test_issue1429_phoneme_getguid_pyi_ratchet.py -m "not requires_live_project" -q`

**run_mode:** mock (Linux cloud agent; no FieldWorks init)

**Pre/post LCM:** N/A (offline ratchet only)

**Result:** See pytest exit code in CI/agent log for this commit.