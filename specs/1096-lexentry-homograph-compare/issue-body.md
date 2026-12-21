## Problem

`MergeOperations` intentionally skips copying ``HomographNumber`` from sync payloads for types where the target project assigns its own homograph numbers (`NOT_COPIED`, #941).

`LexEntryOperations.CompareTo`` (and other GetSyncableProperties-based compares) still surface ``HomographNumber`` drift. ``DiffEngine`` and ``update_object`` therefore keep reporting **MODIFIED** and attempting updates that apply nothing, so homograph-only pairs never clear from sync diffs.

## Observed

Cross-project sync with homograph numbering that legitimately differs on the target LexEntry: perpetual modified churn on every compare/sync pass when ``HomographNumber`` is the only difference.

## Expected

``NOT_COPIED`` keys still do not copy on LexEntry merges, but CompareTo-based **diff** and **merge update** gates treat LexEntry-only ``HomographNumber`` drift as non-actionable (same class of fix as ``guid_only_keys`` for translation rows, #1082).

**Variant** merges remain out of scope here: owning-entry ``HomographNumber`` must still flow through apply (#1037 / #1086).

## Priority

**P2** — false perpetual MODIFIED on a real sync path; workaround is manual homograph alignment or bypassing sync compare.

## Related

#941, #1082, #1037, #1086