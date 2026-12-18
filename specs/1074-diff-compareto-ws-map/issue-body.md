## Problem

`SyncEngine.compare` / `DiffEngine.compare` accept `ws_map` and apply it on
the **getter fallback** comparison path (`_same_value`). When
`Operations.CompareTo()` succeeds (the usual path for sync-enabled types),
property differences use raw `GetSyncableProperties` multistring dicts keyed
by each project's writing-system Id.

With a non-identity `ws_map`, text that matches under the map still appears
as **MODIFIED** (and `sync` may attempt useless updates).

`#1064` plumbed `ws_map` into `DiffEngine.compare` but did not reconcile the
`CompareTo()` branch with the map.

## Request

After `CompareTo()` reports differences, treat multistring `{ws_id: text}`
properties as equal when `_same_value(val1, val2, ws_map)` is true. Apply the
same rule to `TranslationsOC` rows by comparing each row's `Translation` dict
through `ws_map` (other row fields unchanged).

## Context

Sibling to **#1064** / **#1066**. Lex-lead cron discovery 2026-12-17.