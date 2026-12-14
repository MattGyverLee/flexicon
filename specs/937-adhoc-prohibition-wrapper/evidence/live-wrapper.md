# Live verification: issue #937 AdhocProhibition wrapper (real LCM members)

Command (PowerShell):

    $env:FLEXLIBS_REQUIRE_LIVE = "1"
    python -m pytest tests/operations/test_issue937_adhoc_prohibition_wrapper_live.py -m requires_live_project -q -s

run_mode: live (tests/live_status.json)
Projects: tempdir copies only -- `sena3_sandbox` (Sena 3 2026-06-09 1645.fwbackup)
for the Morpheme and Allomorph tests, `target_sandbox` (Target 2026-07-06
0218.fwbackup) for the Grammatical test. The real Sena 3 and Target were not opened.

Each test creates the prohibition with `CreateAdhocProhibition`, wraps exactly
what `GetAllAdhocCoProhibitions()` yields (via `ProhibitionCollection`), reads
every wrapper property, updates through the concrete LCM interface, re-lists
and re-wraps from the LCM to read the post-state, then deletes and re-counts.

| Class | Pre-state read back (wrapper) | Post-update read back (re-listed, re-wrapped) | Count pre / after delete |
|-------|-------------------------------|-----------------------------------------------|--------------------------|
| MoMorphAdhocProhib | adjacency=1 disabled=False items=[116011, 25014] | adjacency=2 disabled=True items=[116011, 25014, 136981] | 0 / 0 |
| MoAlloAdhocProhib | adjacency=1 items=[42189, 91068] | first_item=34279 items=[34279, 91068, 42189] disabled=True | 0 / 0 |
| MoAdhocProhibGr | name='TEST_937' adjacency=1 members=[] | name='TEST_937 renamed' disabled=True members=[(10443, MoMorphAdhocProhib)] | 0 / 0 |

Notes:
- `MorphemesRS.Count` / `AllomorphsRS.Count` read 0 after creating with 2 items,
  so the wrapper reads `First*RA` + `RestOf*RS` for `items` (matches #935).
- `MembersOC` on a group owns other ad hoc prohibitions: a `MoMorphAdhocProhib`
  added to it reads back through `members` as type "Morpheme".

Raw output:

    [EVIDENCE] MoMorphAdhocProhib MorphemesRS.Count after create=0 (items=2)
    [EVIDENCE] MoMorphAdhocProhib hvo=152222 pre=0 read: adj=1 dis=False items=[116011, 25014] updated: adj=2 dis=True items=[116011, 25014, 136981] post_delete=0
    [EVIDENCE] MoAlloAdhocProhib AllomorphsRS.Count after create=0 (items=2)
    [EVIDENCE] MoAlloAdhocProhib hvo=152222 pre=0 read: adj=1 items=[42189, 91068] updated: first=34279 items=[34279, 91068, 42189] dis=True post_delete=0
    [EVIDENCE] MoAdhocProhibGr hvo=10442 pre=0 read: name=TEST_937 adj=1 members=0 updated: name='TEST_937 renamed' dis=True members=[(10443, 'MoMorphAdhocProhib')] post_delete=0
    3 passed in 5.16s

First attempt: 3 failed, all in the test's evidence print, which read the
wrapped object after `Delete` (NullReferenceException / None). All
create/read/update assertions before it had passed. Fixed by reading the
evidence before `Delete`; the run above is the re-run.

Result: PASS (3 passed)
