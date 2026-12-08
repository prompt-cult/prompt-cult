---
name: vanilla-pod-js
description: Use when building framework-free browser JavaScript with light-DOM Web Components, RFC 8927 JTD schemas, generated runtime validators, JSDoc checking, fail-closed typed fetchers, and DOM events. No frameworks, no runtime dependencies, no transpiling, no TypeScript syntax, and no server-side code.
---

# Vanilla Pod JS

Vanilla Pod JS is a family of browser-side practices organized around 無為
(*wu wei*): let the platform do the work, and keep the machinery out of the
way. It is not a framework, a product, or a ceremony. The through-line is
simple: web standards for the UI and communication, a small JSON contract at
the trust boundary, generated checks for that contract, and ordinary
JavaScript everywhere else.

The hard rules are few:

- JTD is the contract at every trust boundary.
- Parse, validate, and deep-freeze before data reaches the UI.
- Generated validators and browser code have zero runtime dependencies.
- The browser runs the plain `.mjs` files you wrote.
- TypeScript checks JSDoc with `--noEmit`; it never emits or transpiles.

Those rules buy simplicity rather than adding ceremony. A generated validator
replaces a runtime validation dependency. A recursive freeze replaces a class
hierarchy of immutable wrappers. JSDoc plus a checker replaces a TypeScript
build path. DOM events replace a framework state bus. The browser already has
the rest.

There is no browser build, bundle, or transpile step. `jtd-codegen` is an
ahead-of-time contract compiler run when a schema changes; that is different
from transpiling application source on every edit.

## The shape at a glance

```text
schemas/*.jtd.json
  -> jtd-codegen
  -> generated/*.mjs validate()
  -> web/validators.mjs barrel

HTTP NDJSON
  -> parse
  -> generated validate()
  -> structuralFreeze()
  -> pure map / flatMap / collect
  -> light-DOM Web Component

light-DOM component
  -> CustomEvent(detail)
  -> light-DOM component
```

The same boundary also works for cached data, event payloads, stored JSON, and
model or tool-call arguments. Anything that crosses from `unknown` into
application state is validated first.

## 1. Foundation: the platform, the contract, and the generated check

### Light-DOM Web Components

Use native custom elements. A component extends `HTMLElement`, registers with
`customElements.define`, and renders ordinary HTML into the page's light DOM.
There is no shadow-root style isolation tax, no virtual DOM, and no framework
runtime.

```js
export class TrayView extends HTMLElement {
  connectedCallback() {
    this.render();
  }

  render() {
    this.innerHTML = "<p>Tray</p>";
  }
}

customElements.define("tray-view", TrayView);
```

Keep the wire data boring. The component receives validated, frozen values and
renders them; transport objects do not learn how to render themselves.

### RFC 8927 JTD is the contract

JTD is a compact, standard, language-agnostic JSON type system designed for
code generation and portable validation. The schema is data, not a TypeScript
artifact: the same contract can drive a JavaScript validator today and a
Rust/WASM, Java, or Lua checker later.

Save a row contract as `schemas/case-workspace.jtd.json`:

```json
{
  "elements": {
    "properties": {
      "case_id": { "type": "string" },
      "case_name": { "type": "string" }
    },
    "optionalProperties": {
      "owner": { "type": "string" },
      "priority": { "enum": ["low", "normal", "high"] }
    }
  }
}
```

Three rules while authoring:

- Properties under `properties` must be present; properties under
  `optionalProperties` may be absent; anything else is rejected unless the
  schema says `"additionalProperties": true`.
- In JTD, the empty form `{}` accepts any JSON value. It is not an empty
  object schema.
- RFC 8927 beats test, documentation, and code when they disagree.

Use the `.jtd.json` suffix. The transposed `.jdt.json` spelling is a deprecated
alias; do not use it.

### The toolchain

You need four tools. Nothing else; the generated validators and browser code
have zero runtime dependencies.

| Tool | What it does | Where it comes from | Pin |
|---|---|---|---|
| jtd-codegen | compiles a JTD schema into a validator module | GitHub Releases of prompt-cult/json-type-definition-RFC-8927, or build from source with cargo | release/0.4.0 (what the fixture proves); bump the pin only after the check gate passes |
| Node.js | runs the validators, the kernel, and the tests | nodejs.org or brew | 18 or newer; 20 or newer recommended |
| TypeScript | checks JSDoc types; never emits | npm | latest; always run with no emit |
| gh CLI | downloads the generator release binary; optional because curl works too | cli.github.com | any recent version |

