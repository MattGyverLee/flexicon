#!/usr/bin/env python
"""Helpers for .github/workflows/upstream-api-monitor.yml.

Extracts SIL.LCModel symbols flexicon uses (AST, not grep) and scans new
upstream commits for watch keywords. Intentionally does not grep liblcm C#
sources for type names: many LCM interfaces are source-generated and never
appear as ``public class`` in checked-in .cs files (flexicon#977).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

WATCH_KEYWORDS_RE = re.compile(
    r"\b(breaking|removed|deprecated|obsolete|renamed|replaced)\b",
    re.IGNORECASE,
)

SIL_LC_MODEL_PREFIXES = (
    "SIL.LCModel",
)


def _git(*args: str, cwd: Path) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def resolve_head_sha(liblcm_root: Path) -> str:
    return _git("rev-parse", "HEAD", cwd=liblcm_root).strip()


def read_state_sha(state_file: Path) -> str | None:
    if not state_file.is_file():
        return None
    line = state_file.read_text(encoding="utf-8").splitlines()
    for raw in line:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.lower() == "unknown":
            return None
        return stripped
    return None


def collect_sil_lcmodel_symbols(code_root: Path) -> list[str]:
    """Return sorted unique symbol names imported from SIL.LCModel namespaces."""
    names: set[str] = set()
    for path in sorted(code_root.rglob("*.py")):
        try:
            source = path.read_text(encoding="utf-8")
        except OSError:
            continue
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                if not any(
                    node.module == p or node.module.startswith(p + ".")
                    for p in SIL_LC_MODEL_PREFIXES
                ):
                    continue
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    names.add(alias.name)
    return sorted(names)


def commits_since(
    liblcm_root: Path,
    since_sha: str | None,
    limit: int = 200,
) -> list[tuple[str, str]]:
    """Return (full_sha, subject) for commits after since_sha up to HEAD."""
    if since_sha:
        if not re.fullmatch(r"[0-9a-f]{7,40}", since_sha, re.IGNORECASE):
            raise ValueError(f"Invalid since_sha: {since_sha!r}")
        # Empty range when since_sha is already HEAD.
        log_range = f"{since_sha}..HEAD"
    else:
        # First run or unknown state: do not scan historical window (flexicon#977).
        return []

    try:
        out = _git(
            "log",
            log_range,
            f"--max-count={limit}",
            "--format=%H%x09%s",
            cwd=liblcm_root,
        )
    except subprocess.CalledProcessError:
        return []

    commits: list[tuple[str, str]] = []
    for line in out.splitlines():
        if "\t" not in line:
            continue
        sha, subject = line.split("\t", 1)
        commits.append((sha.strip(), subject.strip()))
    return commits


def find_keyword_watch_commits(
    liblcm_root: Path,
    since_sha: str | None,
) -> list[tuple[str, str]]:
    matched: list[tuple[str, str]] = []
    for sha, subject in commits_since(liblcm_root, since_sha):
        if WATCH_KEYWORDS_RE.search(subject):
            matched.append((sha, subject))
    return matched


def write_deep_api_analysis(
    symbols: list[str],
    liblcm_root: Path,
    out_path: Path,
) -> None:
    lines = [
        "## Deep API Analysis",
        "",
        "### FlexLibs SIL.LCModel symbol usage",
        "",
        "Extracted with AST (imports only), not line grep:",
        "",
        "```",
        *symbols,
        "```",
        "",
        "### Class availability in upstream source",
        "",
        "Not checked in this workflow. Many LCM domain types are emitted by a",
        "Roslyn source generator and do not appear as `public class` in checked-in",
        ".cs files. For contract-level signal use `tests/contract/` on the",
        "self-hosted upstream compatibility job.",
        "",
        "### Recent commits mentioning flexicon symbols (by subject grep)",
        "",
    ]

    relevant_blocks: list[str] = []
    for name in symbols:
        try:
            hits = _git(
                "log",
                "-10",
                "--oneline",
                f"--grep={name}",
                cwd=liblcm_root,
            ).strip()
        except subprocess.CalledProcessError:
            hits = ""
        if hits:
            relevant_blocks.append(f"For symbol `{name}`:\n{hits}")

    if relevant_blocks:
        lines.append("```")
        lines.extend(relevant_blocks)
        lines.append("```")
    else:
        lines.append("No recent commits mention flexicon-used symbols by name.")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_state_sha(state_file: Path, sha: str) -> None:
    header = (
        "# Last upstream liblcm HEAD processed by upstream-api-monitor.yml\n"
        "# Updated automatically by that workflow. Format: full commit SHA on one line.\n"
    )
    state_file.write_text(f"{header}\n{sha}\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_symbols = sub.add_parser("symbols", help="Print SIL.LCModel symbols (one per line)")
    p_symbols.add_argument(
        "--code-root",
        type=Path,
        default=Path("flexicon/code"),
        help="Python tree to scan (default: flexicon/code)",
    )

    p_break = sub.add_parser("breaking", help="List keyword-watch commits since state SHA")
    p_break.add_argument("--liblcm-root", type=Path, required=True)
    p_break.add_argument("--state-file", type=Path, required=True)
    p_break.add_argument(
        "--format",
        choices=("text", "github-actions"),
        default="text",
    )
    p_break.add_argument(
        "--out-json",
        type=Path,
        default=None,
        help="Write matched commits as JSON (for github-script)",
    )

    p_report = sub.add_parser("deep-report", help="Write deep_api_analysis.md")
    p_report.add_argument("--code-root", type=Path, default=Path("flexicon/code"))
    p_report.add_argument("--liblcm-root", type=Path, required=True)
    p_report.add_argument("--out", type=Path, required=True)

    p_state = sub.add_parser("write-state", help="Record processed HEAD in state file")
    p_state.add_argument("--state-file", type=Path, required=True)
    p_state.add_argument("--sha", required=True)

    args = parser.parse_args(argv)

    if args.command == "symbols":
        for name in collect_sil_lcmodel_symbols(args.code_root):
            print(name)
        return 0

    if args.command == "breaking":
        since = read_state_sha(args.state_file)
        matches = find_keyword_watch_commits(args.liblcm_root, since)
        payload = [{"sha": sha, "subject": subject} for sha, subject in matches]
        if args.out_json:
            args.out_json.write_text(json.dumps(payload), encoding="utf-8")
        if args.format == "github-actions":
            print(f"potential_breaking={'true' if matches else 'false'}")
            return 0
        for sha, subject in matches:
            print(f"{sha}\t{subject}")
        return 0

    if args.command == "deep-report":
        symbols = collect_sil_lcmodel_symbols(args.code_root)
        write_deep_api_analysis(symbols, args.liblcm_root, args.out)
        return 0

    if args.command == "write-state":
        write_state_sha(args.state_file, args.sha)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())