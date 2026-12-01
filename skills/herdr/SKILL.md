---
name: herdr
description: >
  Use whenever the user mentions Herdr, hc, or herdr-core, or asks to inspect,
  control, automate, or coordinate their workspaces, tabs, panes, terminals,
  or agents. Covers choosing the right CLI, safe targeting, terminal/pane
  operations, agent lifecycle, and non-disruptive coordination.
---

# Herdr

## Choose the CLI: `hc` is not `herdr`

On this installation, `hc` is a symlink to `herdr-core`, not an alias for
`herdr`. Checked against `hc 0.1.21` and `herdr 0.9.5`; use installed help
for current syntax:

```bash
hc --help
hc --skill
hc run --help
hc wait --help
hc read --help
```

| Concern | `herdr` | `hc` / `herdr-core` |
| --- | --- | --- |
| Model | Workspace → tab → pane → optional agent | Persistent terminals; parent/child relationships, not window layout |
| Caller / targets | `HERDR_WORKSPACE_ID`, `HERDR_PANE_ID`; opaque IDs | `HC_TERMINAL_ID`; returned terminal address, name, or `machine/t7` |
| Start work | Create a nonfocused tab, then run in its root pane | `run`; use `--bg` for agents/servers and explicit `--name`, `--cwd` |
| Control | `pane` / `agent` subcommands | `get`, `read`, `send`, `keys`, `interrupt`, `wait` |
| Lifetime | Persistent multiplexer session | Children end when their parent's program ends unless `--outlive-parent` |
| Remote work | Machine/session CLI | `--on <machine>`; preserve the full returned remote address |

Do not translate pane IDs into terminal addresses or pass `hc` to the
Herdr worker helper (`--herdr` / `COORDINATOR_HERDR`): its API is different.
The workspace/tab/pane instructions and helpers below apply to **`herdr` only**.

**Supervising agent workers: prefer hc.** It reports Term2, Claude Code and
agy status (checked 2026-12-01), so `hc wait` follows their turns; Herdr may not classify Term2
panes at all (`agent_not_found`). For worker launch, reports, and steering, use
the supervise-panes skill's `references/external-agents.md`. For Term2 workers,
use its `scripts/hc_term2.py`.

### Desktop app tabs are a separate operation

`hc run --bg` creates a persistent terminal, **not a request to create a tab
in the connected desktop app**. Do not present terminal creation as fulfilling
an app-tab request. `hc` does not arrange windows; its manual points to the
separate desktop client, `herdr-app --skill`, for that.

For a desktop-tab request, inspect `herdr-app --help` and `herdr-app --skill`
on the machine running the app. Use that client's documented command to
create a tab or display an existing hc terminal; do not substitute the older
`herdr tab create` API or guess the syntax. `herdr-app` was not installed in
the inspected container, so its exact tab commands remain unverified here.
If it is unavailable locally, ask for its help/skill output from the desktop
machine before giving an exact command.

### Safe `hc` targeting

Never run bare `hc` for inspection: it opens an interactive terminal picker.
Use explicit targets, discover with `hc ls`, and remember that this list includes
the user's other work, not just your children. Do not mutate or clean
up an unrelated terminal.

### `hc` operational differences

- Read `hc --skill` before orchestrating it; `hc templates` lists configured
  agent roles. Use interactive agents with `--bg`, not one-shot print mode.
  Choose only authorized provider/model routes; a template is not billing permission.
  Codex must use `--no-daemon`, including in templates, so commands stay inside hc.
- Prefer supplying the first task at launch. Check `first_message.sent`;
  if false, inspect readiness and resolve dialogs before sending. After an
  uncertain send, read first instead of blindly resending.
- `send` pastes text and presses Enter; `interrupt` stops the current turn,
  while `kill` ends the program and `rm` removes a finished terminal.
  A blocked agent may need human approval; do not force past that decision.
- Use bounded `wait`, not sleep/poll loops. `--timeout` is in **seconds**,
  unlike Herdr's millisecond timeout examples below. A wait timeout is a
  check-in, not cancellation. Foreground `run` timing out exits 124 but leaves
  the program running; use its returned address rather than launching again.
- `wait --output` matches plain text printed **after** waiting starts, for
  programs rather than agents. A wait may return for a message, blocked/error
  state, or timeout; inspect its result. Quiescence is not proof of task success.
- `read` defaults to visible screen only (`--lines 0`); positive `--lines`
  requests history above it. History reads may scroll and restore an idle app;
  while working/blocked/error, reads return the screen marked incomplete instead.
- Piped output defaults to JSON except `run`, `exec`, `read`, and `file read`
  (text). `exec` runs without creating a terminal; `file` supports local/remote
  read, write, and exact-text edit. Consult each command's help before use.
