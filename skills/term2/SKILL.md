---
name: term2
description: Run, configure, and orchestrate term2 instances for interactive coding sessions or non-interactive CLI tasks. Use when launching term2 in hc (herdr-core) terminals or multiplexers (herdr, tmux), running non-interactive batch tasks via term2, configuring providers (OpenRouter, Codex, OpenAI), or querying term2 CLI flags and settings.
compatibility: Requires term2 binary on PATH or node dist/cli.js in repository root.
---

# term2

`term2` is a terminal-based AI coding assistant. It supports interactive React (Ink) TUI sessions, headless non-interactive execution, JSON event streaming, lite sessions, remote SSH sessions, model discovery, and browser-based OAuth login.

## Invocation Modes

### 1. Non-Interactive / Scripted (Recommended for Agents)
When given one or more prompt arguments, `term2` runs headless and exits on completion:

```bash
# Basic query (read-only tools by default)
term2 "explain this function"

# Allow tools (file edits, shell execution) without interactive prompts
term2 --auto-approve "run tests and fix any lint errors"

# Structured NDJSON event stream on stdout (silent stderr)
term2 --json -q "summarize recent git commits"

# Stream reasoning tokens to stderr
term2 --show-reasoning "design an architecture plan"

# Suppress non-error diagnostics on stderr
term2 --quiet "generate json payload"

# Run with minimal context (headless conversations are still persisted)
term2 --lite "summarize this repository"
```

### 2. Interactive TUI (Multiplexer Panes Only)
Running `term2` with **no prompt** launches the interactive full-screen Ink TUI.

> [!CAUTION]
> Never run bare `term2` directly inside an agent tool-execution subshell. It will block waiting for interactive TTY input. Always launch interactive sessions inside an hc terminal or a multiplexer pane.

```bash
# Interactive launch with specific model and provider
term2 -p codex -m gpt-5.6-luna
```

### 3. Session Resumption
Without a follow-up prompt, resume opens the interactive TUI. To continue a saved
conversation headlessly, put its ID first and the follow-up prompt after it:

```bash
term2 --resume                         # Interactive: last conversation in current project
term2 --resume <session-id>            # Interactive: specific conversation
term2 --resume <id> --fork             # Interactive: fork into a fresh session
term2 --resume ls                      # List recent conversations
term2 --resume <id> "Continue the task" # Headless: append a follow-up to the same session
term2 --resume <id> --fork --json "Try another approach" # Headless fork, NDJSON output
```

Headless resume restores saved user/assistant history and session identity, then
appends the new turn to the same conversation. `--fork` uses a new ID and leaves
the source conversation unchanged. Saved reasoning effort and fork/rollover
metadata are retained; explicit CLI overrides still apply. Tool execution still
requires `--auto-approve` for each headless invocation. Run from the conversation's
project directory; a missing conversation fails rather than starting a new one.
`--resume ls` does not accept a follow-up prompt.

If an older installed CLI rejects the extra prompt with “--resume accepts at most
one conversation id,” update to a build containing headless resume support.

---

## Providers & Model Slugs

Override defaults with `-p, --provider <provider>` and `-m, --model <model>`. The model accepts a pattern or ID in `provider/id` form and can include an optional `:<thinking>` suffix; `--list-models [search]` lists available models grouped by provider.

### OpenRouter approval gate

Choose a non-OpenRouter provider by default. Use the `openrouter` provider only after the user explicitly approves OpenRouter for that invocation. A request for a model or model family—even one available through OpenRouter—is not provider approval; ask before selecting `-p openrouter`.

| Provider (`-p`) | Model Slug Format (`-m`) | Examples |
|---|---|---|
| `openrouter` | **Must include vendor prefix** (`author/slug`) | `deepseek/deepseek-v4-flash`, `z-ai/glm-5.3-flash`, `qwen/qwen3.7-flash` |
| `codex` | Standard bare slug | `gpt-5.6-sol`, `gpt-5.6-luna`, `gpt-5.4` |
| `openai` | Standard bare slug | `gpt-4o`, `gpt-4o-mini`, `o3-mini` |
| `opencode` | Bare or contributor slug | `muse-spark-1.2-contributor` |
| Custom OpenAI | Matches custom provider ID from settings | Custom provider names configured in `settings.json` |

### Reasoning Effort (`-r, --reasoning`)
Values: `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `default`.
```bash
term2 -p codex -m gpt-5.6-sol -r medium
term2 --list-models gpt-5
```

### Remote SSH sessions

Run a session against a remote host. Non-lite SSH sessions require the remote working directory; the SSH port defaults to 22.

```bash
term2 --ssh user@host --remote-dir /path/to/project
term2 --ssh user@host --remote-dir /path/to/project --ssh-port 2222
```

### Authentication and diagnostics

Authentication commands open a browser for OAuth login and exit afterward:

```bash
term2 --grok-login
term2 --codex-login
```

Inspect the installed CLI without starting a session:

```bash
term2 --version
term2 --help
```

---

## Running term2 in hc (herdr-core)

Start interactive term2 workers in hc terminals with the supervise-panes helper,
which handles the traps below and returns the terminal's address:

```bash
python3 <supervise-panes>/scripts/hc_term2.py --name luna1 --cwd "$PWD" \
  --provider codex --model gpt-6-luna --effort medium --brief /abs/brief.md
