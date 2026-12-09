---
name: persona-test
description: Simulates different people using the product and reports where each one got stuck. Each persona is a separate subagent with its own goal, device, knowledge gaps, patience and behavior rules, and it drives the real running app on a task script instead of reading screenshots or giving opinions. Output is a task-by-persona matrix and findings ranked by severity, each tied to an observed step and labeled as a hypothesis. Use this when the user wants synthetic users, simulated user testing, persona testing, "how would different people use this", a usability pass before real users see a flow, or simulated feedback on a feature. Not for whether people would want, prefer or pay for something - it says so and points to real users.
---

# Persona test

Several simulated people try to get something done in the running app. You learn where they stalled.

Read this before trusting any of it. Simulated users are useful for one thing and misleading for another:

| Good for | Not for |
|---|---|
| Can a person get through this flow at all | Would people want this |
| Where the path is unclear, a state is missing, a label misleads | Which design people prefer |
| Problems that depend on device, input method or patience | What people would pay |
| A cheap pass before spending real users' time | Replacing real users |

Simulated users are too agreeable, too capable and too alike. They finish tasks real people abandon, and asked for opinions they agree with whatever is in front of them. So this skill never asks a persona what it thinks. It gives each one a task and a patience budget, and records what happened. `references/validity.md` has the evidence.

If the request is about preference, demand or pricing, say this skill cannot answer it and offer what can: five real users, or an experiment (`experiment` in `think-like-a-prod-engineer`).

## Steps

1. **Get the app running and drivable.** Personas need a real browser or a real build: a project verification skill, Playwright, Claude in Chrome. A seeded test account per persona. No way to drive the app means no persona test: say so. Do not fall back to reading screenshots or code.
2. **Choose three to five personas** from `docs/personas/` in the app's repo. If there are none, write them from `assets/persona-template.md`. Ground each trait in something real: `docs/product/context.md`, analytics, support tickets, interview notes. A trait with no source is marked assumed.
3. **Make them differ where it changes behavior.** Device, input method, how well they know this kind of product, how much patience they have, what they came for. Not age, gender or job title unless one of those changes what they do. Include at least one on a phone, one with little patience, and one who uses only a keyboard.
4. **Write the task script.** Two to four tasks, each a goal in the user's own words with a result that can be seen: "save this search so you can find it next week", not "click Save". No steps, no hints, no names of buttons.
5. **Run one `persona` agent per persona,** `model: "sonnet"`, in parallel. Each gets only its own persona file, the task script, how to reach the app, the output path and the findings shape from `assets/findings-example.json`. No persona sees another's run, the plan, or the code.
6. **Aggregate.** `python3 scripts/persona_report.py <run folder>`. It drops findings with no observed step and findings that are opinions, groups what several personas hit at the same place, ranks by severity and by how many hit it, and prints the matrix.
7. **Check the top findings yourself.** Reproduce each "blocks" and "slows" finding in the app before it is reported as real. A simulated user can misread a screen too.
8. **Report as hypotheses.** What to fix now, what to watch with real users, what this run could not see.

## Calibrate once

Nobody has shown that personas driving a browser find what real usability sessions find. So measure it on your own product before relying on it. Pick a flow where you already know the real problems: a known drop-off step, support tickets, a past usability session. Run this skill on it without telling it the answers. Count how many known problems it found and how many of its findings were not real. Write both numbers in `docs/personas/calibration.md`. Rerun when the model changes.

A run that finds nothing is weak evidence. Say "no blocking problems found by simulated users", never "usable".

## Non-negotiables

1. **Personas act. They do not opine.** No ratings, no "users would like", no likelihood of anything.
2. **Every finding points at a step.** A screen, an element, what was expected, what happened, a screenshot or the exact text. No step, no finding.
3. **One persona, one context.** Separate subagents. Shared context makes them converge.
4. **A persona knows only what its file says it knows.** No reading source, URLs or network calls to find the way.
5. **Patience runs out.** Each persona has a budget and stops when it is spent. A persona that never gives up is not simulating anyone.
6. **Assumed traits are labeled.** A persona built from nothing is a guess about a person, and its findings inherit that.
7. **The report says what it is.** Hypotheses from simulated users, with how many of them and on what.

## Reference map

| File | Read it when |
|---|---|
| `assets/persona-template.md` | Writing a persona |
| `assets/findings-example.json` | Briefing a persona agent on the output shape |
| `scripts/persona_report.py` | After the run |
| `references/validity.md` | Someone asks how far to trust this, or wants to use it for preference or demand |

**Reply:** what was tested and on what build, the matrix, findings ranked with their step and evidence, which were reproduced by hand, which persona traits were assumed, and what real users are still needed for.
