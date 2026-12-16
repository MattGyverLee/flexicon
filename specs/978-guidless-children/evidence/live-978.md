# Live evidence: #978 (GUID-less importer children)

Date: 2026-12-16. Branch `fix-978`. Machine: MLeeLoq (live slot).

## Command

```
$env:FLEXLIBS_REQUIRE_LIVE = "1"
python -m pytest tests/test_hierarchical_importer_978_live.py -m requires_live_project -q -s
```

Fixtures: `sena3_sandbox` (source, read only) and `target_sandbox` (tempdir copy of Target `.fwbackup`).
`tests/live_status.json`: `"run_mode": "live"`.

Result: **2 passed** (exit 0).

## 1. `Create(guid=)` on allomorph / pronunciation / etymology

| Type | Requested = read-back GUID |
|------|----------------------------|
| LexEntry | `743dbd72-e78b-4858-8d6f-3c030c72b0bf` |
| Alternate form | `2907ccbd-4f3e-448c-bbec-a1f7c25ace33` |
| Pronunciation | `5918f04d-99d3-438f-92d7-2a865370ad2b` |
| Etymology | `a5b60f77-ee83-4bb4-9aef-6d3566d4be29` |

Each object was re-queried with `Object(guid)` after create; owner attachment counted once.

## 2. `skip_existing=False` re-run does not duplicate alternate forms

| | Value |
|---|---|
| Source entry | `6283da64-0a0e-4aad-adca-cb7aff6a4e13` |
| Alternate-form GUIDs (8) | preserved through first import and re-run |
| Pre-state | entry not in target |
| Post-state (first import) | same 8 GUIDs on target entry's `AlternateFormsOS` |
| Re-run `skip_existing=False` | `AlternateFormsOS` still 8 items, same GUIDs (no duplicates) |

Note: the re-run reported `num_created=1` (MSA/POS side graph), not an extra alternate form.

**Lex-lead ruling (2026-12-16):** out of scope for #978; backfill under
`skip_existing=False` after a partial first import — see
`specs/978-guidless-children/reviews/cycle1-lex-lead-final.md`.

**PASS** (#978 acceptance criteria)