#!/usr/bin/env python3
"""Scope a diff for the readiness gate.

    python3 diff_scope.py --base main [--repo PATH] [--json]

Says whether the change is frontend, backend or both, whether it needs a
video, which changed files are logic worth mutation testing (with their
changed line ranges and a command per language), and whether the diff
weakened a check: an added skip, a disabled rule, removed assertions, a
changed test or mutation config.

It classifies by path and extension. Read its list before trusting it.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

FRONTEND_EXT = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".css", ".scss", ".sass", ".less", ".astro", ".mdx"}
LOGIC_EXT = {".ts", ".js", ".mjs", ".cjs", ".rs", ".py", ".c", ".cc", ".cpp", ".cxx", ".h", ".hpp", ".go"}
DOC_EXT = {".md", ".txt", ".rst"}
TEST = re.compile(
    r"(^|/)(tests?|__tests__|e2e|spec|cypress|playwright)/|\.(test|spec|int|e2e)\.[a-z]+$|"
    r"(^|/)test_[^/]+\.py$|_test\.(py|go|rs|c|cc|cpp)$",
    re.I,
)
GENERATED = re.compile(r"(^|/)(node_modules|dist|build|\.next|target|coverage|vendor|generated|__generated__)/|\.d\.ts$|\.min\.|\.lock$|-lock\.")
BACKEND_PATH = re.compile(r"(^|/)(api|server|backend|functions|workers?|jobs|routes|handlers|actions|services|db|migrations|supabase)/", re.I)
FRONTEND_PATH = re.compile(r"(^|/)(components|pages|views|screens|ui|styles|layouts|app)/", re.I)
CONFIG = re.compile(
    r"(^|/)(package\.json|tsconfig[^/]*\.json|[^/]*\.config\.[a-z]+|\.eslintrc[^/]*|\.prettierrc[^/]*|"
    r"Cargo\.toml|pyproject\.toml|setup\.cfg|Makefile|Dockerfile|[^/]*\.ya?ml|\.env[^/]*)$"
)
CHECK_CONFIG = re.compile(
    r"(^|/)(stryker[^/]*\.(json|js|mjs|cjs|ts)|\.cargo/mutants\.toml|mull\.yml|mutmut[^/]*|"
    r"(vitest|jest|playwright)[^/]*\.config\.[a-z]+|\.eslintrc[^/]*|eslint\.config\.[a-z]+|"
    r"\.github/workflows/[^/]+)$"
)
WEAKENED = [
    (re.compile(r"\b(it|test|describe)\.(skip|only|todo)\s*\(|\bx(it|describe|test)\s*\("), "test skipped or focused"),
    (re.compile(r"#\[ignore\]|@pytest\.mark\.(skip|xfail)|@unittest\.skip|\bt\.Skip\("), "test skipped"),
    (re.compile(r"eslint-disable|@ts-ignore|@ts-expect-error|@ts-nocheck|# type: ignore|# noqa|#\[allow\("), "lint or type check disabled"),
    (re.compile(r"Stryker disable|mutants::skip|pragma: no mutate|istanbul ignore|c8 ignore"), "mutation or coverage check disabled"),
]
ASSERT = re.compile(r"\bexpect\s*\(|\bassert\w*[\s(!]|\.should\b|\bt\.(Error|Fatal)")


def git(repo: str, *args: str) -> str:
    done = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout


def classify(path: str) -> str:
    ext = PurePosixPath(path).suffix.lower()
    if GENERATED.search(path):
        return "generated"
    if TEST.search(path):
        return "test"
    if ext in DOC_EXT or path.startswith("docs/"):
        return "docs"
    if ext == ".sql" or "/migrations/" in f"/{path}":
        return "data"
    if CONFIG.search(path):
        return "config"
    if ext in FRONTEND_EXT:
        return "frontend"
    if ext in LOGIC_EXT:
        if BACKEND_PATH.search(path):
            return "backend"
        if FRONTEND_PATH.search(path):
            return "frontend-logic"
        return "logic"
    return "other"


def merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for start, end in sorted(ranges):
        if out and start <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((start, end))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--base", required=True, help="branch or commit the change is measured against")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    spec = f"{args.base}...HEAD"
    status: dict[str, str] = {}
    for line in git(args.repo, "diff", "--name-status", "-M", spec).splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            status[parts[-1]] = parts[0][0]

    ranges: dict[str, list[tuple[int, int]]] = {}
    weakened: list[str] = []
    asserts_added = asserts_removed = 0
    current = ""
    line_no = 0
    for line in git(args.repo, "diff", "-U0", "-M", spec).splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else ""
            continue
        if line.startswith("--- "):
            continue
        hunk = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if hunk:
            start, count = int(hunk.group(1)), int(hunk.group(2) or "1")
            line_no = start
            if count and current:
                ranges.setdefault(current, []).append((start, start + count - 1))
            continue
        if not current:
            continue
        is_test = classify(current) == "test"
        if line.startswith("+"):
            for pattern, what in WEAKENED:
                if pattern.search(line):
                    weakened.append(f"{current}:{line_no}: {what}: {line[1:].strip()[:80]}")
            if is_test:
                asserts_added += len(ASSERT.findall(line))
            line_no += 1
        elif line.startswith("-") and is_test:
            asserts_removed += len(ASSERT.findall(line))

    kinds = {path: classify(path) for path in status}
    live = {p: k for p, k in kinds.items() if status[p] != "D"}
    has_front = any(k in {"frontend", "frontend-logic"} for k in live.values())
    has_back = any(k in {"backend", "logic", "data"} for k in live.values())
    real = {k for k in kinds.values() if k not in {"generated", "other"}}
    if not real:
        shape = "nothing classified"
    elif real <= {"docs"}:
        shape = "docs only"
    elif real <= {"test"}:
        shape = "tests only"
    elif real <= {"config", "docs"}:
        shape = "config only"
    elif has_front and has_back:
        shape = "frontend and backend"
    elif has_front:
        shape = "frontend"
    else:
        shape = "backend"

    targets = {p: merge(ranges.get(p, [])) for p, k in live.items() if k in {"logic", "backend", "frontend-logic"}}
    flags = list(weakened)
    for path in sorted(status):
        if CHECK_CONFIG.search(path):
            flags.append(f"{path}: test, lint, mutation or CI config changed in this diff")
        if kinds[path] == "test" and status[path] == "D":
            flags.append(f"{path}: test file deleted")
    if asserts_removed > asserts_added:
        flags.append(f"test files lost assertions: {asserts_removed} removed, {asserts_added} added")
    if shape == "tests only":
        flags.append("the diff changes only tests: a diff-scoped mutation run finds nothing. Mutate the code these tests cover")

    commands: list[str] = []
    js = {p: r for p, r in targets.items() if PurePosixPath(p).suffix in {".ts", ".js", ".mjs", ".cjs"}}
    if js:
        entries = [f"{p}:{a}-{b}" for p, rs in sorted(js.items()) for a, b in rs] or sorted(js)
        commands.append('npx stryker run --incremental --mutate "' + ",".join(entries) + '"')
    if any(p.endswith(".rs") for p in targets):
        commands.append(f"git diff {spec} > /tmp/change.diff && cargo mutants --in-diff /tmp/change.diff")
    py = sorted(p for p in targets if p.endswith(".py"))
    if py:
        commands.append("mutmut run  # no diff flag: scope it to " + ", ".join(py))
    if any(PurePosixPath(p).suffix in {".c", ".cc", ".cpp", ".cxx", ".h", ".hpp"} for p in targets):
        commands.append(f"mull: set gitDiffRef: {args.base} in mull.yml, then run mull-runner")

    out = {
        "base": args.base,
        "shape": shape,
        "needs_video": has_front,
        "files": {p: {"status": status[p], "kind": kinds[p]} for p in sorted(status)},
        "mutation_targets": {p: [list(r) for r in rs] for p, rs in sorted(targets.items())},
        "mutation_commands": commands,
        "weakened_checks": flags,
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    print(f"base         {args.base}")
    print(f"shape        {shape}")
    print(f"needs video  {'yes' if has_front else 'no'}")
    print()
    for path in sorted(status):
        print(f"  {status[path]}  {kinds[path]:<15} {path}")
    print()
    if targets:
        print("mutation targets (changed lines):")
        for path, rs in sorted(targets.items()):
            spans = ", ".join(f"{a}-{b}" for a, b in rs) or "whole file"
            print(f"  {path}: {spans}")
        for command in commands:
            print(f"  run: {command}")
    else:
        print("mutation targets: none - no changed logic files")
    print()
    if flags:
        print("weakened checks - each is a finding until explained:")
        for flag in flags:
            print(f"  ! {flag}")
    else:
        print("weakened checks: none found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
