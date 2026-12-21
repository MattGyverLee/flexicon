## Problem

`docs/MIGRATION_GUIDE.md` has no 4.14.0 guidance for **#949** / **#976**: diff
fallback and `FieldMatchStrategy` no longer compare multistring fields through
each project's **default** writing system when the pair's defaults differ.
`DiffEngine` and field matching read per-writing-system alternatives (with
optional ``ws_map`` remapping of ws Ids) so identical text is not reported as
modified just because source default is `pt` and target default is `en`.

Without documentation, upgraders may still assume sync compares "the gloss" as a
single string per project default, or may omit ``ws_map`` when only writing-system
**Ids** differ (#1064, #1066, #1074 are separate follow-ons).

Sibling **#1114** / PR **#1115** documents optional ``ws_map`` on engine/import
surfaces broadly; it does not explain the **#949** default-WS compare behaviour
change that ``ws_map`` builds on.

## Expected

A 4.14.0 **Behaviour Change** section in `docs/MIGRATION_GUIDE.md` describing
cross-project multistring compare semantics and when to pass ``ws_map``, with a
before/after `SyncEngine.compare` example. Offline ratchet pinning required
fragments.

## Priority

**P3** — documentation only; behaviour is already on `main` (#976).

## Related

#949, #976, #939, #1064, #1066, #1074, #1114