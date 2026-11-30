# AGENTS.md

## Purpose

Skills and durable source trees for the prompt-cult organisation. `sources/`
holds newest-version captures with provenance; scratch work lives in `.tmp/`
(gitignored, disposable).

## Article links are mandatory and must be checked

Every article must link to what it writes about in the opening paragraphs:
the project's documentation site (GitHub Pages) first — that is the link for
regular humans — and the repository second. Where no documentation site
exists, the repository is the first link; for private repositories, link the
public organisation page instead. An article without such links is USELESS.
Do not append bare-URL tails like "Documentation: https://…"; the site link
belongs on the project name itself.

Before any commit containing article changes, check every link: run lychee
(or equivalent) over the generated site and the live pages, and fix every
broken href. A broken link is a defect, not an accident.

Never link private repositories from public pages — link the public org page
instead.

The article reader uses an iframe; every external link must therefore carry
`target="_blank" rel="noopener noreferrer"` so it opens in a new tab and is
never swallowed by the frame. The generator (`docs/build.py`) does this
automatically — do not remove it.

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
