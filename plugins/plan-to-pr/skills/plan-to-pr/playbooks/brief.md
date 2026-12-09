### Brief

**You own a prompt that lets a subagent do one task without reading the plan or improvising around it.**

A subagent starts with nothing: not the conversation, not the plan, not what you decided an hour ago. The brief is everything it knows.

1. Pick one task. If `swe-plan` wrote the plan, run its **handoff** playbook for the phase and add the four lines marked `+` below. Otherwise write the whole brief.
2. Copy from the plan. Do not paraphrase: paraphrase is where scope moves.

   ```
   GOAL            what works at the end of this task, in one or two sentences
   WHY             the acceptance checks it serves, by number
   MAY TOUCH       the files and folders it may change
   WILL NOT        what stays as it is, even if it looks wrong
   CONTRACTS       the function signatures, API shapes and data shapes it must
                   match, copied from the plan's technical half
   + DESIGN RECORD the path to the design record, and "use only tokens and
                   components it lists" (screen work only)
   + RELATED TESTS the exact command that runs the tests covering MAY TOUCH
   + FROZEN TESTS  test paths it must make pass and may not edit (only when
                   you wrote the tests first: see below)
   DONE WHEN       the checks, as commands, with what passing looks like
   STOP IF         a file outside MAY TOUCH needs to change, a contract cannot
                   be met, or a check only passes by weakening a test.
                   Stop and report. Do not widen.
   + REPORT        first line is one of DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT,
                   BLOCKED. Then what changed, the output of each check, and
                   anything noticed and not fixed. Under 300 words.
   ```

3. Fill RELATED TESTS with a real command. Telling an agent which tests to run helps more than telling it how to test. Use what the repo has: `vitest related <files> --run`, `jest --findRelatedTests <files>`, `cargo nextest run -E 'package(<crate>)'`, `pytest <paths>`. If nothing maps files to tests, grep for imports of the files in scope and name those test files.
4. Decide on FROZEN TESTS. Write the tests first only when the acceptance check is exact and cheap to test: a bug with a repro, pure logic, a parser, a validator. Then run them, see them fail for the intended reason, and name their paths as frozen. For screens, glue and spikes, leave the line out and rely on the acceptance checks. Do not tell an implementer to "do TDD".
5. Name the model. `implementer` and `researcher` run on `sonnet`. Pass `model` and `effort` on the `Agent` call, even though the agent file pins them: the call wins, and a brief that names its model is one you can audit later.
6. Say what may run in parallel with this task and what may not.

A research brief is shorter: the question, where to look, where not to look, the format of the answer, and a word limit. One question per researcher.

**Reply:** the brief, ready to send, the agent and model it goes to, what it is blocked by if anything, and the checks you will rerun when it comes back.
