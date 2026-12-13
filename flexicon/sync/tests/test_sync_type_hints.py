"""
Regression tests: sync annotations resolve under typing.get_type_hints()

SyncResult.add_change / add_error annotate with the quoted names
"SyncChange" / "SyncError", and DiffEngine.compare with "MatchStrategy".
get_type_hints() evaluates those strings in the module's globals, so the
names must be importable at runtime -- an `if TYPE_CHECKING:` guard
satisfies ruff F821 but still raises NameError here.

Platform: Python.NET, FieldWorks 9+
Copyright: FlexTools Development Team
"""

import typing

from flexicon.sync.diff import DiffEngine
from flexicon.sync.engine import SyncResult
from flexicon.sync.match_strategies import MatchStrategy
from flexicon.sync.merge_ops import SyncChange, SyncError


class TestSyncTypeHints:
    """typing.get_type_hints() resolves every sync annotation."""

    def test_sync_result_add_change_hints_resolve(self):
        hints = typing.get_type_hints(SyncResult.add_change)
        assert hints["change"] is SyncChange

    def test_sync_result_add_error_hints_resolve(self):
        hints = typing.get_type_hints(SyncResult.add_error)
        assert hints["error"] is SyncError

    def test_diff_engine_compare_hints_resolve(self):
        hints = typing.get_type_hints(DiffEngine.compare)
        assert hints["match_strategy"] is MatchStrategy
