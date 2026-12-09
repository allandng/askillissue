#!/usr/bin/env python3
"""Check a plan page before anyone builds from it.

    python3 check_plan.py docs/plans/<slug>.md [--strict]

Fails when a required section is missing or empty, a placeholder is left in,
an acceptance check is not written as given/when/then, the failure list is
short or has a row without a test, no test crosses a real boundary, or an
acceptance check is never referenced in the technical half.

Warns when the plain-language half contains code, or the page is over its
budget. --strict turns warnings into failures.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PART1 = [
    "Goal", "Who it is for", "What it does", "What it does not do",
    "How we will know it works", "Needs that are not features",
    "Assumptions and open questions",
]
LITE = [
    "Approach", "Reuse and libraries", "Contracts", "Failure list and tests",
    "Files and tasks", "Summary for the PR",
]
FULL = LITE + [
    "Data and state", "Time and space budget", "System and network",
    "What breaks first at scale",
]
REQUIRED_PART1 = ["Goal", "What it does", "What it does not do", "How we will know it works"]
NEVER_NA = {
    "Goal", "What it does", "How we will know it works",
    "Failure list and tests", "Files and tasks", "Summary for the PR",
}
BUDGET = {"lite": 700, "full": 2000}
MIN_FAILURES = {"lite": 3, "full": 5}
VAGUE = re.compile(
    r"\bTBD\b|\bTODO\b|\?\?\?|handle (the )?edge cases|as needed|as appropriate|"
    r"and so on|\betc\b\.?|add validation\b(?! for)|to be decided|to be determined",
    re.I,
)
TEMPLATE_SLOT = re.compile(r"<[a-z][^<>\n]*\s[^<>\n]*>")
MARKER = re.compile(r"^\*\((lite and full|full)\)\*\s*$", re.M)
FENCE = re.compile(r"```.*?```", re.S)
INLINE = re.compile(r"`[^`\n]+`")


def strip_code(text: str) -> str:
    return INLINE.sub(" ", FENCE.sub(" ", text))


def sections(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    parts = re.split(r"^### +(.+?)\s*$", text, flags=re.M)
    for title, body in zip(parts[1::2], parts[2::2]):
        body = re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]
        found[title.strip()] = MARKER.sub("", body).strip()
    return found


def table_rows(body: str) -> list[list[str]]:
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def is_na(body: str) -> bool:
    return body.lower().startswith("n/a")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("plan", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    try:
        text = args.plan.read_text(encoding="utf-8")
    except OSError as error:
        print(f"cannot read {args.plan}: {error}", file=sys.stderr)
        return 2

    fails: list[str] = []
    warns: list[str] = []

    tier_line = re.search(r"^Tier:\s*(.+)$", text, re.M)
    tier = tier_line.group(1).strip().lower() if tier_line else ""
    if tier not in BUDGET:
        fails.append("Tier line must be exactly 'Tier: lite' or 'Tier: full'")
        tier = "full"

    secs = sections(text)
    required = REQUIRED_PART1 + (FULL if tier == "full" else LITE)
    for name in required:
        body = secs.get(name)
        if body is None:
            fails.append(f"missing section: {name}")
        elif not body:
            fails.append(f"empty section: {name}")
        elif is_na(body):
            if name in NEVER_NA:
                fails.append(f"{name} cannot be n/a")
            elif len(body.split()) < 4:
                fails.append(f"{name}: n/a needs a reason, as 'n/a: <reason>'")

    for name, body in secs.items():
        plain = strip_code(body)
        for hit in sorted({m.group(0) for m in VAGUE.finditer(plain)}):
            fails.append(f"{name}: vague wording '{hit}' - say which cases, fields or errors")
        for hit in sorted({m.group(0) for m in TEMPLATE_SLOT.finditer(plain)}):
            fails.append(f"{name}: template placeholder left in: {hit}")

    part1 = re.split(r"^## +Part 2", text, maxsplit=1, flags=re.M)[0]
    if "```" in part1 or INLINE.search(part1):
        warns.append("Part 1 contains code or backticks - keep the first half in plain language")

    checks = secs.get("How we will know it works", "")
    ac_ids = sorted(set(re.findall(r"\bAC-\d+\b", checks)), key=lambda s: int(s.split("-")[1]))
    if not ac_ids:
        fails.append("How we will know it works: no acceptance checks numbered AC-1, AC-2, ...")
    for line in checks.splitlines():
        ids = re.findall(r"\bAC-\d+\b", line)
        if ids and not all(word in line.lower() for word in ("given", "when", "then")):
            fails.append(f"{ids[0]} is not written as given / when / then")

    part2 = text.split(part1, 1)[1] if part1 != text else ""
    for ac in ac_ids:
        if not re.search(rf"\b{ac}\b", part2):
            fails.append(f"{ac} is never referenced in Part 2 - no test or task covers it")

    failures = secs.get("Failure list and tests", "")
    rows = table_rows(failures)
    if len(rows) < MIN_FAILURES[tier]:
        fails.append(f"Failure list has {len(rows)} rows, {tier} needs at least {MIN_FAILURES[tier]}")
    kinds = set()
    for row in rows:
        label = row[0] if row else "?"
        if len(row) < 5:
            fails.append(f"Failure list row {label}: needs input, expected result, test and kind")
            continue
        if not row[3]:
            fails.append(f"Failure list row {label}: no test named")
        kind = row[4].lower()
        if kind not in {"unit", "integration", "e2e"}:
            fails.append(f"Failure list row {label}: kind must be unit, integration or e2e, got '{row[4]}'")
        kinds.add(kind)
    if rows and not kinds & {"integration", "e2e"}:
        fails.append("Failure list: no integration or e2e test - at least one test must cross a real boundary")

    tasks = table_rows(secs.get("Files and tasks", ""))
    if not tasks:
        fails.append("Files and tasks: no task table")
    for row in tasks:
        if len(row) < 4 or not row[3]:
            fails.append(f"task {row[0] if row else '?'}: no 'Done when' check")

    summary = secs.get("Summary for the PR", "")
    if len(summary.split()) > 80:
        warns.append(f"Summary for the PR is {len(summary.split())} words - three sentences, about 80 words")

    words = len(FENCE.sub(" ", text).split())
    if words > BUDGET[tier]:
        warns.append(f"{words} words, over the {tier} budget of about {BUDGET[tier]} - is this one plan?")

    for line in fails:
        print(f"FAIL  {line}")
    for line in warns:
        print(f"WARN  {line}")
    bad = bool(fails) or (args.strict and bool(warns))
    if not bad:
        print(f"ok    {tier} plan, {len(ac_ids)} acceptance checks, {len(rows)} failure rows, {len(tasks)} tasks, {words} words")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
