## Problem

`MergeOperations._apply_syncable` skips every `HomographNumber` key via global `NOT_COPIED` (#941), intended to stop **LexEntry** homograph collisions when the target project assigns its own numbers.

`VariantOperations` emits and applies the **owning entry's** `HomographNumber` (#1037). Direct `ApplySyncableProperties` round-trips work; the sync merge path (`copy_properties` / `SyncEngine.sync` → `update_object`) silently drops the field.

## Observed

Compare can flag Variant `HomographNumber` drift; apply runs but never forwards `HomographNumber` to `VariantOperations.ApplySyncableProperties`, so the target owning entry is unchanged when homograph was the only difference.

## Expected

`NOT_COPIED` still applies for LexEntry (and other types where copying collides). **Variant** merge copies must pass `HomographNumber` through to apply, matching #1037.

## Priority

**P2** — silent no-op on a real sync path; workaround is direct `Variants.ApplySyncableProperties` or `LexEntry.SetHomographNumber`.

## Related

#1037, #941, #826