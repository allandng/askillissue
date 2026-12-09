---
name: plan-to-pr
description: The work process from plan to pull request, with one model tier per kind of work. A stronger model (Opus or Fable) plans, briefs, reviews and decides; Sonnet subagents research and write code; a Haiku subagent drafts the PR. Routes to the plan page, the design record, the persona run, the readiness gate and the PR writer, and asks where to push every time. Use this when the user wants a feature built end to end, says "run the pipeline", "plan to PR" or "build this properly", asks how work should be split across models or subagents, wants to set which model does which job, or is about to commit, push or open a PR and the target branch has not been named.
---

# Plan to PR

The entry point for building a feature the way Allan works: a strong model leads, cheaper models do the typing, and every handoff has a check a machine runs.

Match the job to a playbook, copy its steps into your todo list, work them in order. A step that does not apply keeps its line with `n/a: <reason>`.

## Who does what

| Stage | Who | Skill or playbook | Comes out |
|---|---|---|---|
| Plan | Lead: Opus, or Fable for contested or long work | `plan-page` | One page: what we are building, then how |
| Research | `researcher` agents on Sonnet, in parallel | **pipeline** step 3 | Short findings, not file dumps |
| Brief | Lead | **brief** | One brief per task |
| Build | `implementer` agents on Sonnet, one task at a time | **pipeline** step 5 | Small commits with check output |
| Review | `reviewer` agent on Opus, fresh context, read-only | **review** | Gaps against the plan |
| QA | `edge-tester` and `persona` agents on Sonnet; the lead gives the verdict | `ready-check`, `persona-test` | SHIP, SHIP-WITH-FOLLOWUPS or NO-SHIP |
| PR | `pr-writer` agent on Haiku; the lead checks it | `pr-writer` | "What this does" and "What is here" |
| Land | Lead asks the user | **land** | A push to the branch the user named |

The lead is the session you are in. It never writes feature code. `references/models.md` has the model for each role, how Claude Code picks a subagent's model, and what each tier costs.

## Step 0: is this worth the pipeline

If you could describe the diff in one sentence, skip the pipeline: make the change, run the checks, go to **land**. The pipeline is for work with more than one task, more than one file set, or a user-facing change.

## Route

| Playbook | Trigger |
|---|---|
| **pipeline** | A feature, start to finish |
| **brief** | A plan exists and a task needs handing to an implementer |
| **review** | Work came back and nobody independent has read it |
| **land** | Anything is about to be committed, pushed or opened as a PR |
| **setup-models** | First use, or the user wants to change which model does which job |
| **upkeep** | A skill in this plugin is being written or changed |

Every playbook is in `playbooks/`. Each ends with a **Reply** line.

## The other skills in this plugin

| Skill | Does |
|---|---|
| `plan-page` | The two-half plan: plain-language half, technical half, sized to the work |
| `design-record` | The committed record of tokens, buttons and widgets, with a drift check |
| `persona-test` | Simulated users who drive the real app and report only what they observed |
| `ready-check` | The gate before main: edge cases, integration tests, mutation testing, a video for frontend changes, one verdict |
| `pr-writer` | The PR body from the plan and the diff, checked against the diff |

## Non-negotiables

1. **The lead does not write feature code.** It plans, briefs, reviews and decides. Quality comes from the plan and the review. Sonnet buys speed and cost, not better answers.
2. **Name the model on every spawn.** Pass `model` and `effort` on each `Agent` call. An unset model inherits the lead's, and the split is gone.
3. **One brief per task.** No subagent reads the whole plan. The brief carries the goal, the files it may touch, the checks, and when to stop (`playbooks/brief.md`).
4. **Build in sequence, research and review in parallel.** Implementers run one at a time unless their file sets are disjoint. Shared files serialize.
5. **The reviewer has not seen the work being made.** Fresh context, read-only tools, the plan and the diff. It skips style. A reviewer asked for problems always finds some, so it reports only gaps against the plan and things that break.
6. **A check a machine runs beats an instruction.** The plan has `plan-page`'s checker, the design has `design-record`'s drift scan, the tests have the mutation step in `ready-check`, the PR has `pr-writer`'s diff check, the branch has `scripts/branch_check.py`. Run them. Do not reason about whether they would pass.
7. **Ask where to push. Every time.** Never commit to or push a branch the user has not named in this conversation for this change (`playbooks/land.md`).
8. **Label every claim.** measured, observed, inferred or guess. Inconclusive is not a pass (`references/proof.md`).
9. **Passing tests are not proof.** Visible tests pass on work that is wrong. Keep the reviewer and the edge-case agents even when everything is green.

## With the other plugins

| When | Hand off to |
|---|---|
| The work needs the full planning bundle, or a scope fence against an existing repo | `swe-plan` (`/start`, `/addon`). `plan-page` is the one-page layer on top |
| A phase of a `swe-plan` plan needs handing over | `swe-plan`'s **handoff** playbook writes the brief. Add the lines from `playbooks/brief.md` |
| The feature needs a success metric and tracking | `product-mode` in `think-like-a-prod-engineer` (frame, instrument, ship) |
| A screen or flow needs designing | `ui-ux-studio` in `design-suite`. `design-record` keeps what it made from drifting |
| The implementer needs engineering discipline | `/askillissue:allan-mode`. Its role lines are set by **setup-models** |

## Reference map

| File | Read it when |
|---|---|
| `playbooks/pipeline.md` | Running a feature end to end |
| `playbooks/brief.md` | Writing an implementer or researcher brief |
| `playbooks/review.md` | Sending work to the independent reviewer |
| `playbooks/land.md` | Before any commit, push or PR |
| `playbooks/setup-models.md` | Setting or changing model roles |
| `playbooks/upkeep.md` | Writing or changing a skill in this plugin |
| `references/models.md` | Choosing a model or effort, or a spawn ran on the wrong model |
| `references/proof.md` | Before reporting anything |
| `references/sources.md` | Where each part of this plugin was borrowed from |
| `scripts/branch_check.py` | Listing branches and flagging the special ones |

The playbook form and proof labels are adapted from pstack by Lauren Tan (MIT). `references/sources.md` lists every other source.
