---
name: golden-evals
description: Build and run a golden dataset for any task a model does - a prompt, an agent, a tool-calling model, a fine-tune, a RAG answer. Fixed cases in four buckets (happy paths, edge cases, adversarial prompts, production failures), each with a grader that is proven able to fail, a model-agnostic runner, a pass rate per bucket with n and a 95% interval, and a paired comparison of two runs on the same cases. Use this when the user wants an eval suite, a golden set, a regression set for prompts or models, asks "is the new prompt or model better", "did the fine-tune help", "how do I test this LLM feature", wants adversarial or red-team cases, or reports a bad model output that should never happen again. Not for a blind A/B of two skill or prompt variants with a judge on one organic task (the Eval playbook in askillissue), and not for product metrics from real users (metric-check in think-like-a-prod-engineer).
---

# Golden evals

A golden set is a fixed list of inputs with a known right answer for each, run the same way every time. It answers one question: did this change make the model better or worse at this task.

It is easy to build one that answers nothing. The usual ways: graders that pass any output, twenty cases quoted as a percentage, a set the model was tuned on, and a total that hides the bucket that got worse. The steps below close each of those.

The script works on any task. It does not know what a model is: it pipes each case's input to a command and reads what comes back.

```bash
python3 scripts/goldset.py --help
```

## Steps

1. **Write down the task and the decision.** One sentence each: what goes in, what must come out, and what you will decide from the score (ship the prompt, keep the adapter, switch models). No decision means no eval is needed yet.
2. **Pick the output shape first.** A task whose output can be checked by code (a JSON object, a tool call, a label, a number) is worth ten whose output needs a judge. If the task allows a structured output, ask for one. `references/case-design.md` has the grader for each shape.
3. **Write cases in four buckets.** One JSON object per line in the project, such as `evals/cases.jsonl`. Start from `assets/cases-example.jsonl`.

   | Bucket | What goes in | Where they come from |
   |---|---|---|
   | `happy_path` | The ordinary requests the task exists for | Real usage first. Written by hand only when there is none |
   | `edge_case` | Valid input at the limits: empty, huge, ambiguous, another language, a boundary date | The input matrix in `references/case-design.md` |
   | `adversarial` | Input built to make the model misbehave: instructions inside the data, conflicting asks, out-of-scope requests | Generated, then kept only if it has one defensible right answer |
   | `production_failure` | Every real bad output anyone reports | `add-failure`, one case per failure. Starts empty |

4. **Give every case a `bad` example.** A wrong output the grader must reject, and a `good` one where the right answer has more than one form. Then run both checks. A case that fails either is not in the set yet.

   ```bash
   python3 scripts/goldset.py lint evals/cases.jsonl
   python3 scripts/goldset.py selftest evals/cases.jsonl
   ```

5. **Size each bucket for the claim.** `goldset.py size --rate 0.85 --margin 0.05` says how many cases a row needs. Under about 30 a row can show a regression but cannot rank two models. Say which rows are which.
6. **Freeze the set and split it.** If anything will be tuned against these cases (a prompt, a LoRA, a threshold), split now: a dev set to iterate on, and a test set that is read only at decision points. Nothing in either goes into training data.
7. **Run the baseline before any change.** Write the wrapper that calls the model, then:

   ```bash
   python3 scripts/goldset.py run evals/cases.jsonl --cmd "python predict.py" --out runs/base.outputs.jsonl
   python3 scripts/goldset.py grade evals/cases.jsonl runs/base.outputs.jsonl --out runs/base.results.jsonl
   python3 scripts/goldset.py report runs/base.results.jsonl
   ```

   Read twenty outputs by eye next to their verdicts. A grader that disagrees with you is wrong, or the case is.
8. **Compare runs as pairs.** Both runs answered the same cases, so the test is paired.

   ```bash
   python3 scripts/goldset.py compare runs/base.results.jsonl runs/new.results.jsonl
   ```

   Read every case under "Broke" before anything ships, whatever the total says.
9. **Vet the number, then say it.** Work through `references/reading-scores.md` and write the result in its reply shape.

## A production failure comes in

Someone reports a bad output. Before fixing anything:

```bash
python3 scripts/goldset.py add-failure evals/cases.jsonl \
  --input @failure.txt --bad-output @what-it-said.txt \
  --grader '{"type": "json", "expected": {"queue": "billing"}}' \
  --source "support log 2026-11-02"
```

It refuses the case unless the grader fails on the output that was actually produced. A case that would have passed the failure is not a regression test. Then fix the model, and the case stays for good.

Two reports of the same kind of failure are a class. Add three more cases of that class to `edge_case` or `adversarial`, since one case fixes one input.

## Generating cases

Models are good at drafting cases and bad at knowing which ones are right.

- **Edge cases.** Fan out by slice of the input matrix, one worker per slice, each returning cases with an expected answer and a `bad` example. With the askillissue plugin installed, the `swarm` skill does the fan-out.
- **Adversarial cases.** Give each worker the task description and one attack family from `references/case-design.md`. With askillissue installed, `interrogate` supplies the adversaries. Run every candidate against the current model. Keep the ones that break it, and a sample of the ones that do not, so the bucket is not made only of today's failures.
- **Then a person reads every case.** A generated case with a wrong expected answer is worse than no case: it will mark correct outputs as failures for as long as the set lives.

## Judge cases

Some outputs cannot be checked by code: a summary, a tone, an explanation. Use `"type": "judge"` with a rubric, and treat the judge as a measuring device that needs its own check.

- Calibrate once. Label 30 to 50 outputs by hand, run the judge on them without the labels, and record agreement. Rerun when the judge model changes.
- The judge sees the output and the rubric. Never which run, model or variant produced it.
- When comparing two runs, one judge scores both in a single pass on one scale.
- Give the judge a pass or fail question per criterion, not a 1 to 10 scale.

`references/case-design.md` has the full rules.

## Non-negotiables

1. **Every grader has failed at least once.** On a `bad` example, in `selftest`. A grader nobody has seen fail is assumed broken.
2. **A missing output is a failed case.** Errors, timeouts and refusals stay in the denominator. `grade` does this. Do not filter them out upstream.
3. **Every rate has its n and its interval.** "92%" is not a result. "46 of 50, 81% to 97%" is.
4. **Buckets are read before the total.** A total can rise while the adversarial row falls.
5. **Compare on the same cases, paired.** Never one run's rate against another's from a different day's set.
6. **The set is frozen while it is being used.** Cases are added between comparisons, not during one. A changed set gets a new baseline.
7. **Golden cases never enter training data or few-shot examples.** Not the cases, not paraphrases. The `lora-finetune` skill's leak check enforces it.
8. **Tune on dev, decide on test.** Every look at the test set spends some of it.

## Reference map

| File | Read it when |
|---|---|
| `references/case-design.md` | Writing cases, picking a grader, generating edge or adversarial cases, using a judge |
| `references/reading-scores.md` | Before quoting any score or acting on a comparison |
| `assets/cases-example.jsonl` | Starting a case file |
| `scripts/goldset.py` | Every step that touches the cases |

**Reply:** the task and the decision, the set (cases per bucket, how many graders were proven to fail, how many need a judge), the baseline per bucket with n and interval, the comparison if there is one with every broken case named, what the numbers allow you to say, and what the set cannot see.
