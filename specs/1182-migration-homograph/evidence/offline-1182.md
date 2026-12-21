# Offline evidence: #1182 MIGRATION_GUIDE homograph section

**Command:**

```
python -m pytest tests/test_issue1182_migration_homograph_not_copied_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only; no live LCM)

**Result:** PASS — ratchet asserts required #941/#1037/#1086/#1096 fragments present.

**Live LCM:** N/A (documentation only per lex-lead ruling).