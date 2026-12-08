---
title: "JSON Schema set the dumpster alight, JSON Type Definition puts the fire out"
description: "How the JSON Schema red-flag moment left me looking for a fire extinguisher, to then find RFC 8927 and generate JTD validators built from ASTs that emit to Java; then JavaScript, Lua, Python, Rust, and WASM. Spicy Takes"
date: 2026-12-07
slug: rfc8927-jtd-typed-definitions
---

# JSON Schema set the dumpster alight; JSON Type Definition puts the fire out 

When I sat down to implement JSON
Schema using the `java.util.json` incubating Java API I expected a compliance standard that was easy to follow. No such luck. What I found instead was a dumpster fire where no-one is really fully implementing many of the standards and drafts.

It seemed so fundamental. It's part of MCP, after all. Yet the JSON Schema artefacts were generated from
TypeScript definitions rather than there being a first-class contract of the
shape of the data from which different tooling could generate sub-code for a
client or a server. There was no "here is the contract" to generate client- and server-side code in the MCP world. 
I guess the whole AI thing can make a lot of smart people look like they figured out engineering from a chatbot in 2024. I was not
able to even figure out what a reasonable subset of JSON Schema to cover would
be to see which were the core standards; it is a swamp out there. 
JSON Schema is one of those jumped-the-shark moments where you need to slowly move to the
exit and then run for the hills.

When I found
[RFC 8927, the JSON Type Definition (JTD)](https://www.rfc-editor.org/rfc/rfc8927),
the contrast was night and day. It had a neat RFC spec. It had a compatibility suite.
It has a reasonable-sized compatibility test suite. There were some of the usual strict or non-strict 
interpretations, but there was not a vast amount
to do. A tiny closed vocabulary, a nice-sized compliance suite. 

# What Was Built

To cut to the chase, here is my online demo [live playground](https://prompt-cult.github.io/json-type-definition-RFC-8927/) the engine is checked against the
[official JTD compliance suite](https://github.com/jsontypedef/json-typedef-spec)
(316 tests). Here is a gif where the demo schema is on the right, the JSON to check is on the left, with valid JSON we get green, it has examples of bad JSON and you get the red validation errors:

![The jtd-codegen live playground: a JTD schema on the left, generated JavaScript and WASM validators on the right](../assets/jtd-playground.gif)

Rust-to-WASM that works in browser mode. The tooling can also generate Python, Lua, or JavaScript code. 

Yet I did not start there.  My first encounters were with Java. No, not the horrid old Java from decades past. The new super cool meta-programming with AST and generates code-it-like-you-know-modern-programming sort of cool kids' stuff. 

## The Java `java.util.json` JTD-to-AST-to-Classfile Fun

I first implemented RFC 8927 JTD in Java to show off the new  
`java.util.json` API.  The code lives in
[`json-java21-jtd` and `json-java21-jtd-codegen`](https://github.com/simbo1905/java.util.json.Java21),
part of my backport project for `java.util.json`, which is now in preview
toward Java 28. 

I could mechanically get it to pass all the
strict tests. In Java that made sense: be strict by
default, with opt-in for non-compliance. Listening to Brian Goetz, the Java
language architect, you learn that lots of places where there were good ideas
and optionality ended up creating security problems. He also makes me laugh. So the new Java world is
strict by default, and you opt into any vagaries that carry risk. It was an
easy decision. 

With the Java 24 class-file API, you no longer have to use ASM
or another bytecode library: you can use the actual JVM to create classes. So
I built some code that parses the JTD JSON and compiles a class on the fly to implement the validator.
Top stuff. In my humble opinion: a nice little metaprogramming engine that
builds validators. Top stuff. But the cool kids code Python, Rust and JavaScript. Well, the super cool kids code Lua. Let's do it!

## JTD AST insight is to generate all the things

How about we parse the JTD in Rust to an AST, and then generate code in Rust, Python, JavaScript or Lua! No interpreter, no AST at runtime, zero dependencies in the generated code. Something like this! 

```bash
jtd-codegen --target js     schema.json > validator.mjs
jtd-codegen --target lua    schema.json > validator.lua
jtd-codegen --target python schema.json > validator.py
jtd-codegen --target rust   schema.json > validator.rs
```

The code is
[`prompt-cult/json-type-definition-RFC-8927`](https://github.com/prompt-cult/json-type-definition-RFC-8927).
It is a build-time tool that takes your RFC 8927 schema, which is just a JSON file,
and generates your validator.

The Rust program builds an AST and we walk the AST to generate code in any language. Once again, you can try it in
the [live playground](https://prompt-cult.github.io/json-type-definition-RFC-8927/) before you
install anything. 

There is even a bunch of skills in the repo at [prompt-cult/json-type-definition-RFC-8927/skills](https://github.com/prompt-cult/json-type-definition-RFC-8927/tree/master/skills)


## Why the typed-definitions stance wins

A JSON Schema file is documentation your validator reads at runtime. Here is the simple User type

```javascript
{
  "properties": {
    "name": {
      "type": "string"
    },
    "age": {
      "type": "int32"
    },
    "email": {
      "type": "string"
    }
  },
  "optionalProperties": {
    "phone": {
      "type": "string"
    }
  }
}
```

A JTD schema
is a type your build compiles. That type is JSON documentation that you compile:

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

JTD cannot express conditionals, regex, or numeric ranges,
because a static type system cannot either, and it refuses to smuggle dynamic
predicates into a typed contract. If you need open-world descriptive
documents, JSON Schema is the fire your dumpster longs for.

I genuinely think I did all of the above, the whole multi-language engine, in
less time than anybody can spend finding their way through the tar pit that is
the JSON Schema debacle. One neat RFC, one manageable compatibility suite, a tight AST, and the
contract your whole stack compiles against. 
If only more engineers knew that more is less and less is more. 
Oh well. Some day.
