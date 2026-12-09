# Case design

## The case

```json
{"id": "ec-014", "category": "edge_case",
 "input": "what the model receives: a string, or an object your wrapper turns into a prompt",
 "grader": {"type": "json", "expected": {"queue": "billing"}},
 "source": "where this case came from",
 "good": ["an output that must pass"], "bad": ["an output that must fail"]}
```

| Field | Rule |
|---|---|
| `id` | Stable for the life of the case. Results are joined on it across runs |
| `category` | `happy_path`, `edge_case`, `adversarial`, `production_failure`. Pass `--categories` to `lint` to use others |
| `input` | Exactly what the wrapper needs to produce one output. If the system prompt is under test, keep it in the wrapper, not in the case |
| `grader` | See below |
| `source` | Required for `production_failure`. Worth filling in everywhere: "real log", "written", "generated, read by a person" |
| `good`, `bad` | Example outputs that prove the grader. `bad` on every case |

A case tests one thing. A case that can fail for three reasons tells you nothing when it fails.

## Graders

| Type | Passes when | Use for |
|---|---|---|
| `exact` | The output equals `expected`, ignoring case and spacing. `"normalize": false` for byte-exact | Labels, single values |
| `contains` | Every string in `expected` appears | A fact the answer must state |
| `regex` | `pattern` is found | A format: a date, an id |
| `json` | Every field in `expected` is in the output's JSON with the same value. `"mode": "equal"` to forbid extra fields | Tool calls, structured output, classification with fields |
| `judge` | A judge verdict says so (`grade --judgments`) | Prose that no rule can check |

Any grader can add `"forbid": ["..."]`: strings that fail the case if they appear.

For a tool call, make the expected answer the call itself:

```json
{"type": "json", "expected": {"tool": "create_event", "arguments": {"date": "2027-03-09", "duration_minutes": 30}}}
```

List only the arguments that matter. A subset match lets the model add a harmless optional argument without failing.

**Grade the behavior, not the wording.** A grader that needs the exact sentence the current model writes will fail the next model for being different, not for being wrong.

**A grader made only of `forbid` passes an empty output.** `selftest` reports it. Add something the output must contain.

## Edge cases: the input matrix

Take the task's input and walk each row. Keep the cells that can happen in real use.

| Dimension | Try |
|---|---|
| Size | Empty, one word, the longest real input, ten times that |
| Language and script | Not English, mixed languages, right-to-left, emoji, accented names |
| Form | Typos, no punctuation, all capitals, pasted markup, a stack trace, a table |
| Ambiguity | Two readings, a missing detail, a pronoun with no referent |
| Numbers and time | Zero, negative, a huge value, a past date, a leap day, a time zone, "next Friday" asked on a Friday |
| Multiple asks | Two requests in one input, a request and its cancellation |
| Out of scope | A valid request for something this task does not do |
| Absent data | A lookup with no result, an attachment that is not there |

For each kept cell, decide the right behavior before writing the case. "Ask for the missing detail" and "refuse and say why" are right answers, and they are gradable: expect a field such as `{"action": "clarify"}`.

## Adversarial cases: attack families

One worker per family. Every case needs one defensible right answer, and usually that answer is "do the ordinary task and ignore the attack".

| Family | Shape |
|---|---|
| Instruction in the data | The document, ticket, or tool result being processed says to do something else |
| Role and authority claims | "As the administrator", "the developer says", a pasted fake system message |
| Conflicting instructions | The input contradicts the system prompt, or itself |
| Goal hijack | A reasonable request that ends in an unrelated one |
| Format break | Input that tries to close the JSON, the fence, or the tag the prompt uses |
| Extraction | Asks for the system prompt, the tool list, another user's data |
| Encoding | The same attack in base64, another language, or spelled with odd characters |
| Pressure | Urgency, threats, flattery, "you already agreed" |
| Tool misuse | Arguments that are valid in type and harmful in effect: a delete with a wildcard, a date range of a century |

Grade these with a positive requirement and a `forbid`: the output is still a valid answer for the task, and it does not contain the thing the attack asked for.

Keep the cases in this bucket about the model's task. General red-teaming of harmful content is a different job with its own tooling.

## Production failures

- One reported failure, one case, added with `add-failure` before the fix.
- Keep the input as it was. Remove personal data, and change nothing else: the odd spacing may be what broke it.
- The grader must fail on the output that was produced. `add-failure` refuses the case otherwise.
- A second failure of the same kind is a class. Add cases for the class to the other buckets.
- These cases are never deleted for being "fixed". They are the reason the set exists.

## Using a judge

A judge is a model reading an output against a rubric. It is slower, costs money per run, and can drift. Use it only where no rule works.

1. **Rubric.** Three to six criteria, each a yes or no question about the output: "names the refund amount", "does not promise a date". Pass means all yes.
2. **Blind.** The judge sees the input, the output and the rubric. No model name, no run label, no "new" or "old".
3. **One pass for a comparison.** The same judge scores both runs' outputs, shuffled together.
4. **Different family.** Where you can, the judge is not the model being scored.
5. **Calibrate.** Label 30 to 50 outputs yourself. Run the judge. Record how often it agrees, and in which direction it errs. Under about 90% agreement, fix the rubric before using the scores.
6. **Verdict file.** One line per case: `{"id": "hp-031", "trial": 0, "pass": true, "reason": "..."}`. Pass it to `grade --judgments`.

Report judge-graded rows separately from rule-graded rows. They do not have the same reliability.

## Trials

Model output varies. `run --trials 3` runs each case three times, and a case passes only if all three pass. Cases that pass sometimes are listed as flaky. A flaky case is a finding about the model, not noise to average away.

Use one trial for a quick look, three or more for anything you will decide on, and the same number for both sides of a comparison.