Install the generator (macOS arm64 in this example; the asset table follows):

```sh
mkdir -p .bin
gh release download release/0.4.0 \
  --repo prompt-cult/json-type-definition-RFC-8927 \
  --pattern "*aarch64-apple-darwin*" \
  --dir .bin --clobber
tar -xzf .bin/jtd-codegen*.tar.gz -C .bin
chmod +x .bin/jtd-codegen
```

Without the gh CLI, use the release page as the stable pointer; the asset names
carry the build tag of the same commit:

```sh
curl -sL https://github.com/prompt-cult/json-type-definition-RFC-8927/releases/tag/release%2F0.4.0
```

Or build from source:

```sh
git clone https://github.com/prompt-cult/json-type-definition-RFC-8927
cd json-type-definition-RFC-8927 && cargo build --release -p jtd-codegen
# binary lands at target/release/jtd-codegen
```

Release assets are named `jtd-codegen_<tag>_<platform>.tar.gz` with these
platforms: aarch64-apple-darwin, aarch64-unknown-linux-gnu,
x86_64-unknown-linux-gnu, x86_64-pc-windows-msvc (zip).

### Generate the validator

One schema in, one module out on stdout:

```sh
mkdir -p generated
.bin/jtd-codegen --target js schemas/case-workspace.jtd.json > generated/case-workspace.mjs
```

The generated module imports nothing and exports one function:

```js
import { validate } from "./generated/case-workspace.mjs";

validate([{ case_id: "CNA-2041", case_name: "Shunt" }]);
// valid input returns [] — an empty array means valid

validate([{ case_id: 42 }]);
// returns [{ instancePath: "/0/case_id", schemaPath: "/elements/properties/case_id/type" },
//          { instancePath: "/0",        schemaPath: "/elements/properties/case_name" }]
```

The validator contract, in plain terms:

- Pass a parsed value, never a JSON string.
- Validation never throws; it collects every error in one pass. An empty
  array means valid.
- Errors are pairs of JSON Pointers: `instancePath` says where the data is
  wrong, `schemaPath` says which part of the schema rejected it (RFC 8927
  section 3.3).
- The generator emits only the checks the schema requires, one validation
  path per form. If the schema does not mention a form, the generated code
  has no logic for it and no dead code besides.
- Generated internals carry a `// @ts-nocheck` banner. Handwritten code
  stays fully checked. Test what the validator does, not how it is written.

### Barrel re-exports

Every generated module exports the same generic name `validate`, so a barrel
module re-exports each under its own name. Save as `web/validators.mjs`:

```js
export { validate as validateCaseWorkspaces } from "../generated/case-workspace.mjs";
export { validate as validateTrayUpdate } from "../generated/tray-update.mjs";
```

Name rule: `validate` plus the capitalized schema stem. Respect plural
semantics for collection schemas. Import from the barrel and never alias two
`validate` functions into one scope by hand.

## 2. Typing without a compiler

TypeScript runs as a checker only. It reads the JavaScript, checks the JSDoc,
and writes nothing. Commit this `tsconfig.json`:

```json
{
  "compilerOptions": {
    "allowJs": true,
    "checkJs": true,
    "noEmit": true,
    "strict": true,
    "target": "es2022",
    "module": "node16",
    "moduleResolution": "node16",
    "types": ["node"],
    "skipLibCheck": true
  },
  "include": ["src/**/*.mjs", "generated/**/*.mjs", "web/**/*.mjs", "test/**/*.mjs"]
}
```

There are no `.ts` files, no `.d.ts` files, no emit, and no transpilation: the
browser runs the exact `.mjs` file you wrote. Resolution is `node16`, not
`Bundler`, because there is no bundler. Keep the DOM libraries available when
checking browser code so `document`, `window`, `HTMLElement`, `fetch`,
`AbortController`, `URL`, and event types are known.

### Browser baseline

State the baseline instead of hiding it in a bundler. Target current evergreen
Chrome, Edge, Firefox, and Safari unless a measured audience says otherwise.
Native ES modules, async iterators, top-level await, optional chaining,
nullish assignment, private fields, static blocks, modern array methods,
`structuredClone`, `AbortController`, `URL`, `crypto.randomUUID`, and `fetch`
are fair game where that baseline supports them.

