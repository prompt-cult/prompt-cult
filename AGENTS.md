# AGENTS.md

## Purpose

Skills and durable source trees for the prompt-cult organisation. `sources/`
holds newest-version captures with provenance; scratch work lives in `.tmp/`
(gitignored, disposable).

## Delegation

Major work items are delegated to subagents, whichever agent tool the work
runs in — no specific agent tool is mandated. The process: write an
`itemNN.md` spec into `.tmp/items/`, launch one agent per spec, have agents
`git add` but never `git commit`, and let the orchestrator review the diff
and commit — wherever doing so does not overwrite any other instruction in
this file or the user's prior statements of preference. The process is
documented at
https://github.com/prompt-cult/opencode-subagent-delegation (repository
name is historical).

## Testing pi-ticketing (or any tool-driven agent run)

Run agent sessions on a fast hosted model, not local ollama — e.g.:

    pi -p --model mistral/zai-glm-5-3-flash "<prompt>"

Local models (gemma4) take minutes per turn and stall live tests; the fast
model completes the same ticket/todo workloads in seconds. For long runs,
launch in the background with output tee'd to a log and poll, instead of
blocking the terminal.
