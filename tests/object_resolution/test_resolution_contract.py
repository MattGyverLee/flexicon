#
#   test_resolution_contract.py
#
#   Offline contract for typed object resolution (decision record
#   docs/decisions/02-typed-object-resolution.md).
#
#   Platform: Python 3.8+
#   Copyright 2026
#

"""Contract: no private resolvers or direct casts outside object_resolution.

Decision record docs/decisions/02-typed-object-resolution.md (contract
step). Replaces the per-issue source-grep ratchets for resolvers and casts;
their live gates stay. Pure ``ast``, no FieldWorks needed.
"""

import textwrap

import pytest

from tests.object_resolution import scan_resolution as scan


def _sites(source):
    return [(item[3], item[4]) for item in scan.scan_source(textwrap.dedent(source))]


class TestTree:
    def test_no_private_resolver_or_direct_cast_outside_the_module(self):
        remaining, _stale = scan.split_allowlisted(scan.scan_tree())
        lines = [
            f"  - {relpath}:{line} {qualname} [{rule}] {text}"
            for relpath, line, qualname, rule, _what, text in remaining
        ]
        assert not remaining, (
            "Resolve objects with self._Resolve(x, \"<LcmClass>\") and cast "
            "with concrete() / is_a() from Shared/object_resolution.py, or "
            "allowlist the site with a reason in "
            "tests/object_resolution/scan_resolution.py:\n" + "\n".join(lines)
        )

    def test_every_allowlist_entry_still_matches_a_site(self):
        _remaining, stale = scan.split_allowlisted(scan.scan_tree())
        assert not stale, f"Stale allowlist entries; delete them: {stale}"

    def test_every_allowlist_entry_names_a_site_and_a_reason(self):
        for (relpath, qualname, what), reason in scan.ALLOWLIST.items():
            assert relpath.endswith(".py") and "." in qualname and what
            assert isinstance(reason, str) and reason.strip()
            assert "\n" not in reason

    def test_resolution_module_itself_is_not_scanned(self):
        assert "Shared/object_resolution.py" in scan.SKIP_FILES


class TestFlaggedShapes:
    def test_private_resolve_method(self):
        assert _sites("""
            class Ops:
                def __ResolveObject(self, x):
                    return x
        """) == [("resolver", "resolver")]

    def test_private_get_object_method(self):
        assert _sites("""
            class Ops:
                def __GetIndexObject(self, x):
                    return x
        """) == [("resolver", "resolver")]

    def test_cast_to_concrete_call(self):
        assert _sites("""
            def f(x):
                return cast_to_concrete(x)
        """) == [("cast", "cast_to_concrete")]

    def test_qualified_cast_to_concrete_call(self):
        assert _sites("""
            def f(x):
                return lcm_casting.cast_to_concrete(x)
        """) == [("cast", "cast_to_concrete")]

    def test_interface_cast(self):
        assert _sites("""
            def f(x):
                return ILexEntry(x)
        """) == [("cast", "ILexEntry")]

    def test_interface_cast_of_project_object(self):
        assert _sites("""
            def f(self, hvo):
                return ILexSense(self.project.Object(hvo))
        """) == [("cast", "ILexSense")]

    def test_resolver_with_casts_reports_each_site(self):
        assert sorted(_sites("""
            class Ops:
                def __ResolveObject(self, x):
                    if isinstance(x, int):
                        return IScrBook(self.project.Object(x))
                    return IScrBook(x)
        """)) == [("cast", "IScrBook"), ("cast", "IScrBook"),
                    ("resolver", "resolver")]

    def test_site_reports_qualified_name(self):
        found = scan.scan_source(textwrap.dedent("""
            class LexOps:
                def Delete(self, x):
                    ILexEntry(x).Delete()
        """), "Lexicon/LexOps.py")
        assert [(f[0], f[2], f[3], f[4]) for f in found] == [
            ("Lexicon/LexOps.py", "LexOps.Delete", "cast", "ILexEntry")
        ]

    def test_allowlist_matches_by_path_qualname_and_target(self):
        found = scan.scan_source(textwrap.dedent("""
            class Ops:
                def F(self, x):
                    return IFsClosedFeature(x), ILexEntry(x)
        """), "Grammar/Ops.py")
        allow = {("Grammar/Ops.py", "Ops.F", "IFsClosedFeature"): "reason"}
        remaining, stale = scan.split_allowlisted(found, allow)
        assert [r[4] for r in remaining] == ["ILexEntry"]
        assert stale == []

    def test_unused_allowlist_entry_is_stale(self):
        allow = {("Grammar/Ops.py", "Ops.Gone", "IFsClosedFeature"): "reason"}
        _remaining, stale = scan.split_allowlisted([], allow)
        assert stale == [("Grammar/Ops.py", "Ops.Gone", "IFsClosedFeature")]


class TestNotFlagged:
    @pytest.mark.parametrize("source", [
        # The resolution API itself
        """
        def f(self, x):
            obj = self._Resolve(x, "LexEntry")
            if is_a(obj.Owner.ClassName, "LexEntry"):
                return concrete(obj.Owner)
        """,
        # Strings, text properties and metadata are not LCM object casts
        """
        def f(self, x):
            text = ITsString(x.Form.BestVernacularAlternative).Text
            mdc = IFwMetaDataCacheManaged(self.project.MetaDataCacheAccessor)
            return text, IMultiString(x.Comment)
        """,
        # Services, factories and repositories are passed, not called on x
        """
        def f(self):
            factory = self.project.ServiceLocator.GetService(ILexEntryFactory)
            return factory.Create()
        """,
        # isinstance against an interface is not a cast
        """
        def f(x):
            return isinstance(x, ILexEntry)
        """,
        # Single-underscore and public names are not private resolvers
        """
        class Ops:
            def _ResolveWS(self, ws):
                return ws

            def ResolveObject(self, x):
                return x
        """,
    ])
    def test_shape_is_not_flagged(self, source):
        assert _sites(source) == []
