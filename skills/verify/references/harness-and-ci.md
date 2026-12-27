# Harness and CI enforcement

Prompts and `AGENTS.md` rules are polite suggestions under context pressure.
The constraint an agent always obeys is a command that exits non-zero.
Use these patterns when a repository needs durable protection against mocked-only
verification.

## 1. One canonical verification command

Define a single entrypoint that runs unit tests **and** real integration or
smoke checks together, then instruct agents in the repo's `AGENTS.md` to run
that command instead of cherry-picking a unit runner.

Example (`package.json`):

```json
{
  "scripts": {
    "test:unit": "vitest run src/pure",
    "test:integration": "vitest run tests/integration",
    "verify": "pnpm build && pnpm test:unit && pnpm test:integration"
  }
}
```

Example (`Makefile`):

```makefile
.PHONY: check
check:
	pytest tests/unit
	pytest tests/integration
	./scripts/smoke.sh
```

In the repo's `AGENTS.md`:

```markdown
Run `pnpm verify` (or `make check`) before claiming a change is done. Do not
substitute `vitest` / `pytest` on a single unit file as final verification for
boundary-crossing changes.
```

## 2. Pre-commit / CI guard for mock-heavy test diffs

Use `scripts/check_test_diff.py` to flag newly added mock-boundary or
call-count patterns in test diffs.

- **Advisory (prints findings, exits 0):**
  ```sh
  python3 /path/to/qduc-skills/skills/verify/scripts/check_test_diff.py --range origin/main...HEAD
  ```
- **Enforcing (exits 1 when findings exist, for CI or pre-commit):**
  ```sh
  python3 /path/to/qduc-skills/skills/verify/scripts/check_test_diff.py --staged --fail-on-findings
  ```

Allow explicit, reviewed exceptions inline only when necessary (for example,
mocking a clock or paid third-party API) by adding `# verify-allow-mock: <reason>`
or `// verify-allow-mock: <reason>` on the same line, which the script ignores.

## 3. Pull request evidence template

Add a short `## Evidence` section to `.github/pull_request_template.md` so
reviewers and CI checks require raw non-mocked output:

```markdown
## Evidence

- **Canonical check:** `<command>` (paste raw summary output)
- **Real boundary exercised:** <DB / container / CLI / HTTP / payload>
- **Negative control:** <confirmed failure before fix, or N/A>
- **Not verified / remaining risk:** <explicit gaps, or none>
```
