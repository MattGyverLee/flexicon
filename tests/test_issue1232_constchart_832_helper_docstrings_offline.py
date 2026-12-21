"""Offline ratchet for #1232: no false 4.14.0 dependent-clause helper in Ops docstrings."""

from pathlib import Path
import unittest

_REPO_ROOT = Path(__file__).resolve().parents[1]
_OPS = (
    _REPO_ROOT
    / "flexicon"
    / "code"
    / "Discourse"
    / "ConstChartClauseMarkerOperations.py"
)

_FALSE_PROMISE_FRAGMENTS = (
    "planned for 4.14.0",
    "helper arrives (planned for 4.14.0)",
    "Until the FLEx-faithful helper arrives",
)


class TestIssue1232ConstChart832HelperDocstringsOffline(unittest.TestCase):
    def test_const_chart_clause_marker_ops_docstrings_no_4140_helper_promise(self):
        text = _OPS.read_text(encoding="utf-8")
        for fragment in _FALSE_PROMISE_FRAGMENTS:
            self.assertNotIn(
                fragment,
                text,
                msg=(
                    "ConstChartClauseMarkerOperations still promises a 4.14.0 "
                    f"helper ({fragment!r}); see issue #1232 / #832."
                ),
            )
        self.assertEqual(
            text.count("There is no Operations helper"),
            2,
            msg="AddDependentClause and InsertDependentClause must each document no 4.14.0 helper",
        )


if __name__ == "__main__":
    unittest.main()