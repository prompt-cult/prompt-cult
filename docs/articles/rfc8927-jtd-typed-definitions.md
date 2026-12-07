---
title: "JSON Schema set the dumpster alight, JSON Type Definition puts the fire out"
description: "How the JSON Schema red-flag moment left me looking for a fire extinguisher, to then find RFC 8927 and generate JTD validators built from ASTs that emit to Java; then JavaScript, Lua, Python, Rust, and WASM."
date: 2026-12-07
slug: rfc8927-jtd-typed-definitions
---

# JSON Schema set the dumpster alight, JSON Type Definition puts the fire out

When I sat down to implement JSON
Schema using the `java.util.json` incubating Java API I expected a compliance standard that was easy to follow. No such luck. What I found instead was a dumpster fire where no-one is really fully implementing many of the standards and drafts.

It seemed so fundamental. It is made part of MCP, after all. Yet it seemed
like the JSON Schema artifacts you meet in the wild were generated from
TypeScript definitions rather than there being a first-class contract of the
shape of the data from which different tooling could generate sub-code for a
client or a server. There was no "here is the contract" to generate client and server side in the MCP world. I guess the whole AI thing can make a lot of smart people look like they figured out engineering from a chatbot in 2024. I was not
able to even figure out what a reasonable subset of JSON Schema to cover would
be. Looking at implementing JSON Schema is one of those red-flag moments where you need to slowly move to the
fire escape and then run for the hills.

When I found
[RFC 8927, the JSON Type Definition (JTD)](https://www.rfc-editor.org/rfc/rfc8927),
the contrast was stark. It had a full RFC spec. It had a compatibility suite.
It has a reasonable-sized test suite. There were some of the usual vagaries about whether you
accept strict or non-strict interpretations, but there was not a vast amount
to do. A tiny closed vocabulary, one compliance suite, done.

## The Java evolution: strict by default

So then I went and did some building to implement JTD in Java against the upcoming `java.util.json` API in Java, I could mechanically get it to pass all the
tests and make a choice to be strict. In Java that made sense: be strict by
default, with opt-in for non-compliance. Listening to Brian Goetz, the Java
language architect, you learn that lots of places where there were good ideas
and optionality ended up creating security problems. He also makes me laugh. So the new Java world is
strict by default, and you opt into any vagaries that carry risk. It was an
easy decision. With the Java 24 class-file API, so you no longer have to use ASM
or another bytecode library: you can use the actual JVM to create classes. So
I did a version that compiles a class on the fly to implement the validator.
Top stuff. The code lives in
[`json-java21-jtd` and `json-java21-jtd-codegen`](https://github.com/simbo1905/java.util.json.Java21),
part of my backport project for `java.util.json`, which is now in preview
toward Java 28. In my humble opinion: a nice little metaprogramming engine that
builds validators. Top stuff. But Java is not cool, the cool kids code Python, Rust and JavaScript. Well, the super cool kids code Lua. Let's do it!

## JTD AST insight: generate all the things

Let's parse the JTD in Rust, and then generate code in any of Rust, Python, JavaScript or Lua! No interpreter, no AST at runtime, zero dependencies in the generated code.
The Rust output runs in a Rust server, or compiles to WASM and loads in the
browser for genuinely high-performance validation of JSON. You can try it in
the [live playground](https://prompt-cult.github.io/json-type-definition-RFC-8927/) before you
install anything, and the whole thing is checked against the
[official JTD compliance suite](https://github.com/jsontypedef/json-typedef-spec)
(316 tests).

![The jtd-codegen live playground: a JTD schema on the left, generated JavaScript and WASM validators on the right](../assets/jtd-playground.gif)

That code is
[`prompt-cult/json-type-definition-RFC-8927`](https://github.com/prompt-cult/json-type-definition-RFC-8927).
A build-time tool that takes your RFC 8927 schema, which is just a JSON file,
and generates your validator:

```bash
jtd-codegen --target js     schema.json > validator.mjs
jtd-codegen --target lua    schema.json > validator.lua
jtd-codegen --target python schema.json > validator.py
jtd-codegen --target rust   schema.json > validator.rs
```

## Why the typed-definitions stance wins

A JSON Schema file is documentation your validator reads at runtime. A JTD schema
is a type your build compiles. When the contract matters, compile it:

- **Closed world by default.** Absent keys are errors, not surprises. No
  `additionalProperties` finger-crossing, no dialect differences between
  validator libraries.
- **One source of truth, five type systems.** The same schema generates the
  Python check for the data team, the LuaJIT check at the gateway
  (nginx/OpenResty, Redis, game runtimes), the Rust check in the service, and
  the WASM check in the browser.
- **Strict is a feature.** For agent pipelines and structured LLM outputs this
  is exactly what you want: anything the contract did not declare is drift,
  and you reject it at the boundary.

The honest trade: JTD cannot express conditionals, regex, or numeric ranges,
because a static type system cannot either, and it refuses to smuggle dynamic
predicates into a typed contract. If you need open-world descriptive
documents, JSON Schema is the fire your dumpster needs.

I genuinely think I did all of the above, the whole multi-language engine, in
less time than anybody can spend finding their way through the tar pit that is
the JSON Schema situation. One RFC, one test suite, one AST, and the
contract your whole stack compiles against. If only more engineers in the world knew that more is less and less is more. Oh well. Some day.
