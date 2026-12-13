"""Exercise the public CLI from fresh processes, never the user's store."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "scripts" / "memory.py"


def note(key="export", scope="project", **changes):
    return dict({"key": key, "scope": scope, "lesson": "Compare output with preview",
                 "when": "Export may finish after switching", "evidence": "Fixture A",
                 "tags": "export continuity"}, **changes)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.store = root / "private"
        self.db = self.store / "memory.sqlite3"
        self.a, self.b = root / "a", root / "b"
        for path in (self.a, self.b):
            path.mkdir()
            subprocess.run(["git", "init", "-q", str(path)], check=True)

    def run_cli(self, *args, data=None, cwd=None, fail=False):
        result = subprocess.run(
            [sys.executable, str(CLI), "--store", str(self.store), *args],
            input=json.dumps(data), text=True, cwd=cwd or self.a, capture_output=True,
        )
        if fail:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_new_session_and_scope_boundaries(self):
        self.assertEqual(self.run_cli("recall"), [])
        self.assertFalse(self.store.exists())
        items = [note(), note("rule", "shared"), note("voice", "personal", kind="preference")]
        self.run_cli("save", data=items)
        sub = self.a / "nested"
        sub.mkdir()
        self.assertEqual(len(self.run_cli("recall", cwd=sub)), 3)
        self.assertEqual({n["key"] for n in self.run_cli("recall", cwd=self.b)}, {"rule", "voice"})
        self.assertEqual(self.run_cli("recall", "--scope", "project", cwd=self.b), [])
        if os.name == "posix":
            for path in (self.store, self.db):
                self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_linked_worktree(self):
        other = self.a.parent / "linked"
        subprocess.run(["git", "-c", "user.name=Example", "-c", "user.email=a@example.invalid",
                        "commit", "-qm", "base", "--allow-empty"], cwd=self.a, check=True)
        subprocess.run(["git", "worktree", "add", "-q", "--detach", str(other)],
                       cwd=self.a, check=True)
        self.run_cli("save", data=note())
        self.assertEqual(self.run_cli("recall", cwd=other)[0]["key"], "export")

    def test_correction_replay_and_forget(self):
        first = self.run_cli("save", data=note())
        self.assertEqual(first, self.run_cli("save", data=note()))
        rev = first[0]["revision"]
        replacement = note(lesson="Recheck destination", replaces=rev)
        second = self.run_cli("save", data=replacement)[0]["revision"]
        self.run_cli("save", data=note(lesson="Bad overwrite", replaces=rev), fail=True)
        self.run_cli("forget", "export", rev, fail=True)
        self.run_cli("forget", "export", second, cwd=self.b, fail=True)
        self.assertEqual(self.run_cli("recall")[0]["lesson"], "Recheck destination")
        self.run_cli("forget", "export", second)
        self.assertEqual(self.run_cli("recall"), [])
        self.run_cli("save", data=replacement, fail=True)

    def test_expiry_and_cleanup(self):
        self.run_cli("save", data=note())
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE notes SET expires=?", (datetime.now(timezone.utc).date().isoformat(),))
        self.assertEqual(self.run_cli("recall"), [])
        self.run_cli("save", data=note("next"))
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT name FROM notes").fetchall(), [("next",)])

    def test_concurrent_writers(self):
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda i: self.run_cli("save", data=note(f"item-{i}")), range(8)))
        self.assertEqual(len(self.run_cli("recall", "--limit", "20")), 8)
        self.assertEqual(len(self.run_cli("recall")), 5)

    def test_order_and_bounds(self):
        self.run_cli("save", data=[note("generic"), note("specific", tags="album export")])
        self.assertEqual(self.run_cli("recall", "ALBUM", "export", "--limit", "1")[0]["key"], "specific")
        self.assertEqual(self.run_cli("recall", "absent"), [])
        self.run_cli("recall", "--limit", "500", fail=True)

    def test_lifetime_pagination_and_evidence(self):
        first = self.run_cli("save", data=note(days=60))[0]
        self.run_cli("save", data=note(days=1), fail=True)
        updated = self.run_cli("save", data=note(days=1, replaces=first["revision"]))[0]
        self.assertLess(updated["expires"], first["expires"])
        self.run_cli("save", data=[note("a", evidence="UniqueInput"), note("b")])
        self.assertEqual(self.run_cli("recall", "uniqueinput")[0]["key"], "a")
        self.assertEqual(self.run_cli("recall", "--offset", "2")[0]["key"], "export")
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE notes SET expires='2000-01-01' WHERE name='a'")
        self.assertEqual(self.run_cli("prune"), {"pruned": 1})

    def test_reused_path(self):
        self.run_cli("save", data=note())
        self.a.rename(self.a.parent / "original")
        self.a.mkdir()
        subprocess.run(["git", "init", "-q", str(self.a)], check=True)
        self.assertEqual(self.run_cli("recall"), [])

    def test_invalid_batch_is_atomic(self):
        for bad in [note("other", "shared", kind="campaign"), note("other", "personal"),
                    note("other", days=0), note("other", lesson="x"*501), note("other", raw="log")]:
            self.run_cli("save", data=[note(), bad], fail=True)
            self.assertEqual(self.run_cli("recall"), [])


if __name__ == "__main__":
    unittest.main()
