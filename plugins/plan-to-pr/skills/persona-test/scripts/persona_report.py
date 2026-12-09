#!/usr/bin/env python3
"""Turn a folder of persona findings into one ranked report.

    python3 persona_report.py RUN_FOLDER [--out report.md]

Reads every *.json in the folder (one per persona, in the shape of
assets/findings-example.json). Drops findings with no observed step, merges
findings from several personas at the same place in the same task, ranks by severity and by how many
personas hit it, and prints a task-by-persona matrix.

Exits 1 when a file cannot be read or has no tasks, so a broken run is not
mistaken for a clean one.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEVERITY = ["blocks", "slows", "confuses", "cosmetic"]
OUTCOME_MARK = {"completed": "done", "gave_up": "GAVE UP", "blocked": "BLOCKED"}
NEEDED = ("task", "step", "where", "what", "evidence")
OPINION = re.compile(
    r"\b(users? (would|will|might)|feels?|clean|intuitive|modern|i (like|love|think)|"
    r"consider adding|should consider|overall|rating|out of (5|10))\b",
    re.I,
)


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    files = sorted(args.folder.glob("*.json"))
    if not files:
        print(f"no .json files in {args.folder}", file=sys.stderr)
        return 1

    problems: list[str] = []
    personas: list[str] = []
    outcomes: dict[str, dict[str, str]] = {}
    goals: dict[str, str] = {}
    merged: dict[tuple[str, str], dict] = {}
    unsupported: list[str] = []
    opinions: list[str] = []
    steps: dict[str, list[int]] = {}

    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            problems.append(f"{path.name}: unreadable ({error})")
            continue
        name = str(data.get("persona") or path.stem)
        tasks = data.get("tasks") or []
        if not tasks:
            problems.append(f"{path.name}: no tasks recorded - the persona did not run")
            continue
        personas.append(name)
        for task in tasks:
            tid = str(task.get("task", "?"))
            goals.setdefault(tid, str(task.get("goal", "")))
            outcome = str(task.get("outcome", "?"))
            mark = OUTCOME_MARK.get(outcome, outcome)
            if outcome in ("gave_up", "blocked") and task.get("at_step") is not None:
                mark += f" @{task['at_step']}"
            outcomes.setdefault(tid, {})[name] = mark
            if isinstance(task.get("steps_taken"), int):
                steps.setdefault(tid, []).append(task["steps_taken"])
        for finding in data.get("findings") or []:
            missing = [k for k in NEEDED if finding.get(k) in (None, "")]
            label = f"{name}: {str(finding.get('what', ''))[:90]}"
            if missing:
                unsupported.append(f"{label} (missing {', '.join(missing)})")
                continue
            if OPINION.search(str(finding["what"])):
                opinions.append(label)
                continue
            severity = str(finding.get("severity", "confuses")).lower()
            if severity not in SEVERITY:
                severity = "confuses"
            key = (str(finding["task"]), norm(finding["where"]))
            entry = merged.setdefault(key, {
                "task": str(finding["task"]), "where": str(finding["where"]),
                "severity": severity, "seen": {},
            })
            if SEVERITY.index(severity) < SEVERITY.index(entry["severity"]):
                entry["severity"] = severity
            entry["seen"].setdefault(name, dict(finding, severity=severity))

    ranked = sorted(merged.values(), key=lambda e: (SEVERITY.index(e["severity"]), -len(e["seen"]), e["task"]))
    lines: list[str] = []
    add = lines.append
    add("# Persona run")
    add("")
    add(f"{len(personas)} simulated users, {len(goals)} tasks. These are hypotheses from simulated users, not findings from people.")
    add("Simulated users finish tasks more often than people do. A task marked done here may still fail for real users.")
    add("")
    add("## Tasks by persona")
    add("")
    add("| Task | " + " | ".join(personas) + " |")
    add("|---|" + "---|" * len(personas))
    for tid in sorted(goals):
        row = [outcomes.get(tid, {}).get(p, "not run") for p in personas]
        add(f"| {tid} {goals[tid]} | " + " | ".join(row) + " |")
    add("")
    add("## Findings, ranked")
    add("")
    if ranked:
        add("| # | Severity | Hit by | Task | Where | What happened | Evidence |")
        add("|---|---|---|---|---|---|---|")
        for index, entry in enumerate(ranked, 1):
            seen = sorted(entry["seen"].items(), key=lambda item: SEVERITY.index(item[1]["severity"]))
            who = f"{len(seen)} of {len(personas)}"
            cell = lambda text: str(text).replace("|", "/").replace("\n", " ")
            what = "<br>".join(f"**{name}** (step {f['step']}, {f['severity']}): {cell(f['what'])}" for name, f in seen)
            evidence = "<br>".join(cell(f["evidence"]) for _, f in seen)
            add(f"| {index} | {entry['severity']} | {who} | {entry['task']} | {cell(entry['where'])} | {what} | {evidence} |")
    else:
        add("None with an observed step. That is weak evidence: say \"no blocking problems found by simulated users\", not \"usable\".")
    add("")
    cautions: list[str] = []
    all_done = all(mark == "done" for per in outcomes.values() for mark in per.values())
    if all_done and outcomes:
        cautions.append("Every persona completed every task. Check the patience budgets and the lists of what each persona does not know: they may not be binding.")
    for tid, counts in sorted(steps.items()):
        if len(counts) >= 3 and max(counts) - min(counts) <= 1:
            cautions.append(f"{tid}: every persona took about the same number of steps ({min(counts)} to {max(counts)}). The personas may not be behaving differently.")
    if opinions:
        cautions.append(f"Dropped as opinion, not observation ({len(opinions)}). Reword from the step to keep one:")
        cautions.extend(f"  - {o}" for o in opinions)
    if unsupported:
        cautions.append(f"Dropped for having no observed step or evidence ({len(unsupported)}):")
        cautions.extend(f"  - {u}" for u in unsupported)
    if problems:
        cautions.append("Files that could not be used:")
        cautions.extend(f"  - {p}" for p in problems)
    if cautions:
        add("## Before trusting this run")
        add("")
        lines.extend(c if c.startswith("  - ") else f"- {c}" for c in cautions)
        add("")
    add("## Still to do")
    add("")
    add("- Reproduce each \"blocks\" and \"slows\" finding in the app by hand before reporting it as real.")
    add("- This run says nothing about whether people want the feature, prefer it, or would pay for it.")

    report = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(report, encoding="utf-8")
        print(f"wrote {args.out}: {len(ranked)} findings from {len(personas)} personas")
    else:
        print(report, end="")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
