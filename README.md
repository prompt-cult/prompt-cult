# prompt-cult

This is the prompt-cult organisation's documentation and articles repository.
The published catalog lives at
<https://prompt-cult.github.io/prompt-cult/>. Skills and tools are maintained
in separate public project repositories; this README indexes their verified
`SKILL.md` entry points.

## Skills

The index covers user-facing skill documents found in public prompt-cult
repository trees. Source captures under `sources/` and test fixtures are not
catalogued as standalone skills. Fork-specific skills and skills in archived
repositories are listed separately.

### Maintained skills

| Skill | What it is | Entry point |
|---|---|---|
| [vanilla-pod-js](https://github.com/prompt-cult/prompt-cult) | Framework-free browser JavaScript with generated JTD validators, frozen data at the trust boundary, typed NDJSON fetchers, and JSDoc checking without transpiling | [SKILL.md](https://github.com/prompt-cult/prompt-cult/blob/main/skills/vanilla-pod-js/SKILL.md) |
| [deleting-dead-code](https://github.com/prompt-cult/deleting-dead-code) | Deletion-first rationalisation of git-tracked code and documentation, with explicit checks before removing whole files | [SKILL.md](https://github.com/prompt-cult/deleting-dead-code/blob/main/SKILL.md) |
| [codex-chat-history](https://github.com/prompt-cult/codex-chat-history) | Backup, search, inspect, and export Codex CLI session rollout JSONL | [SKILL.md](https://github.com/prompt-cult/codex-chat-history/blob/main/codex_chat_history/SKILL.md) |
| [gh-actions-monitor](https://github.com/prompt-cult/gh-action-monitor) | Blocking poll loop over fresh GitHub Actions run and PR-check state when `gh --watch` is not sufficient | [SKILL.md](https://github.com/prompt-cult/gh-action-monitor/blob/main/gh-actions-monitor/SKILL.md) |
| [git-veil-everyday](https://github.com/prompt-cult/git-veil) | Everyday encrypted-secret workflow for repositories already using git-veil | [SKILL.md](https://github.com/prompt-cult/git-veil/blob/main/SKILL.md) |
| [stardust-search-template](https://github.com/prompt-cult/stardust-search-template) | Provision an IPv6-only Scaleway Stardust search service with OpenResty, FastAPI, Whoosh, bearer auth, and HTTPS | [SKILL.md](https://github.com/prompt-cult/stardust-search-template/blob/main/skills/stardust-search-template/SKILL.md) |
| [total-recall](https://github.com/prompt-cult/total-recall) | Mine, index, search, and summarise agent session history across OpenCode, Vibe, Codex, and Pi through an MCP server or CLI | [SKILL.md](https://github.com/prompt-cult/total-recall/blob/main/skills/total-recall/SKILL.md) |
| [opencode-db-vacuum](https://github.com/prompt-cult/total-recall) | Reclaim space and safely swap the OpenCode SQLite session store with verification and rollback | [SKILL.md](https://github.com/prompt-cult/total-recall/blob/main/skills/opencode-db-vacuum/SKILL.md) |
| [opencode-ticketing](https://github.com/prompt-cult/opencode-ticketing) | Durable tickets, numbered todos, and subagent delegation for OpenCode | [SKILL.md](https://github.com/prompt-cult/opencode-ticketing/blob/main/skills/opencode-ticketing/SKILL.md) |
| [ticketing — Mistral Vibe](https://github.com/prompt-cult/mistral-vibe-ticketing) | Durable tickets, numbered todos, and subagent delegation for Mistral Vibe | [SKILL.md](https://github.com/prompt-cult/mistral-vibe-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [ticketing — Pi](https://github.com/prompt-cult/pi-ticketing) | Durable tickets, numbered todos, and subagent delegation for Pi | [SKILL.md](https://github.com/prompt-cult/pi-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [codex-ticketing](https://github.com/prompt-cult/codex-ticketing) | Create, inspect, comment on, and update tickets from Codex, including delegated ownership | [SKILL.md](https://github.com/prompt-cult/codex-ticketing/blob/main/skills/codex-ticketing/SKILL.md) |

### Fork-specific skills

These skills belong to the organisation's public
[`opencode` fork](https://github.com/prompt-cult/opencode).

| Skill | What it is | Entry point |
|---|---|---|
| [effect](https://github.com/prompt-cult/opencode) | Effect v4 / effect-smol TypeScript conventions for the OpenCode codebase | [SKILL.md](https://github.com/prompt-cult/opencode/blob/dev/.opencode/skills/effect/SKILL.md) |
| [rtl-aware-development](https://github.com/prompt-cult/opencode) | RTL/LTR behaviour across the OpenCode web app, desktop app, CSS, interactions, and Electron title bars | [SKILL.md](https://github.com/prompt-cult/opencode/blob/dev/.opencode/skills/rtl-aware-development/SKILL.md) |

### Archived repository skills

These repositories are public but archived; their skills remain available as
snapshots.

| Skill | What it is | Entry point |
|---|---|---|
| [babysit-pr](https://github.com/prompt-cult/codex-proxy) | Continuously monitor PR review feedback, CI checks, and mergeability until merge, closure, or a blocker | [SKILL.md](https://github.com/prompt-cult/codex-proxy/blob/simbo1905/.codex/skills/babysit-pr/SKILL.md) |
| [codex-bug](https://github.com/prompt-cult/codex-proxy) | Diagnose `openai/codex` bug reports and decide whether to verify, request information, or explain expected behaviour | [SKILL.md](https://github.com/prompt-cult/codex-proxy/blob/simbo1905/.codex/skills/codex-bug/SKILL.md) |
| [remote-tests](https://github.com/prompt-cult/codex-proxy) | Run Codex integration tests through the remote executor | [SKILL.md](https://github.com/prompt-cult/codex-proxy/blob/simbo1905/.codex/skills/remote-tests/SKILL.md) |
| [test-tui](https://github.com/prompt-cult/codex-proxy) | Exercise the Codex TUI interactively with trace logging | [SKILL.md](https://github.com/prompt-cult/codex-proxy/blob/simbo1905/.codex/skills/test-tui/SKILL.md) |
| [opencode-chat-history](https://github.com/prompt-cult/opencode-chat-history) | List and export local OpenCode SQLite session history as Chat-JSONL or text | [SKILL.md](https://github.com/prompt-cult/opencode-chat-history/blob/main/opencode_chat_history/skills/SKILL.md) |
| [tix-qa-sweep](https://github.com/prompt-cult/gitoxide) | Validate every visible commit in a Tix-managed stack oldest-first under a fast or thorough QA profile | [SKILL.md](https://github.com/prompt-cult/gitoxide/blob/main/.agents/skills/tix-qa-sweep/SKILL.md) |

## Tooling this organisation maintains

- [json-type-definition-RFC-8927](https://github.com/prompt-cult/json-type-definition-RFC-8927) —
  ahead-of-time RFC 8927 JTD code generator (jtd-codegen) with
  compatibility suites for JavaScript, Lua, Python, Rust, and WASM.

## Related organisations

- [lua-lunet](https://github.com/lua-lunet) — Lua and LuaJIT tooling in
  the same constellation.

## Site

The published catalog lives at
<https://prompt-cult.github.io/prompt-cult/> (served from `docs/`).

## Working conventions

- Major work items are delegated to subagents — one spec per item, one
  agent per spec, agents stage their work and never commit, the
  orchestrator reviews the diff and commits. No specific agent tool is
  mandated; the process is documented in
  [opencode-ticketing](https://github.com/prompt-cult/opencode-ticketing).
  See `AGENTS.md`.
- Scratch work lives in `.tmp/`, which is gitignored and disposable.
- `sources/` holds newest-version captures with provenance.
