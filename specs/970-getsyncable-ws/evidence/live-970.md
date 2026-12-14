# Live evidence: #970 (GetSyncableProperties writing system for CVPattern/Tone/Title)

- Date: 2026-12-14, `run_timestamp` 2026-12-14T22:50:10Z
- `tests/live_status.json`: `"run_mode": "live"`
- Projects: `target_sandbox` and `sena3_sandbox` only -- fresh tempdir copies
  from `tests/fixtures/*.fwbackup`. In-place Target and Sena 3 were not opened.

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/operations/test_issue826_syncable_scalar_fields_live.py::TestIssue826Live::test_pronunciation_cvpattern_tone tests/operations/test_352_datanotebook_live.py::Test352DataNotebookTitleContentRoundTrip::test_create_readback_title_content tests/operations/test_issue970_apply_syncable_live.py -m requires_live_project -q -s
```

## Result

```
4 passed in 6.93s
```

## Pre / post state (re-read from LCM after write)

### target_sandbox: pronunciation CVPattern/Tone shape (#826 / #970)

| Step | CVPattern | Tone | WS handle on target |
|------|-----------|------|---------------------|
| source props (GetSyncableProperties) | `{en: CVC}` | `{en: HL}` | default analysis `en` = 999000001 |
| after ApplySyncableProperties on second pronunciation | `CVC` | `HL` | 999000001 (not retagged) |

### target_sandbox: notebook Title GetSyncableProperties (#352 / #970)

| Step | Title prop from GetSyncableProperties |
|------|----------------------------------------|
| after Create + readback | `{en: TEST_352 title}` |

### Cross-project: sena3_sandbox -> target_sandbox (mirror #957, ws_map seh -> etu)

**Pronunciation**

| Step | CVPattern (text, handle) | Tone (text, handle) |
|------|--------------------------|---------------------|
| Sena 3 source props | `{"seh": TEST_970_CVC}` / `{"seh": TEST_970_HL}` | |
| Target pre | `(None, None)` / `(None, None)` | |
| Target post apply | `(TEST_970_CVC, 999000002)` | `(TEST_970_HL, 999000002)` |
| Target readback GetSyncableProperties | `{"etu": TEST_970_CVC}` | `{"etu": TEST_970_HL}` |

Target handles: `en` = 999000001, `etu` = 999000002.

**Notebook Title**

| Step | Title (text, handle) |
|------|----------------------|
| Sena 3 source props | `{"seh": TEST_970_notebook title}` |
| Target pre | `(TEST_970_placeholder, 999000001)` |
| Target post apply | `(TEST_970_notebook title, 999000002)` |
| Target readback GetSyncableProperties | `{"etu": TEST_970_notebook title}` |

## Pass / fail

PASS: all four live tests passed; cross-project apply preserved mapped writing
system handles (etu), not Target default analysis `en`.