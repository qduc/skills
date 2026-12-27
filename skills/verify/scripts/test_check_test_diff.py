#!/usr/bin/env python3
"""Real git-subprocess integration tests for check_test_diff.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_test_diff.py"


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def run_checker(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCheckTestDiff(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init")
        git(self.repo, "config", "user.email", "test@example.com")
        git(self.repo, "config", "user.name", "Test User")
        (self.repo / "app.py").write_text("def add(a, b):\n    return a + b\n")
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "test_app.py").write_text(
            "def test_add():\n    assert 1 + 1 == 2\n"
        )
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-m", "init")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_clean_test_diff_passes(self) -> None:
        test_file = self.repo / "tests" / "test_app.py"
        test_file.write_text(
            "def test_add():\n    assert 1 + 1 == 2\n\n"
            "def test_sub():\n    assert 3 - 1 == 2\n"
        )
        proc = run_checker(self.repo, "--fail-on-findings")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("No mock/change-detector findings", proc.stdout)

    def test_flags_mock_boundary_and_call_count_in_staged_diff(self) -> None:
        test_file = self.repo / "tests" / "test_app.py"
        test_file.write_text(
            "from unittest.mock import patch\n\n"
            "@patch('app.db.query')\n"
            "def test_query(mock_q):\n"
            "    mock_q.assert_called_once_with('SELECT 1')\n"
        )
        git(self.repo, "add", "tests/test_app.py")

        proc = run_checker(self.repo, "--staged", "--fail-on-findings", "--json")
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        categories = {item["category"] for item in payload["findings"]}
        self.assertEqual(categories, {"mock-boundary", "call-count-or-spy"})
        self.assertTrue(
            all(item["file"] == "tests/test_app.py" for item in payload["findings"])
        )

    def test_ignores_non_test_files_and_allow_marker(self) -> None:
        (self.repo / "app.py").write_text(
            "def add(a, b):\n    # jest.mock('db') in production comment\n    return a + b\n"
        )
        (self.repo / "tests" / "test_app.py").write_text(
            "def test_clock(monkeypatch):\n"
            "    monkeypatch.setattr('time.time', lambda: 0)  # verify-allow-mock: deterministic clock\n"
        )
        proc = run_checker(self.repo, "--fail-on-findings")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_range_mode_across_commits_and_js_spec(self) -> None:
        spec = self.repo / "client.test.ts"
        spec.write_text(
            "vi.mock('./http');\n"
            "expect(fetchSpy).toHaveBeenCalledTimes(1);\n"
        )
        git(self.repo, "add", "client.test.ts")
        git(self.repo, "commit", "-m", "add mocked spec")

        proc = run_checker(self.repo, "--range", "HEAD~1..HEAD", "--fail-on-findings")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("client.test.ts:1: [mock-boundary]", proc.stdout)
        self.assertIn("client.test.ts:2: [call-count-or-spy]", proc.stdout)

    def test_invalid_git_range_exits_2(self) -> None:
        proc = run_checker(self.repo, "--range", "nonexistent-ref..HEAD")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("error:", proc.stderr)


if __name__ == "__main__":
    unittest.main()
