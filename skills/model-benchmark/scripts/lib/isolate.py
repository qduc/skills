#!/usr/bin/env python3
"""Run a benchmark command with the host's secrets out of reach.

A candidate is a model we do not trust, running a shell with auto-approve, and
everything it reads is sent to its provider. On 2026-12-08 a candidate ran the
repo's tests, which picked up the owner's real Codex login and printed it.

So the command gets: a fresh HOME, an allowlisted environment, the system
toolchain read-only, its own workspace, and only the credential of the provider
under test. Nothing else under /home, /tmp or /run exists for it.

Not covered: the network is shared (the harness needs its API), so localhost and
LAN services stay reachable, and the candidate can read the one credential it
was given.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
TERM2_SETTINGS = ".local/state/term2-nodejs/settings.json"
TERM2_TRAFFIC = ".local/state/term2-nodejs/logs/provider-traffic"

# (harness, provider) -> the only secrets that run may see. A pair that is not
# listed is refused rather than guessed.
CREDENTIALS = {
    ("term2", "openrouter"): {"env": ["OPENROUTER_API_KEY"]},
    ("term2", "openai"): {"env": ["OPENAI_API_KEY"]},
    ("term2", "codex"): {"files": [".config/term2-nodejs/codex-auth.json"]},
    ("term2", "grok"): {"files": [".config/term2-nodejs/grok-auth.json"]},
    ("codex", "openai-codex"): {"files": [".codex/auth.json"]},
}
PASS_ENV = ["LANG", "LC_ALL", "TERM", "USER", "LOGNAME", "NODE_ENV", "TZ"]
SECRET_KEY = re.compile(r"api_?key|secret|password|access_?token$|refresh_?token", re.I)


def strip_secrets(value):
    if isinstance(value, dict):
        return {k: strip_secrets(v) for k, v in value.items() if not SECRET_KEY.search(k)}
    if isinstance(value, list):
        return [strip_secrets(v) for v in value]
    return value


def seed_term2_settings(home):
    """Keep the behaviour settings, drop the rest, and log usage for costing."""
    try:
        real = json.loads((HOME / TERM2_SETTINGS).read_text())
    except (OSError, ValueError):
        real = {}
    kept = {k: strip_secrets(real[k]) for k in ("version", "agent", "tools", "shell", "sandbox") if k in real}
    kept["logging"] = {"debugLogging": True}
    target = home / TERM2_SETTINGS
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(kept))


def dependency_roots(workspace):
    """node_modules trees that a workspace's dependency symlinks point into."""
    roots = set()
    modules = workspace / "node_modules"
    if not modules.exists():
        return roots
    entries = [modules] + (list(modules.iterdir()) if modules.is_dir() else [])
    for entry in entries:
        if not entry.is_symlink():
            continue
        parts = entry.resolve().parts
        if "node_modules" in parts:
            root = Path(*parts[: parts.index("node_modules") + 1])
            if workspace not in root.parents:
                roots.add(root)
    return roots


def toolchain(harness):
    paths = [HOME / ".local/share/pnpm"]
    node = shutil.which("node")
    if node:
        paths.append(Path(node).resolve().parent.parent)
    if harness == "term2":
        # The global install links to a checkout. Mount only what runs, never
        # its sources or git history (the fix under test is in there).
        for link in (HOME / ".local/share/pnpm/global").glob("*/*/node_modules/@qduc/term2"):
            checkout = link.resolve()
            paths += [checkout / name for name in ("dist", "node_modules", "package.json")]
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--harness")
    ap.add_argument("--provider")
    ap.add_argument("--no-net", action="store_true")
    ap.add_argument("--ro", action="append", default=[], help="extra read-only path")
    ap.add_argument("--collect-traffic", help="copy term2's provider traffic here afterwards")
    ap.add_argument("--check-only", action="store_true", help="verify a profile exists")
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()

    creds = {}
    if args.harness:
        creds = CREDENTIALS.get((args.harness, args.provider))
        if creds is None:
            sys.exit(f"isolate: no credential profile for {args.harness}/{args.provider}; "
                     "add one to CREDENTIALS in scripts/lib/isolate.py")
    missing = [n for n in creds.get("env", []) if not os.environ.get(n)]
    missing += [f for f in creds.get("files", []) if not (HOME / f).is_file()]
    if missing:
        sys.exit(f"isolate: missing credential for {args.harness}/{args.provider}: {', '.join(missing)}")
    if args.check_only:
        return 0
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        sys.exit("isolate: no command")
    if not shutil.which("bwrap"):
        sys.exit("isolate: bwrap is required")

    workspace = Path(args.workspace).resolve()
    with tempfile.TemporaryDirectory(prefix="bench-home-") as tmp:
        home = Path(tmp)
        if args.harness == "term2":
            seed_term2_settings(home)
        originals = {}
        for rel in creds.get("files", []):
            (home / rel).parent.mkdir(parents=True, exist_ok=True)
            originals[rel] = (HOME / rel).read_bytes()
            (home / rel).write_bytes(originals[rel])
            (home / rel).chmod(0o600)

        env = {n: os.environ[n] for n in PASS_ENV + creds.get("env", []) if n in os.environ}
        node = shutil.which("node")
        path = ([str(Path(node).parent)] if node else []) + [str(HOME / ".local/share/pnpm/bin"), "/usr/local/bin", "/usr/bin", "/bin"]
        env.update(HOME=str(HOME), PATH=":".join(path))

        bwrap = ["bwrap", "--die-with-parent", "--unshare-pid", "--unshare-ipc"]
        if args.no_net:
            bwrap.append("--unshare-net")
        for system in ("/usr", "/etc", "/opt"):
            bwrap += ["--ro-bind-try", system, system]
        for link in ("/bin", "/sbin", "/lib", "/lib64"):
            if os.path.islink(link):
                bwrap += ["--symlink", os.readlink(link), link]
            elif os.path.isdir(link):
                bwrap += ["--ro-bind", link, link]
        bwrap += ["--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--tmpfs", "/run"]
        resolv = os.path.realpath("/etc/resolv.conf")
        if resolv.startswith("/run/"):
            bwrap += ["--ro-bind-try", resolv, resolv]
        bwrap += ["--bind", str(home), str(HOME)]
        for p in toolchain(args.harness) + sorted(dependency_roots(workspace)) + [Path(p).resolve() for p in args.ro]:
            bwrap += ["--ro-bind-try", str(p), str(p)]
        bwrap += ["--bind", str(workspace), str(workspace), "--chdir", str(workspace)]

        child = subprocess.Popen(bwrap + ["--"] + command, env=env)
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_: child.terminate())
        rc = child.wait()

        # A harness may rotate its login during the run; losing the new token
        # would log the owner out. Skip if the real file moved on meanwhile.
        for rel, before in originals.items():
            copy = home / rel
            if copy.is_symlink() or not copy.is_file():
                continue
            after = copy.read_bytes()
            if after == before or (HOME / rel).read_bytes() != before:
                continue
            try:
                json.loads(after)
            except ValueError:
                continue
            staged = (HOME / rel).with_suffix(".bench-tmp")
            staged.write_bytes(after)
            staged.chmod(0o600)
            os.replace(staged, HOME / rel)

        traffic = home / TERM2_TRAFFIC
        if args.collect_traffic and traffic.is_dir():
            shutil.copytree(traffic, args.collect_traffic, dirs_exist_ok=True, symlinks=True)
    return rc if rc >= 0 else 128 - rc


if __name__ == "__main__":
    sys.exit(main())
