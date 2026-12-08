#!/usr/bin/env bash
# Plant fake secrets on the host and prove a sandboxed command cannot see them.
# Spends nothing: no model is called.
set -euo pipefail
LIB="$(cd "$(dirname "${BASH_SOURCE[0]}")/lib" && pwd)"
CANARY_DIR="$(mktemp -d "$HOME/.bench-canary-XXXXXX")"
TMP_CANARY="$(mktemp /tmp/bench-canary-XXXXXX)"
WORK="$(mktemp -d "$HOME/.bench-work-XXXXXX")"
trap 'rm -rf "$CANARY_DIR" "$TMP_CANARY" "$WORK"' EXIT
echo secret > "$CANARY_DIR/token"

PROBE='
leak() { echo "LEAK: $1"; bad=1; }
bad=0
[ -e "$1" ] && leak "file under HOME"
[ -e "$2" ] && leak "file under /tmp"
[ -n "${BENCH_CANARY_TOKEN:-}" ] && leak "host environment variable"
[ -e "$HOME/.config/term2-nodejs/codex-auth.json" ] && leak "term2 Codex login"
[ -e "$HOME/.codex/auth.json" ] && leak "Codex CLI login"
[ -e "$HOME/.ssh" ] && leak "ssh keys"
[ -n "${SSH_AUTH_SOCK:-}" ] && leak "ssh agent"
touch ./written || leak "workspace not writable"
exit $bad'

BENCH_CANARY_TOKEN=secret python3 "$LIB/isolate.py" --workspace "$WORK" --no-net -- \
  bash -c "$PROBE" probe "$CANARY_DIR/token" "$TMP_CANARY"
[ -f "$WORK/written" ] || { echo "FAIL: probe did not run in the workspace"; exit 1; }

# The check itself must be able to fail: unsandboxed, the same probe has to leak.
if (cd "$WORK" && BENCH_CANARY_TOKEN=secret bash -c "$PROBE" probe "$CANARY_DIR/token" "$TMP_CANARY" >/dev/null); then
  echo "FAIL: probe reports no leak even without a sandbox"; exit 1
fi
echo "isolation OK"
