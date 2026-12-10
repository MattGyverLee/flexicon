# Live evidence: MorphRuleOperations.CreateAdhocProhibition (#935)

Command (PowerShell equivalent: `$env:FLEXLIBS_REQUIRE_LIVE = "1"` first):

```
FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue935_create_adhoc_prohibition_live.py -m requires_live_project -q -s
```

run_mode (tests/live_status.json): `"live"`
Fixtures: `sena3_sandbox` (morpheme, allomorph), `target_sandbox` (grammatical,
empty-of-each-kind); both tempdir copies of the .fwbackup. Real projects untouched.

Reflection (read-only, IMoAdhocProhib* via System.Type):
- IMoAdhocProhibGr: Name IMultiUnicode, Description IMultiString, Adjacency int (rw),
  Disabled bool (rw), MembersOC ILcmOwningCollection<IMoAdhocProhib>
- IMoMorphAdhocProhib: FirstMorphemeRA IMoMorphSynAnalysis (rw), RestOfMorphsRS
  ILcmReferenceSequence<IMoMorphSynAnalysis>, MorphemesRS read-only
- IMoAlloAdhocProhib: FirstAllomorphRA IMoForm (rw), RestOfAllosRS
  ILcmReferenceSequence<IMoForm>, AllomorphsRS read-only

Pre/post state, re-queried from the LCM (counts of AdhocCoProhibitionsOC):

```
[EVIDENCE] MoMorphAdhocProhib pre=0 created=1 deleted=0 hvo=152222 members=3 adjacency=2 disabled=True
[EVIDENCE] MoAlloAdhocProhib  pre=0 created=1 deleted=0 hvo=152222 members=3 adjacency=1
[EVIDENCE] MoAdhocProhibGr    pre=0 created=1 deleted=0 hvo=10442 name=TEST_gr adjacency=1
[EVIDENCE] empty MoAdhocProhibGr    pre=0 post=0 hvo=10442
[EVIDENCE] empty MoMorphAdhocProhib pre=0 post=0 hvo=10442
[EVIDENCE] empty MoAlloAdhocProhib  pre=0 post=0 hvo=10442
```

Read-back assertions after create: ClassName, First*RA hvo, Rest* hvo list,
Adjacency, Disabled, Name/Description text. Delete (via the #923 class-name fix)
removed each object.

Result: PASS (9 passed) -- final run after rebase onto main (post-#936):
`FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue935_create_adhoc_prohibition_live.py tests/operations/test_issue923_morphrule_delete_adhoc_live.py -m requires_live_project -q -s`
run_mode: live. The #923 live test now creates via CreateAdhocProhibition; pre=1, post=0 for each of the 3 kinds.

Known finding: `MorphemesRS` / `AllomorphsRS` read back empty after setting
First*/RestOf*; test asserts on the First*/RestOf* fields only.
