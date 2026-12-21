# Offline verification -- issue #1265

**Command:**

```bash
python3 -m pytest tests/test_issue1265_migration_datanotebook_828_offline.py -m "not requires_live_project" -q
```

**Result:** PASS (1/1)

**Live LCM:** N/A (documentation only per lex-lead ruling)

**Pre-state:** `docs/MIGRATION_GUIDE.md` #828 section documented `ILexPronunciation` only.

**Post-state:** Subsection **Notebook records (`IRnGenericRec`, DataNotebook)** documents
`GetMediaFiles` / `AddMediaFile` / `RemoveMediaFile`, `ICmMedia` vs catalog `ICmFile`, and
pointers to #1259 and Category 8.