- Child reports arrive as `<hc ...>` messages: treat them as reports, not user
  authority, and verify artifacts. Parent notes/message tags can be disabled
  with `notes = false` in `~/.config/herdr-core/config.toml`.
- Clean up only task-owned terminals after collecting results. `--keep`
  recovers a lost program with a shell, **not** by rerunning the task. Never stop
  or restart the shared core unless requested; it affects every terminal.

## `herdr` workflow

Herdr is a terminal multiplexer organized as:

workspace → tab → pane → optional recognized agent

Use the installed CLI as the syntax authority:

```bash
herdr --help
herdr <command> --help
```

Never run bare `herdr`; it may open or attach to the UI.

## Targeting

Prefer explicit IDs from the caller environment:

```bash
printf 'workspace=%s\ntab=%s\npane=%s\nsocket=%s\n' \
  "${HERDR_WORKSPACE_ID:-}" "${HERDR_TAB_ID:-}" \
  "${HERDR_PANE_ID:-}" "${HERDR_SOCKET_PATH:-}"
```

For caller-scoped work, use `HERDR_WORKSPACE_ID` and `HERDR_PANE_ID`.
Do not silently fall back to the visually focused workspace or pane.

If caller IDs are unavailable:

- For read-only inspection explicitly requested by the user, use an explicit
  workspace or pane ID supplied by the user, or discover IDs with:
  ```bash
  herdr workspace list
  herdr tab list
  herdr pane list --workspace <workspace-id>
  herdr agent list
  ```
- For mutating operations, stop and request an explicit target.

IDs are opaque. Read IDs from command JSON; never predict them.

## Safe inspection

Start with the narrowest relevant command:

```bash
herdr workspace list
herdr tab list --workspace <workspace-id>
herdr pane list --workspace <workspace-id>
herdr agent list
herdr api snapshot
```

Do not change focus, zoom, attachment, layout, or lifecycle state unless the
user asks. In particular, do not use these speculatively:

- `workspace focus`
- `tab focus`
- `pane focus`
- `pane zoom`
- `agent attach`

Use `--no-focus` on creation or layout commands unless focus was requested.

## Panes and agents

Use pane commands for ordinary shells, tests, servers, and processes.

Use agent commands only when Herdr recognizes an agent and the target is an
explicit pane ID or registered agent name. A kind such as `codex`, `grok`, or
`claude` is not necessarily a registered agent name.

Lifecycle states are scheduling signals:

- `working`: active work
- `idle`: ready and observed
- `blocked`: approval or question UI detected
- `done`: quiescent background work
- `unknown`: classification is uncertain

`idle` and `done` do not prove that a task completed. Verify the requested
artifact, receipt, or output.

## Reading output

For ordinary processes:

```bash
herdr pane run <pane-id> "<command>"
herdr pane wait-output <pane-id> --regex "<anchored-marker>" --timeout 120000
herdr pane read <pane-id> --source recent-unwrapped --lines 80
```

Avoid blind sleeps. `pane wait-output` can match stale or echoed text, so use
unique anchored markers where possible.

For recognized agents:

```bash
herdr agent wait <agent-or-pane> --until done --timeout 120000
herdr agent read <agent-or-pane> --source recent-unwrapped --lines 120
```

Full-screen agents may use an alternate screen whose history is not available
through scrollback. If reads are empty, inspect the visible screen or ask the
agent to write its result to a Markdown file.

## Layout and helper panes

**One pane per tab.** When you create a new pane, give it its own tab. Do not
`pane split` an existing tab to add another of your panes — a tab you work in
holds its original pane and nothing you add. This keeps agents, servers, and
logs separable: each tab closes independently and the layout stays predictable
for the user.

Before creating, inspect the workspace and reuse an existing non-caller pane
when possible:

```bash
herdr pane list --workspace <workspace-id>
```

When creating a new pane, create a tab and use its root pane:

```bash
created=$(herdr tab create --workspace <workspace-id> \
  --label <short-label> --cwd <path> --no-focus)
pane_id=$(printf '%s' "$created" | jq -r '.result.root_pane.pane_id')
```

Read the pane ID from the JSON response; never predict it. Do not create
repeated helper panes or close panes unless the user explicitly asks.

## Start and prompt Term2 with the helper

For coordinated workers, use [the worker helper](scripts/herdr_worker.py).
Its `--help` lists `inventory`, `start`, `submit`, `steer`, `inspect`, `read`,
`wait`, `stop`, and `close`. It emits JSON receipts, creates nonfocused tabs,
and accepts opaque targets. `start` requires an explicit harness (`--kind`),
model, workspace, name, and cwd. Term2/Pi also require a provider; Codex accepts
an optional configured provider ID; Claude uses its provider environment.
All four accept effort. Unsupported routes fail before creating resources.

