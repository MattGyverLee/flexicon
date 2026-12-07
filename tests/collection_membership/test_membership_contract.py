#
#   test_membership_contract.py
#
#   Offline contract for collection membership by HVO (decision record
#   docs/decisions/01-collection-membership.md).
#
#   Platform: Python 3.8+
#   Copyright 2026
#

"""Contract: no hand-rolled collection membership outside Members.

Decision record docs/decisions/01-collection-membership.md (contract step).
Replaces the per-issue source-grep ratchets for HVO membership; their live
gates stay. Pure ``ast``, no FieldWorks needed.
"""

import textwrap

import pytest

from tests.collection_membership import scan_membership as scan


def _rules(source):
    return [item[3] for item in scan.scan_source(textwrap.dedent(source))]


class TestTree:
    def test_no_hand_rolled_membership_outside_members(self):
        remaining, _stale = scan.split_allowlisted(scan.scan_tree())
        lines = [
            f"  - {relpath}:{line} {qualname} [{rule}] {text}"
            for relpath, line, qualname, rule, text in remaining
        ]
        assert not remaining, (
            "Collection membership must go through Members "
            "(BaseOperations._Members / Shared/collection_membership.py), "
            "or be allowlisted with a reason in "
            "tests/collection_membership/scan_membership.py:\n" + "\n".join(lines)
        )

    def test_every_allowlist_entry_still_matches_a_site(self):
        _remaining, stale = scan.split_allowlisted(scan.scan_tree())
        assert not stale, f"Stale allowlist entries; delete them: {stale}"

    def test_every_allowlist_entry_names_a_site_and_a_reason(self):
        for (relpath, qualname, rule), reason in scan.ALLOWLIST.items():
            assert relpath.endswith(".py") and "." in qualname and rule
            assert isinstance(reason, str) and reason.strip()

    def test_members_module_itself_is_not_scanned(self):
        assert "Shared/collection_membership.py" in scan.SKIP_FILES


class TestFlaggedShapes:
    def test_for_loop_hvo_compare(self):
        assert _rules("""
            def f(owner, target_hvo):
                for s in owner.SensesOS:
                    if s.Hvo == target_hvo:
                        return s
        """) == ["hvo-compare"]

    def test_int_wrapped_hvo_compare_over_enumerate(self):
        assert _rules("""
            def f(owner, target_hvo):
                for i, s in enumerate(list(owner.PossibilitiesOS)):
                    if int(s.Hvo) == target_hvo:
                        return i
        """) == ["hvo-compare"]

    def test_getattr_hvo_compare(self):
        assert _rules("""
            def f(seg, old_hvo):
                for i, token in enumerate(seg.AnalysesRS):
                    if getattr(token, "Hvo", None) == old_hvo:
                        return i
        """) == ["hvo-compare"]

    def test_any_generator_hvo_compare(self):
        assert _rules("""
            def f(entry, target_hvo):
                return any(p.Hvo == target_hvo for p in entry.ResearchersRC)
        """) == ["hvo-compare"]

    def test_all_generator_hvo_compare(self):
        assert _rules("""
            def f(entry, target_hvo):
                return all(p.Hvo != target_hvo for p in entry.ResearchersRC)
        """) == ["hvo-compare"]

    def test_comprehension_filter_hvo_compare(self):
        assert _rules("""
            def f(wf, hvo):
                return [a for a in wf.AnalysesOC if a.Hvo == hvo]
        """) == ["hvo-compare"]

    def test_remove_on_collection_attribute(self):
        assert _rules("""
            def f(owner, x):
                owner.SensesOS.Remove(x)
        """) == ["remove"]

    def test_indexof_on_collection_attribute(self):
        assert _rules("""
            def f(owner, x):
                return owner.SensesOS.IndexOf(x)
        """) == ["indexof"]

    def test_contains_on_collection_attribute(self):
        assert _rules("""
            def f(owner, x):
                return owner.SemanticDomainsRC.Contains(x)
        """) == ["contains"]

    def test_in_collection_attribute(self):
        assert _rules("""
            def f(owner, x):
                return x in owner.ComponentLexemesRS
        """) == ["in"]

    def test_not_in_collection_attribute(self):
        assert _rules("""
            def f(owner, x):
                return x not in owner.MorphoSyntaxAnalysesOC
        """) == ["in"]

    def test_violation_reports_qualified_name(self):
        found = scan.scan_source(textwrap.dedent("""
            class LexOps:
                def Delete(self, owner, x):
                    owner.SensesOS.Remove(x)
        """), "Lexicon/LexOps.py")
        assert [(f[0], f[2], f[3]) for f in found] == [
            ("Lexicon/LexOps.py", "LexOps.Delete", "remove")
        ]


class TestNotFlagged:
    @pytest.mark.parametrize("source", [
        # Members reads and writes
        """
        def f(self, owner, x):
            members = self._Members(owner, "SensesOS")
            if members.contains(x):
                members.remove(members.require(x))
            return members.index_of(x), members.get(x)
        """,
        # Adding and inserting by object is correct
        """
        def f(owner, x):
            owner.SensesOS.Add(x)
            owner.SensesOS.Insert(0, x)
        """,
        # Comparing an atomic reference of the member is not membership
        """
        def f(sense, msa):
            for s in sense.SensesOS:
                if s.MorphoSyntaxAnalysisRA.Hvo == msa.Hvo:
                    return s
        """,
        # Keying by HVO without comparing
        """
        def f(entry):
            return {s.Hvo: s for s in entry.SensesOS}
        """,
        # Python lists are not LCM collections
        """
        def f(results, x):
            results.remove(x)
            return x in results
        """,
    ])
    def test_shape_is_not_flagged(self, source):
        assert _rules(source) == []
