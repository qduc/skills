---
name: verify
description: Verify that a fix, feature, or pull request works across real integration boundaries before claiming done. Use when wrapping up a task, checking a bug fix, reviewing a PR's verification claims, auditing test diffs for mocked failure boundaries or brittle change-detector tests, running a high-stakes verifier pass, or setting up harness/CI verification guards.
---

# Verify

Prove the change works against reality, not against its own mocks.
Assume the abstraction stack underneath hides bugs that unit tests cannot see.

## Do you need the full ladder?

Scale verification to the risk—do not turn a typo or pure-logic edit into ceremony:

- **Trivial or pure-text edits** (typos, docs, comments): run the cheapest check that covers the change (or direct inspection) and stop.
- **Isolated pure logic** (parsers, math, pure state transitions): targeted unit tests + negative control when fixing a bug.
- **Boundary-crossing changes** (DB, network, filesystem, serialization, subprocesses, CLI/HTTP, third-party APIs, migrations, config) or **PR wrap-up / review**: run the full escalation ladder below.

Do not build bespoke private clones or custom verification rigs when the repository already has a standard setup. If a check fails because of a local setup or environment glitch, repair the environment and rerun rather than mocking around it or turning a one-minute fix into a round trip.

## Escalation ladder

### 0. Prefer the project's canonical verification command

Check repository instructions (`AGENTS.md`, `VERIFY.md`, `Makefile`, `package.json`, `pyproject.toml`, CI config) for a canonical verification command (for example, `pnpm verify` or `make check`) that runs real integration or smoke checks alongside unit tests. Run that command instead of hand-picking a unit-test runner.

### 1. Run targeted unit tests *only* for changed pure logic

Run focused unit tests for changed parsers, math, state transitions, and edge cases. Record what they cover—and never count them as proof of wiring, persistence, serialization, or end-to-end behavior.

### 2. Run a real boundary check

Exercise every changed failure boundary against reality:

- Real database or local container (not a mocked ORM/driver)
- Real serialized payloads, schemas, or wire formats
- Actual CLI binary, subprocess, filesystem, or HTTP endpoint invocation
- Smoke test or end-to-end run against the real build artifact

Capture the **raw command and output**. If an environment genuinely prevents hitting a real boundary (missing credentials, unavailable external service, network sandbox), do **not** mock the boundary and claim end-to-end confidence. Explicitly record what was verified, what could not be verified, and what could still break in production.

### 3. Run a negative control

Confirm the test or check actually **fails** when the bug is present—agents frequently write accidentally tautological tests that pass regardless of product behavior.

- For a bug fix: show the reproducer failing on the pre-fix code and passing after the fix.
- For a new check without an existing bug: when feasible, apply a small, bounded temporary mutation to the code under test, confirm the check catches it, and restore the mutation before finishing.
- **Check why it failed:** a timeout, missing runner, syntax/import error, or fixture crash is **not** a valid negative control. Confirm the failure is the expected behavioral mismatch.

### 4. Audit the test diff

Inspect added and modified test code for the green-checkmark trap:

- **Mocked failure boundaries:** mocking DB, network, filesystem, serialization, subprocesses, or third-party APIs just to make a test pass.
- **Brittle change-detector tests:** asserting mock call counts (`toHaveBeenCalledTimes`, `assert_called_with`), private call sequences, or mirroring production logic so tests break on harmless refactors.
- **Tautological assertions:** assertions that never exercise the changed behavior or always pass.

For deterministic scanning of a git diff, run:

```sh
python3 scripts/check_test_diff.py           # unstaged working tree
python3 scripts/check_test_diff.py --staged  # staged changes
python3 scripts/check_test_diff.py --range origin/main...HEAD
```

Treat hits as signals to inspect, not blind bans—mocking a clock, randomness, or a paid external API can be legitimate when the mock gap is explicitly stated.

## High-stakes critic pass

Use **only** for high-stakes changes (auth, payments, migrations, concurrency, public API contracts, irreversible operations, or after repeated failed fixes). Do not add a critic pass to routine edits.

Spawn a fresh agent session (separate judgment using the project's standard setup, not a separate bespoke environment) with the original goal, diff, and raw evidence—without your persuasive narrative. Its sole job:

1. Try to break the fix across real boundaries.
2. Reject any claim backed only by mocked unit tests, stale output, or ambiguous failures.
3. Return concrete counterexamples, missing boundary evidence, or `PASS` with what was actually checked.

## Enforce in the harness

Prompts are polite suggestions; commands that exit non-zero are obeyed. When the same verification gap recurs in a repository, harden the harness instead of adding more prompt prose. Read [references/harness-and-ci.md](references/harness-and-ci.md) for templates covering:

- Defining one canonical verification command (`pnpm verify`, `make check`)
- Wiring `scripts/check_test_diff.py --fail-on-findings` into pre-commit or CI
- Requiring a raw-output `## Evidence` section in pull requests

## Evidence report

Separate unit proof from real-boundary proof in your final report:

```markdown
## Verification evidence
- **Verified (real boundary):** <boundary exercised> — `<exact command>` → <raw observed result>
- **Verified (pure logic / unit):** <logic covered> — `<exact command>` → <raw observed result>
- **Negative control:** <how failure was confirmed and why it failed | N/A with reason>
- **Test diff audit:** <clean | mock/brittleness findings resolved or justified>
- **Not verified / production risk:** <what could not be hit and what could still break | none>
```
