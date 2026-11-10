# opencode-ticketing

**Jira for your opencode agents. One SQLite file.
Every session, every repo.**

`opencode-ticketing` provides a "Jira for your opencode agents." It is a skill + companion plugin pair designed to manage tasks across sessions and repositories using a centralized SQLite database.

## Core Workflow
1. **Create a ticket**: `ticket_add` creates a unique, immutable record.
2. **Track progress**: Number the todo item with the ticket number (e.g., `N: ...`).
3. **Delegate**: Use the ticket as a contract for subagents.

## Key Features
- **Persistent State**: Survives across sessions and repository forks.
- **Strict Contract**: Every action is a tool with a specific schema.
- **Hot Ordering**: A built-in todo list managed by `todo_write`.

## Versioning

This plugin tracks opencode releases: each plugin release is tagged
`v - ` (for example `v2.2.5-abc1234`),
mirroring the opencode version it has been tested against plus this repo's
commit hash, so you can tell at a glance which opencode versions a given
plugin build is known to work with. The short SHA is the commit the tag
points at.

This release was tested against **opencode v2.2.5** (the version running when
the Beam schema fix in issue #22 was verified live).

- Live site: https://prompt-cult.github.io/opencode-ticketing/
- Full docs: docs/src/index.md
- 中文文档: README.zh-CN.md
