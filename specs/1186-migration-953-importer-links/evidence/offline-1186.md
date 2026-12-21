# Evidence: #1186 offline verification

**Command:**

```
python -m pytest tests/test_issue1186_migration_953_importer_links_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only ratchet; no LCM session)

**Result:** PASS (see pytest output at commit time)

**WHAT WAS NOT EXERCISED:** Live FLEx / HierarchicalImporter write path (behaviour
proven in `specs/962-953-954-importer-links/evidence/live-962-953-954.md`).