#!/usr/bin/env python3
"""Check a PR description against the diff it describes.

    python3 pr_check.py --body pr.md --diff change.diff
    python3 pr_check.py --body pr.md --base main [--repo PATH]

Fails when the two sections are missing or out of order, when "What this
does" contains code, or when "What is here" names something in backticks
that does not appear anywhere in the diff. Names under "Tests and checks"
and "Planned, not implemented" are not checked against the diff.

Warns when the body is over a five-minute read, or a state diagram names no
state that appears in the diff.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

WORDS_PER_MINUTE = 200
FENCE = re.compile(r"```.*?```", re.S)
MERMAID = re.compile(r"```mermaid\s*\n(.*?)```", re.S)
INLINE = re.compile(r"`([^`\n]+)`")
EXEMPT = {"tests and checks", "planned, not implemented"}


def read_diff(args: argparse.Namespace) -> str:
    if args.diff:
        return Path(args.diff).read_text(encoding="utf-8", errors="replace")
    done = subprocess.run(
        ["git", "-C", args.repo, "diff", f"{args.base}...HEAD"],
        capture_output=True, text=True,
    )
    if done.returncode != 0:
        sys.exit(f"git diff failed: {done.stderr.strip()}")
    return done.stdout


def split(text: str, level: str) -> list[tuple[str, str]]:
    parts = re.split(rf"^{level} +(.+?)\s*$", text, flags=re.M)
    return [(t.strip(), b) for t, b in zip(parts[1::2], parts[2::2])]


def key_token(span: str) -> str:
    """The part of a code span that must exist in the diff: its longest name."""
    span = re.sub(r"<[^<>]*>", "", span)
    tokens = re.findall(r"[A-Za-z_$][\w$./-]*|/[\w./\-\[\]:]+", span)
    tokens = [t.strip("./-") for t in tokens]
    tokens = [t for t in tokens if len(t) >= 3]
    return max(tokens, key=len) if tokens else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--body", required=True)
    parser.add_argument("--diff")
    parser.add_argument("--base")
    parser.add_argument("--repo", default=".")
    args = parser.parse_args()
    if not args.diff and not args.base:
        parser.error("give --diff FILE or --base REF")

    body = Path(args.body).read_text(encoding="utf-8")
    diff = read_diff(args)
    fails: list[str] = []
    warns: list[str] = []

    tops = split(body, "##")
    titles = [t.lower() for t, _ in tops]
    does = next((b for t, b in tops if t.lower() == "what this does"), None)
    here = next((b for t, b in tops if t.lower() == "what is here"), None)
    if does is None:
        fails.append("missing section: ## What this does")
    if here is None:
        fails.append("missing section: ## What is here")
    if does is not None and here is not None and titles.index("what this does") > titles.index("what is here"):
        fails.append("'What this does' must come before 'What is here'")

    if does is not None:
        if "```" in does or INLINE.search(does):
            fails.append("'What this does' contains code or backticks - it is the plain-language half")
        count = len(does.split())
        if count < 25:
            warns.append(f"'What this does' is {count} words - say what changes for a user and why")
        if count > 160:
            warns.append(f"'What this does' is {count} words - three to six sentences")

    checked = 0
    if here is not None:
        if not diff.strip():
            fails.append("the diff is empty - nothing to check the description against")
        subsections = split(here, "###") or [("", here)]
        for title, text in subsections:
            if title.lower() in EXEMPT:
                continue
            for span in sorted(set(INLINE.findall(FENCE.sub(" ", text)))):
                token = key_token(span)
                if not token:
                    continue
                checked += 1
                if token not in diff:
                    where = f" (under {title})" if title else ""
                    fails.append(f"`{span}`{where} is not in the diff - '{token}' appears nowhere in it")
        if not any(t.lower() == "planned, not implemented" for t, _ in subsections):
            fails.append("missing '### Planned, not implemented' - write 'Nothing' if the diff does everything planned")

        for block in MERMAID.findall(here):
            states = set(re.findall(r"^\s*([A-Za-z_]\w*)\s*-->", block, re.M))
            states |= set(re.findall(r"-->\s*([A-Za-z_]\w*)", block))
            if states and not any(s.lower() in diff.lower() for s in states):
                warns.append("the state diagram names no state that appears in the diff: " + ", ".join(sorted(states)))

    words = len(FENCE.sub(" ", body).split())
    minutes = words / WORDS_PER_MINUTE
    if minutes > 5:
        warns.append(f"{words} words is about a {minutes:.0f}-minute read - over five. Is this two PRs?")

    for line in fails:
        print(f"FAIL  {line}")
    for line in warns:
        print(f"WARN  {line}")
    if not fails:
        print(f"ok    {words} words, about a {max(minutes, 0.5):.1f}-minute read, {checked} names found in the diff")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