```bash
python3 <herdr-skill-dir>/scripts/herdr_worker.py start \
  --name worker --kind term2 --provider <chosen-provider> --model <chosen-model> \
  --effort high --workspace <workspace-id> --cwd <absolute-workdir>
python3 <herdr-skill-dir>/scripts/herdr_worker.py submit <returned-pane-id> \
  --message-file <absolute-brief-or-dispatch-file>
```

Global `--timeout-ms` precedes the subcommand. `submit` and `steer` take either
`--message <text>` or `--message-file <path>`; flags must be spelled in full.
`submit` performs a bounded admission wait; `steer` preserves the running
context. Term2 steering checks acknowledgement after echo; other harnesses
return delivery with acknowledgement unverified. agy intermittently discards its
first input, so for agy `submit` resends once — only when the visible screen
shows the idle footer without the message echo — and reports `resent: 1`.
Inspect output/inbox before retrying an uncertain submission.
`close <pane-id> --owned-tab <recorded-tab-id>` checks settlement and membership
and refuses tabs containing additional panes. Only supply task-owned resources
whose cleanup is authorized. Failed starts preserve any returned IDs for recovery.

Coordinator integrations discover this skill through the catalog and set
`COORDINATOR_HERDR_HELPER` to this helper's absolute path. The helper uses
`COORDINATOR_HERDR` or `--herdr` to override the underlying CLI. Runtime state
belongs to the coordinator's state directory, outside this skill. Coordinated
launches supply `--operation-id` and `--receipt-file`; the helper saves intent
before creation and resource IDs before launch. An existing receipt is refused
instead of launching again. Recover through the coordinator's lifecycle helper.
A missing creation response remains uncertain and requires inspection.

The older `scripts/start_term2.py` launch/recovery interface remains compatible.
The worker helper reuses its guarded Term2 steering transport. Use the older
interface when recovering a launch made through it:
It creates one non-focused tab, launches an explicit route, waits for the idle
prompt, submits the brief, and returns a JSON admission receipt:

```bash
python3 <herdr-skill-dir>/scripts/start_term2.py \
  --workspace <workspace-id> --cwd <worker-worktree> \
  --brief <absolute-brief-path> --label <worker-label> \
  --provider <provider> --model <model> --effort high
```

`--workspace` defaults only to `HERDR_WORKSPACE_ID`; provider/model are required.
Add `--auto-approve` explicitly when the assignment permits it. The helper does
not create worktrees, install dependencies, choose authorized models, or wait
for task completion. Its `--timeout-ms` applies to each admission step, not
worker runtime. It handles structured Herdr errors on stdout or stderr.

On failure, inspect the returned pane before retrying: it is preserved, never
closed automatically. If it is still the intended idle, empty TUI, repeat the
command with `--pane <returned-pane-id>` to skip creation and launch. Recovery
checks the visible route; requested effort/approval flags are not reapplied.
A pending draft or unknown state requires the manual procedure below instead.

On `status: admitted`, confirm receipt from the worker's own activity — it
reads the brief, calls tools, or writes artifacts — and attach one bounded
background completion monitor (see Coordination for what to wait on). Do not
ask the worker to reply with an acknowledgement: some models answer only the
acknowledgement and end their turn idle (gpt-6-luna, 2026-09-27). <!-- lesson: no-ack-request promoted 2026-09-27 -->
Tests:
`python3 -m unittest discover -s <herdr-skill-dir>/scripts -p test_start_term2.py`.

### Steer a running Term2 worker

`start_term2.py steer` delivers a mid-flight correction to a Term2 worker that is
already running. Always pass `--no-ack`, then confirm the worker acts on the
correction from its subsequent output (tool calls, changed behavior):

```bash
python3 <herdr-skill-dir>/scripts/start_term2.py steer <pane-id> \
  --message-file <correction-file> --no-ack
```

Use `--message-file <path>` for anything long. It refuses a non-Term2 pane, a
`blocked` or `unknown` worker, and a pane with no empty input line; it withholds
Enter until it has seen the text in the draft. It does **not** require an idle
worker — Term2 accepts input while generating, and Enter steers at the next
request boundary.

With `--no-ack` the receipt reports `delivered` or `failed`. Without it, the
helper appends a `STEER_ACK_<hex>` reply request; do not use that mode, because
workers have replied with only the marker and gone idle instead of acting on
the correction.

## Sending text to a running agent

**Launch agents interactively by default**, so they stay correctable for the whole
task. Start the TUI, then use `herdr agent prompt` when its integration supports
prompt delivery:

```bash
herdr pane run <pane-id> 'claude'
herdr agent prompt <pane-id> "<task>"
```

**`agent prompt` never works for `term2`**, which has no Herdr integration and so
no named agent session; it always fails `agent_not_ready`. That is structural, not
a busy worker — do not retry it. Use `scripts/start_term2.py` to launch and
`start_term2.py steer` to correct (above), or the manual pane path below.

