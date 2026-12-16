"""Offline tests for .github/scripts/upstream_api_monitor.py (flexicon#977)."""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path
from unittest.mock import patch

import pytest

_SCRIPTS = Path(__file__).resolve().parents[1] / ".github" / "scripts"
sys.path.insert(0, str(_SCRIPTS))

from upstream_api_monitor import (  # noqa: E402
    WATCH_KEYWORDS_RE,
    collect_sil_lcmodel_symbols,
    commits_since,
    find_keyword_watch_commits,
    read_state_sha,
)


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content), encoding="utf-8")


def test_watch_keywords_match_obsolete_not_ci_head_only():
    assert WATCH_KEYWORDS_RE.search("Remove obsolete MSBuild wrapper scripts")
    assert not WATCH_KEYWORDS_RE.search("Run only net8.0 tests on the Linux CI job")


def test_collect_symbols_ignores_grep_junk(tmp_path: Path):
    _write(
        tmp_path / "flexicon/code/sample.py",
        """
        from SIL.LCModel import ILexEntry, LexEntry
        # not a symbol: ( so they
        from SIL.LCModel.Core.KernelInterfaces import ITextFactory
        """,
    )
    names = collect_sil_lcmodel_symbols(tmp_path / "flexicon/code")
    assert names == ["ILexEntry", "ITextFactory", "LexEntry"]


def test_read_state_unknown_is_none(tmp_path: Path):
    state = tmp_path / "last-api-monitor-sha.txt"
    state.write_text("# comment\nunknown\n", encoding="utf-8")
    assert read_state_sha(state) is None


def test_commits_since_unknown_state_returns_empty(tmp_path: Path):
    assert commits_since(tmp_path, None) == []


def test_commits_since_and_keyword_watch_use_git_log_range(tmp_path: Path):
    base = "a" * 40
    log_out = (
        f"{'b' * 40}\tRun only net8.0 tests on the Linux CI job\n"
        f"{'c' * 40}\tRemove obsolete MSBuild wrapper scripts\n"
    )

    def fake_git(*args: str, cwd: Path) -> str:
        assert args[:3] == ("log", f"{base}..HEAD", "--max-count=200")
        return log_out

    with patch("upstream_api_monitor._git", side_effect=fake_git):
        found = commits_since(tmp_path, base)
        assert len(found) == 2
        matches = find_keyword_watch_commits(tmp_path, base)
        assert len(matches) == 1
        assert matches[0][0] == "c" * 40
        assert "obsolete" in matches[0][1].lower()