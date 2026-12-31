# Offline evidence -- issue #1661

## Command

```
python3 -m pytest -m "not requires_live_project" -q tests/operations/test_issue1661_scrnote_book_annotations_offline.py
```

## run_mode

mock (no `FLEXLIBS_REQUIRE_LIVE=1`; source ratchet only)

## Result

3 passed