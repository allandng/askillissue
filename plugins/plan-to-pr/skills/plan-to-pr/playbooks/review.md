### Review

**You own getting the work read by something that did not watch it being made.**

Handing the same task to a second agent does not give a better answer. A reader with a fresh context does, because it has not seen the reasoning that made the mistakes look right.

1. Write the diff to a file: `git diff <base>...HEAD > <path>`. The reviewer has no shell.
2. Spawn the `reviewer` agent with `model: "opus"`. Give it three paths and nothing else: the plan page, the diff file, the repo root. Use `model: "fable"` when the design was contested, the change crosses subsystems, or an earlier review missed something.
3. Tell it what to return:
   - each acceptance check: met, not met, or cannot tell from the diff, with the file and line
   - anything in the diff the plan did not ask for
   - anything in the plan the diff does not do
   - what breaks: a contract the diff does not match, an error path with no handling, a state the plan's failure list names and the diff ignores
   - nothing about style, naming or formatting
4. Read every finding against the code. A reviewer told to look for problems finds some whether or not they exist. Keep a finding only when you can point at the line and say what input makes it fail.
5. Send each kept finding back as a new brief to a fresh `implementer`. Do not fix it yourself.
6. For a change where being wrong is expensive (money, auth, data loss, a migration), run `/askillissue:interrogate` as well. It keeps only findings a run proves.

**Reply:** the acceptance checks with their status, findings kept with file and line, findings dropped and why, and what goes back to an implementer.
