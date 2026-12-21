"""Offline ratchet for #1241: no false 4.14.0 audio API promise in ExampleOperations."""

from pathlib import Path
import unittest

_REPO_ROOT = Path(__file__).resolve().parents[1]
_OPS = _REPO_ROOT / "flexicon" / "code" / "Lexicon" / "ExampleOperations.py"

_FALSE_PROMISE_FRAGMENTS = (
    "are planned for 4.14.0",
    "Dedicated audio methods are planned for 4.14.0",
    "planned for 4.14.0 as additive",
)


class TestIssue1241Example831WithdrawalOffline(unittest.TestCase):
    def test_withdrawal_constant_bans_false_4140_helper_promise(self):
        text = _OPS.read_text(encoding="utf-8")
        for fragment in _FALSE_PROMISE_FRAGMENTS:
            self.assertNotIn(
                fragment,
                text,
                msg=f"ExampleOperations still contains false promise: {fragment!r}",
            )
        self.assertIn("No dedicated audio methods", text)
        self.assertIn("ship in 4.14.0", text)
        self.assertNotIn("are planned for 4.14.0", text)