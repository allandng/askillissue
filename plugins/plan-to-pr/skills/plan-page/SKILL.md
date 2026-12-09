---
name: plan-page
description: Builds one plan page with two halves, sized to the work. The first half says what is being built in plain language - goal, features, non-goals, acceptance checks, needs that are not features. The second says how - approach, libraries to reuse, API and function contracts, data and state, time and space budget, system and network design, what breaks first at scale, and the integration tests. Asks at most five questions, each with a default, and only ones whose answer changes the build. Use this when the user wants a plan, says "plan this", "what will be built and how", "break this down", "scope this", wants a plan a non-technical person can read, or a feature is about to be built and no plan exists. For a whole new product or a full document bundle, use swe-plan instead.
---

# Plan page

One page. The top half a product person can read and say yes to. The bottom half an implementer can build from without asking. Too little and the implementer guesses. Too much and nobody reads it, and the plan drifts from the code within a day.

The plan is the contract for everything after it: briefs are copied from it, the reviewer checks the diff against it, and the PR is written from it.

## Step 0: size it

| Tier | When | The page |
|---|---|---|
| **None** | You could describe the diff in one sentence | No plan. Make the change |
| **Lite** | One feature, one subsystem, nothing in the full list | About one page. Six technical sections |
| **Full** | An API or contract changes, data migrates, it touches auth, money, privacy or security, it adds a service or an outside dependency, or it touches 8 or more files | Two to three pages. All ten technical sections |

When in doubt between Lite and Full, ask. `references/sizing.md` has the rules and the reasons.

If the work is a new product, or needs a requirements bundle a team will maintain, stop and use `swe-plan`. This page is then the summary on top of its documents.

## Steps

1. **Read before asking.** The repo, the design record if there is one, `docs/product/context.md` if there is one, earlier plans in `docs/plans/`. A question the repo answers is a question wasted.
2. **Ask at most five questions, in one round.** Pick them by how much the answer changes the build times how unsure you are. Give each a default: `(default: X)`. Skip anything about style or stack the repo already settles. If no question would change the build, ask none and say what you assumed (`references/sizing.md`).
3. **Write the first half** from `assets/plan-template.md`. No code, no file names, no library names. If a sentence needs a backtick it belongs in the second half.
4. **Stop for a yes** on the first half. It is the cheap place to be wrong.
5. **Survey for the second half.** Find what to reuse before deciding what to build: existing functions and components, installed libraries, then prebuilt libraries worth adding. For each library: what it replaces, its license, its size, when it was last released.
6. **Write the second half.** For Full, every section. For Lite, the six marked in the template. A section that does not apply keeps its heading with `n/a: <reason>`.
7. **Write the failure list.** The five inputs or states most likely to break this, each tied to a named test and its kind. At least one must be an integration test that crosses a real boundary: a database, a network call, a queue, the browser.
8. **Check it.** `python3 scripts/check_plan.py <plan>`. Fix what it prints. Then read the page once as the implementer: is there anything you would have to ask?
9. **Save it** to `docs/plans/<slug>.md` in the app's repo, and set `Status: approved` when the user agrees.

## What each half must not do

**The first half** must not name a technology, restate the request, or list more than the reader can hold. Each feature is one line. Each non-goal has a reason. Each acceptance check is something a person could do with the app and see.

**The second half** must not say "handle edge cases", "add validation", "as needed" or "etc". Those are the places an implementer improvises. Say which cases, which fields, which errors. It must not be longer than the code it describes: when it is, the task is too big for one plan or the plan is doing the implementer's job.

## The four sections other templates skip

No published plan template was found with these as named sections. They are where agent-built features most often go wrong, so they are required here.

- **Contracts.** Every endpoint, function and event that crosses a boundary: name, inputs, outputs, errors. Copied word for word into briefs.
- **Time and space budget.** How big the input gets, what the hot path costs at that size, what is stored and how it grows. A number, even a rough one, beats "should be fast".
- **System and network.** Where each piece runs, what calls what, what happens when a call is slow or fails.
- **Failure list and tests.** Named failures, named tests. This is what `ready-check` runs against.

## Reference map

| File | Read it when |
|---|---|
| `assets/plan-template.md` | Writing the page |
| `references/sizing.md` | Choosing a tier, choosing questions, or the page is getting long |
| `scripts/check_plan.py` | Before showing the plan to anyone |

The question rules and tier triggers are adapted from spec-kit, superpowers and OpenSpec. The `plan-to-pr` skill's sources page has the links.
