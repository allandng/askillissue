### Pipeline

**You own the plan, the briefs and the verdict. You do not own the keyboard.**

1. Step 0 from `SKILL.md`. A one-sentence diff skips to step 9.
2. Write the plan with the `plan-page` skill. Stop for the user's yes on the plain-language half before anything is built. For a change with a screen in it, read the design record first (`design-record` skill); if the repo has none, say so and offer to create it.
3. Send `researcher` agents for what the plan does not know: how the touched subsystem works, which library to reuse, which tests cover the files in scope. One question per agent, in parallel, each told the format to answer in. Fold the answers into the plan. Do not paste their output into it.
4. Cut the plan into tasks that each end in a state a command can check. Write one brief per task (`playbooks/brief.md`).
5. Spawn one `implementer` per task with `model: "sonnet"`. One at a time, unless two tasks touch disjoint files. Read what comes back:
   - `DONE` - go to step 6 for that task.
   - `DONE_WITH_CONCERNS` - read the concerns before anything else. A concern about scope goes to the user.
   - `NEEDS_CONTEXT` - answer it and spawn a fresh implementer with the answer in the brief. Do not resume the old one.
   - `BLOCKED` - the plan is wrong somewhere. Fix the plan, not the brief.
6. Check each task yourself: diff against the brief's MAY TOUCH list, rerun its checks, read the output. An implementer's "tests pass" is a report, not a result.
7. When the last task is in, run **review** on the whole branch.
8. Run the `ready-check` skill. For a change users will see, it runs `persona-test` on the changed flow. Its verdict decides whether the work goes on.
9. Run the `pr-writer` skill. Read the draft once against the plan.
10. Run **land**. Ask where it goes.

A NO-SHIP at step 8 or a failed check at step 6 goes back to step 4 with a new brief for a fresh implementer. Do not fix it yourself: you would be reviewing your own work at step 7.

**Reply:** the verdict and what it rests on, what was built against the plan's acceptance checks, what was cut or deferred, which model ran each stage, and the question of where to push.
