---
name: term2
description: Run, configure, and orchestrate term2 instances for interactive coding sessions or non-interactive CLI tasks. Use when launching term2 in hc (herdr-core) terminals or multiplexers (herdr, tmux), running non-interactive batch tasks via term2, configuring providers (OpenRouter, Codex, OpenAI, Grok, or custom endpoints), using the daemon/web/ACP interfaces, or querying term2 CLI flags and settings.
compatibility: Requires Node.js 24+, the term2 and term2-web binaries on PATH, or the corresponding dist entrypoint in a built repository checkout.
---

# term2

`term2` is a terminal and browser AI coding assistant with a React (Ink) TUI, one-shot headless runs, NDJSON output, SSH workspaces, a shared local daemon, ACP, and a packaged web UI. The npm bins are `term2` → `dist/cli.js` and `term2-web` → `dist/web.js`; the main CLI implementation starts at `src/app/cli.ts`.

## Invocation modes

### Interactive TUI

With no prompt, `term2` opens the interactive TUI and requires interactive stdin/stdout. To submit a positional prompt as the TUI's first input while keeping the session steerable, use `-i`/`--interactive`:

```bash
term2
term2 -p codex -m gpt-5.4
term2 -i "inspect the failing test"
```

> [!CAUTION]
> Never run bare `term2` inside an agent tool-execution subshell: it waits for TTY input. Use an hc terminal or multiplexer pane for interactive sessions.

### Headless / scripted

Without `--interactive`, one or more positional prompt arguments select a one-shot headless run. It does not read stdin for steering and exits after the run:

```bash
term2 "explain this function"
term2 --auto-approve "run tests and fix any lint errors"  # reviewer may still refuse
term2 --json -q "summarize recent git commits"
term2 --show-reasoning "design an architecture plan"
```

Headless runs never ask a person for approval. By default, only work admitted without approval runs; tool approvals that would wait for a person are refused, and questions have no headless answer. `--auto-approve` changes an `off` approval policy to `auto` unless `--approval-mode` was explicit. It delegates to the approval reviewer; it is **not** blanket permission for every tool. The accepted policies are `off`, `auto`, `unattended`, and `always`. Even under `always`, questions, explicit-user decisions, Docker-host-control restrictions, hooks, Term2 settings, and git hooks/config remain protected. See the safety notes in `term2 --help` before using `always`.

Output controls:

- `--json` emits NDJSON events on stdout, including run errors and a final `run_summary`/`completed` sequence. Daemon and other diagnostics can still use stderr.
- `-q`/`--quiet` suppresses non-error diagnostics on stderr in headless mode.
- `--show-reasoning` streams reasoning deltas to stderr in plain headless output.
- Exit status is 0 for completion, 2 for context/budget pauses or blocked turns, and 1 for other failures or cancellation without a signal.

### Session resumption

Without a follow-up prompt, resume opens the TUI. A follow-up prompt makes resume headless:

```bash
term2 --resume                         # TUI: latest conversation in this workspace
term2 --resume <session-id>            # TUI: specific conversation
term2 --resume <id> --fork             # TUI: fork into a fresh conversation
term2 --resume ls                      # List recent conversations (alias: list)
term2 --resume <id> "Continue the task" # Headless: append to the same conversation
term2 --resume last "Continue the task" # Headless: append to the latest conversation
term2 --resume <id> --fork --json "Try another approach"
```

Use `last`, the bare UUID printed by the list command, or its `conv_<uuid>` form. Because `--resume`'s optional value consumes the next token, pass `--resume last "follow-up"` when continuing the latest conversation headlessly (`--resume "follow-up"` treats the prompt as an ID). Run locally from the conversation's project directory; SSH conversations also require the matching endpoint and remote root. A missing or foreign conversation fails instead of creating a replacement. `--fork` copies the conversation to a new ID and leaves the source unchanged. Saved model, profile, reasoning, goal, and rollover history are restored; explicit CLI selection flags override the restored selection for the launch without rewriting global `settings.json`. `--resume ls` accepts neither a prompt nor `--fork`.

