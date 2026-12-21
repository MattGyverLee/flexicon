## Problem

`docs/API_ISSUES_CATEGORIZED.md` under **Issues #939 / #928** still ends with:

> Related, not fixed here: `diff.py` and `match_strategies.py` still compare default-writing-system text across projects (#949).

Issue **#949** closed with **#976** on `main`. Compare paths also honour ``ws_map`` (#1064, #1066, #1074, #1076). The doc falsely implies the read/compare gap remains open.

## Expected

Replace the stale paragraph with an accurate status pointer to #949 / #976 and the ws_map follow-ons. Add an offline ratchet so the "still compare" sentence cannot return.

## Priority

**P3** — documentation accuracy only; no runtime behaviour change.

## Related

#939, #949, #976, #1064, #1074