```

What it works around, if you launch by hand:

- **No prompt on the command line**: that runs term2 headless (see Gotchas).
  Launch the TUI, `hc wait <t>` until idle, then `hc send <t> "<message>"`.
- **Daemon launch environment**: the term2 daemon refuses clients whose
  `PATH`, `TERM` and similar variables differ from its own (`handshake failed
  (forbidden): ... different launch environment`). The hc core's environment
  differs from the user's shell, so launch through the login shell
  (`hc run --bg --name t -- "$SHELL" -lic 'exec term2 ...'`) or add `--in-process`.
- **Absolute paths**: the hc core's `PATH` may not contain `term2` at all.
- **First message**: `term2 -i "<prompt>"` (v2.3.0-dev+b6f4088 and later)
  starts the TUI and submits the prompt once as its first message; the session
  stays steerable. Older builds needed an idle wait, `hc keys <t> ctrl+u` to
  clear a stray `\` left by a late terminal probe reply (fixed in term2 #543),
  then `hc send`.

hc reports term2's status (`hc get <t>` → `status: {app: term2, state: idle}`),
so `hc wait <t>` and `hc wait --children any` follow its turns. Read the screen
with `hc read <t>`.

Older herdr panes: herdr may not classify term2 panes (`agent_not_found`), so
its `agent prompt`, `agent get` and the herdr skill's `start_term2.py` fail.
Use `herdr pane read` and `herdr pane send-text` + `send-keys Enter`, or start
new workers in hc.

---

## Settings & Storage

- **Linux Settings Path**: `~/.local/state/term2-nodejs/settings.json`
- **macOS Settings Path**: `~/Library/Logs/term2-nodejs/settings.json`
- **Conversations / Logs**: `~/.local/share/term2-nodejs/conversations/`

CLI flags (`-p`, `-m`, `-r`, `-l`) override persisted settings for that invocation without mutating `settings.json`. `--quiet`, `--json`, and `--show-reasoning` affect non-interactive output; `--fork` only applies with `--resume`.

---

## Gotchas

- **Bare invocations start TUI**: Omitting a prompt string enters the interactive TUI. For background/scripted use, always pass the prompt as an argument.
- **A positional prompt is non-interactive and CANNOT be steered**: `term2 ... "<prompt>"` takes the non-interactive path (`source/cli.tsx` → `source/non-interactive.ts`). It never mounts Ink and never reads stdin, so **no mechanism can send it a mid-flight correction** — not `herdr pane send-text`, not `herdr agent prompt`. To change its instructions, let it finish or stop it, then launch a follow-up with `term2 --resume <id> "Updated brief"`; this is a new turn, not a mid-flight correction.

  Typing into such a pane is actively harmful: the **tty line discipline echoes** the text, so it shows up in `herdr pane read` and looks delivered, while the process never receives it. The bytes then sit in the tty input buffer and **the shell runs them when the process exits** (observed: `zsh: command not found: CORRECTION`). Quotes in the message open a `>` continuation prompt.

  **Verify, do not assume:** grep the run's tee'd stdout for a distinctive phrase from your message. Present in `herdr pane read` but absent from the tee log = terminal echo only. Headless runs persist conversation logs (including `--lite` runs); use `term2 --resume ls` from the same project directory to find their IDs. A transcript or a later resumed turn does not prove a mid-flight message was delivered.

  **Default to interactive when running under a terminal multiplexer.** Launch the TUI (`term2 -m <model> -p <provider> -r high`), passing the first message with `-i "<prompt>"` to keep it interactive. Without `-i`, in hc send the first message after `hc wait` reports idle (see [Running term2 in hc](#running-term2-in-hc-herdr-core)). In herdr, use `herdr agent prompt` when supported, else the [Herdr verified-idle initial-input fallback](../herdr/SKILL.md#initial-input-fallback-for-an-unintegrated-tui). Reserve positional prompts for contexts with no tty, such as a shell tool or pipeline.
- **Tool execution requires `--auto-approve`**: In non-interactive mode, tool calls are refused by default unless `--auto-approve` is passed.
- **Lite mode is a profile choice, not disposable storage**: `--lite` selects minimal context; it does not disable headless conversation persistence or erase history restored by `--resume`.
- **SSH requires a directory for full sessions**: Pass `--remote-dir` with `--ssh` unless using a lite session; use `--ssh-port` for non-default SSH ports.
- **Model discovery is provider-aware**: Use `--list-models` (optionally with a search term) instead of guessing model IDs.
- **Login flags exit after authentication**: `--grok-login` and `--codex-login` are setup commands, not conversation modes.
- **OpenRouter requires vendor prefix**: Passing bare `deepseek-v4-flash` to OpenRouter may fail; always pass `deepseek/deepseek-v4-flash` or `z-ai/glm-5.3-flash`.
- **Alternate screen output**: In terminal multiplexers, `term2` renders to the alternate screen. Standard scrollback reads (`recent-unwrapped`) will appear empty; read with `--source visible` instead.
