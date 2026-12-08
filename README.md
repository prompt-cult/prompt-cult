# prompt-cult

This is the prompt-cult organisation's documentation and articles repository.
The published catalog lives at
<https://prompt-cult.github.io/prompt-cult/>. Skills and tools are maintained
in separate public project repositories; this README indexes their verified
`SKILL.md` entry points.

## Skills

The index covers user-facing skill documents found in public prompt-cult
repository trees. Source captures under `sources/` and test fixtures are not
catalogued as standalone skills.

### Maintained skills

| Skill | What it is | Entry point |
|---|---|---|
| [vanilla-pod-js](https://github.com/prompt-cult/prompt-cult) | Framework-free browser JavaScript with generated JTD validators, frozen data at the trust boundary, typed NDJSON fetchers, and JSDoc checking without transpiling | [SKILL.md](https://github.com/prompt-cult/prompt-cult/blob/main/skills/vanilla-pod-js/SKILL.md) |
| [rodney](https://github.com/simonw/rodney) | Exploratory browser testing with the rodney Chrome automation CLI: one controlled session, micro-fragment see/touch/input steps, and a strict no-scripted-user-flows rule | [SKILL.md](https://github.com/prompt-cult/prompt-cult/blob/main/skills/rodney/SKILL.md) |
| [deleting-dead-code](https://github.com/prompt-cult/deleting-dead-code) | Deletion-first rationalisation of git-tracked code and documentation, with explicit checks before removing whole files | [SKILL.md](https://github.com/prompt-cult/deleting-dead-code/blob/main/SKILL.md) |
| [codex-chat-history](https://github.com/prompt-cult/codex-chat-history) | Backup, search, inspect, and export Codex CLI session rollout JSONL | [SKILL.md](https://github.com/prompt-cult/codex-chat-history/blob/main/codex_chat_history/SKILL.md) |
| [gh-actions-monitor](https://github.com/prompt-cult/gh-action-monitor) | Blocking poll loop over fresh GitHub Actions run and PR-check state when `gh --watch` stalls agentic harnesses; POSIX wrapper with bounded timeout and unique per-run logs | [SKILL.md](https://github.com/prompt-cult/gh-action-monitor/blob/main/gh-actions-monitor/SKILL.md) |
| [git-veil-everyday](https://github.com/prompt-cult/git-veil) | Everyday encrypted-secret workflow for repositories already using git-veil | [SKILL.md](https://github.com/prompt-cult/git-veil/blob/main/SKILL.md) |
| [stardust-search-template](https://github.com/prompt-cult/stardust-search-template) | Provision an IPv6-only Scaleway Stardust search service with OpenResty, FastAPI, Whoosh, bearer auth, and HTTPS | [SKILL.md](https://github.com/prompt-cult/stardust-search-template/blob/main/skills/stardust-search-template/SKILL.md) |
| [total-recall](https://github.com/prompt-cult/total-recall) | Mine, index, search, and summarise agent session history across OpenCode, Vibe, Codex, and Pi through an MCP server or CLI | [skills/](https://github.com/prompt-cult/total-recall/tree/main/skills) |
| [opencode-db-vacuum](https://github.com/prompt-cult/total-recall) | Reclaim space and safely swap the OpenCode SQLite session store with verification and rollback | [SKILL.md](https://github.com/prompt-cult/total-recall/blob/main/skills/opencode-db-vacuum/SKILL.md) |
| [ticketing — Mistral Vibe](https://github.com/prompt-cult/mistral-vibe-ticketing) | Durable tickets, numbered todos, and subagent delegation for Mistral Vibe | [SKILL.md](https://github.com/prompt-cult/mistral-vibe-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [ticketing — Pi](https://github.com/prompt-cult/pi-ticketing) | Durable tickets, numbered todos, and subagent delegation for Pi | [SKILL.md](https://github.com/prompt-cult/pi-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [codex-ticketing](https://github.com/prompt-cult/codex-ticketing) | Create, inspect, comment on, and update tickets from Codex, including delegated ownership | [SKILL.md](https://github.com/prompt-cult/codex-ticketing/blob/main/skills/codex-ticketing/SKILL.md) |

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

Operator guide: [Stop waiting blind on GitHub Actions](docs/posts/gh-actions-monitor.html).
简体中文：[不要再盲目等待 GitHub Actions](docs/posts/gh-actions-monitor-cn.html)。
