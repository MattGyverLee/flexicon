# Offline verification -- issue #1142

**Command:**

```bash
python3 -m unittest tests.test_issue1142_migration_phoneme_create_offline -v
```

**Result:** PASS (1/1)

**Live LCM:** N/A (documentation only per lex-lead ruling)

**Pre-state:** `docs/MIGRATION_GUIDE.md` ended at the #954 `MergeOperations` section with no `Phonemes.Create` note.

**Post-state:** Section **Behaviour change: `Phonemes.Create()` seeds the first code (4.14.0)** present with `ImportCatalog`, `AddCode`, HermitCrab, and duplicate-code guidance.