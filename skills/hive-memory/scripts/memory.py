#!/usr/bin/env python3
"""Local, scoped campaign notes. Python 3.9+, standard library only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

LIFETIME = {"project": 180, "shared": 365, "personal": 365}
FIELDS = {"lesson": 500, "when": 250, "evidence": 400, "tags": 120}
KEY = re.compile(r"[a-z0-9][a-z0-9.-]{0,63}")


def project_id(root):
    """Use the common Git directory across worktrees, otherwise the given folder."""
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Choose a project directory")
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--git-common-dir"], cwd=root, capture_output=True,
            text=True, timeout=4,
            env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
        )
        if result.returncode == 0:
            root = (root / result.stdout.rstrip("\r\n")).resolve()
    except FileNotFoundError:
        pass
    return "project-" + hashlib.sha256(os.fsencode(root) + b"\0" + str(root.stat().st_ino).encode()).hexdigest()[:20]


def connect(folder, action):
    write = action != "recall"
    if not folder.is_absolute() or folder.is_symlink():
        raise ValueError("Use an absolute, private storage directory")
    db = folder / "memory.sqlite3"
    if action != "save" and not db.exists():
        return None
    if write:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    for path in (folder, db):
        if path.is_symlink():
            raise ValueError("Refusing a symlinked memory store")
        if os.name == "posix" and path.exists():
            st = path.stat()
            if st.st_uid != os.getuid() or st.st_mode & 0o077:
                raise ValueError("Memory directory and file must be private to the user")
    if write:
        con = sqlite3.connect(db, timeout=10)
        con.execute("PRAGMA secure_delete=ON")
        con.execute("""CREATE TABLE IF NOT EXISTS notes (
            scope TEXT, name TEXT, revision TEXT, saved TEXT, expires TEXT, data TEXT,
            PRIMARY KEY (scope, name))""")
    else:
        con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def normalize(entry, project, today):
    if not isinstance(entry, dict):
        raise ValueError("Expected a JSON object per note")
    unknown = set(entry) - set(FIELDS) - {"scope", "key", "kind", "days", "replaces"}
    if unknown:
        raise ValueError("Unexpected fields. See SKILL.md for the note format")
    scope = entry.get("scope", "project")
    key = entry.get("key")
    if scope not in LIFETIME or not isinstance(key, str) or not KEY.fullmatch(key):
        raise ValueError("Use a valid scope and a short lowercase key")
    kind = entry.get("kind", "observation")
    if scope == "personal":
        if kind != "preference":
            raise ValueError("Personal notes must be explicit preferences")
    elif kind not in ("observation", "hypothesis", "campaign"):
        raise ValueError("Unknown kind")
    if kind == "campaign" and scope != "project":
        raise ValueError("Campaign details belong to the project")
    days = entry.get("days", LIFETIME[scope])
    if type(days) is not int or not 1 <= days <= 365:
        raise ValueError("Use 1 to 365 days")
    data = {"kind": kind}
    for field, size in FIELDS.items():
        value = entry.get(field)
        if not isinstance(value, str) or not value.strip() or len(value) > size:
            raise ValueError(f"Supply {field} as text up to {size} characters")
        data[field] = " ".join(value.split())
    return (project if scope == "project" else scope, key, secrets.token_hex(6),
            datetime.now(timezone.utc).isoformat(), (today + timedelta(days=days)).isoformat(), json.dumps(data))


def save(con, entries, project, today):
    if not isinstance(entries, list):
        entries = [entries]
    if not 1 <= len(entries) <= 20:
        raise ValueError("Use 1 to 20 notes per save")
    output = []
    with con:
        con.execute("BEGIN IMMEDIATE")
        con.execute("DELETE FROM notes WHERE expires<=?", (today.isoformat(),))
        for entry in entries:
            row = normalize(entry, project, today)
            old = con.execute("SELECT revision, data, saved, expires FROM notes WHERE scope=? AND name=?",
                              row[:2]).fetchone()
            if old and old["data"] == row[-1] and not entry.get("replaces"):
                lifetime = date.fromisoformat(old["expires"]) - date.fromisoformat(old["saved"][:10])
                if "days" in entry and lifetime.days != entry["days"]:
                    raise ValueError("Changing retention requires the current revision")
                revision, expires = old["revision"], old["expires"]
            else:
                if (old["revision"] if old else None) != entry.get("replaces"):
                    raise ValueError(f"Conflict for {row[1]}. Recall it before revising")
                con.execute("INSERT OR REPLACE INTO notes VALUES (?,?,?,?,?,?)", row)
                revision, expires = row[2], row[4]
            output.append({"scope": entry.get("scope", "project"), "key": row[1],
                           "revision": revision, "expires": expires})
    return output


def recall(con, args, project, today):
    if con is None:
        return []
    scopes = [args.scope] if args.scope else list(LIFETIME)
    terms = set(re.findall(r"\w+", " ".join(args.terms).casefold()))
    matches = []
    for label in scopes:
        scope = project if label == "project" else label
        for row in con.execute("SELECT * FROM notes WHERE scope=? AND expires>?",
                               (scope, today.isoformat())):
            if args.key and row["name"] != args.key:
                continue
            data = json.loads(row["data"])
            words = " ".join([row["name"], data["lesson"], data["when"], data["tags"], data["evidence"]])
            tokens = set(re.findall(r"\w+", words.casefold()))
            score = len(terms & tokens)
            if terms and not score:
                continue
            note = dict(scope=label, key=row["name"], revision=row["revision"],
                        saved=row["saved"], expires=row["expires"], **data)
            matches.append(((score, row["saved"], label == "project", row["name"]), note))
    matches.sort(key=lambda item: item[0], reverse=True)
    return [note for _, note in matches[args.offset:args.offset + args.limit]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=Path.home()/".local/share/hive-memory")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="action", required=True)
    find = commands.add_parser("recall", help="Read current project, shared and personal notes")
    find.add_argument("terms", nargs="*")
    find.add_argument("--scope", choices=LIFETIME)
    find.add_argument("--key")
    find.add_argument("--offset", type=int, default=0)
    commands.add_parser("prune", help="Remove expired notes across all scopes")
    find.add_argument("--limit", type=int, default=5)
    commands.add_parser("save", help="Read one note or a batch as JSON from stdin")
    delete = commands.add_parser("forget", help="Remove one recalled revision")
    delete.add_argument("key")
    delete.add_argument("revision")
    delete.add_argument("--scope", choices=LIFETIME, default="project")
    args = parser.parse_args()
    if args.action == "recall" and (not 1 <= args.limit <= 20 or args.offset < 0):
        parser.error("Use a limit from 1 to 20 and a nonnegative offset")
    today = datetime.now(timezone.utc).date()
    project = project_id(args.root)
    con = connect(args.store, args.action)
    try:
        if args.action == "recall":
            result = recall(con, args, project, today)
        elif args.action == "save":
            result = save(con, json.load(sys.stdin), project, today)
        elif args.action == "prune":
            count = 0
            if con is not None:
                with con:
                    count = con.execute("DELETE FROM notes WHERE expires<=?", (today.isoformat(),)).rowcount
            result = {"pruned": count}
        else:
            scope = project if args.scope == "project" else args.scope
            if con is None:
                raise ValueError("No stored notes")
            with con:
                removed = con.execute("DELETE FROM notes WHERE scope=? AND name=? AND revision=?",
                                      (scope, args.key, args.revision))
                if not removed.rowcount:
                    raise ValueError("No matching revision in this scope")
            result = {"forgotten": args.key, "scope": args.scope}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        if con is not None:
            con.close()


if __name__ == "__main__":
    if os.name == "posix":
        os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, TypeError, sqlite3.Error, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Memory unavailable: {exc}")