Do not assume Temporal, decorators, the pipeline operator, records/tuples,
operator overloading, or experimental iterator helpers are available. Check
the actual support floor. Legacy transpilation can be added later if a
measured userbase needs it; it does not have to be the architecture.

### JSDoc patterns you actually need

Rely on inference first; add JSDoc where inference is not enough. The useful
tags are `@typedef` with `@property` for DTOs, `@param` and `@returns` on
functions, `@callback` for function shapes, `@template` for generics,
literal unions for closed sets, and `import("./module.mjs")` type expressions
to pull a typedef from another file. `@type`, `@this`, `@extends`, and `@enum`
are available when they make the intent clearer.

```js
/**
 * @typedef {Object} CaseWorkspace
 * @property {string} case_id
 * @property {string} case_name
 * @property {string} [owner]
 * @property {"low" | "normal" | "high"} [priority]
 */
```

Pin the contract with sample data:

```js
/** @type {import("./src/kernel.mjs").KernelConfig} */
const config = { name: "case-workspace", validate: validateCaseWorkspaces };
```

Now the schema, the JSDoc, the validator, and the sample must agree: change
the JSDoc and the sample stops compiling; change the schema and the runtime
validator test fails; change the wire and the browser validator rejects it
before a DTO is returned. One field-name invariant, four artifacts.

For incremental adoption, `// @ts-check` can opt a file in. Generated code is
the deliberate exception: it carries `// @ts-nocheck`, while everything you
write stays checked.

## 3. Tests outside the browser, without transpilation

Use Node's built-in test runner over the same plain `.mjs` files the browser
ships. Inject fakes at the boundary; the kernel is a pure function, so an
in-memory line stream is enough.

```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { validateTrayUpdate } from "../web/validators.mjs";
import { fetcherKernel } from "../src/kernel.mjs";

const config = { name: "tray-update", validate: validateTrayUpdate };
const obs = { info() {}, warn() {} };

async function collect(stream) {
  const out = [];
  for await (const row of stream) out.push(row);
  return out;
}

const lines = async function* () {
  yield `${JSON.stringify({ _type: "tray_moved", case_id: "CNA-2041", from_tray: "intake", to_tray: "review" })}\n`;
};

test("yields frozen validated rows", async () => {
  const rows = await collect(fetcherKernel(config, obs, lines, {}, {}));
  assert.equal(rows.length, 1);
  assert.ok(Object.isFrozen(rows[0]));
});

test("fails closed on a bad row mid-stream", async () => {
  const bad = async function* () {
    yield `${JSON.stringify({ _type: "tray_moved", case_id: "CNA-1", from_tray: "intake", to_tray: "review" })}\n`;
    yield `{"_type":"tray_moved","case_id":42,"from_tray":"intake","to_tray":"review"}`;
  };
  await assert.rejects(
    () => collect(fetcherKernel(config, obs, bad, {}, {})),
    /row 2/
  );
});

test("empty stream yields zero rows, not null", async () => {
  const empty = async function* () {};
  const rows = await collect(fetcherKernel(config, obs, empty, {}, {}));
  assert.deepEqual(rows, []);
});
```

Beyond these three, prove the rejection cases with the same fakes: a wrong
primitive type, a missing required property, and an undeclared extra property
each come back rejected with their `instancePath` and `schemaPath` pairs.
Prove exhaustiveness negatively: a handlers object missing a case keeps
failing `tsc --noEmit` with `@ts-expect-error`, and the check fails if the
error ever stops appearing.

Tests prove behaviour; they do not decorate generated implementation details.

### Browser smoke

Node tests do not prove that the served module graph works. Add a small
browser smoke that imports the validator from the path the page actually
uses and proves only the boundary:

- the validator module loads from the shipped location;
- a valid row is accepted;
- an empty stream is accepted;
- malformed or invalid wire JSON is rejected;
- a chained follow-on lookup works;
- a tiny Web Component renders the collected rows.

Keep interactive, keyboard, visual, and screen-reader checks separate. A
headless smoke is necessary, not sufficient.

## 4. The browser as event bus

Components communicate through DOM `CustomEvent`s, not framework state and
not a global mutable store. Use a namespaced event name, put a plain JSON
contract in `detail`, validate before dispatch, and validate again before
application. The second check matters because any code in the page can
construct an event.

