---
title: "total-recall: searchable memory for agent sessions"
description: "A local-first skill for finding, extracting, and indexing agent session history, with optional Mercury summaries."
date: 2026-11-30
slug: total-recall-skill
---

# Give your agents a memory they can actually query

Agent sessions are valuable long after the live context window fills. They
contain the user's exact instructions, design discussions, tool calls, failed
approaches, and decisions that never made it into a final report. The problem
is that much of that history is buried in harness-specific files.

**total-recall turns those local rollout stores into queryable long-term
memory.** It is both a CLI and an MCP server, with a bundled skill that teaches
an agent how to list sessions, inspect a rollout, extract exact records, build
search indexes, and optionally summarise older work.

The result is a simple division of labour: the context window is for working;
the session store is for remembering.

## Pass by reference, not by prompt dump

The design follows the
[NOOA paper](https://arxiv.org/abs/2607.20709): pass historical rollouts by
reference instead of serialising the whole program state into a prompt.

An agent gets a bounded preview of past events and can follow references to
larger records when needed. That makes history useful without forcing every
old tool result, reasoning trace, and file payload into the current request.
Search can locate the moment something happened; extraction can then recover
the exact source record.

This is the difference between an agent that says “I think we discussed this”
and one that can show the relevant user message, tool call, or compaction
boundary.

## Local-first, read-only mining

Every supported harness already writes session history to disk. total-recall
reads those existing stores rather than requiring a separate upload or a new
logging pipeline.

The source stores are opened read-only. Derived data goes into disposable
shadow folders beside the store, never inside it:

- one full-text index per session;
- a profile cache per session;
- an inspectable summary cache with block coverage and text parts.

Those shadow folders can be deleted and rebuilt. They are caches, not the
system of record.

Four harness adapters cover SQLite and file-based JSONL/content-addressed
stores. Each MCP server instance binds to one harness, while the CLI selects
one with `--harness <name>`. That gives scripts and agents the same core
workflow across different local session formats.

## Find the moment, then extract the evidence

The skill's strength is the combination of ranked discovery and exact
recovery.

`index_sessions` builds or refreshes per-session
[tantivy](https://github.com/quickwit-oss/tantivy) indexes. Available message
content and thinking are indexed, with session id, role, timestamp, and sequence
number stored for display. Search merges the strongest hits across the selected
sessions and marks matches that came from thinking rather than visible text.

For a verbatim question, however, search is only the locator. `extract_by_type`
returns the underlying records. It can select user messages, assistant text,
tool activity, thinking, todo history, compaction points, and question/answer
pairs. `extract_user_messages` focuses on what the user actually said, and
`extract_messages` provides the normalised message stream over MCP.

That separation matters. A search fragment helps an agent find a promising
session; extraction lets it check the claim against the source.

A minimal CLI workflow looks like this:

```bash
total-recall --harness <name> list
total-recall --harness <name> index --hours 24
total-recall --harness <name> do-android-dream-of-electric-sheep \
  --query "why did we change the interface" --hours 48
```

The MCP surface exposes the same operations to an agent through JSON-RPC 2.0
over stdio. Start the server with:

```bash
total-recall mcp --harness <name>
```

The generated MCP schemas and `total-recall --help` are the parameter
authorities for each installed version.

## Bounded output without silent loss

History can be enormous. total-recall therefore treats response size as a
first-class contract rather than an afterthought.

MCP extraction defaults to 100 records, with a maximum of 1,000, and an 8 MiB
response budget. Metadata reports the total, offset, limits, and any clamped
record indices. When a record array exceeds its byte budget, the response keeps
a valid, never-torn prefix and appends an EOF marker naming a private JSONL
overflow file. That file contains every selected record after any explicit
per-record clamp and is pruned after 24 hours.

There are two distinct controls:

- **Byte-budget overflow** moves every selected record into the overflow file;
  it does not itself clamp their content.
- **`max_record_bytes`** explicitly limits individual records. A positive value
  can truncate content. Setting it to `0` disables per-record clamping and is
  the exact-fidelity choice for native tool inputs and results.

CLI extraction is unbounded unless `--limit` or `--max-bytes` is supplied;
`--max-record-bytes` independently clamps each record. These are deliberate
differences between an agent-facing MCP response and a script's stdout stream.

The practical rule is simple: use bounded responses for routine exploration,
follow the overflow report when you need the full selection, and disable
per-record clamping when exact reproduction matters.

## Optional summaries, not a mandatory model dependency

The core mining path needs **no API key and no LLM call**. Listing, profiling,
extraction, indexing, search, and summary-cache inspection all work in a build
compiled without language-model provider features.

Mercury summaries are an optional layer. `summarise_from` can summarise from
the first unsummarised message id, and `prior_period_summary` provides an
orientation to an earlier period of work. The summary cache makes that work
inspectable: block ranges, type counts, character and token estimates, the
unsummarised tail, and a one-block rollback operation. Inspecting or rolling
back the cache does not call a model.

When a summary is requested, the assembled prompt is sent to the configured
model service and the usual provider credentials are required. Local-first
mining should not be confused with local-only summarisation.

## A skill for the work between sessions

total-recall is at its best when an agent needs to recover context rather than
merely produce more text:

- find the session where a design decision was made;
- recover a user's exact wording;
- inspect tool input and output without guessing from a summary;
- search reasoning that never became a visible assistant message;
- reconstruct todo or compaction history;
- continue work with a clear account of what is already cached and what remains.

It does not replace the harness's live context, and it does not make every
historical fact correct. It makes the historical record reachable, inspectable,
and bounded enough to use.

That is a powerful foundation for durable agent memory: your rollout files stay
on your machine, your source stores stay read-only, and the skill gives your
agent a disciplined way to search them when the context window is no longer
enough.

See the [public documentation](https://prompt-cult.github.io/total-recall/) for
installation, MCP registration, configuration, and the full tool reference.
