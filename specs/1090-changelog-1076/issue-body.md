## Problem

PR #1077 landed the **#1076** fix (`ws_map` reconciliation on
`MergeOperations.update_object` CompareTo before `copy_properties`) but
`[Unreleased]` in `CHANGELOG.md` never recorded it. The **#1074** bullet
documents the `DiffEngine` compare path only; release notes for 4.14.0 do
not mention that merge apply now skips spurious updates when CompareTo drift
is only writing-system Id mismatch.

## Expected

`CHANGELOG.md` `[Unreleased]` / **Fixed** includes a bullet for **#1076**
describing merge apply-path `ws_map` parity with the diff gate (#1074).

## Priority

**P3** — documentation / release hygiene only; behaviour is already on `main`.

## Related

#1076, #1077, #1074, #1064