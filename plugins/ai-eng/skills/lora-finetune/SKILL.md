---
name: lora-finetune
description: Fine-tune a small open model with LoRA for any task and prove the adapter beats the base model. Decides first whether a fine-tune is the right tool, measures a tuned baseline on a held-out set, checks and splits the data and tests it for leaks into the eval, proves the pipeline on a tiny overfit run, then runs one change at a time with a config and a log row per run, and ends in a paired base-versus-tuned comparison on cases the adapter never saw. Picks tooling for the hardware from current docs instead of memory. Use this when the user wants to fine-tune, LoRA, QLoRA or adapter-train an open or local model, asks "should I fine-tune or prompt", "why is my fine-tune worse", "how much data do I need", "what rank or learning rate", or wants a small on-device model to do one task well. Not for full-weight training, pretraining, or training-speed and kernel work.
---

# LoRA fine-tune

LoRA freezes the model and trains a small pair of matrices beside chosen layers. The result is an adapter file a few megabytes to a few hundred megabytes in size. It is cheap enough to run on a laptop, which is why most of what goes wrong is not compute. It is a fine-tune that was never needed, an eval that leaked, a baseline nobody tuned, or an adapter that was never loaded when the score was taken.

The claim this skill produces is one sentence: on held-out cases, the tuned model does the task better than the best prompt on the base model, by this much, and got worse at nothing that matters.

## 1. Should this be a fine-tune?

| Fine-tune when | Do not fine-tune when |
|---|---|
| The task is narrow and repeats: a format, a tool-call schema, a routing decision, a house style | The model lacks facts. That is retrieval |
| A good prompt on the base model is measurably short of the target | Nobody has measured the base model with a good prompt |
| The model must be small, local, fast or cheap, and a bigger one already does the task | No model does the task yet. Fix the task definition first |
| You have, or can make and verify, hundreds of correct examples | The examples would be unverified model output |
| There is an eval that can tell better from worse | "It feels better" is the eval |

When the right column fits, say so and stop. Prompting, few-shot examples, a schema-constrained output, or retrieval is the answer, and each is cheaper to keep working.

## 2. Steps

1. **Write the claim and the stop rule.** The task, the metric, the target, and a cap on runs: "tool-call accuracy on the test set from 71% to at least 90%, within 12 runs". Agree it before the first run.
2. **Build the eval first.** Use the `golden-evals` skill. Split it into a dev set, for the loop below, and a test set that is read twice: once for the baseline and once at the end.
3. **Measure a tuned baseline.** The base model with the best system prompt you can write, and few-shot examples if they help. Score it on dev and test. If it meets the target, stop: there is nothing to train.
4. **Pick the model and the tooling from today's docs.** Check the machine (GPU, memory, OS) and read `references/tooling.md`. Library flags and model names in this area go stale in months, so look them up. Choose the base model by where it must run after training: size, license, chat template, tool-call support.
5. **Build the data, then check it.** `references/data.md` for how. Then:

   ```bash
   python3 scripts/dataset.py check data/all.jsonl
   python3 scripts/dataset.py split data/all.jsonl --out-dir data --valid 0.1 --key source_id
   python3 scripts/dataset.py leak --train data/train.jsonl --eval data/valid.jsonl evals/cases.jsonl
   ```

   A leak is fixed by removing training rows. Never by removing eval cases.
6. **Smoke run: overfit 20 rows.** Train on 20 training rows until the loss is near zero, then generate on those same rows. They should come back almost word for word. This proves the chat template, the loss masking, saving, and loading in minutes. If 20 rows cannot be memorized, a full run will not work either.
7. **First real run, on defaults.** The tool's documented defaults, from `references/knobs.md`. One config file for the run, committed, with the seed and a hash of the data file in it.
8. **Score it with the same harness as the baseline.** Same prompt format, same decoding settings, same cases. Then prove the adapter was in the loop: outputs differ from the base model's, and scoring with the adapter off reproduces the baseline.
9. **Loop: one change, one run, keep or revert.** State a hypothesis that names a mechanism ("dev failures are all multi-step requests and the data has 12 of them, so add 150"). Change one thing. Score on dev. Keep it only if the gain is larger than the spread between two runs with different seeds. Log a row in the run log either way. Order of what to change: data, then prompt format, then learning rate and steps, then rank and target layers.
10. **Decide on the test set, once.** `goldset.py compare` on base and tuned results. Read every case that broke. Then run the guardrail set: a handful of things the model must still do (answer out-of-scope requests sanely, hold a normal conversation, refuse what it refused before).
11. **Measure the thing you ship.** Merging the adapter, quantizing, or converting to another runtime's format makes a different artifact. Score that file, in that runtime, before calling it done.

With the askillissue plugin installed, the loop in step 9 is its Hillclimb playbook with a dev set as the frozen harness, `benchmark-checklist` vets each number, and `show-me-your-work` keeps the log.

## The run log

One row per run, kept in the project, started from `assets/runs-template.tsv`.

```
run  date  hypothesis  change  config  data_hash  seed  train_loss  valid_loss  dev_pass  dev_n  verdict  note
```

`verdict` is kept, reverted, or inconclusive. A reverted run stays in the log: it is how the next person learns that rank 64 was tried.

## Non-negotiables

1. **The eval exists before the first training run,** and the baseline on it is written down.
2. **The baseline is tuned.** Best prompt, same output format, same decoding settings as the tuned model.
3. **No held-out case is in the training data.** `dataset.py leak` passes on every file that will ever be scored.
4. **Tune on dev, decide on test.** The test set is not looked at during the loop.
5. **One change per run.** Two changes and a gain means you do not know which one to keep.
6. **A gain smaller than the seed-to-seed spread is not a gain.**
7. **Every run can be repeated from its config.** Model revision, data hash, seed, every setting.
8. **The adapter is proven loaded** before any score is believed.
9. **Lower training loss is not the result.** The dev score is.
10. **The shipped artifact is the one that was scored.**

## Reference map

| File | Read it when |
|---|---|
| `references/tooling.md` | Choosing the base model and the training library for this machine, and before shipping the artifact |
| `references/data.md` | Building, formatting, sizing or generating the training set |
| `references/knobs.md` | Setting up a run, and when a run goes wrong |
| `scripts/dataset.py` | Before every training run that uses new data |
| `assets/runs-template.tsv` | Starting the run log |

**Reply:** whether a fine-tune was the right tool and why, the baseline, the data (rows, checks passed, leak result), runs made with kept and reverted counts, base versus tuned on the test set per bucket with intervals and every broken case, the guardrail result, the artifact that was scored and where it is, and the best idea not yet tried.
