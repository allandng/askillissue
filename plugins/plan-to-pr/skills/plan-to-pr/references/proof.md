# Proof

Work is done when someone who was not there could check it and reach the same answer.

## Labels

Every claim in a reply, a verdict or a PR carries one.

| Label | Means | Example |
|---|---|---|
| **measured** | A command ran and printed it | "41 of 44 mutants killed, measured: `stryker run` output attached" |
| **observed** | Seen directly: the app was driven, the screen was looked at | "The empty state shows the import button, observed in the recording at 0:12" |
| **inferred** | Reasoned from other findings | "The retry path is probably covered: it shares the handler the test exercises, inferred" |
| **guess** | None of the above | "Safari should behave the same, guess: not run" |

A reply built on inferred and guess lines has not been verified, whatever its tone. Run the check. Do not reword the claim.

## What does not count

- An implementer's report that tests pass. Rerun them.
- A test that passes on code written to make it pass, when the same agent wrote both in the same turn.
- A persona run with no findings. Simulated users finish tasks more often than people do.
- A lint that passes after a rule was disabled or a token was added in the same diff.
- "Inconclusive". It is its own result and it is not a pass.

## Verdicts

`ready-check` ends in one of three words. They mean the same thing everywhere in this plugin.

| Verdict | Means |
|---|---|
| **SHIP** | Every acceptance check is measured or observed as met, and nothing above "minor" is open |
| **SHIP-WITH-FOLLOWUPS** | As SHIP, with named items that can land later, each written as an issue or a line in the PR |
| **NO-SHIP** | An acceptance check is not met, a check could not be run, or a finding that loses data, money or access is open |

## The reply

Each playbook ends with its own **Reply** line. All of them share this frame:

```
RESULT      one or two sentences, in plain words
EVIDENCE    each claim with its label and where to see it
NOT DONE    what was skipped, cut or could not be checked, and why
RISKS       what could still be wrong
NEXT        one action, or one question for the user
```

Lead with the result. Do not narrate the method. Do not hand the user a check you could have run.