```js
import { validateTrayUpdate } from "./web/validators.mjs";

export function publishTrayUpdate(target, update) {
  const errors = validateTrayUpdate(update);
  if (errors.length > 0) {
    throw new Error(`Invalid tray update: ${JSON.stringify(errors)}`);
  }
  target.dispatchEvent(new CustomEvent("tray:update", {
    detail: update,
    bubbles: true,
  }));
}

export function subscribeTrayUpdate(target, handler) {
  const listener = (event) => {
    const errors = validateTrayUpdate(event.detail);
    if (errors.length > 0) {
      throw new Error(`Invalid tray update: ${JSON.stringify(errors)}`);
    }
    handler(event.detail);
  };
  target.addEventListener("tray:update", listener);
  return () => target.removeEventListener("tray:update", listener);
}
```

Keep the event contract small:

- `detail` is JSON data: no DOM nodes, functions, or class instances.
- Include source, domain, and any business scope the receiver must check.
- Drop events whose tenant, business date, or other scope does not match.
- Return an unsubscribe function and call it when a component disconnects.
- Let events bubble through ordinary DOM; do not build a second event system.

Automation is a client of the same surface. It should observe the live DOM,
index the current interactive controls, decide, validate or gate, execute one
action, and then re-observe. It should drive the same DOM and event contracts,
not reach around them.

## 5. Fail-closed typed fetchers

The fetcher consumes an NDJSON stream: one JSON object per line, no envelope,
no page wrapper. The wire contract is a predicate in, a row stream out; the
stream may be empty and is never null. In JavaScript the row stream is an
async generator.

Every API response crosses the same perimeter: parse, validate, deep-freeze,
and only then expose the value to application code. For a streaming response,
apply that rule to every row. For a single JSON response, validate the parsed
value and freeze it before use. The server is assumed to implement the same
RFC 8927 contract, but the browser does not trust that promise; it validates
again.

The kernel does one thing per row: parse, validate, freeze, yield. It fails
closed: the first bad line throws with that row's diagnostics. It never drops
a row and never yields unvalidated data.

```js
// src/kernel.mjs
import { structuralFreeze } from "./structural-freeze.mjs";

export async function* fetcherKernel(config, obs, fetchAssembly, ctx, predicate) {
  const lines = await fetchAssembly(config, ctx, predicate);
  let line = 0;
  for await (const raw of lines) {
    line += 1;
    if (typeof raw !== "string" || raw.trim() === "") continue;
    let instance;
    try {
      instance = JSON.parse(raw);
    } catch {
      throw new Error(`[${config.name}] row ${line}: malformed JSON line`);
    }
    const errors = config.validate(instance);
    if (errors.length > 0) {
      throw new Error(`[${config.name}] row ${line}: ${JSON.stringify(errors)}`);
    }
    obs.info(`accepted row ${line}`, { schema: config.name });
    yield structuralFreeze(instance);
  }
}
```

The kernel takes everything it needs as arguments: config, including the
validator; observability; the fetch assembly; a run context; and the
predicate. Bind and freeze the stable parts once at page load, create and
freeze a fresh run context per invocation, and let the predicate be the only
per-call change.

The fetch assembly is any function that returns an async iterable of lines.
An HTTP NDJSON source is one adapter, an in-memory fake is another for tests,
and an IndexedDB store is a third. Alternate data sources are adapters over
the validated contract, never special-case page objects.

The endpoint is not your problem here. This skill teaches browser-side
consumption only; it does not implement the endpoint.

Compose streams with small helpers:

```js
async function* mapAsync(fn, stream) {
  for await (const value of stream) yield fn(value);
}
async function* flatMapAsync(fn, stream) {
  for await (const value of stream) yield* fn(value);
}
async function collect(stream) {
  const out = [];
  for await (const value of stream) out.push(value);
  return out;
}
```

A follow-on lookup is just another fetcher; plain composition, no
orchestration object.

## 6. Freeze, project, and dispatch exhaustively

### Freeze at the perimeter

Freeze recursively, right after validation:

```js
// src/structural-freeze.mjs
export function structuralFreeze(value) {
  if (value === null || typeof value !== "object") return value;
  for (const item of Object.values(value)) structuralFreeze(item);
  Object.freeze(value);
  return value;
}
```

After this, the row and everything nested inside it is read-only, both to
the type checker and at runtime. `structuredClone` gives you a fresh copy,
not immutability; the recursive freeze is the half it is missing.

### Project without mutating the wire

