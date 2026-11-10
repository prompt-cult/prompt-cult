# pi-ticketing

**Tickets, todos, and delegation for pi. One SQLite file. Every session, every repo.**

`pi-ticketing` is the pi-native port of the same ticketing contract that powers
[opencode-ticketing](https://github.com/prompt-cult/opencode-ticketing) and
[mistral-vibe-ticketing](https://github.com/prompt-cult/mistral-vibe-ticketing).
It provides a Jira-like experience for pi agents: immutable records with
append-only comment streams, a hot todo list that mirrors status onto tickets,
and subagent delegation with injected ticket namespaces.

## Core Workflow

1. **Create a ticket** — `ticket_add todo="one-line summary" md_content=<spec>`
   returns the permanent global number **N**. The body is written once, here —
   never after. Your session is stamped as the owner; you never pass a session
   id to add.
2. **Todo** — append item **`N: <descriptive name>`** at the end of the list.
   Closing the item closes ticket N automatically (fail-open).
3. **Work** — everything after creation is a comment:
   `ticket_comment id=N content="..."` — a short go/no-go note (≤1000 chars).
4. **Status** — `ticket_status id=N rollout_id=<owner> status=...` is the only
   mutation. To supersede, set the status and name the replacement ticket in
   a comment.
5. **Delegate** — `delegate { id: N, task: "..." }` hands the ticket to a spawned
   pi subagent with an isolated context. The delegatee's first calls are
   `ticket_get id=N` and `ticket_rules` — obey every rule it returns.

## Key Features

- **Persistent State** — one SQLite file (`~/.pi/agent/ticketing/ticket.db`,
  WAL mode, `node:sqlite`) shared by all sessions on all projects and
  worktrees; the autoincrement id is the only global ticket number.
- **Strict Contract** — one tool per action; TypeBox schemas enforce each
  tool's legal parameters at the harness layer; every failure returns
  `{code, message, corrected_call}` (re-emit verbatim → success).
- **Hot Ordering** — `todo_write` flushes the list wholesale; state lives in
  tool-result details, so it is automatically correct when you branch or
  fork a session.
- **Fail-open Mirror** — closing todo item `N: …` mirrors ticket N's status
  automatically; a broken store never breaks the flush.
- **Namespace Injection** — delegatees receive `TICKET_ROLLOUT_ID` in their
  environment; their writes are stamped with it automatically.

## Install

Two routes: into a target git repo (project-local), or into your global pi
config (every project, this user).

```sh
make install-repo DEST=~/work/some-repo   # project-local → some-repo/.pi/
make install-global                       # → ~/.pi/agent/extensions/pi-ticketing/
```

Project-local extensions load after you trust the project; run `/reload` in a
live session to pick one up immediately. To try it without installing:
`pi -e ./extensions/index.ts`.

## Versioning

Each release is tagged `v<pi-version>-<short-sha>` against the pi release it
was tested with.

## Links

- Repository: https://github.com/prompt-cult/pi-ticketing
- Site: https://prompt-cult.github.io/pi-ticketing/
- Sibling projects: [opencode-ticketing](https://github.com/prompt-cult/opencode-ticketing) · [mistral-vibe-ticketing](https://github.com/prompt-cult/mistral-vibe-ticketing)
