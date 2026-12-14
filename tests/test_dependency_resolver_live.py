#
#   test_dependency_resolver_live.py
#
#   Live verification for issues #933 / #934: DependencyResolver's
#   ownership and reference maps against real LCM objects (pythonnet
#   collection iteration, null atomic values, interface vs concrete casts,
#   completeness), and a HierarchicalImporter run with resolve_references
#   on -- before #933 the resolver typed a sense's MSA as a part of speech.
#
#   Source: sena3_sandbox (populated; only read).
#   Target: target_sandbox (a tempdir copy -- nothing can leak).
#
#   Run with:
#     $env:FLEXLIBS_REQUIRE_LIVE = "1"
#     python -m pytest tests/test_dependency_resolver_live.py -m requires_live_project -q -s
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import pytest

pytestmark = pytest.mark.requires_live_project

# Direct children the resolver deliberately does not follow (no import
# path; see DependencyResolver.ownership_map).
NOT_FOLLOWED = {
    "LexEntry": {
        "LexEntryRef",
        "MoStemMsa",
        "MoInflAffMsa",
        "MoDerivAffMsa",
        "MoUnclassifiedAffixMsa",
        "MoDerivStepMsa",
    },
    "LexSense": {"CmPicture", "LexExtendedNote"},
}

# Graph type -> LCM classes an object of that graph type may really be.
GRAPH_TYPE_CLASSES = {
    "LexSense": {"LexSense"},
    "LexExampleSentence": {"LexExampleSentence"},
    "LexPronunciation": {"LexPronunciation"},
    "LexEtymology": {"LexEtymology"},
    "MoForm": {"MoStemAllomorph", "MoAffixAllomorph", "MoAffixProcess"},
    "PartOfSpeech": {"PartOfSpeech"},
    "CmSemanticDomain": {"CmSemanticDomain"},
    "MoMorphType": {"MoMorphType"},
}

MSA_POS_PROPS = ("PartOfSpeechRA", "FromPartOfSpeechRA", "ToPartOfSpeechRA")


def _guids(objs):
    return {str(o.Guid) for o in objs}


def _alts(project, multistring):
    """{ws_id: text} for every non-empty alternative of an LCM multistring."""
    wsf = project.project.WritingSystemFactory
    out = {}
    for handle in multistring.AvailableWritingSystemIds:
        text = multistring.get_String(handle).Text
        if text:
            out[wsf.GetStrFromWs(handle)] = text
    return out


def _expected_pos(sense):
    """POS reached through the sense's MSA, read independently of the resolver."""
    from flexicon import cast_to_concrete

    msa = sense.MorphoSyntaxAnalysisRA
    if msa is None:
        return set()
    msa = cast_to_concrete(msa)
    return {str(p.Guid) for p in (getattr(msa, n, None) for n in MSA_POS_PROPS) if p is not None}


def _direct_children(obj):
    from flexicon import cast_to_concrete

    return [cast_to_concrete(c) for c in obj.OwnedObjects]


def _all_senses(entry):
    senses = list(entry.SensesOS)
    for s in senses:
        senses.extend(s.SensesOS)
    return senses


class TestDependencyResolverMapsLive:
    @pytest.mark.live_phase("DependencyResolver", "read")
    def test_maps_read_real_objects_and_are_complete(self, sena3_sandbox):
        from flexicon import cast_to_concrete
        from flexicon.sync.dependency_resolver import DependencyResolver

        resolver = DependencyResolver(sena3_sandbox, sena3_sandbox)
        counts = {}
        unfollowed = {"LexEntry": set(), "LexSense": set()}

        def bump(key, n=1):
            counts[key] = counts.get(key, 0) + n

        def check_owned(obj, graph_type):
            owned = resolver.get_owned_objects(obj, graph_type)
            children = _direct_children(obj)
            child_guids = _guids(children)
            for child, child_type in owned:
                # Every owned object really is a direct child, of the declared kind.
                assert str(child.Guid) in child_guids, (graph_type, obj.Guid, child.Guid)
                assert child.ClassName in GRAPH_TYPE_CLASSES[child_type], (child_type, child.ClassName)
                bump(f"{graph_type}->{child_type}")
            # Completeness: any direct child not followed is a documented exclusion.
            followed = _guids(o for o, _ in owned)
            for child in children:
                if str(child.Guid) not in followed:
                    unfollowed[graph_type].add(child.ClassName)
            return owned

        for entry in sena3_sandbox.LexiconAllEntries():
            entry = cast_to_concrete(entry)
            bump("entries")
            for form, form_type in check_owned(entry, "LexEntry"):
                if form_type != "MoForm":
                    continue
                for ref, ref_type in resolver.get_referenced_objects(form, "MoForm"):
                    assert ref.ClassName in GRAPH_TYPE_CLASSES[ref_type], (ref_type, ref.ClassName)
                    bump(f"MoForm->{ref_type}")
            for sense in _all_senses(entry):
                check_owned(sense, "LexSense")
                refs = resolver.get_referenced_objects(sense, "LexSense")
                for ref, ref_type in refs:
                    assert ref.ClassName in GRAPH_TYPE_CLASSES[ref_type], (ref_type, ref.ClassName)
                    bump(f"LexSense->{ref_type}")
                got_pos = _guids(r for r, t in refs if t == "PartOfSpeech")
                got_domains = _guids(r for r, t in refs if t == "CmSemanticDomain")
                assert got_pos == _expected_pos(sense), sense.Guid
                assert got_domains == _guids(sense.SemanticDomainsRC), sense.Guid
                if sense.MorphoSyntaxAnalysisRA is not None:
                    # The MSA itself is never returned as a reference (#933).
                    assert str(sense.MorphoSyntaxAnalysisRA.Guid) not in _guids(r for r, _ in refs)
                    bump(f"msa:{cast_to_concrete(sense.MorphoSyntaxAnalysisRA).ClassName}")

        print(f"[INFO] edge counts: {sorted(counts.items())}")
        print(f"[INFO] direct children not followed: {unfollowed}")

        for graph_type, classes in unfollowed.items():
            assert classes <= NOT_FOLLOWED[graph_type], (graph_type, classes - NOT_FOLLOWED[graph_type])
        # Edges Sena 3 certainly has: the reads work through pythonnet, not just hasattr.
        for edge in (
            "LexEntry->MoForm",
            "LexEntry->LexSense",
            "LexSense->LexExampleSentence",
            "LexSense->PartOfSpeech",
            "LexSense->CmSemanticDomain",
            "MoForm->MoMorphType",
        ):
            assert counts.get(edge, 0) > 0, f"no {edge} edge read from Sena 3: {counts}"


