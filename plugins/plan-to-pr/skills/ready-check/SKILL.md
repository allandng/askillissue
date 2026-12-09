---
name: ready-check
description: The gate before a feature goes to main. Scopes the diff, checks each acceptance check has evidence, runs integration tests, runs mutation testing on changed logic to find tests that assert nothing, sends edge-case agents through every state and input that could break it, records a short video when the change is one a user can see, and ends in one verdict - SHIP, SHIP-WITH-FOLLOWUPS or NO-SHIP. Use this when the user asks "is this ready", "QA this", "test the edge cases", "can this merge", "ready for main", "ready to deploy", wants a video or demo of a frontend change, wants integration tests written or checked, or asks about mutation testing or whether the tests are any good.
---

# Ready check

One question: can this go to main. The answer is one of three words, and every part of it points at something that ran.

Agents are bad at testing by default. They write tests that pass because they repeat what the code does, and they report green. So this gate does not ask whether tests exist or pass. It asks whether they would fail if the feature broke, and it sends something independent to break it.

The lead runs this. Testers run on Sonnet. The verdict is the lead's.

## Steps

1. **Scope the diff.** `python3 scripts/diff_scope.py --base <base>`. It says whether the change is frontend, backend or both, which files are logic worth mutating, whether a video is needed, and whether the diff did anything that weakens a check: a skipped test, a disabled lint rule, a removed assertion, a changed test config. Each of those is a finding until explained.
2. **List what must be true.** From the plan page: every acceptance check and every row of the failure list. No plan: write three to five acceptance checks from the diff and the request, and say they were written after the fact.
3. **Run the repo's own checks.** Type check, lint, unit tests, build. Read the output. For a frontend change, run the `design-record` skill's drift scan.
4. **Integration tests.** Every failure-list row marked integration or e2e has a test that exists, crosses the boundary it names, and passes. A missing one is written by an `implementer` from a brief, not by you (`references/tests.md`).
5. **Mutation step,** for changed logic. Scoped to the changed lines. Every surviving mutant is killed by a new test or explained (`references/mutation.md`). Skip for a diff with no logic files, with `n/a: <reason>`.
6. **Edge cases.** Cut the change into slices: one screen, one endpoint, one flow. Give each slice a matrix of states and inputs, starting from the plan's failure list. Spawn one `edge-tester` per slice with `model: "sonnet"`, in parallel. Keep only failures they reproduced. Rerun each kept failure yourself before it counts.
7. **Persona run,** for a flow a user will see. The `persona-test` skill. Its findings are hypotheses: check each against the app before it affects the verdict.
8. **Video,** for a frontend change. After everything above passes, not before. Under a minute, the changed flow, and one failure-list state such as empty or error (`references/video.md`). Skip for backend-only changes.
9. **Verdict.** Fill the evidence table. Give one word.

A failed step goes back to an `implementer` as a brief. Then rerun from step 3: a fix can break what passed.

## The evidence table

```
AC-1   met      measured   saved-searches.int.test.ts, 4 passed
AC-2   met      observed   video 0:18, results reload
F-3    not met  measured   edge-tester slice 2, step 4: 500 on a deleted venue
```

Every acceptance check and every failure-list row gets a line: met or not met, a label (measured, observed, inferred, guess), and where to see it. A line that says inferred or guess has not been checked.

## Verdict

| Verdict | Requires |
|---|---|
| **SHIP** | Every line is met, and measured or observed. No reproduced failure worse than cosmetic is open. No unexplained weakened check. No test skipped by an agent |
| **SHIP-WITH-FOLLOWUPS** | As SHIP, except for named items that can land later. Each is written down as an issue or a line in the PR, with why it can wait |
| **NO-SHIP** | A line is not met, a check could not be run, a surviving mutant on a changed line is unexplained, or an open failure loses data, money or access |

"Could not run" is NO-SHIP, not a pass with a note. Inconclusive is not a pass.

## What does not count as evidence

- An implementer's report. Rerun it.
- A test written in the same turn as the code it tests, by the same agent, that has never been seen to fail.
- A test an agent repaired by marking it skipped.
- A persona run that found nothing.
- A passing lint after a rule was disabled in the same diff.

## Reference map

| File | Read it when |
|---|---|
| `scripts/diff_scope.py` | First, every time |
| `references/tests.md` | Writing or judging integration tests, deciding on test-first, telling an implementer which tests to run |
| `references/mutation.md` | The diff has logic files |
| `references/video.md` | The diff has frontend files |

With `askillissue` installed, three of its skills slot in: `create-verification-skill` builds the harness that drives your app, which the edge testers, the personas and the video all need. `interrogate` is the stronger review for changes where being wrong is expensive. `blast-radius` looks for what the change breaks outside the diff. With `design-suite` installed, its state coverage script checks the seven screen states in step 6.

**Reply:** the verdict, the evidence table, reproduced failures ranked by severity, weakened checks and their explanations, the video path, and for anything not SHIP, what has to change.
