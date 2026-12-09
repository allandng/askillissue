---
name: pr-writer
description: Writes a pull request description in plain English from the plan and the diff, in two sections a reviewer can read in one to five minutes. "What this does" is non-technical - what changes for a user and why. "What is here" breaks down the features, functions, API calls, data changes and tests, with a state diagram when something has a lifecycle. A Haiku subagent drafts it, a script checks every name against the diff, and the lead reads it once. Use this when a PR is about to be opened, the user says "write the PR", "PR description", "summarize this branch for review", or wants an existing PR description rewritten so a reviewer can follow it.
---

# PR writer

A reviewer should be able to stop after the first section and know what this PR is for, or read to the end in five minutes and know where everything is.

The draft is cheap to write and easy to get wrong. A small model describing a diff will sometimes describe the plan instead: things that were intended and never built. So the writer works from both, and a script checks the result against the diff.

## Steps

1. **Collect four inputs.** The lead does this, not the writer.
   - the plan page, if there is one (`docs/plans/<slug>.md`)
   - the diff, written to a file: `git diff <base>...HEAD > <path>`
   - the file list: `git diff --stat <base>...HEAD`
   - what was verified: the output of the checks that ran, the `ready-check` verdict, the path of the video if one was recorded
2. **Keep it small.** If the diff is over about 3,000 lines, give the writer the stat, the plan, and only the hunks for files the plan names. Say what was left out.
3. **Spawn the `pr-writer` agent** with `model: "haiku"` and the four paths. It returns the body as text. It has read-only tools.
4. **Save the body** to a file and run `python3 scripts/pr_check.py --body <file> --diff <diff file>`. A name it cannot find in the diff is the writer describing something that is not there. Send the failures back to a fresh `pr-writer` with the same inputs, or fix the line yourself if it is one line.
5. **Read it once against the plan.** You know what was built. Check the first section says what a user gets, and that nothing cut or deferred is described as done.
6. **Hand it to land.** The `plan-to-pr` skill's **land** playbook asks where it goes and opens the PR. Attach the video with `gh pr create --attach <file>` when there is one.

With no plan, the writer works from the diff and the commit messages alone. Say so at the top of the PR: "Written from the diff. No plan."

## The two sections

`assets/pr-template.md` is the template. The rules that matter:

**What this does** is for someone who will not read the code.

- Three to six sentences. No file names, function names or backticks.
- What a user can do now, or what stopped going wrong. Then why. Then what the reviewer should look at first.
- Start from the plan's "Summary for the PR" when there is one. Do not add to it.

**What is here** is for someone who will.

- **Features**: one line each, in the order a user meets them.
- **Functions and components**: the ones that carry the change, not every helper. Name, where it lives, what it does in one line.
- **API calls**: each call this PR adds or changes. When it fires, what it sends, what happens when it fails.
- **State**: only when something has a lifecycle - an order, an upload, a session. A Mermaid `stateDiagram-v2` block, with every state a name that exists in the code. No diagram for a boolean.
- **Data**: tables, columns and migrations, only if they changed.
- **Tests and checks**: what ran and what it printed. The verdict. The video.
- **Planned, not implemented**: anything the plan promised that the diff does not contain. This section is how a reviewer learns what is missing, so it is never left out to look tidy.

Say each thing once. A detail in the table is not repeated in the prose.

## Length

One to five minutes at reading speed is about 200 to 1,000 words. A small PR can be shorter. A PR that needs more than 1,000 words to describe is usually two PRs: say so.

## Reference map

| File | Read it when |
|---|---|
| `assets/pr-template.md` | Writing or checking a body |
| `scripts/pr_check.py` | After every draft, before anyone reads it |

GitHub renders Mermaid in PR bodies. Check once in your repo that a `stateDiagram-v2` block draws: GitHub's page lists flowcharts and sequence diagrams by name and not state diagrams. If it does not draw, use a `flowchart LR` with the same states.

No published evaluation of a small model writing PR descriptions was found. The diff check and the lead's read are there because of that, not as ceremony.
