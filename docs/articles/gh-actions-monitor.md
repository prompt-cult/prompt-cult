---
title: Stop waiting blind on GitHub Actions
description: Why gh watch stalls agentic harnesses and how gh-actions-monitor restores bounded, observable CI polling.
date: 2026-12-04
slug: gh-actions-monitor
---

# Stop waiting blind on GitHub Actions

[`gh-actions-monitor`](https://github.com/prompt-cult/gh-action-monitor) is a
small polling tool for agents that need fresh GitHub Actions run or PR-check
state without trusting `gh --watch`. Repository:
[`prompt-cult/gh-action-monitor`](https://github.com/prompt-cult/gh-action-monitor).
Version 0.2.3 adds a safe global logging opt-in with a unique file for every
invocation.

## The failure mode

`gh watch` can look sensible in a terminal and still be wrong for an agentic
harness. A long blind sleep hides state transitions. When the refresh finally
arrives, the answer may be stale, the harness may already be near its own
timeout, and the agent has learned nothing useful while waiting. In the worst
case the run failed minutes ago, but the session is still asleep.

The wrapper exists to prevent that stalled work. It polls fresh `gh` state on
a short interval and returns as soon as the monitored run or checks settle.
The Lua implementation remains canonical; the POSIX `sh` wrapper only adds
runtime detection and optional process controls.

## Basic use

Watch one run:

```sh
gh-actions-monitor run RUN_ID \
  --repo OWNER/REPO \
  --interval 15 \
  --soft-deadline 480 \
  --timeout 1200
```

Watch all checks on a pull request and stop early on a failure:

```sh
gh-actions-monitor pr-checks PR_NUMBER \
  --repo OWNER/REPO \
  --interval 15 \
  --soft-deadline 480 \
  --timeout 1200 \
  --fail-fast
```

The important options:

- `--interval` controls how often fresh state is requested.
- `--soft-deadline` forces a re-check when a run looks suspiciously stuck.
- `--timeout` bounds the monitor's own wait.
- `--fail-fast` returns as soon as a PR check fails.
- `--verbose` is available when a handover needs more detail.

Exit codes are stable: `0` success, `2` monitored failure, `3` soft deadline,
`4` hard timeout, and `5` tool or `gh` error.

## Optional wrapper controls

The wrapper has a direct `exec` fast path. When no optional environment control
is set, it does not invoke `timeout`, `gtimeout`, `tee`, or `mktemp`.

### External timeout

`GH_ACTIONS_MONITOR_TIMEOUT` bounds the complete Lua process, including a
hung `gh` child. It is independent of the tool's `--timeout` option:

```sh
GH_ACTIONS_MONITOR_TIMEOUT=1200 \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO
```

The selected `timeout` or `gtimeout` status is passed through unchanged;
GNU-style timeout commands commonly return `124` on expiry.

### Unique per-run logs

`GH_ACTIONS_MONITOR_LOG_DIR` is the safe global opt-in. The wrapper creates the
directory and uses `mktemp` to allocate a unique file for each invocation, so
concurrent runs never share a writer:

```sh
GH_ACTIONS_MONITOR_LOG_DIR=.tmp/logs/gh-actions-monitor \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200
```

`GH_ACTIONS_MONITOR_LOG` remains the explicit per-command override and takes
precedence over the directory:

```sh
GH_ACTIONS_MONITOR_LOG=.tmp/logs/monitor_00.txt \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO
```

Built-in logging tees combined stdout/stderr while preserving the Lua tool's
exit status.

## Dependencies and progressive disclosure

Required:

- `gh`
- `jq`
- LuaJIT, or `lua` for the Lua 5.1 API

Optional:

- `timeout` or `gtimeout`, only with `GH_ACTIONS_MONITOR_TIMEOUT`
- `tee`, with either logging variable
- `mktemp`, with `GH_ACTIONS_MONITOR_LOG_DIR` when no explicit log file is set
- `actionlint`, for workflow validation
- `shellcheck`, for wrapper linting

`timeout` may be absent on macOS. Coreutils provides `gtimeout` and may expose
`timeout` through `libexec/gnubin`. Check with `command -v timeout` and
`command -v gtimeout`; ask before installing anything.

Before enabling global defaults, check availability with `command -v`, explain
that an external timeout can terminate a legitimately long run and that logs
may contain repository or run metadata, and ask before editing a shell profile.
After approval, these zsh lines enable the wrapper, a 30-minute external
timeout, and private per-invocation logs:

```zsh
export PATH="$HOME/.config/opencode/skills/gh-actions-monitor/gh-actions-monitor:$PATH"
export GH_ACTIONS_MONITOR_TIMEOUT=1800
export GH_ACTIONS_MONITOR_LOG_DIR="$HOME/.local/state/gh-actions-monitor"
```

## Proven operating discipline

The wrapper fixes the wait, but the surrounding agent discipline still
matters.

### Pause before inspecting a fresh run

GitHub needs a moment to register a push or PR event. Do not immediately assume
that an empty run list means failure. Use a short bounded pause, then query:

```sh
sleep 5
timeout 15 gh run list --repo OWNER/REPO --branch BRANCH --limit 4
```

### Use stable job IDs

For targeted reruns and failure inspection, use the job's stable `databaseId`,
not the number from a browser URL:

```sh
timeout 30 gh run view RUN_ID --repo OWNER/REPO --json jobs \
  --jq '.jobs[] | {name, databaseId, conclusion, url}'
```

```sh
gh run rerun RUN_ID --repo OWNER/REPO --job DATABASE_ID
```

### Prefer one blocking monitor

Do not replace the monitor with repeated manual polling. Do not cancel an
active run just to accelerate iteration. Wait for it to settle, then rerun only
failed or cancelled jobs when appropriate.

### Keep logs complete and attributable

Write logs under the gitignored `.tmp/` directory. Use one numbered clobber
file per command, or let `GH_ACTIONS_MONITOR_LOG_DIR` allocate the unique file.
Never give one file two writers.

Do not use `head` or `tail` on a live log to guess what happened. Read the
whole captured file, or grep the tee'd file for the relevant run, job, or
error. Record the run ID, head SHA, and exact log path in the handover.

When using a manual `tee` pipeline, enable `pipefail` so `tee` cannot mask the
monitor's exit status:

```zsh
setopt pipefail
gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200 2>&1 \
  | tee .tmp/logs/monitor_00.txt
```

```bash
set -o pipefail
gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200 2>&1 \
  | tee .tmp/logs/monitor_00.txt
```

### Validate workflows before pushing

Use `actionlint` and make intentional exceptions explicit:

```sh
actionlint \
  -ignore 'label "custom-runner-[^"]+" is unknown' \
  -ignore 'SC2046' \
  -ignore 'SC2086' \
  .github/workflows/build.yml
```

Treat separately named workflows such as Build and Pages as separate
validation lanes, not duplicate builds.

## Raw Lua escape hatch

The wrapper is optional. Bypass runtime detection and wrapper controls by
invoking the canonical tool directly:

```sh
luajit gh-actions-monitor/gh-actions-monitor.lua run RUN_ID --repo OWNER/REPO
```

The operational goal is simple: never let a CI wait become a blind sleep, and
never let a pipeline hide the status that matters.
