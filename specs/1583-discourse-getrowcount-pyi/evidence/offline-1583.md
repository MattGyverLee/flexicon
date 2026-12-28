# Offline verification -- Issue #1583

## Command

```text
python -m pytest tests/test_issue1583_discourse_getrowcount_pyi_ratchet.py -m "not requires_live_project" -q
```

## run_mode

N/A (typing-only slice; no `FLEXLIBS_REQUIRE_LIVE=1` run required).

## Result

PASS: stub `GetRowCount` annotates `-> int`.

## Live LCM

N/A per lex-lead ruling.