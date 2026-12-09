# Mutation testing

A mutation tool makes small breaks in the code, one at a time, and runs the tests after each. A break the tests catch is a killed mutant. A break they miss is a survivor: a line that can be wrong without any test noticing.

Coverage says a line ran. Mutation says a test would fail if the line were wrong. For agent-written tests that difference is the whole point: a large study of agent-authored pull requests found most test patches assert little or nothing. In one reported case, 20 passing tests killed 72% of mutants, and working through the survivors took that to 90%.

## It is a tool run, not an instruction

Told to "do mutation testing", agents mostly do ordinary testing and say they did. Run the tool. Read its report.

## Where it earns its time

| Use it on | Skip it on |
|---|---|
| Pure logic: pricing, date math, scoring, permissions | Components that only lay things out |
| Validators and parsers | Glue that passes values through |
| Route handlers and server actions | End-to-end tests: too slow per mutant |
| Reducers and state machines | Generated code, config, migrations |

`scripts/diff_scope.py` lists the changed logic files and the changed line ranges in each.

## Scope it to the change

A full run on a real project takes too long for a per-PR gate. Mutate only what the diff touched, and schedule the full run weekly.

Flags below were read from each tool's docs in December 2026. Check `--help` before relying on one.

**TypeScript and JavaScript: StrykerJS.** No git-diff flag was found. Pass the changed files or line ranges to `--mutate`, and cache between runs with `--incremental`.

```bash
npx stryker run --incremental --mutate "src/lib/price.ts:12-40,src/lib/dates.ts"
```

A line range cannot be combined with a glob in the same entry. Incremental mode does not notice changes to snapshots, environment variables or dependencies: use `--force` after those. Vitest browser mode is reported as unsupported, so run component logic through the node runner or leave it out.

**Rust: cargo-mutants.** Has a diff mode.

```bash
git diff <base>...HEAD > /tmp/change.diff
cargo mutants --in-diff /tmp/change.diff
```

A diff that changes only tests produces zero mutants. That is not a pass. Mutate the code those tests cover.

**Python: mutmut.** No diff flag was found. Scope by module on the command line or with its mutate and skip settings.

**C and C++: Mull.** Scopes to a diff through config (`gitDiffRef`, `gitProjectRoot`), not a command-line flag.

## Survivors are the worklist

For each survivor on a changed line, one of three things happens:

1. **A new test kills it.** Hand the survivor list to an `implementer` whose brief allows test files only. The new test must fail on the mutant and pass on the real code.
2. **It is equivalent.** The mutant behaves the same as the original: no input tells them apart. Write one line saying why. If you cannot say why, it is not equivalent.
3. **The code is dead.** If breaking a line changes nothing anyone can observe, the line may not be needed. That goes to the lead, not to the test writer.

No universal score to aim for. The rule is that no survivor on a changed line is left unexplained. Published skills range from "100% of changed files" to "85%, or only equivalent mutants left": pick what the team will keep to, and write it in the repo.

## Keep the writer and the judge apart

The agent that wrote the tests does not decide which survivors are equivalent. The lead does, or a second agent that has not seen the test-writing. A writer marking its own survivors "equivalent" is how the score goes up while the tests stay the same.

## Ways the number gets gamed

These checks are this plugin's own design. No source was found that tests them. `scripts/diff_scope.py` flags the first four.

- **The mutation config changed in the same diff.** New excludes, a lowered threshold, fewer mutators.
- **A disable comment appeared** next to the code: `Stryker disable`, `mutants::skip`.
- **A test was skipped or deleted**, or an assertion was removed from a test file.
- **The diff changes only tests**, so nothing is mutated.
- **Fewer mutants than last time** on the same files. Code was moved out of scope, or deleted to make a survivor go away.
- **A new test has no assertion,** or asserts only that nothing threw. Rerun the tool: if the survivor is still alive, the test did nothing.

## What it does not tell you

A killed mutant means some test noticed a small break. It does not mean the feature is right: the tests can be thorough about the wrong behavior. Mutation checks the tests. The acceptance checks, the reviewer and the edge testers check the feature.

## An LLM variant

Meta's ACH writes a few targeted mutants for a kind of fault that matters, such as a privacy leak, and then writes tests that kill them. No open-source implementation was found. The cheap version of the idea: ask the reviewer to name three realistic bugs for the change, apply each by hand on a scratch branch, and see whether a test fails.
