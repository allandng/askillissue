# AI Eng

Rigor for work with models: find out whether a change made the model better, fine-tune only when it beats a tuned baseline, and build tool servers a model can use and a client can trust.

```bash
/plugin install ai-eng@allan-skills
```

The three skills are task-agnostic. None assumes a domain, a model or a framework. They share one method: write down the claim, build the check before the work, prove the check can fail, and report a number with its n and its interval.

## Start here

Describe the work. The skill that fits loads on its own.

- "Build an eval suite for our ticket router", "is the new prompt better?" loads `golden-evals`.
- "Fine-tune a small model to emit our tool calls", "should I fine-tune or prompt?" loads `lora-finetune`.
- "Expose our app to Claude as tools", "why does the model pick the wrong tool?" loads `mcp-server`.

They are built to run in that order on one project. The eval comes first, because the other two are proven with it.

## The three skills

| Skill | Does |
|---|---|
| `golden-evals` | A fixed case set in four buckets (happy paths, edge cases, adversarial prompts, production failures), graders proven able to fail, a runner that works with any model, a pass rate per bucket with an interval, and a paired comparison of two runs |
| `lora-finetune` | Decides whether to fine-tune at all, measures a tuned baseline, checks the data and tests it for leaks into the eval, runs one change at a time with a log, and ends in base versus tuned on held-out cases |
| `mcp-server` | Designs tools from user jobs, builds behind a storage interface, and verifies through the protocol: a conformance check, a tool lint, a per-tool test matrix and a tool-selection eval |

## What the rigor consists of

- **Every grader has failed once.** `goldset.py selftest` rejects a grader that passes an empty output or a known-bad one.
- **A production failure becomes a case only if the case would have caught it.** `goldset.py add-failure` refuses it otherwise.
- **Errors stay in the denominator.** A timeout is a failed case, not a missing one.
- **Every rate has a count and a 95% interval,** and buckets are read before the total.
- **Two runs are compared as pairs.** Both answered the same cases, so the test uses only the cases where they disagree, and names every case that broke.
- **Held-out cases stay held out.** `dataset.py leak` finds eval inputs, and close rewrites of them, inside training data.
- **A fine-tune has to beat the best prompt,** on a test set that was not tuned on, by more than the spread between seeds.
- **A server is proven through the protocol.** `mcp_probe.py` speaks MCP over stdio with no SDK in between, to servers on either side of the 2026 protocol change.
- **Spec and library facts are looked up, with a date.** The skills say where, and say what was true when they were written.

## Scripts

Python 3.11+, standard library only. Nothing to install.

| Script | In | Does |
|---|---|---|
| `goldset.py` | `golden-evals` | `lint`, `selftest`, `run`, `grade`, `report`, `compare`, `add-failure`, `size` |
| `dataset.py` | `lora-finetune` | `check` a training file, `split` it deterministically, and `leak`-test it against held-out files |
| `mcp_probe.py` | `mcp-server` | `discover`, `list`, `call` and `check` a server over stdio |
| `tool_lint.py` | `mcp-server` | Lints a tool list for spec rules and for what a model needs to call a tool well |

## With the other plugins

Each skill stands alone. With `askillissue` installed they hand off to it: `architect` for tool and schema design, `swarm` and `interrogate` for generating edge and adversarial cases, the Hillclimb playbook for the fine-tuning loop, `benchmark-checklist` for vetting a number, `show-me-your-work` for the run log, and `create-verification-skill` to keep a server's checks as a project skill.

`metric-check` and `experiment` in `think-like-a-prod-engineer` cover the other half: what real users did after the model shipped.

## What it does not do

- It does not train anything for you. `lora-finetune` picks the library for your hardware from current docs and you run it.
- It does not ship a judge. Judge-graded cases take verdicts from a file, and the skill says how to calibrate whoever writes it.
- It is not a red-team suite for harmful content. The adversarial bucket is about your task.
- `mcp_probe.py` covers stdio. A remote server over HTTP needs its authorization tested as well, and that is not here yet.