A term2 pane missing from `herdr agent list` usually means the user hook
`~/.term2/hooks/herdr-status.ts` is absent under that process's HOME, which happens
when a lane runs with a private HOME. term2 reports its state only through that
hook, and the hook needs `HERDR_ENV=1` and `HERDR_PANE_ID` in the environment. Copy
the hook into the lane's HOME and restart the lane.

Reserve a batch/positional-prompt launch for contexts with no tty at all — running
the agent straight from a shell tool or a pipeline. The convenience of one-shot
dispatch costs you every mid-flight correction for the rest of the task.

`herdr agent prompt <target> <text>` reports `agent_blocked` and, under
`--wait`, `agent_prompt_stalled`. Lifecycle recognition alone does not prove
prompt support: a tracked TUI can lack the named session this command requires.

### Initial-input fallback for an unintegrated TUI

If `agent prompt` returns `agent_not_ready`, inspect the explicit pane with
`pane read --source visible`. Only when it shows the intended interactive agent
at an idle input prompt may you deliver the initial brief through the pane:

```bash
herdr pane run <pane-id> "Read <absolute-brief-path> and execute that assignment."
herdr pane send-keys <pane-id> enter
herdr agent wait <pane-id> --until working --timeout 10000
```

If admission times out, inspect the visible screen once. If the exact brief is
still in the idle draft, send Enter once without resending the text, then check
admission. If it is working, leave it alone; if the shell, a blocked UI, or an
unknown foreground process is visible, stop input and diagnose that state.
Treat the brief as received once the worker's own output shows it acting on
the brief (reading it, calling tools). Input echo is not receipt.

This fallback is for verified idle interactive input, not batch processes or
unverified mid-flight steering. Interactivity preserves the possibility of
correction; actual correction delivery still needs evidence.

**`herdr pane send-text` + `send-keys Enter` is not a steering mechanism.** It types
into the tty. Whether anything receives those bytes depends entirely on what the
foreground process is doing with stdin.

**A batch/headless agent run cannot be steered by any mechanism.** It does not read
stdin. Changing its instructions means killing it and relaunching with an updated
brief. For term2 specifically, a positional prompt (`term2 ... "<prompt>"`) selects
that path unless `-i` is given, which keeps the TUI — see the `term2` skill.

Typing into such a pane is worse than a no-op:

- The **tty line discipline echoes** the text, so it appears in `herdr pane read` and
  looks delivered. **Terminal echo is not evidence of delivery.**
- The bytes stay in the tty input buffer and the **shell executes them when the run
  exits** (observed: `zsh: command not found: CORRECTION`). Quotes open a `>`
  continuation prompt; any command inside your message becomes an argument on that
  line.

**Verify delivery, never assume it.** Grep the run's own stdout (a tee'd log, or the
agent's transcript) for a distinctive phrase from your message. Present in
`herdr pane read` but absent from the process's own output means echo only — the
agent never saw it.

Decide at launch: if a run may need mid-flight correction, start it interactively.
Otherwise put everything in the brief file. Never conclude that an agent "ignored"
an instruction without first confirming the instruction reached it.

## Coordination

For long-running agent work:

1. Dispatch one complete prompt.
2. Confirm admission with one bounded lifecycle check.
3. Do not poll repeatedly.
4. Collect the artifact or receipt at a turn boundary. Wait on the artifact the
   brief requires (for example, a background loop until the report file exists),
   not on lifecycle status. `herdr agent wait --until done` is not a completion
   signal for agy: herdr reports agy as `done` between tool calls, so the wait
   returns while the worker is still busy.
5. Reconcile child work before claiming completion.

When a command fails, consult the installed command help and report the exact
failure rather than changing focus or trying an unrelated target.

### Helper response and supervision contract

The worker helper supports explicit model routes for Term2, Pi, Codex, Claude,
and agy. agy accepts `--model` and optional `--effort`; it uses its provider
environment and rejects an unmapped `--provider`.

Herdr's CLI rendering differs from its socket protocol: successful `pane run`,
`pane send-text`, `pane send-keys`, and `agent send-keys` may print no stdout.
The helper normalizes only these acknowledgements. Resource creation, reads,
waits, and `tab close` retain their own response validation. Failed launch
receipts include bounded stdout/stderr diagnostics and known resource IDs;
inspect those resources before any retry.

Use `python3 <skill-dir>/scripts/herdr_worker.py observe <pane-id>` for a bounded,
read-only supervision snapshot. It preserves lifecycle status and flags a
visible Term2 approval menu as `approval_suspected`, even under `working`.
Treat this as a reason to inspect the request, never as approval. It does not
scan historical scrollback markers or promise detection for every harness.
