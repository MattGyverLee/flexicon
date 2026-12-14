#
#   test_fx01_transaction_phoneme_live.py
#
#   Class: TestTransactionUndoableLive, TestPhonemeCreateCodeLive
#          Live LCM verification that
#            * FLExProject.Transaction() opens a real unit of work in
#              undoable mode (commit on clean exit, rollback on exception),
#            * Phonemes.Create() gives the new phoneme a code equal to the
#              representation.
#
#   Runs against a throwaway blank project created in a temp directory
#   (LcmCache.CreateCacheWithNewBlankLangProj); no real project is opened.
#
#   Platform: Python.NET
#             FieldWorks Version 9+
#
#   Copyright 2026
#

import os
import shutil
import tempfile

import pytest

pytestmark = pytest.mark.requires_live_project


def _create_blank_project(projects_dir, name):
    """Create an empty project under ``projects_dir``; return its .fwdata path."""
    from flexicon.code import FLExLCM  # noqa: F401  (loads the FW assemblies)
    from flexicon.code.headless_ui import HeadlessLcmUI
    from SIL.FieldWorks import ProjectId
    from SIL.FieldWorks.Common.FwUtils import FwDirectoryFinder
    from SIL.LCModel import IocHelpers, IUndoStackManager, LcmCache, LcmFileHelper, LcmSettings
    from SIL.LCModel.Core.Text import TsStringUtils
    from SIL.LCModel.Infrastructure import NonUndoableUnitOfWorkHelper
    from System import Action

    path = os.path.join(projects_dir, name, name + LcmFileHelper.ksFwDataXmlFileExtension)
    os.makedirs(os.path.dirname(path))
    settings = LcmSettings()
    settings.DisableDataMigration = True
    cache = LcmCache.CreateCacheWithNewBlankLangProj(
        ProjectId(path), "en", "en", "en", HeadlessLcmUI(),
        FwDirectoryFinder.LcmDirectories, settings,
    )
    try:
        # A blank cache writes nothing until a unit of work commits.
        def commit_name():
            ws = cache.DefaultAnalWs
            cache.LangProject.Description.set_String(ws, TsStringUtils.MakeString(name, ws))

        NonUndoableUnitOfWorkHelper.Do(cache.ActionHandlerAccessor, Action(commit_name))
        IocHelpers.GetInstance[IUndoStackManager](cache.ServiceLocator).Save()
    finally:
        cache.Dispose()
    return path


@pytest.fixture
def scratch_project():
    """Yield a factory ``open(undoable) -> FLExProject`` on a fresh blank project."""
    import flexicon
    from flexicon import FLExProject

    flexicon.FLExInitialize()
    root = tempfile.mkdtemp(prefix="fx01_scratch_")
    opened = []
    try:
        path = _create_blank_project(root, "Fx01Scratch")

        def open_project(undoable):
            project = FLExProject()
            project.OpenProject(path, writeEnabled=True, undoable=undoable)
            opened.append(project)
            return project

        yield open_project
    finally:
        for project in opened:
            try:
                project.CloseProject()
            except Exception:
                pass
        shutil.rmtree(root, ignore_errors=True)


def _description(project):
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    lp = project.lp
    ws = project.project.DefaultAnalWs
    return ITsString(lp.Description.get_String(ws)).Text or ""


def _set_description_raw(project, text):
    from SIL.LCModel.Core.Text import TsStringUtils

    ws = project.project.DefaultAnalWs
    project.lp.Description.set_String(ws, TsStringUtils.MakeString(text, ws))


def _code_texts(project, phoneme):
    """Read each IPhCode's representation straight from the LCM."""
    from SIL.LCModel.Core.KernelInterfaces import ITsString

    ws = project.project.DefaultVernWs
    return [ITsString(c.Representation.get_String(ws)).Text for c in phoneme.CodesOS]


class TestTransactionUndoableLive:
    def test_clean_exit_commits_one_undoable_task(self, scratch_project):
        project = scratch_project(undoable=True)
        handler = project.project.ActionHandlerAccessor
        before = _description(project)
        undo_count = handler.UndoableSequenceCount

        # A raw LCM write: before the fix this raised InvalidOperationException
        # ("Not in the right state to register a change") in undoable mode.
        with project.Transaction("fx01 commit"):
            _set_description_raw(project, "fx01 committed")

        assert handler.CurrentDepth == 0
        assert _description(project) == "fx01 committed"
        assert before != "fx01 committed"
        assert handler.UndoableSequenceCount == undo_count + 1
        assert handler.CanUndo()

        project.Undo()
        assert _description(project) == before

    def test_exception_rolls_back_and_reraises(self, scratch_project):
        project = scratch_project(undoable=True)
        handler = project.project.ActionHandlerAccessor
        before = _description(project)
        undo_count = handler.UndoableSequenceCount

        with pytest.raises(RuntimeError, match="boom"):
            with project.Transaction("fx01 rollback"):
                _set_description_raw(project, "fx01 should vanish")
                assert _description(project) == "fx01 should vanish"
                raise RuntimeError("boom")

        assert handler.CurrentDepth == 0
        assert _description(project) == before
        assert handler.UndoableSequenceCount == undo_count

    def test_nested_transactions_join_outer_unit_of_work(self, scratch_project):
        project = scratch_project(undoable=True)
        handler = project.project.ActionHandlerAccessor
        before = _description(project)

        with pytest.raises(RuntimeError, match="outer"):
            with project.Transaction("outer"):
                with project.Transaction("inner"):
                    _set_description_raw(project, "fx01 inner")
                raise RuntimeError("outer")

        assert handler.CurrentDepth == 0
        assert _description(project) == before


class TestPhonemeCreateCodeLive:
    def _ensure_phoneme_set(self, project):
        """A blank project has no phoneme set; add one with raw LCM."""
        from SIL.LCModel import IPhPhonemeSetFactory

        phon_data = project.lp.PhonologicalDataOA
        if phon_data.PhonemeSetsOS.Count == 0:
            sl = project.project.ServiceLocator
            with project.Transaction("fx01 phoneme set"):
                phon_data.PhonemeSetsOS.Add(sl.GetService(IPhPhonemeSetFactory).Create())

    @pytest.mark.parametrize("undoable", [True, False])
    def test_create_gives_phoneme_a_code_equal_to_representation(self, scratch_project, undoable):
        project = scratch_project(undoable=undoable)
        self._ensure_phoneme_set(project)

        phoneme = project.Phonemes.Create("t")

        # Re-query through the project, not the object just returned.
        found = project.Phonemes.Find("t")
        assert found is not None
        codes = _code_texts(project, found)
        assert codes == ["t"]
        assert phoneme.Guid == found.Guid

    def test_create_leaves_no_placeholder_code(self, scratch_project):
        project = scratch_project(undoable=True)
        self._ensure_phoneme_set(project)

        phoneme = project.Phonemes.Create("k")

        codes = _code_texts(project, phoneme)
        assert "***" not in codes
        assert len(codes) == 1

    def test_further_allophones_are_added_after_the_default_code(self, scratch_project):
        project = scratch_project(undoable=True)
        self._ensure_phoneme_set(project)

        phoneme = project.Phonemes.Create("p")
        project.Phonemes.AddCode(phoneme, "pʰ")

        codes = _code_texts(project, phoneme)
        assert codes == ["p", "pʰ"]