When the view needs a different shape, derive it with a pure projection that
builds a new frozen array and never touches the wire rows:

```js
// src/projections.mjs
export function projectMap(rows, project) {
  return structuralFreeze(rows.map((row, index) => project(row, index)));
}
```

Keep the wire DTO boring. Validate it, freeze it, leave it alone. If the UI
needs another shape, derive the shape with a small pure `map` or `flatMap`;
do not teach transport objects how to render themselves.

### Exhaustive `_type` switch

When the wire carries variants, tag them with a `_type` string and make the
tag set a bounded enum. The schema does the same with the discriminator form:

```json
{
  "discriminator": "_type",
  "mapping": {
    "tray_moved": {
      "properties": {
        "case_id": { "type": "string" },
        "from_tray": { "type": "string" },
        "to_tray": { "type": "string" }
      }
    },
    "tray_note_added": {
      "properties": {
        "case_id": { "type": "string" },
        "note": { "type": "string" }
      }
    }
  }
}
```

Dispatch with an exhaustive switch: every known tag gets a case, the default
case throws, and the tag set is frozen as the closed set of types.

```js
export const TRAY_UPDATE_TYPES = Object.freeze(["tray_moved", "tray_note_added"]);

export function switchTrayUpdate(update, handlers) {
  switch (update._type) {
    case "tray_moved":      return handlers.trayMoved(update);
    case "tray_note_added": return handlers.trayNoteAdded(update);
    default: throw new Error(`Unknown _type: ${JSON.stringify(update)}`);
  }
}
```

No magic strings in handlers, no if-else chains over known types. A handlers
object that misses a case must fail the type check; the negative test proves
it.

## 7. Boundaries and naming

- Schema files use `.jtd.json`, never `.jdt.json`.
- Barrel exports are `validate` plus the capitalized schema stem; respect
  plural semantics for collections.
- User-related endpoint names follow GitHub conventions: `GET /user` and
  `getUser` identify the user the bearer token belongs to; never `/me` or
  `getMe`.
- The kernel's stable inputs are config, observability, and fetch assembly;
  the per-run inputs are context and predicate.
- Custom element names are lowercase kebab-case and contain a hyphen.
- Shared cross-page controls belong in reusable Web Components. Page-specific
  fetch orchestration, table assembly, and one-off DOM fragments stay
  page-local unless reuse is real.
- For a screen with meaningful behavior, keep a sibling page spec that states
  behavior, API usage, controls, and invariants. Regression checks should fail
  when the page and its spec drift apart.
- Endpoint implementation guidance lives elsewhere. This skill is
  browser-side only.

## 8. The check gate and the fixture

`fixture/` is the green reference implementation this document describes.
Read it before changing any claim above.

`make check` in the fixture proves, permanently:

1. valid workspace collections and tray commands are accepted with an empty
   error array;
2. wrong-type, missing-required, and undeclared-extra inputs are rejected with
   their error pairs;
3. the barrel keeps differentiated names wired to their own validators;
4. the kernel yields frozen validated rows, fails closed on the first bad or
   malformed row, and yields zero rows for an empty stream;
5. rows and nested collections are deeply frozen; projections create new
   frozen values without mutating wire rows;
6. the `_type` switch handles every known tag, throws on unknown tags, and a
   missing handlers case stays a compile error.

The check gate runs the codegen step, `node --check` on every module, the
test suite, and `tsc --noEmit` over the whole tree, and produces no transpiled
output. `make init` fetches the pinned generator binary into the gitignored
`.bin/` directory and installs the checker; both steps degrade gracefully
without a network, because the generated validators are committed: with the
binary present the codegen step regenerates them, without it the script
verifies the committed validators and rebuilds the barrel only. A missing or
malformed committed validator is a hard error.

For a browser-facing application, extend the gate with the shipped-path smoke
described above. Check the artifact the browser loads, not only the source
tree and not only the generator's stdout.

## 9. Evidence, not doctrine

The case for this approach is measured, but the measurements describe a dated
specimen rather than a promise for every application.

### Same-spec RealWorld run

On 2026-09-28/29, the same RealWorld "Conduit" spec was implemented with
React + Redux and with vanilla-pod-js. Both used the same mock backend and the
official stylesheet byte-for-byte; its sha256 was `f4b3d622`. The reference was
`gothinkster/react-redux-realworld-example-app` (5,614 stars and the
most-starred React implementation at the time), React 16 + Redux + JSX. Oxc was
represented fairly with oxlint 1.86 and oxc-parser 0.151.

