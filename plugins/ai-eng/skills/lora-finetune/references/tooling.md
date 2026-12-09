# Tooling

Training libraries, their flags, and the list of good small models change within months. This file says what to decide and where to look. Look it up before you write the command.

## Check the machine first

```bash
uname -sm                      # OS and CPU architecture
nvidia-smi                     # NVIDIA GPU and its memory, if present
sysctl -n hw.memsize           # macOS: total memory in bytes (unified memory on Apple silicon)
python3 --version
```

Memory decides everything else. The frozen model has to fit, with room for activations and the optimizer.

## Pick the library by hardware

| Machine | Usual route | Read before using |
|---|---|---|
| NVIDIA GPU, local or rented | Hugging Face PEFT with Transformers, or a wrapper built on them | The PEFT LoRA docs and the model card's fine-tuning notes |
| Apple silicon Mac | MLX LM, which trains LoRA adapters on unified memory | The MLX LM LoRA guide in its repository |
| CPU only | Do not train here. Rent a GPU for an hour, or use a hosted notebook | |
| A hosted fine-tuning service | Whatever it exposes. The method in this skill is unchanged | Its data format and how to export the adapter |

Checked on 2026-12-09, so treat as a starting point and confirm:

- **PEFT.** `LoraConfig` defaults to rank 8, alpha 8, dropout 0, no bias training. With no `target_modules` it picks layers for known architectures, and `"all-linear"` targets every linear layer except the output layer. `use_rslora=True` changes the scale from alpha divided by rank to alpha divided by the square root of rank. Call `print_trainable_parameters()` and confirm the share is small and nonzero.
- **MLX LM.** `mlx_lm.lora --model <model> --train --data <folder> --iters <n>`. The folder holds `train.jsonl` and `valid.jsonl`, and `test.jsonl` if you want its test pass. Rows may be chat messages, prompt and completion pairs, or plain text. If the model is already quantized, training is QLoRA. There is an option to compute the loss on the answer only. Run `mlx_lm.lora --help` for the current flags.

`scripts/dataset.py split` writes `train.jsonl` and `valid.jsonl`, and `test.jsonl` when asked. That is the folder layout MLX LM expects, and they are plain JSONL files that Hugging Face `datasets` can load.

## Pick the base model

Decide by where the tuned model has to run, then look up what is current. Do not pick from memory.

| Question | Why |
|---|---|
| What must it run on after training? A phone, a laptop, a server | Sets the size ceiling. Check memory at the quantization you will ship |
| Is the license compatible with how it will be used? | Some open-weight licenses restrict commercial use or require attribution |
| Does it have a chat template and, if needed, a tool-calling format? | Fine-tuning a tool-call task on a model with no tool format means inventing one |
| Does the base model already nearly do the task with a good prompt? | The best predictor of a good fine-tune. Run the baseline on two or three candidates before choosing |
| Is there a runtime for it on the target device? | A model nothing can serve on the device is not a candidate |

Pin the exact revision of the model you download, and write it in the run config. "The same model" re-downloaded months later can be a different file.

## Config, not flags

Put every setting in one file per run and pass the file. Most libraries accept a config file. If yours does not, write a small script that reads one. A run that exists only as a shell history line cannot be repeated.

The config holds: base model and revision, data file hash, seed, rank, alpha, dropout, target layers, learning rate, schedule, steps, batch size, max length, whether loss is on the answer only, and quantization.

## Proving the adapter is loaded

Before trusting any score:

1. Generate on five dev cases with the base model and with the adapter. At least some outputs differ.
2. Point the loader at a path that does not exist. It must raise an error. A loader that falls back to the base model without complaint will give you baseline scores labeled as tuned.
3. Score with the adapter removed. You should get the baseline number back.

## Shipping the artifact

| Step | What can change | What to do |
|---|---|---|
| Keep the adapter separate | Nothing, if the same base revision is loaded | Ship the adapter with the base revision it was trained on |
| Merge the adapter into the weights | Small numeric differences, larger if the base was quantized during training | Score the merged model |
| Quantize for the device | Accuracy, sometimes a lot on a narrow fine-tune | Score at the exact quantization you ship |
| Convert to another runtime's format | The chat template and stop tokens may not carry over | Run the eval through that runtime, not the training library |

The score that counts is the one taken on the file the user runs, in the runtime they run it in.
