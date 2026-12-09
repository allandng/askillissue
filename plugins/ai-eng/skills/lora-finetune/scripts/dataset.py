#!/usr/bin/env python3
"""Check, split and leak-test a fine-tuning dataset before any GPU time is spent.

    dataset.py check  data.jsonl
    dataset.py split  data.jsonl --out-dir data --valid 0.1 [--key source_id]
    dataset.py leak   --train data/train.jsonl --eval evals/cases.jsonl [more files]

Rows are JSON objects, one per line, in one of three shapes:

    {"messages": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
    {"prompt": "...", "completion": "..."}
    {"text": "..."}

`leak` also reads golden-eval cases ({"id": ..., "input": ...}) on the eval side.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median


def read_jsonl(path: str) -> list[dict]:
    rows = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            sys.exit(f"{path}:{number}: not valid JSON ({error.msg})")
        if not isinstance(row, dict):
            sys.exit(f"{path}:{number}: each line must be a JSON object")
        rows.append(row)
    return rows


def as_text(value) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)


def shape(row: dict) -> str:
    if isinstance(row.get("messages"), list):
        return "messages"
    if "prompt" in row and "completion" in row:
        return "completion"
    if "text" in row:
        return "text"
    if "input" in row:
        return "case"
    return "unknown"


def sides(row: dict) -> tuple[str, str]:
    """(what the model is given, what it is trained to produce)."""
    kind = shape(row)
    if kind == "messages":
        messages = [m for m in row["messages"] if isinstance(m, dict)]
        target = as_text(messages[-1].get("content", "")) if messages and messages[-1].get("role") == "assistant" else ""
        if messages and messages[-1].get("role") == "assistant" and not target:
            target = as_text(messages[-1].get("tool_calls", ""))
        given = "\n".join(as_text(m.get("content", "")) for m in messages if m.get("role") in ("user", "tool"))
        return given, target
    if kind == "completion":
        return as_text(row["prompt"]), as_text(row["completion"])
    if kind == "text":
        return as_text(row["text"]), ""
    if kind == "case":
        return as_text(row["input"]), ""
    return "", ""


def normal(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())


def shingles(text: str, size: int = 2) -> set[str]:
    words = normal(text).split()
    if len(words) < size:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def percentile(values: list[int], q: float) -> int:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


# ---------------------------------------------------------------- check

def cmd_check(args) -> int:
    rows = read_jsonl(args.file)
    if not rows:
        sys.exit(f"{args.file}: no rows")
    failures, warnings = [], []
    shapes = Counter(shape(r) for r in rows)
    if len(shapes) > 1:
        failures.append(f"mixed row shapes {dict(shapes)}: a trainer reads one shape per file")
    if shapes.get("unknown") or shapes.get("case"):
        failures.append("rows need `messages`, or `prompt` and `completion`, or `text`")

    empty_target = bad_roles = 0
    for row in rows:
        given, target = sides(row)
        kind = shape(row)
        if kind == "messages":
            roles = [m.get("role") for m in row["messages"] if isinstance(m, dict)]
            if not roles or roles[-1] != "assistant" or not set(roles) <= {"system", "user", "assistant", "tool"}:
                bad_roles += 1
        if kind in ("messages", "completion") and not target.strip():
            empty_target += 1
    if bad_roles:
        failures.append(f"{bad_roles} row(s) do not end with an assistant turn, or use an unknown role")
    if empty_target:
        failures.append(f"{empty_target} row(s) have nothing for the model to learn to produce")

    keys = Counter(normal(sides(r)[0]) + "\x00" + normal(sides(r)[1]) for r in rows)
    dupes = sum(n - 1 for n in keys.values() if n > 1)
    if dupes:
        warnings.append(f"{dupes} exact duplicate row(s): they weight those examples more and inflate a validation score if split apart")
    inputs: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        given, target = sides(row)
        inputs[normal(given)].add(normal(target))
    conflicts = sum(1 for targets in inputs.values() if len(targets) > 1)
    if conflicts:
        warnings.append(f"{conflicts} input(s) appear with more than one answer: the model is being taught both")

    lengths = [len(sides(r)[0]) + len(sides(r)[1]) for r in rows]
    long_rows = sum(1 for n in lengths if n > args.max_chars)
    if long_rows:
        warnings.append(f"{long_rows} row(s) are over {args.max_chars} characters and may be cut off at the trainer's maximum length. "
                        "A row cut off before its answer teaches nothing")
    targets = Counter(normal(sides(r)[1])[:80] for r in rows if sides(r)[1].strip())
    if targets:
        top, count = targets.most_common(1)[0]
        if count / len(rows) > args.max_share:
            warnings.append(f"{100 * count / len(rows):.0f}% of rows share one answer ({top!r}): the model can score well by always saying it")
    if len(rows) < args.min_rows:
        warnings.append(f"{len(rows)} rows is small. It can work for a narrow format task: check it against the baseline before adding more")

    print(f"{len(rows)} rows, shape: {', '.join(shapes)}")
    print(f"  characters per row   min {min(lengths)}   median {int(median(lengths))}   p95 {percentile(lengths, 0.95)}   max {max(lengths)}")
    if targets:
        print(f"  distinct answers     {len(targets)}")
        for answer, count in targets.most_common(5):
            print(f"    {100 * count / len(rows):5.1f}%  {answer[:60]!r}")
    for line in failures:
        print(f"FAIL  {line}")
    for line in warnings:
        print(f"WARN  {line}")
    print("ok" if not failures and not warnings else f"{len(failures)} failure(s), {len(warnings)} warning(s)")
    return 1 if failures else 0


# ---------------------------------------------------------------- split

def cmd_split(args) -> int:
    rows = read_jsonl(args.file)
    if args.valid + args.test >= 1:
        sys.exit("--valid and --test together must be under 1")
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    buckets: dict[str, list[dict]] = {"train": [], "valid": [], "test": []}
    missing_key = 0
    for row in rows:
        if args.key:
            group = row.get(args.key)
            missing_key += group is None
            basis = as_text(group) if group is not None else as_text(row)
        else:
            # Rows with the same input always land in the same file.
            basis = normal(sides(row)[0]) or as_text(row)
        point = int(hashlib.sha256(f"{args.seed}:{basis}".encode()).hexdigest()[:12], 16) / 16**12
        name = "test" if point < args.test else "valid" if point < args.test + args.valid else "train"
        buckets[name].append(row)
    for name, items in buckets.items():
        if name == "test" and not args.test:
            continue
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as handle:
            for row in items:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"  {name:<6}{len(items):>7}  {out / (name + '.jsonl')}")
    if missing_key:
        print(f"WARN  {missing_key} row(s) have no `{args.key}` and were split on their own content")
    if not buckets["valid"]:
        print("WARN  the validation file is empty: raise --valid or add rows")
    print(f"Split by {'`' + args.key + '`' if args.key else 'input text'}, seed {args.seed}. The same command gives the same split.")
    return 0


# ---------------------------------------------------------------- leak

def cmd_leak(args) -> int:
    train = [(path, i, sides(r)[0]) for path in args.train for i, r in enumerate(read_jsonl(path), 1)]
    held = []
    for path in args.eval:
        for i, row in enumerate(read_jsonl(path), 1):
            held.append((path, str(row.get("id", i)), sides(row)[0]))
    if not train or not held:
        sys.exit("need rows on both sides")
    exact_index: dict[str, tuple[str, int]] = {}
    shingle_index: dict[str, list[int]] = defaultdict(list)
    train_shingles = []
    for position, (path, line, text) in enumerate(train):
        exact_index.setdefault(normal(text), (path, line))
        grams = shingles(text)
        train_shingles.append(grams)
        for gram in grams:
            shingle_index[gram].append(position)
    # Word pairs that most rows share are the prompt template, not the content. Leave them out.
    limit = max(5, 0.2 * len(train))
    boilerplate = {gram for gram, positions in shingle_index.items() if len(positions) > limit}
    train_shingles = [grams - boilerplate for grams in train_shingles]

    exact, near = [], []
    for path, case_id, text in held:
        key = normal(text)
        if not key:
            continue
        if key in exact_index:
            exact.append((path, case_id, exact_index[key]))
            continue
        grams = shingles(text) - boilerplate
        if not grams:
            continue
        shared = Counter(pos for gram in grams for pos in shingle_index.get(gram, ()))
        best, best_score = None, 0.0
        for position, overlap in shared.most_common(50):
            score = overlap / len(grams | train_shingles[position])
            if score > best_score:
                best, best_score = position, score
        if best is not None and best_score >= args.near:
            near.append((path, case_id, train[best][:2], best_score))

    for path, case_id, (train_path, line) in exact:
        print(f"LEAK  {path} {case_id} is in the training data: {train_path}:{line}")
    for path, case_id, (train_path, line), score in near:
        print(f"NEAR  {path} {case_id} overlaps {train_path}:{line} ({100 * score:.0f}% of their distinctive word pairs)")
    print(f"{len(held)} held-out inputs against {len(train)} training rows: {len(exact)} exact, {len(near)} near (threshold {args.near})")
    if exact or near:
        print("Remove the training rows, not the eval cases. A score on leaked cases measures memory.")
        return 1
    print("ok. This finds copies and close rewrites. It cannot find a paraphrase: keep eval authors away from the training set.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="format, duplicates, conflicts, length, answer balance")
    p.add_argument("file")
    p.add_argument("--max-chars", type=int, default=8000, help="rows longer than this are flagged")
    p.add_argument("--max-share", type=float, default=0.5, help="flag when one answer exceeds this share")
    p.add_argument("--min-rows", type=int, default=100)
    p.set_defaults(run=cmd_check)

    p = sub.add_parser("split", help="deterministic train/valid/test files")
    p.add_argument("file")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--valid", type=float, default=0.1)
    p.add_argument("--test", type=float, default=0.0)
    p.add_argument("--key", help="field that groups rows which must stay together (a source document, a user, a thread)")
    p.add_argument("--seed", default="0")
    p.set_defaults(run=cmd_split)

    p = sub.add_parser("leak", help="held-out inputs that also appear in training data")
    p.add_argument("--train", nargs="+", required=True)
    p.add_argument("--eval", nargs="+", required=True, help="validation, test and golden case files")
    p.add_argument("--near", type=float, default=0.6, help="share of distinctive word pairs in common that counts as a near copy")
    p.set_defaults(run=cmd_leak)

    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
