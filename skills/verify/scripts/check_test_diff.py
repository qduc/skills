#!/usr/bin/env python3
"""Flag newly added mock-boundary and call-count patterns in git test diffs.

Usage:
    python3 check_test_diff.py [--staged | --range REVSPEC] [--repo DIR]
                               [--fail-on-findings] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TEST_DIR_NAMES = {"test", "tests", "__tests__", "spec", "specs"}
TEST_FILE_RE = re.compile(
    r"(^test_.*|.*_test\.[^/]+|.*\.(test|spec)\.[^/]+|.*Test\.[^/]+)$"
)

ALLOW_MARKER = "verify-allow-mock:"

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "mock-boundary",
        re.compile(
            r"\b(?:jest|vi)\.(?:mock|doMock|spyOn)\s*\("
            r"|\bsinon\.(?:stub|mock|fake)\s*\("
            r"|\b(?:unittest\.mock\.)?(?:patch|MagicMock|AsyncMock)\b"
            r"|@patch\b"
            r"|\bmonkeypatch\.setattr\s*\("
            r"|\bgomock\.NewController\b"
        ),
    ),
    (
        "call-count-or-spy",
        re.compile(
            r"\btoHaveBeenCalled(?:Times|With|LastCalledWith|NthCalledWith)?\s*\("
            r"|\bassert_called(?:_once|_with|_once_with|_any_call)?\s*\("
            r"|\.call_count\b"
        ),
    ),
]

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def is_test_file(rel_path: str) -> bool:
    path = Path(rel_path)
    if any(part in TEST_DIR_NAMES for part in path.parts[:-1]):
        return True
    return bool(TEST_FILE_RE.match(path.name))


def scan_diff(diff_text: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    current_file: str | None = None
    in_test_file = False
    new_line = 0

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ "):
            target = raw_line[4:].strip()
            if target == "/dev/null":
                current_file = None
                in_test_file = False
            else:
                current_file = target[2:] if target.startswith("b/") else target
                in_test_file = is_test_file(current_file)
            continue

        if raw_line.startswith("@@ "):
            match = HUNK_RE.match(raw_line)
            if match:
                new_line = int(match.group(1))
            continue

        if not in_test_file or current_file is None:
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            added = raw_line[1:]
            if ALLOW_MARKER not in added:
                for category, pattern in PATTERNS:
                    if pattern.search(added):
                        findings.append(
                            {
                                "file": current_file,
                                "line": new_line,
                                "category": category,
                                "text": added.strip(),
                            }
                        )
            new_line += 1
        elif not raw_line.startswith("-"):
            new_line += 1

    return findings


def run_git_diff(repo: str | None, staged: bool, rev_range: str | None) -> str:
    cmd = ["git"]
    if repo:
        cmd.extend(["-C", repo])
    cmd.extend(["diff", "--no-color", "-U0"])
    if staged:
        cmd.append("--cached")
    elif rev_range:
        cmd.append(rev_range)

    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        err = result.stderr.strip() or f"git diff exited with code {result.returncode}"
        print(f"error: {err}", file=sys.stderr)
        sys.exit(2)
    return result.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Flag newly added mock-boundary and call-count patterns in test diffs."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--staged", action="store_true", help="Inspect staged changes.")
    mode.add_argument(
        "--range",
        dest="rev_range",
        help="Inspect a git revision range (e.g., origin/main...HEAD).",
    )
    parser.add_argument("--repo", help="Path to git repository (defaults to cwd).")
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="Exit with status 1 if any findings are reported.",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Emit findings as JSON.",
    )
    args = parser.parse_args(argv)

    diff_text = run_git_diff(args.repo, args.staged, args.rev_range)
    findings = scan_diff(diff_text)

    if args.as_json:
        print(json.dumps({"count": len(findings), "findings": findings}, indent=2))
    elif findings:
        for item in findings:
            print(
                f"{item['file']}:{item['line']}: [{item['category']}] {item['text']}"
            )
        print(
            f"\nFound {len(findings)} potential mock-boundary / change-detector pattern(s) in test diff."
        )
    else:
        print("No mock/change-detector findings in test diff.")

    if args.fail_on_findings and findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