class TestImportWithReferencesLive:
    @pytest.mark.live_phase("HierarchicalImporter", "add")
    def test_import_with_references_brings_pos_not_msa(self, sena3_sandbox, target_sandbox):
        from flexicon import cast_to_concrete
        from flexicon.sync import HierarchicalImporter
        from flexicon.sync.dependency_resolver import DependencyConfig

        target_ws_ids = {ws.Id for ws in target_sandbox.WritingSystems.GetAll()}
        target_guids_before = {
            "pos": _guids(target_sandbox.POS.GetAll()),
            "entries": _guids(target_sandbox.LexiconAllEntries()),
        }

        from flexicon.code.exceptions import FP_ParameterError

        def in_target(guid):
            try:
                target_sandbox.Object(guid)
                return True
            except FP_ParameterError:  # Object() raises for an unknown GUID
                return False

        def candidate(entry):
            """An entry whose senses all have a gloss Target can hold and a top-level POS Target lacks."""
            senses = _all_senses(entry)
            if not senses:
                return None
            pos_objs = []
            for sense in senses:
                if not any(ws in target_ws_ids for ws in _alts(sena3_sandbox, sense.Gloss)):
                    return None
                # Semantic domains are a shared list: only pick senses whose
                # domains Target already has (a missing sub-domain would need
                # its owner; out of scope here, see #953).
                if not all(in_target(str(d.Guid)) for d in sense.SemanticDomainsRC):
                    return None
                # Examples: keep the tree simple -- every example text must fit.
                if any(
                    not any(ws in target_ws_ids for ws in _alts(sena3_sandbox, x.Example)) for x in sense.ExamplesOS
                ):
                    return None
                msa = sense.MorphoSyntaxAnalysisRA
                pos = getattr(cast_to_concrete(msa), "PartOfSpeechRA", None) if msa is not None else None
                if pos is None:
                    return None
                pos = cast_to_concrete(pos)
                if pos.Owner.ClassName != "CmPossibilityList":  # sub-POS: see #953
                    return None
                if not any(ws in target_ws_ids for ws in _alts(sena3_sandbox, pos.Name)):
                    return None
                pos_objs.append(pos)
            new = [p for p in pos_objs if str(p.Guid) not in target_guids_before["pos"]]
            return new or None

        source_entry = None
        for entry in sena3_sandbox.LexiconAllEntries():
            entry = cast_to_concrete(entry)
            new_pos = candidate(entry)
            if new_pos:
                source_entry = entry
                break
        if source_entry is None:
            pytest.fail("Sena 3 has no entry with a top-level POS that Target lacks; pick another source")

        msa_guids = {str(s.MorphoSyntaxAnalysisRA.Guid) for s in _all_senses(source_entry)}
        src_pos = {str(p.Guid): _alts(sena3_sandbox, p.Name) for p in new_pos}
        print(f"[INFO] source entry {source_entry.Guid}; source POS needed {src_pos}; MSAs {msa_guids}")
        print(f"[INFO] target POS before: {len(target_guids_before['pos'])}")

        importer = HierarchicalImporter(sena3_sandbox, target_sandbox)
        result = importer.import_with_dependencies(
            "LexEntry",
            [str(source_entry.Guid)],
            config=DependencyConfig(resolve_references=True),
            validate_references=False,
        )
        print(
            f"[INFO] changes {[(c.object_type, c.object_guid) for c in result.changes]}; "
            f"skipped {result.num_skipped}; errors {[e.error_message for e in result.errors]}"
        )
        assert result.num_errors == 0, [e.error_message for e in result.errors]

        # No MSA was imported as a part of speech.
        assert not msa_guids & {c.object_guid for c in result.changes}
        assert {c.object_type for c in result.changes if c.object_guid in src_pos} == {"PartOfSpeech"}

        # Read back from the LCM: one new POS per needed source POS, with its name.
        pos_after = list(target_sandbox.POS.GetAll())
        new_target_pos = [cast_to_concrete(p) for p in pos_after if str(p.Guid) not in target_guids_before["pos"]]
        new_names = [_alts(target_sandbox, p.Name) for p in new_target_pos]
        print(f"[INFO] target POS after: {len(pos_after)}; new {new_names}")
        assert len(new_target_pos) == len(src_pos), new_names
        for src_names in src_pos.values():
            shared = {ws: t for ws, t in src_names.items() if ws in target_ws_ids}
            assert any(all(n.get(ws) == t for ws, t in shared.items()) for n in new_names), (shared, new_names)

        new_entries = [e for e in target_sandbox.LexiconAllEntries() if str(e.Guid) not in target_guids_before["entries"]]
        assert len(new_entries) == 1, [str(e.Guid) for e in new_entries]
        print(f"[INFO] new target entry {new_entries[0].Guid} senses {new_entries[0].SensesOS.Count}")
