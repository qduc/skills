# Worker observation

Read this before supervising persistent terminal workers. Native host workers
use the host's own wait and inspection tools; process-runtime workers use
receipts and process identity through `coord_runtime.py observe`.

## One wait, not a poll

For hc workers, arm one `hc wait --children any --timeout 1800` as a
harness-managed background job. hc tracks each child's status itself, so this
single wait covers what a separate watcher used to: it returns when a child's
turn ends, when it blocks on a dialog, hits an error or exits, and when a
message (a worker's `hc send` report) reaches you. hc also notes blocked, error
and exit events into your input unless the worker was started with
`--no-notify`. A finished turn without a report file is the stall signal.

Re-arm the wait after it returns. Keep one armed at a time; several waits
compete for the same news.

Term2 workers end a turn whenever they wait on their own background commands,
so with several of them busy, `--children any` wakes you every few minutes for
nothing. Once workers are past admission, wait on their completion files
instead: one background loop over every report or marker path, with a hard
`timeout` of about 25 minutes. Treat the timeout as a check-in, and sweep every
worker. hc still types a worker's `hc send` report, blocked, error and exit
notes into your input, so you don't lose those.

## On every wake

1. Run `date`, and judge elapsed time against the last checkpoint.
2. Read the wait's result and every report that arrived since.
3. Sweep each live worker you own: `hc get <name>` for status and turn, the
   report file's mtime, and new commits or diff activity in its worktree.
4. Act on what changed: accept a report, resolve a blocker, steer a stalled
   worker, or leave an active worker alone.

A quiet terminal alone doesn't establish no progress, and a running wait
doesn't prove any worker is active. Compare report, commits and worktree since
the last checkpoint before calling a worker stalled.

## Blockers and stalls

- `blocked`: read the screen. Answer only decisions covered by recorded
  authority; otherwise escalate the exact question to the user.
- Provider error (`Model request stalled`, `service_unavailable_error`,
  `Use /retry turn`): hc reports a Term2 worker in this state as plain `idle`,
  not `error`, so the only signal is a finished turn with no report. Read the
  screen. Reconcile partial effects, then `hc send <name> "/retry-turn"`. If a
  message was sent during the failed turn, Term2 shows **Queue paused** and
  ignores pasted text. Press `hc keys <name> r` to resume, which runs the queued
  message as the next turn with full history, or `x` to discard it. Confirm activity
  resumed. If recovery fails, do not automatically re-dispatch uncertain work.
- Turn ended, no report: read the last screen. A Term2 footer showing
  `Tasks · N active` means it ended the turn to wait on its own background
  commands (usually long test runs) and resumes when they finish. hc shows
  that as `idle` too. That's not a stall; re-arm the wait. Otherwise, if it stopped early, steer it
  with the specific remaining work; if it is waiting on you, answer.
- Exited: inspect partial output and the worktree before relaunching under a
  new name with a brief that states what is already done.

## Steering and receipt

Decide steerability at dispatch: interactive TUIs only, never a positional
one-shot prompt. For a dispatch or correction, confirm receipt from the turn
advancing (`hc get`) or the worker's activity. Never ask the worker to reply
with an acknowledgement; some models send it and then stop.

Do not wait for another notification from a finished worker before starting
the next action.

## Older Herdr-bound tasks

Workers still in Herdr panes keep the delegate skill's `watch_workers.py`
watcher (`--follow` under a monitor, `mark-read` after reading each report).
When Herdr cannot classify a Term2 pane (`agent_not_found`), its status signals
are absent; wait on the report file with a hard timeout instead.
