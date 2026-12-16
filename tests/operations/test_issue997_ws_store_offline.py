#
#   test_issue997_ws_store_offline.py
#
#   Offline coverage for issue #997: ExistsInStore / _GetWSByTag and
#   GetMultiStringDict(read) must see the LDML store
#   (WritingSystemManager.WritingSystems), not only
#   ServiceLocator.WritingSystems.AllWritingSystems.
#
#   Platform: Python 3
#   Copyright 2026
#

from unittest.mock import Mock

from flexicon.code.FLExProject import FLExProject
from flexicon.code.System.WritingSystemOperations import WritingSystemOperations


class _FakeWS:
    def __init__(self, tag, handle):
        self.Id = tag
        self.Handle = handle


class _FakeMultiString:
    def __init__(self, by_handle):
        self._by_handle = by_handle

    def get_String(self, handle):
        return self._by_handle.get(handle)


def _make_project_with_store_divergence():
    """Active union is en+etu; store also holds inactive fr (issue #997)."""
    en = _FakeWS("en", 1)
    etu = _FakeWS("etu", 2)
    fr = _FakeWS("fr", 3)
    active = [en, etu]
    store = [en, etu, fr]

    inner = Mock()
    inner.ServiceLocator.WritingSystems.AllWritingSystems = active
    inner.ServiceLocator.WritingSystemManager.WritingSystems = store

    project = Mock(spec=FLExProject)
    project.project = inner
    project.writeEnabled = True
    project.lp.CurVernWss = "etu"
    project.lp.CurAnalysisWss = "en"

    ws_ops = WritingSystemOperations(project)
    project.WritingSystems = ws_ops
    return project, ws_ops, fr


class TestIssue997ExistsInStore:
    def test_inactive_ldml_tag_is_in_store(self):
        _, ops, _ = _make_project_with_store_divergence()
        assert ops.ExistsInStore("fr") is True
        assert ops.Exists("fr") is False

    def test_get_all_in_store_includes_inactive(self):
        _, ops, _ = _make_project_with_store_divergence()
        tags = {ws.Id for ws in ops.GetAllInStore()}
        assert tags == {"en", "etu", "fr"}
        active_tags = {ws.Id for ws in ops.GetAll()}
        assert active_tags == {"en", "etu"}


class TestIssue997GetMultiStringDict:
    @staticmethod
    def _bind_get_multi_string_dict(project):
        project.GetMultiStringDict = FLExProject.GetMultiStringDict.__get__(
            project, FLExProject
        )

    def test_default_reads_active_only(self, monkeypatch):
        class _Ts:
            def __init__(self, text):
                self.Text = text

        monkeypatch.setattr(
            "flexicon.code.FLExProject.ITsString",
            lambda raw: raw if hasattr(raw, "Text") else _Ts(raw),
        )
        monkeypatch.setattr(
            "flexicon.code.FLExProject.normalize_text",
            lambda t: t or "",
        )
        project, _, _ = _make_project_with_store_divergence()
        self._bind_get_multi_string_dict(project)
        multi = _FakeMultiString({1: "hello", 2: "etu-text", 3: "bonjour"})
        result = project.GetMultiStringDict(multi)
        assert "fr" not in result
        assert result.get("en") == "hello"

    def test_include_stored_inactive_reads_store(self, monkeypatch):
        class _Ts:
            def __init__(self, text):
                self.Text = text

        monkeypatch.setattr(
            "flexicon.code.FLExProject.ITsString",
            lambda raw: raw if hasattr(raw, "Text") else _Ts(raw),
        )
        monkeypatch.setattr(
            "flexicon.code.FLExProject.normalize_text",
            lambda t: t or "",
        )
        project, _, _ = _make_project_with_store_divergence()
        self._bind_get_multi_string_dict(project)
        multi = _FakeMultiString({1: "hello", 2: "etu-text", 3: "bonjour"})
        result = project.GetMultiStringDict(multi, include_stored_inactive=True)
        assert result["fr"] == "bonjour"