## Flags and subcommands

The main parser is `src/app/cli-args.ts`; dispatch is in `src/app/cli.ts`.

### Session flags

- Selection: `-m/--model`, `-p/--provider`, `-r/--reasoning`, `--goal <text>`, and `--goal-criteria <text>` (requires `--goal`; each goal field is limited to 2,000 characters).
- Compatibility profiles: `-l/--lite` and hidden `--profile bare|standard|full|lite` select **Bare**. Lite is not a separate minimal-context or disposable-storage mode. Dropped Plan/Pair/Mentor/Orchestrator workflows are not available as explicit CLI profiles.
- Approval: `--auto-approve`, `--approval-mode <mode>`, and `--show-review`.
- Remote/control: `--ssh <host-or-user@host>`, `--remote-dir <path>`, `--ssh-port <port>`, `--control-socket[=<name>]`, and `--discord-input`.
- Discovery/auth: `--list-models [search]`, `--refresh` (only with `--list-models`), `--grok-login`, and `--codex-login`.
- Sessions/host: `-R/--resume [conversation-id|last|ls]`, `--fork`, and global `--in-process`.
- Informational: `-h/--help` and `-v/--version`.

`--provider` requires `--model`; provider-only selection is rejected. A bare `-m`/`--model` opens the model picker only in an eligible interactive TTY session. In headless mode it is a no-op; ambiguous model patterns choose the highest-ranked match with a warning, while an unmatched pattern fails.

### Subcommands

Subcommands must be the first argument (apart from the globally stripped `--in-process` flag):

| Command | Current behavior |
| --- | --- |
| `term2 serve` | Runs the lower-level web gateway. Requires `--local-owner <userId>` and at least one `--bff-key <kid>=<pem>` or `--pairing`. Defaults to a Unix socket and read-only workspace grants. |
| `term2 acp` | Serves ACP over stdio. Accepts only `--provider`, `--model`, and `--effort`; starts in Ask mode with the sandbox required and rejects `--auto-approve`. Use an exact model ID or `<provider>/<model>` for non-interactive resolution. |
| `term2 daemon [start\|status\|stop]` | Manages the per-user daemon. Supports `--socket`, `--state-dir`, `--force`, `--idle-exit-ms`, and `--foreground`. Manual `start` runs in the foreground. |
| `term2 control ...` | Drives an interactive control socket: `list [--status]`, `status`, `get`, `submit`, `steer`, `interrupt`, and `wait-turn`. Requires an absolute `XDG_RUNTIME_DIR`; submit/steer text comes from stdin. |
| `term2 discord ...` | Runs the explicitly opted-in Discord bridge. Use `term2 discord --help` for config and `--save-token` enrollment. |
| `term2 sandbox-network ...` | Manages current-project approvals: `allow\|revoke <host> <port>` or `listen <allow\|revoke>`. |
| `term2 doctor antigravity\|claude [--no-live]` | Checks an external agent installation, containment, login, and optionally live network behavior. |

The packaged web build also recognizes first-argument `--server`, `--login-connect`, and `--logout-connect`; these are not normal session flags.

## Providers, models, and reasoning

Built-in LLM provider IDs are `openai`, `openrouter`, `codex`, and `grok`. Other adapters are configured as custom connections in `settings.json` under `providers[]`: `openai`, `openai-compatible`, `llama.cpp`, `anthropic`, `google`, or `opencode`. Thus `opencode` is a custom provider **type**, not a built-in provider ID; its configured connection ID is what `-p` accepts. Web-search providers (`exa`, `tavily`, `firecrawl`, `searxng`) use a separate registry, not main-model `-p` selection. Prefer `/providers` in the TUI or the web provider settings over hand-editing credentials.

Override defaults with `-p, --provider <provider>` and `-m, --model <model>`. The model can be a catalog pattern or ID, optionally prefixed by a known provider as `provider/id`, and may end in a recognized `:<effort>` suffix (unrecognized suffixes such as `:batch` remain part of the model ID). An explicit `-r` wins over the suffix. Use provider-discovery rather than guessing IDs:

