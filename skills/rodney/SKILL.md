---
name: rodney
description: Use when doing exploratory browser testing with rodney, the Chrome automation CLI at https://github.com/simonw/rodney. Covers the observe-act loop (start, open, waitidle, screenshot, click, input, assert, stop), the prohibition on scripting user flows, and the browser+agent -> agent+action event horizon.
---

# rodney

## When to use

rodney is Chrome automation from the command line
(https://github.com/simonw/rodney). Use it for exploratory browser testing:
open a page, look at it, click, type, assert, screenshot, stop. It is not a
testing framework and it is not a reason to write one.

Run `rodney --help` first and read the command list. The high-level flow other
agents use flawlessly:

```sh
rodney start                  # one controlled headless Chrome session
rodney open http://…          # navigate
rodney waitidle               # settle (wait for network idle)
rodney screenshot out.png     # see
rodney click "selector"       # touch
rodney input "selector" text  # type
rodney assert "expr" expected # judge
rodney html "selector"        # last resort read
rodney stop                   # always tear down
```

One session at a time. Always stop it.

## Toxic automation — do not do this

It is toxic to write software to automate testing a user interface when there
are clear internal contracts and isolated data contracts. Any logic that
encodes the user interface as-is to test it — so it must be changed when the
screens change — robs the user three times: once to write it, once to
maintain it, once to debug the test instead of the product.

An agent using rodney is not coding. It is doing exploratory testing. It
steps through the details one tiny step at a time, inching through the system
as a human would: eyeball, judge, interact, look again. Scripting the user
flow is forbidden. Only micro-fragments are allowed — a single "see"
(screenshot), a single "touch" (click/focus/hover), a single "input" — each
driven by what was just observed, never by a plan written ahead of the
session.

The screen is the browser. The vision is screenshots and element selections of
inputs. Avoid DOM dumps where a screenshot, text, or accessibility query
answers the same question. Do not look ahead. An agent cannot guess that the
browser will not freeze, so writing code for a future screen state is theft
of the user's time.

## The only event horizon

```text
browser + agent -> agent + action
```

Observe the live browser, act once, observe again. That loop is the entire
method. Nothing else.