| Fact | React + Redux | vanilla-pod-js |
|---|---|---|
| Runtime dependencies | 14 | 0 |
| Packages installed | 1,452 (163 audit vulnerabilities) | 4, dev-only |
| `node_modules` on disk | 196 MB | none at runtime |
| Install time | 31.6 s | 2 s (+1 s generator download) |
| Build before first paint | 1 required (2.85 s), plus `--openssl-legacy-provider` for webpack 3 on modern Node | 0 — the served file is the source file |
| Home page downloads | ~347 KB (653 B HTML + 29 KB CSS + 318 KB JS) | ~70 KB total (678 B HTML + 29 KB CSS + ~40 KB app modules) |
| Source lines | 2,340, including 493 lines of framework machinery | 1,242 total; the draft itemizes schemas 52, generated validators 160, kernel 141, components 416, glue 135, and tests 173 |
| Type checking | JSX compiled away by Babel | JSDoc + `tsc --noEmit`; 18–38 boundary tests green |

The vanilla frontend also passed the official RealWorld hurl compatibility
suite against the lunet backend: 13 files, 173 requests, 100%. That backend
measured 73 ms cold start, 11.0 MB idle RSS, about 21 MB settled after a
3,000-request burst, about 4,300 requests/second at concurrency 16 for five
seconds, and 23.4 kB gzipped frontend (114 kB raw across 16 files). Those
backend numbers are context, not server implementation guidance.

Oxc itself is capable tooling: oxlint scanned the React tree in 7.3 seconds
and found two unused parameters; oxc-parser returned exact byte-offset ASTs.
The architectural question is not whether the tool is good. It is whether a
build layer is needed when the browser can run the source directly.

### The legacy-browser defence

The toolchains' own defaults had already moved beyond legacy browsers:

- Vite 7: Chrome/Edge 107+, Firefox 104+, Safari 16+.
- Next.js 16: Chrome/Edge 111+, Firefox 111+, Safari 16.4+.
- Rsbuild: the same default as Vite.
- Babel's cited accounting: browserslist `defaults` covered 83.4% of users,
  Baseline Widely Available 89.3%, and IE11 0.36%.

The framework world's default floor was already a 2022-era browser. Genuine
legacy support can be an opt-in transpile later; it does not have to be the
architecture.

### Why zero runtime dependencies is a security claim

Saltzer and Schroeder's 1975 design principles map directly onto this shape:
economy of mechanism favors a small design; fail-safe defaults favor a
fetcher that throws on the first invalid row; least common mechanism favors
pages that do not all depend on one shared framework runtime.

The supply-chain evidence is concrete. Ladisa et al.'s IEEE S&P 2023 taxonomy
catalogued 107 attack vectors across 94 real-world incidents in npm-class
ecosystems, alongside 33 safeguards. Ohm et al. analysed 174 malicious
npm/PyPI/RubyGems packages. A 1,452-package install inherits that surface
before application code runs; zero runtime dependencies shrinks it.

The history points the same way. Ryan Dahl's 2018 "10 Things I Regret About
Node.js" criticized the build system, packages, and `node_modules`; Deno later
shipped full npm compatibility in 2.0. The lesson is not that tools are bad.
It is that dependency habits persist unless the architecture makes the common
case cheap.

### Production proof and verification economics

The pattern shipped end-to-end in a 549-page production corpus: ahead-of-time
validators guarded tool calls, session ingestion was JTD-validated, search ran
over a Tantivy WASM index, `tsc --noEmit` was clean, the browser QA suite was
green, and no framework runtime was present.

The measured RealWorld campaign used 33 agent sessions, about 5.6 hours of
machine time, about 3 hours of human steering, and $25.45 of compute, against
a $6k–16k human-team estimate for the same artifact. DHH's Rails World 2026
claim that hand-coding was over did not remove verification. The "Swiss
cheese" composition problem — individually fine changes that are collectively
unsound — is answered by validated boundaries and exhaustive checks, not by a
better model alone.

### References