```bash
term2 --list-models
term2 --list-models gpt-5
term2 --list-models --refresh
```

### OpenRouter approval gate

Choose a non-OpenRouter provider by default. Use the `openrouter` provider only after the user explicitly approves OpenRouter for that invocation. A request for a model or model family—even one available through OpenRouter—is not provider approval; ask before selecting `-p openrouter`.

OpenRouter model IDs use the provider's native `vendor/slug` form. Select or copy the exact ID from `--list-models`; do not assume a bare model slug is valid.

### Reasoning effort

`-r/--reasoning` accepts exactly:

```text
default, none, minimal, low, medium, high, xhigh
```

For example: `term2 -p codex -m gpt-5.4 -r medium`.

## Daemon, web, and SSH behavior

### Shared daemon

On supported platforms, local TUI, headless, `serve`, web, and ACP launches use a per-user daemon by default. The first launch auto-starts it; an auto-started daemon exits after 10 idle minutes, while one started manually stays up until stopped (unless given an idle timeout). Native Windows does not use this Unix-socket daemon.

```bash
term2 daemon status
term2 daemon stop          # graceful; add --force for immediate shutdown
term2 --in-process "one-shot without the daemon"
```

`--in-process`, `TERM2_IN_PROCESS=1`, or `TERM2_DAEMON_MODE=0` selects the in-process host. SSH, over-long Unix socket paths, custom `serve --issuer/--audience`, and ACP v1 clients have their own in-process fallback rules.

A running daemon keeps its startup environment. Provider credentials/endpoints, proxy/TLS settings, and the settings directory are checked at attach; a mismatch is refused rather than silently changing the daemon. **`PATH`, `TERM`, terminal multiplexer variables, and temp-directory variables are not compared.** If the daemon's shell or executable environment is unsuitable, use the matching environment, stop it, or launch with `--in-process`.

### Browser interfaces

`term2-web` starts the packaged Next.js UI and its private gateway, normally at `http://127.0.0.1:3000`. Read-write folder access is allowed by default; pass `--read-only` to forbid it. `--port` overrides the port. For trusted-LAN use, `term2-web --lan [IPv4]` enables HTTPS and device pairing; `--no-tls` disables encryption and `--no-auth` grants owner access to anyone who can reach the listener—treat the latter as unsafe on an untrusted network.

`term2 --server` is the separate Term2 Connect personal-remote UI. First-time remote access requires an explicit interactive opt-in and account confirmation. Manage its optional persistent service with `term2 --server install|status|stop|uninstall`; disconnect locally with `term2 --logout-connect`.

`term2 serve` is the lower-level gateway used by these launchers, not a synonym for either browser command. Its default transport is `<state-dir>/gateway.sock`; network mode requires `--listen <host:port> --tls-cert <pem> --tls-key <pem>`, loopback unless `--allow-remote` is explicit. Unlike `term2-web`, it is read-only unless `--allow-write` is passed.

### SSH workspaces

```bash
term2 --ssh user@host --remote-dir /path/to/project
term2 --ssh host-alias --remote-dir /path/to/project --ssh-port 2222
term2 --ssh user@host --lite "summarize the remote home directory"
```

`--remote-dir` is required except with `--lite`; lite SSH without a directory uses the remote login home. The target may be a host, `user@host`, or an alias from `~/.ssh/config`. The simple resolver reads `Host`, `HostName`, `User`, `Port`, and `IdentityFile`; precedence is explicit CLI port, config port, then 22. Relative remote directories resolve against the remote login directory, never the local cwd. SSH launches run in-process and are not filesystem-isolated: selecting the SSH target authorizes unconfined shell execution on that remote workspace.

Authentication commands such as `--grok-login` and `--codex-login` perform browser/OAuth setup and exit; they do not start a conversation.

## Settings and storage

