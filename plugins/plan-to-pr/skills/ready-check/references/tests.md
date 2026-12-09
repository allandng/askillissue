# Tests

What kind of test to ask for, when to write tests first, and how to tell an implementer which tests to run.

## Integration tests

An integration test crosses a real boundary: the database, an HTTP call, a queue, the file system, the browser. A test that mocks the boundary away is a unit test, whatever its file is called.

Ask for one when the failure-list row is about something that happens at a boundary: a duplicate insert, an expired session, a slow call, a permission enforced by the database, a migration against existing rows.

A good one:

- **States behavior a user or a caller could observe.** "Saving a second search with the same name returns NameTaken and stores nothing", not "saveSearch calls insert once".
- **Sets up its own data and removes it.** It passes alone, and in any order.
- **Uses the project's test database or test project.** Never production, never a shared staging database other people rely on. If the project has no test database, that is a finding for the user, not something to work around with mocks.
- **Fails for one reason.** One behavior per test.
- **Would fail if the feature broke.** Check by breaking it: comment out the line that enforces the rule and run the test. If it still passes, it tests nothing. This is the hand version of mutation testing and takes a minute.

Browser end-to-end tests are the most expensive kind. Keep them for the acceptance checks themselves, and cover the variations below them.

### Flaky is not passing

Run a failing test three times before reading anything into it. A test that fails and then passes on retry is flaky: report it as flaky, with the failure output. Do not record it as passed. Do not fix it by adding a retry or a sleep.

### Agent-repaired tests

Playwright's test agents split the job into a planner, a generator and a healer. The healer can decide a test is failing because the feature is broken, and mark it skipped. Any test an agent skipped, or "fixed" by loosening an assertion, is listed in the verdict. `scripts/diff_scope.py` flags added skips.

## Which tests to run

Tell the implementer the exact command that runs the tests covering the files it will touch. In one study, giving an agent a map from source files to tests cut the share of previously passing tests it broke by about 70%, while telling it only to "follow TDD" made that worse. The result used small local models on Python projects, the count of tasks with any regression did not fall, and its authors say stronger models may not show the effect. The cost of adding one line to a brief is close to nothing either way.

| Stack | Command for "tests related to these files" |
|---|---|
| Vitest | `vitest related <files> --run` |
| Jest | `jest --findRelatedTests <files>` |
| Rust | `cargo nextest run -p <crate>`, or `cargo test -p <crate> <module>` |
| Python | `pytest <test paths>`. With `pytest-testmon` installed, `pytest --testmon` |
| Anything else | grep for imports of the changed files and name those test files |

The full suite still runs in the gate. The related-tests command is for the implementer's loop.

## Writing tests first

Two independent evaluations found that telling an agent to follow test-driven development, inside one agent's loop, bought no measurable quality. One of them measured the cost at three to eight and a half times the tokens. Agents skipped the failing step, or wrote the code and then a test that passed on the first run. Results that did show a gain built the tests-first step into the harness, with something outside the agent checking it.

So: no "do TDD" instruction. Instead, the lead owns the tests when the case fits.

**It fits** when the acceptance check is exact and cheap to test: a bug with a reproduction, pure logic, a parser, a validator, a pricing rule.

**It does not fit** screens, layout, exploratory work, glue code, or anything where the test would be mostly mocks. Use the acceptance checks and the integration tests there.

When it fits:

1. The lead writes the tests from the acceptance checks, or has one `implementer` write only the tests.
2. The lead runs them and sees each one fail, for the intended reason. A test that errors on a missing import has not failed for the intended reason.
3. The lead freezes the test paths and names them in the brief as FROZEN TESTS.
4. A different `implementer` makes them pass, and may not edit them.
5. The lead diffs the test paths afterwards. Any change is a failed task.

### Freezing, mechanically

An instruction not to edit tests is an instruction. A block is a check. In the project's Claude Code settings, add a `PreToolUse` hook on `Edit|Write` that exits with code 2 when the target path is under the frozen paths, and a `permissions.deny` rule for the same paths, because an edit hook alone can be bypassed through the shell. A written rule that keeps being ignored belongs in a hook.

Two limits. Hooks set in a plugin agent's own file are ignored, so the hook lives in project settings. And whether project hooks fire for tool calls made inside subagents was not verified: test it once, and rely on step 5 either way.

## Order of trust

From most to least, for "does this feature work":

1. An integration test seen to fail when the feature is broken, now passing.
2. A reproduced run by an independent tester.
3. A unit test that survived the mutation step.
4. A unit test.
5. An implementer's report.