- [RFC 8927 — JSON Type Definition](https://www.rfc-editor.org/rfc/rfc8927)
- [jtd-codegen and the JTD tooling repository](https://github.com/prompt-cult/json-type-definition-RFC-8927)
- [prompt-cult catalogue](https://prompt-cult.github.io/prompt-cult/)
- [RealWorld “Conduit” specification](https://github.com/gothinkster/realworld)
- [Measured vanilla frontend specimen](https://github.com/lua-lunet/realworld-lua)
- [Vite 7 release notes](https://vite.dev/blog/announcing-vite7)
- [Browserslist Baseline configuration](https://github.com/web-platform-dx/browserslist-config-baseline)
- Saltzer, J. & Schroeder, M. (1975), [*The Protection of Information in Computer Systems*](https://en.wikipedia.org/wiki/Saltzer_and_Schroeder%27s_design_principles), Proc. IEEE 63(9).
- Ladisa, P. et al. (2023), [*SoK: Taxonomy of Attacks on Open-Source Software Supply Chains*](https://ieeexplore.ieee.org/document/10179304), IEEE Symposium on Security and Privacy.
- Ohm, M. et al. (2020), [*Journey to the Center of Software Supply Chain Attacks*](https://www.researchgate.net/publication/369946043_Journey_to_the_Center_of_Software_Supply_Chain_Attacks).
- Ryan Dahl, [*10 Things I Regret About Node.js*](https://www.youtube.com/watch?v=M3BM9TB-8yA), JSConf EU 2018; [InfoWorld summary](https://www.infoworld.com/article/3283250/ryan-dahls-nodejs-regrets-lead-to-deno.html); [Deno 2.0 npm-compatibility discussion](https://blogoverflow.com/2024/08/20/ryan-dahl-deno-20-scale-improve-npm-nodejs).
- [Rails World 2026 opening keynote — DHH](https://www.youtube.com/watch?v=vDjW_dRyKXY).
- [Oxc Parser in 2026](https://dev.to/jsmanifest/oxc-parser-in-2026-the-rust-powered-ast-tool-that-is-making-babel-replaceable-for-real-codebases-2k7g).

## 10. Late-arriver catch-up

Late-arriver catch-up is a separate companion topic. When a component mounts
after state has already settled, replay, hydration, and echo suppression need
their own contract; see [`prompt-cult/late-arriver`](https://github.com/prompt-cult/late-arriver).
This skill supplies the validated event and data boundaries that such a
companion can build on, but does not absorb its implementation.

## Accessibility posture

Target WCAG 2.2 AA, using native browser semantics before ARIA:

- one `h1` in an ordered heading hierarchy, with banner, main, navigation,
  region, and complementary landmarks;
- native links, buttons, search input, lists, description lists, and popovers,
  with keyboard-operable popovers using Escape dismissal and focus return;
- a first-focus skip link and a visible high-contrast focus indicator;
- minimum 24 by 24 CSS-pixel targets, 44 for primary controls; status text
  that never relies on colour alone;
- polite live regions for filtering and tray updates; focus restoration after
  asynchronous rerenders; reduced-motion and forced-colours support;
- reflow at 320 CSS pixels without horizontal scrolling.

Automated checks are necessary but not sufficient: keep keyboard, zoom and
reflow, forced-colours, screen-reader, and user testing at release.

## What this approach does not need

For this architecture, the browser path does not need frameworks, bundlers,
TypeScript syntax, `.d.ts` files, dependency-injection containers, class
hierarchies, decorators, nested mutable models, generic client registries, or
page globals as hidden inputs. It does not include endpoint implementation,
server-side tooling, or backend demo servers standing in for proofs.

That is a scoped choice, not a universal doctrine. The point of 無為 here is
to use the smallest sufficient machinery: web standards for interaction,
JTD for the contract, generated code for the repetitive check, JSDoc for
handwritten types, and tests for proof.

## Rules worth remembering

- Fail closed. The first bad row throws; nothing invalid is dropped, yielded,
  or coerced.
- The stream is a stream. Zero rows is a valid answer; null never is.
- Closed objects. Unknown keys are rejected unless the schema permits them.
- `{}` in JTD accepts any JSON value. It is the empty form, not an empty
  object.
- RFC 8927 beats test, documentation, and code when they disagree.
- Generated code validates and types rows; adapters acquire rows; kernels
  transform validated rows. No layer assumes the physical substrate unless
  it is explicitly an adapter.
- Freeze stable config, observability, and fetch assembly when bound; freeze
  each fresh run context when it is created.
- Freeze validated data at the trust boundary; derive view models with pure
  projections.
- Tests prove behaviour, not generated implementation details.
- The browser loads source; the checker emits nothing.
