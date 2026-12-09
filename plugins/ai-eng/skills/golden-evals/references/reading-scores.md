# Reading a score

Run this on an eval number before it leaves your hands. A score is a claim about a model on a task. The question is whether it means what the sentence around it says.

Write one line per item: what you checked and what you found. An item that does not apply gets `n/a: <reason>`.

## 1. What is it, exactly

- **Definition.** Which cases, which grader, which model, which prompt, which settings (temperature, max tokens, quantization). If it cannot be written in one sentence it is not ready to quote.
- **Denominator.** Every case in the set, including the ones that errored, timed out or refused. A rate over "cases that returned something" is a different and better-looking number.
- **As originally defined.** Is this the bucket and the grader chosen before the run, or the one found afterwards that looks best?

## 2. Did the work happen

- **Errors.** Count them. A run with 12% errors is a broken harness until shown otherwise.
- **The model that ran.** Confirm it is the one you think: the adapter loaded, the new prompt was the one sent, the right checkpoint. Check one output that could only come from the new version.
- **Truncation.** Outputs cut off at the token limit fail for the wrong reason. Count outputs that end mid-sentence.
- **Twenty by eye.** Read twenty outputs with their verdicts. Count the ones where you disagree with the grader.

## 3. Can the grader be trusted

- **It can fail.** `selftest` passes, with a `bad` example on the cases that matter.
- **It is not too strict.** A correct answer in a new form (different key order, a synonym, extra whitespace) still passes.
- **Judge rows.** Calibration is on file and current for this judge model.

## 4. How sure

- **n.** On every row.
- **Interval.** A 95% interval on every rate. 18 of 20 is "70% to 97%".
- **Run-to-run spread.** Run the same model twice. If the two runs differ by more than the effect you are claiming, you have no effect.
- **Many comparisons.** Ten variants tried and one "won"? One in twenty wins by chance. Confirm the winner on the test set.

## 5. Is the comparison fair

- **Same cases, paired.** `compare`, not two reports side by side.
- **Same settings on both sides.** Prompt format, system prompt, decoding settings, context given. A fine-tune scored with its training prompt against a base model scored with no prompt at all compares prompts, not models.
- **Both sides tuned.** The baseline got the best prompt you could write for it. Beating a careless baseline proves nothing.
- **The set was not tuned on.** If the prompt or the adapter was iterated against these cases, the score is optimistic. Decide on the held-out test set.
- **No leakage.** No case, and no paraphrase of one, is in the training data or the few-shot examples.

## 6. What does it allow you to say

- **About this task, on inputs like these.** The set covers what its cases cover. A model at 95% here can be at 60% on inputs the set has none of.
- **Broken cases outrank the total.** Three regressions on the adversarial row can matter more than eight points on happy paths.
- **Practical size.** At the low end of the interval, is the gain still worth the cost of the change?
- **Not "safe", not "robust".** A clean adversarial row means these attacks did not work.

## 7. The gaming test

How could this score rise with no user better off? Shorter outputs that dodge a `forbid`, a model that always asks for clarification, a grader that rewards the template. If that is the easy way up, fix the grader or add the case before anyone optimizes against it.

## The reply

```
NUMBER      per bucket: passed/n, rate, 95% interval. Errors and ungraded counted
DEFINITION  one sentence: cases, grader, model, prompt, settings
COMPARED    base vs new on the same cases: fixed, broke, difference with interval, p
BROKE       every case that passed before and fails now, with one line on why
CHECKED     the items above that mattered here, one line each
VERDICT     better / worse / no difference detected / not readable yet
SAY THIS    the sentence the numbers support
FIX         what would make it firmer
```

"Not readable yet" is a useful answer. It is cheaper than shipping on a number that was noise.