Default paths (XDG environment variables replace the shown Linux roots):

| Purpose | Linux | macOS | Windows |
| --- | --- | --- | --- |
| Settings | `~/.local/state/term2-nodejs/settings.json` | `~/Library/Logs/term2-nodejs/settings.json` | `%LOCALAPPDATA%\term2-nodejs\Log\settings.json` |
| Native conversations | `~/.local/share/term2-nodejs/conversations-next/` | `~/Library/Application Support/term2-nodejs/conversations-next/` | `%LOCALAPPDATA%\term2-nodejs\Data\conversations-next\` |
| Logs | `~/.local/state/term2-nodejs/logs/` | `~/Library/Logs/term2-nodejs/logs/` | `%LOCALAPPDATA%\term2-nodejs\Log\logs\` |

`TERM2_CONVERSATIONS_DIR` selects a different native conversation store. The legacy `conversations` directory is read-only and refused; do not point the CLI at it. `TERM2_SETTINGS_DIR` overrides the daemon's settings directory. Codex/Grok credential files and Connect registration use `TERM2_CONFIG_DIR` or the platform config directory instead—`TERM2_CONFIG_DIR` does not relocate `settings.json`.

CLI model/provider/reasoning/profile/output flags are launch-scoped and do not mutate `settings.json`. Interactive settings changes made deliberately through the TUI or web UI can persist separately.

## Running term2 in hc (herdr-core)

Start interactive term2 workers in hc terminals with the supervise-panes helper, which handles terminal lifecycle and returns the terminal's address:

```bash
python3 <supervise-panes>/scripts/hc_term2.py --name luna1 --cwd "$PWD" \
  --provider codex --model <model> --effort medium --brief /abs/brief.md
```

When launching by hand:

- With no prompt, term2 opens the TUI. Wait until idle, then use `hc send <t> "<message>"`. Alternatively, launch with `-i "<prompt>"` to submit the first message while keeping the session steerable.
- A positional prompt without `-i` is headless; do not expect terminal input to steer it.
- Use an absolute path to the installed bin or built `dist/cli.js` if the hc environment's `PATH` is unreliable. The daemon retains its startup `PATH`; use `--in-process` when its shell or tool environment differs from the current shell.
- `PATH`/`TERM` differences alone do not cause the current daemon handshake refusal. Provider credential/endpoint, proxy, and settings-directory mismatches do; match those or use `--in-process`.

`hc get <t>` reports term2 status, so `hc wait <t>` and `hc wait --children any` can follow turns. Read the screen with `hc read <t>`.

Older herdr panes may not classify term2 (`agent_not_found`), so herdr agent commands and its term2 starter can fail. In that case use `herdr pane read` and `herdr pane send-text` plus Enter, or prefer new hc workers.

## Gotchas

- **Prompt routing:** no prompt → TUI; positional prompt → headless; positional prompt plus `-i` → TUI with an initial message.
- **No stdin steering in a one-shot run:** typing into its pane can produce terminal echo that looks delivered while the process never reads it; buffered input may reach the shell after exit. For steering, use an interactive `-i` session (optionally with its control socket); otherwise start a later `--resume <id> "Updated brief"` (or `--resume last "Updated brief"`) turn. Verify delivery in the run output, not just pane echo.
- **Headless conversations persist:** `--lite` still uses the native conversation store and can be resumed. It is a profile compatibility alias, not disposable storage.
- **Project directory matters:** fresh non-lite launches from the home or filesystem root directory are refused/guarded. Start in a project subdirectory; resume, SSH, and lite have separate guard behavior.
- **SSH directory:** pass `--remote-dir` for full SSH sessions, or use `--lite` to select the remote home.
- **Alternate screen:** in multiplexers, ordinary scrollback reads can be empty. Read the visible pane with the multiplexer's visible-screen option (for example, `recent-unwrapped --source visible` where supported).
- **Discovery and login:** use `--list-models` instead of guessing IDs; login flags are setup commands and exit after authentication.
