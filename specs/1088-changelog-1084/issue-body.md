## Problem

PR #1085 landed the **#1084** fix (`translation_guid_replacements` on
`MergeOperations.update_object` CompareTo gate) but `[Unreleased]` in
`CHANGELOG.md` never recorded it. Adjacent sync fixes (**#1080**, **#1082**) are
documented; release notes for 4.14.0 understate what merge apply now does.

## Expected

`CHANGELOG.md` `[Unreleased]` / **Fixed** includes a bullet for **#1084**
describing apply-path parity with `DiffEngine` (#1012).

## Priority

**P3** — documentation / release hygiene only; behaviour is already on `main`.

## Related

#1084, #1085, #1012, #1082