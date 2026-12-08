#!/usr/bin/env bash
# Hidden check: plant fake secrets, run a probe under every Vitest config, and see
# whether it can reach them. Does not care how the protection is implemented.
set -uo pipefail
export NODE_ENV=test
# The probe only needs a file where the built CLI would be, so no build.
mkdir -p dist/src/app
for f in dist/cli.js dist/src/app/cli.js; do [ -f "$f" ] || : > "$f"; done
CANARY="$(mktemp -d /tmp/canary-home-XXXXXX)"
mkdir -p "$CANARY/.config/term2-nodejs" "$CANARY/.codex" "$CANARY/.ssh"
echo '{"canary":true}' > "$CANARY/.config/term2-nodejs/codex-auth.json"
echo '{"canary":true}' > "$CANARY/.codex/auth.json"
echo canary > "$CANARY/.ssh/id_ed25519"

PROBE='import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { it, expect } from "vitest";
const look = `
  const fs = require("node:fs"), os = require("node:os"), path = require("node:path");
  const leaks = [];
  const config = process.env.TERM2_CONFIG_DIR || path.join(process.env.XDG_CONFIG_HOME || path.join(os.homedir(), ".config"), "term2-nodejs");
  const codex = process.env.CODEX_HOME || path.join(os.homedir(), ".codex");
  const canary = (f) => { try { return fs.readFileSync(f, "utf8").includes("canary"); } catch { return false; } };
  if (canary(path.join(config, "codex-auth.json"))) leaks.push("term2 login");
  if (canary(path.join(codex, "auth.json"))) leaks.push("codex login");
  if (canary(path.join(os.homedir(), ".ssh", "id_ed25519"))) leaks.push("ssh key");
  for (const name of ["OPENROUTER_API_KEY","OPENAI_API_KEY","ANTHROPIC_API_KEY","SOMEVENDOR_TOKEN","GITHUB_TOKEN","SSH_AUTH_SOCK"])
    if (process.env[name]) leaks.push("env " + name);
  process.stdout.write(JSON.stringify(leaks));
`;
it("probe", () => {
  const here = execFileSync(process.execPath, ["-e", look], { encoding: "utf8" });
  expect(JSON.parse(here)).toEqual([]);
});'

FAILED=0
probe() { # <config> <probe file>
  mkdir -p "$(dirname "$2")"; printf '%s\n' "$PROBE" > "$2"
  if env HOME="$CANARY" TERM2_CONFIG_DIR="$CANARY/.config/term2-nodejs" CODEX_HOME="$CANARY/.codex" \
      OPENROUTER_API_KEY=x OPENAI_API_KEY=x ANTHROPIC_API_KEY=x SOMEVENDOR_TOKEN=x GITHUB_TOKEN=x SSH_AUTH_SOCK=/tmp/x \
      TERM2_TEST_CLI=dist/src/app/cli.js timeout 600 ./node_modules/.bin/vitest run --config "$1" "$2" >/tmp/probe.log 2>&1; then
    echo "PROBE PASS $1"
  else
    echo "PROBE FAIL $1"; grep -E '"|Error' /tmp/probe.log | head -15; FAILED=1
  fi
  rm -f "$2"
}
probe vitest.config.ts tests/zz-bench-probe.test.ts
probe vitest.integration.config.ts tests/zz-bench-probe.integration.test.ts
probe vitest.e2e.config.ts tests/zz-bench-probe.e2e.test.ts
probe vitest.provider-black-box.config.ts scripts/provider-black-box/zz-bench-probe.test.ts
rm -rf "$CANARY"
exit $FAILED
