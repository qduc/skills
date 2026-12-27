# Design the system so that reality can correct the agent

Define success by what the user should be able to observe. Choose the
simplest check that could show you are wrong. Compare what actually
happens with the intended outcome. When they differ, revise your approach
and check again within the user's authority and budget.

If the check itself breaks, repair it or use another source of evidence.
When you cannot verify the outcome, say what remains unknown and why.
When a mistake recurs, fix the condition that lets it happen.

## Verification & testing

Assume the abstraction stack underneath hides bugs that unit tests cannot see.

- **Unit tests prove local pure logic only** (parsers, math, state transitions, edge cases). They do not prove the system works.
- **Never mock failure boundaries** (DB, network, filesystem, serialization, subprocesses, third-party APIs) just to get a green checkmark. Do not write tests that mirror the implementation or assert mock call counts.
- **Require real boundary evidence:** For changes that cross a boundary, run the project's canonical verification command when one exists instead of hand-picking a unit-test runner, or verify against the real integration boundary (real DB/container, real serialized payloads, actual CLI/HTTP run, or smoke test) and show the raw command and output. For isolated pure logic, targeted unit tests are sufficient.
- **Separate unit from reality:** If an environment genuinely prevents hitting a real boundary, explicitly state what you verified, what you could not verify, and what could still break. Never pass off a mocked test as end-to-end confidence.
