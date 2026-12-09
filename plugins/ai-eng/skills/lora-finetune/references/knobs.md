# Knobs

Start from the training library's documented defaults and its own example for your model family. The values below are common starting points, not rules. Libraries disagree on defaults and change them between releases: read the current docs for the one you are using.

## What each setting does

| Setting | What it does | Start | Change it when |
|---|---|---|---|
| Rank (`r`) | Size of the trained matrices. More rank is more capacity and a bigger file | 8 to 16 | The model cannot fit the training set (underfits) after learning rate and steps are right. Go up one step: 16, 32 |
| Alpha | Scales the adapter's effect. The effective scale is alpha divided by rank, or by the square root of rank with rank-stabilized LoRA | Equal to rank, or twice it | You change rank. Keep the scale where it was unless you mean to change it |
| Target layers | Which layers get an adapter. Attention projections only, or every linear layer | The library default for the architecture | Underfitting persists: widen to all linear layers. This raises capacity more reliably than rank does |
| Learning rate | Step size | The library's example value for LoRA | First thing to sweep. Try one order of magnitude each way before touching anything else |
| Steps or epochs | How long | 1 to 3 passes over the data | Validation loss still falling at the end: more. Rising while training loss falls: fewer |
| Dropout | Noise on the adapter input | 0 to 0.1 | Small datasets that overfit |
| Max sequence length | Rows longer than this are cut | Above the 95th percentile of your rows | `dataset.py check` reports rows near the limit. A row cut before its answer teaches nothing |
| Batch size and accumulation | Rows per update. Memory is the limit | What fits. Accumulate to an effective 8 to 32 | Out of memory: lower the batch, raise accumulation |
| Loss on the answer only | Train on the assistant's turn, not the prompt | On, when the library offers it | Almost never off for a task model |
| Quantized base (QLoRA) | Load the frozen model in 4-bit so it fits in memory | Only if the full-precision model does not fit | Fits without it: skip it, one less variable |
| Weight decomposition (DoRA and others) | Variants that sometimes help at low rank | Off | Plain LoRA has plateaued short of the target. Slower to train: measure whether it earns it |
| Seed | Run-to-run noise | Fixed and written down | Run two seeds once, early, to learn the spread |

An adapter starts as a no-op: one of its two matrices is initialized to zero, so an untrained adapter changes nothing. If the outputs are identical to the base model after training, suspect loading before you suspect learning.

## When a run goes wrong

| What you see | Likely cause | Check |
|---|---|---|
| Training loss does not fall | Learning rate far too low, adapters attached to no layers, or loss computed on nothing | Print the trainable parameter count. It should be a small, nonzero share of the model |
| Loss falls to near zero in a few steps | Leak between the prompt and the answer, or a tiny dataset | Read three formatted rows exactly as the trainer sees them |
| Training loss falls, validation loss rises | Overfitting | Fewer steps, more data, dropout, lower rank, in that order |
| Losses look fine, dev score is bad | The eval prompt is not formatted like the training rows, or the data does not teach what the eval asks | Diff one training row and one eval prompt after templating |
| Outputs identical to the base model | The adapter was not loaded, or was loaded onto the wrong base revision | Score with a deliberately broken adapter path. It should fail loudly, not silently score |
| Output never stops, or repeats | End-of-turn token missing from the training rows, or the wrong chat template | Look at the last tokens of a formatted row |
| Output is the right content in the wrong format | Format examples are a minority of the data | Count rows per format |
| Good at the task, worse at everything else | Forgetting | Lower learning rate or steps, mix in ordinary examples, and keep the guardrail set in the loop |
| Score swings between identical runs | Sampling at inference, or a tiny dev set | Greedy decoding for the eval, and more cases |
| Good in the training library, bad after export | Merging, quantizing or converting changed the model | Score the exported file. See the tooling reference |

## Order of experiments

1. Two seeds on defaults, to learn the spread.
2. Learning rate: one order of magnitude down and up.
3. Steps: stop where validation loss turns.
4. Data: read the dev failures, group them, add rows for the biggest group. This is where most of the gain is.
5. Target layers, then rank.
6. Variants such as rank-stabilized scaling or DoRA, last.

Change one per run. Log all of them.
