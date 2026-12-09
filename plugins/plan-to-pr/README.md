# Plan to PR

One pipeline from plan to pull request, with one model tier per kind of work and a check a machine runs at every handoff.

```bash
/plugin install plan-to-pr@allan-skills
```

A strong model leads: it plans, briefs, reviews and decides. Sonnet subagents research and write the code. A Haiku subagent drafts the PR. The lead never writes feature code, and never pushes without asking where.

## Start here

1. Run **setup-models** once: "set up plan-to-pr models". It moves the code roles to Sonnet, shows you the role lines before writing them, and proves each role ran on the model it should.
2. Describe a feature and say "run the pipeline". `plan-to-pr` picks the playbook.
3. Or use one skill on its own: "plan this", "is this ready for main", "write the PR", "test this as different users", "record the design system".

## The pipeline

| Stage | Who | Skill | Comes out |
|---|---|---|---|
| Plan | Lead: Opus, or Fable | `plan-page` | One page: what we are building, then how |
| Research | `researcher` on Sonnet, in parallel | `plan-to-pr` | Short findings |
| Brief and build | Lead briefs, `implementer` on Sonnet builds, one task at a time | `plan-to-pr` | Small commits with check output |
| Review | `reviewer` on Opus, fresh context, read-only | `plan-to-pr` | Gaps against the plan |
| QA | `edge-tester` and `persona` on Sonnet. The lead gives the verdict | `ready-check`, `persona-test` | SHIP, SHIP-WITH-FOLLOWUPS or NO-SHIP |
| PR | `pr-writer` on Haiku. The lead checks it | `pr-writer` | "What this does" and "What is here" |
| Land | The lead asks you | `plan-to-pr` | A push to the branch you named |

## The six skills

| Skill | Does |
|---|---|
| `plan-to-pr` | The entry point. Six playbooks: pipeline, brief, review, land, setup-models, upkeep |
| `plan-page` | A two-half plan sized to the work: plain language, then technical. At most five questions |
| `design-record` | A committed record of tokens, buttons and widgets, and a scanner that catches drift |
| `persona-test` | Simulated users who drive the real app and report only what they observed |
| `ready-check` | The gate before main: integration tests, mutation testing, edge-case agents, a video, one verdict |
| `pr-writer` | The PR body from the plan and the diff, with every name checked against the diff |

## The six agents

| Agent | Model | Tools | Job |
|---|---|---|---|
| `implementer` | sonnet | all | Builds one task from a brief. Reports DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT or BLOCKED |
| `researcher` | sonnet | read, search, web | Answers one question with paths and links |
| `reviewer` | opus | read only | Compares the diff with the plan. Skips style |
| `edge-tester` | sonnet | all | Tries to break one slice by running it. Reports only what it reproduced |
| `persona` | sonnet | all | Plays one simulated user. Records actions, not opinions |
| `pr-writer` | haiku | read only | Drafts the PR body. Names only what is in the diff |

The model in each file is a fallback. The lead passes `model` and `effort` on every spawn, so a run can be audited afterwards.

## Scripts

Python 3.11+, standard library only. Nothing to install.

| Script | In | Does |
|---|---|---|
| `branch_check.py` | `plan-to-pr` | Lists branches and flags the special ones: default, environment names, named in CI or deploy config, own env file |
| `check_plan.py` | `plan-page` | Fails a plan with a missing section, a placeholder, vague wording, an untested acceptance check, or no test that crosses a real boundary |
| `design_drift.py` | `design-record` | Flags raw colors, arbitrary values, inline styles and duplicate components on the lines a change added, and names the token to use |
| `persona_report.py` | `persona-test` | Turns per-persona findings into one ranked report. Drops findings with no observed step, and opinions |
| `diff_scope.py` | `ready-check` | Says frontend or backend, whether a video is needed, what to mutation-test and with which command, and whether the diff weakened a check |
| `pr_check.py` | `pr-writer` | Fails a PR body that names something not in the diff, or puts code in the plain-language half |

## What the rigor consists of

- **The lead does not type.** Handing a task to a subagent does not make the answer better. The plan and an independent review do. Sonnet buys speed and cost.
- **Every handoff has a check.** The plan, the design, the tests, the PR text and the branch each have a script. The scripts run. Nobody reasons about whether they would pass.
- **Tests are tested.** Most agent-written tests assert little. The mutation step breaks the changed code on purpose and counts what the tests miss.
- **Telling an agent to "do TDD" is not in here.** Two evaluations found it bought nothing for several times the tokens. Tests come first only when the lead writes them, sees them fail, and freezes them.
- **Simulated users act, they do not opine.** They are good at finding where a flow breaks and poor at saying what people want. The skill refuses the second question.
- **The PR describes the diff, not the intention.** Anything planned and not built gets its own section.
- **It asks where to push. Every time.** And it says what is special about each branch before you answer.
- **The skills have their own tests.** The upkeep playbook writes scenarios first, holds some out, and breaks the skill on purpose to see whether they notice.

## What is not proven

Stated plainly, because it changes how much to trust a green result:

- No study was found that compares browser-driving personas with real usability sessions. Calibrate on a flow whose problems you already know.
- No published evaluation of Haiku writing PR descriptions was found. That is why the diff check exists.
- The verdict words, the page budgets and the mutation anti-gaming checks are this plugin's own design.
- Whether project hooks fire inside subagents, and whether `sonnet` and `haiku` role values work through the `askillissue` adapter, were not tested. **setup-models** and the tests reference say how to check each in a few minutes.
- These skills have not been run through their own upkeep playbook yet. The scripts were tested on sample input. The skill text was not evaluated on any model.

## With the other plugins

Works alone. Better with the rest of the marketplace:

- `swe-plan` for a full planning bundle, and its handoff brief.
- `design-suite` to extract the design and to compare screenshots.
- `think-like-a-prod-engineer` for the success metric and the tracking.
- `askillissue` for engineering discipline inside each task, the verification harness that drives your app, and `interrogate` for high-stakes review.

## Sources

Every borrowed idea and where it came from is in [`references/sources.md`](skills/plan-to-pr/references/sources.md). The playbook form and proof labels are adapted from pstack by Lauren Tan (MIT).
