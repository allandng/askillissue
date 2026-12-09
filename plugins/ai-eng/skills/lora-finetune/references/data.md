# Training data

The data is the fine-tune. A run on clean, well-shaped rows with default settings beats a tuned run on careless rows.

## One rule for shape

**Train on rows that look exactly like production calls.** The same system prompt, the same tool definitions, the same input layout, the same output format the caller will parse. A model trained on tidy inputs and called with messy ones has been trained for a different task.

Store rows as chat messages, one JSON object per line:

```json
{"messages": [
  {"role": "system", "content": "the production system prompt"},
  {"role": "user", "content": "the input as it really arrives"},
  {"role": "assistant", "content": "the exact output the caller expects"}
]}
```

Let the tokenizer's chat template turn this into text. Do not write special tokens by hand: they differ between model families, and a hand-written one that is slightly wrong trains without error and fails at inference. For tool-calling models, use the model family's own format for tool definitions and tool calls, from its model card.

`prompt` and `completion` pairs also work for single-turn tasks. Use one shape per file.

## Where rows come from

| Source | Good for | Watch for |
|---|---|---|
| Real inputs with corrected outputs | Everything. The best source there is | Personal data. Remove it |
| Real inputs, outputs from a stronger model, then verified | Scale | Unverified output teaches the stronger model's mistakes. Verify by rule where the output is structured, by a person on a sample where it is not |
| Written by hand | The first 50 rows, and rare cases | Your own phrasing, repeated. Real inputs are messier than what you write |
| Generated inputs and outputs | Coverage of rare cases | Sameness. Vary length, tone, language and errors on purpose, and read a sample |

Never generate training rows from eval cases, and never give the generator the eval file "for inspiration". That is a leak the leak check cannot see.

## What to include

- **The ordinary cases**, in roughly the mix production sees.
- **The hard cases**, more than their natural share. Read the baseline's failures on the dev set, name the groups, and write rows for each group. Write new inputs: do not copy the dev cases.
- **Negatives.** Requests the model should decline, ask about, or pass through unchanged. A set made only of "do the thing" rows trains a model that always does the thing.
- **Variation in the input, consistency in the output.** Ten ways of asking, one way of answering.

## How many

There is no number that holds across tasks. Measure it:

1. Train on 25%, 50% and 100% of the data with the same settings.
2. Plot the dev score for each.
3. Still rising at 100%: more data will help. Flat: it will not, and the gap is somewhere else.

As a rough guide, a narrow format or routing task can move on a few hundred verified rows, and a change in behavior across varied inputs usually needs thousands. Treat that as a guess until the curve says so.

## Checks before training

```bash
python3 scripts/dataset.py check data/all.jsonl
```

| It reports | Why it matters |
|---|---|
| Mixed shapes, rows with no answer, rows not ending on the assistant | The trainer will fail, or silently skip them |
| Exact duplicates | They weight some examples more, and split across train and validation they make validation loss look better than it is |
| One input with two answers | The model is taught both. Decide which is right |
| Rows over the length limit | Cut off rows. If the answer is what is cut, the row teaches nothing |
| One answer over half the rows | The model can score well by always giving it. Rebalance, or confirm production really looks like that |

## Splitting

```bash
python3 scripts/dataset.py split data/all.jsonl --out-dir data --valid 0.1 --key source_id
```

- The split is a hash of the row, so the same command always gives the same files.
- `--key` keeps related rows together: every row from one document, one user, or one conversation goes to the same side. Without it, near-identical rows land on both sides and validation loss means nothing.
- Without `--key`, rows with the same input still stay together.
- The validation file is for watching the training curve. The golden set is for the score. They are different files with different jobs.

## Leak check

```bash
python3 scripts/dataset.py leak --train data/train.jsonl --eval data/valid.jsonl evals/cases.jsonl
```

It finds exact copies and close rewrites, ignoring the prompt template that every row shares. It exits nonzero on any hit. It cannot find a paraphrase, so the real protection is process: whoever writes training rows does not work from the eval file.

Run it again every time the training data or the eval set changes.

## Keep a record

Put the data file's hash, row count and the command that built it in the run log. "The dataset" changes more often than anyone remembers, and a result that cannot be tied to a data version cannot be reproduced.
