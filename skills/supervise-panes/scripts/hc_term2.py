#!/usr/bin/env python3
"""Start one interactive Term2 worker in an hc terminal and hand it its brief.

usage: hc_term2.py --name NAME --cwd DIR --provider P --model M --brief FILE
                   [--effort E] [--auto-approve] [--label K=V ...]
                   [--outlive-parent] [--in-process] [--parent T]
                   [--timeout S] [--dry-run]

It does what a bare `hc run` gets wrong for Term2:

- A prompt on Term2's command line runs it headless, so it can't be steered.
  The TUI starts with no prompt; the brief is sent once hc reports it idle.
- The Term2 daemon refuses clients whose launch environment (PATH, TERM, ...)
  differs from its own. The hc core's environment differs from the user's
  shell, so Term2 starts through the user's login shell, like a human pane.
  When that still mismatches, the helper says so; rerun with --in-process.
- Under hc's headless emulator a terminal probe reply can leave a stray
  character in Term2's composer, which would be glued to the brief. The
  composer is cleared (ctrl+u) before sending.
- The brief stays in a file. The worker gets one line naming the file and the
  terminal to report to with `hc send` when done or stuck.

Prints one JSON object: status "started" (turn began), "unconfirmed" (sent,
turn not seen yet: read the terminal before resending), or "failed" with the
screen. Exit 0, 2, 1 respectively. It never launches twice under one name.
"""
import argparse, json, os, shlex, subprocess, sys, time


def hc(*args, timeout=60):
    r = subprocess.run(["hc", *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def hc_json(*args, timeout=60):
    rc, out, err = hc(*args, "--json", timeout=timeout)
    try:
        return rc, json.loads(out) if out else {}, err
    except ValueError:
        return rc, {"raw": out}, err


def screen(term):
    rc, out, err = hc("read", term, "--lines", "40")
    return out if rc == 0 else err


def state_of(term):
    _, data, _ = hc_json("get", term)
    status = data.get("status")
    state = status.get("state") if isinstance(status, dict) else status
    return data.get("state"), state, data.get("turn")


def term2_argv(a):
    argv = ["term2", "-p", a.provider, "-m", a.model]
    if a.effort:
        argv += ["-r", a.effort]
    if a.auto_approve:
        argv.append("--auto-approve")
    if a.in_process:
        argv.append("--in-process")
    return argv


def launch_argv(a):
    shell = os.environ.get("SHELL") or "/bin/sh"
    run = ["run", "--bg", "--name", a.name, "--cwd", a.cwd, "--label", "role=worker"]
    for label in a.label:
        run += ["--label", label]
    if a.outlive_parent:
        run.append("--outlive-parent")
    if a.parent:
        run += ["--parent", a.parent]
    return run + ["--", shell, "-lic", "exec " + shlex.join(term2_argv(a))]


def fail(result, msg, term=None):
    result.update(status="failed", error=msg)
    if term:
        result["screen"] = screen(term)[-2000:]
        if "different launch environment" in result["screen"]:
            result["next_action"] = ("The Term2 daemon runs with another environment. Rerun with "
                                     "--in-process under a new --name, or launch from the daemon's shell.")
    print(json.dumps(result))
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 allow_abbrev=False)
    ap.add_argument("--name", required=True, help="hc terminal name, unique among live terminals")
    ap.add_argument("--cwd", required=True)
    ap.add_argument("--provider", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--brief", required=True, help="readable file holding the full assignment")
    ap.add_argument("--effort", choices=["none", "minimal", "low", "medium", "high", "xhigh", "default"])
    ap.add_argument("--auto-approve", action="store_true")
    ap.add_argument("--label", action="append", default=[], help="extra hc label K=V (repeatable)")
    ap.add_argument("--outlive-parent", action="store_true",
                    help="keep the worker when this session ends; use for work another session may resume")
    ap.add_argument("--in-process", action="store_true", help="run Term2 without the shared daemon")
    ap.add_argument("--parent", help="terminal that receives reports (default: $HC_TERMINAL_ID)")
    ap.add_argument("--timeout", type=int, default=90, help="seconds to wait for the TUI to become idle")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    a.cwd, a.brief = os.path.abspath(a.cwd), os.path.abspath(a.brief)
    report_to = a.parent or os.environ.get("HC_TERMINAL_ID")
    if not os.path.isfile(a.brief) or not os.access(a.brief, os.R_OK):
        sys.exit(f"brief not readable: {a.brief}")
    if not report_to:
        sys.exit("no report target: run inside an hc terminal ($HC_TERMINAL_ID) or pass --parent")
    message = (f"Read and carry out the brief at {a.brief}. When you finish or get stuck, "
               f"run: hc send {report_to} \"<one-line outcome and your report path>\"")
    argv = launch_argv(a)
    result = {"name": a.name, "cwd": a.cwd, "provider": a.provider, "model": a.model,
              "effort": a.effort, "brief": a.brief, "report_to": report_to}
    if a.dry_run:
        print(json.dumps({**result, "status": "dry-run", "hc": argv, "message": message}))
        return

    rc, data, err = hc_json(*argv)
    if rc != 0 or not data.get("address"):
        fail(result, f"hc run failed: {err or data}")
    term = result["address"] = data["address"]

    # `hc wait` also returns when a message reaches the caller (reason "message"); that says
    # nothing about this terminal, so keep waiting until it is idle, exits, or the deadline passes.
    deadline = time.monotonic() + a.timeout
    while True:
        left = max(1, int(deadline - time.monotonic()))
        rc, waited, err = hc_json("wait", term, "--timeout", str(left), timeout=left + 15)
        if waited.get("reason") == "exit" or waited.get("ended") and waited.get("exit_code") is not None:
            fail(result, "Term2 exited during startup", term)
        if waited.get("status") == "idle" or state_of(term)[1] == "idle":
            break
        if time.monotonic() >= deadline:
            fail(result, f"Term2 not idle after startup: {waited or err}", term)

    hc("keys", term, "ctrl+u")
    _, _, before = state_of(term)
    rc, out, err = hc("send", term, message, timeout=90)
    if rc != 0:
        fail(result, f"hc send failed: {err or out}", term)
    for _ in range(20):
        live, state, turn = state_of(term)
        if live != "live":
            fail(result, "Term2 exited after the brief was sent", term)
        if state == "working" or (turn is not None and before is not None and turn > before):
            result.update(status="started", turn=turn)
            print(json.dumps(result))
            return
        time.sleep(1)
    result.update(status="unconfirmed", next_action=f"hc read {term} before resending; the brief may have arrived")
    print(json.dumps(result))
    sys.exit(2)


if __name__ == "__main__":
    main()
