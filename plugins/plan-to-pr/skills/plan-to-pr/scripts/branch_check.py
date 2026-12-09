#!/usr/bin/env python3
"""List a repo's branches and flag the ones a push would do more than update.

    python3 branch_check.py [REPO] [--json]

A branch is flagged as special when it is the default branch, has a name that
usually means an environment (main, dev, staging, production, release/*), is
named in a CI workflow or a deploy config, or has its own env file.

This reads names and files in the working tree. It cannot see branch
protection rules, hosted environment variables or required reviews. A branch
it does not flag can still be special.

Standard library only. Python 3.11+.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ENV_NAMES = re.compile(
    r"^(main|master|trunk|dev|develop|development|staging|stage|preview|qa|uat|"
    r"prod|production|live|canary|beta)$|^(release|hotfix|deploy|env)[/-]",
    re.I,
)
# Short names that also name an environment file: .env.dev -> dev, development.
ENV_ALIASES = {
    "dev": {"dev", "develop", "development"},
    "staging": {"staging", "stage"},
    "prod": {"prod", "production", "live", "main", "master"},
    "preview": {"preview"},
    "test": {"test", "qa", "uat"},
}
CONFIG_FILES = [
    "vercel.json", "netlify.toml", "fly.toml", "render.yaml", "railway.json",
    "railway.toml", "amplify.yml", "app.yaml", "firebase.json", ".firebaserc",
    "supabase/config.toml", "wrangler.toml", "eas.json", "Procfile",
    ".gitlab-ci.yml", "azure-pipelines.yml", "bitbucket-pipelines.yml",
    ".circleci/config.yml", "Jenkinsfile",
]


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def branches(repo: Path) -> tuple[list[str], list[str], bool]:
    """Local branches, remote branches, and whether the remote itself answered.

    A shallow or single-branch clone knows one remote branch, so ask the remote.
    """
    local = [b for b in git(repo, "branch", "--format=%(refname:short)").splitlines() if b]
    remote = []
    for ref in git(repo, "branch", "-r", "--format=%(refname:short)").splitlines():
        if ref and not ref.endswith("/HEAD") and "/" in ref:
            remote.append(ref.split("/", 1)[1])
    asked = False
    try:
        done = subprocess.run(
            ["git", "-C", str(repo), "ls-remote", "--heads", "origin"],
            capture_output=True, text=True, timeout=20,
        )
        if done.returncode == 0:
            asked = True
            for line in done.stdout.splitlines():
                if "refs/heads/" in line:
                    remote.append(line.split("refs/heads/", 1)[1].strip())
    except (subprocess.TimeoutExpired, OSError):
        pass
    return local, sorted(set(remote)), asked


def default_branch(repo: Path) -> str:
    head = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.split("/", 1)[1]
    return git(repo, "config", "--get", "init.defaultBranch")


def named_in(path: Path, branch: str) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return re.search(rf"(?<![\w/.-]){re.escape(branch)}(?![\w/.-])", text) is not None


def env_files(repo: Path, branch: str) -> list[str]:
    wanted = {branch.lower()}
    for names in ENV_ALIASES.values():
        if branch.lower() in names:
            wanted |= names
    found = []
    for path in sorted(repo.glob(".env.*")):
        parts = path.name.lower().split(".")[2:]
        if any(part in wanted for part in parts):
            found.append(path.name)
    return found


def reasons(repo: Path, branch: str, default: str) -> list[str]:
    why = []
    if branch == default:
        why.append("default branch")
    if ENV_NAMES.search(branch):
        why.append("name usually means an environment or a release line")
    workflows = sorted((repo / ".github/workflows").glob("*.y*ml")) if (repo / ".github/workflows").is_dir() else []
    hits = [w.name for w in workflows if named_in(w, branch)]
    if hits:
        why.append("named in CI workflow: " + ", ".join(hits))
    configs = [c for c in CONFIG_FILES if (repo / c).is_file() and named_in(repo / c, branch)]
    if configs:
        why.append("named in deploy config: " + ", ".join(configs))
    envs = env_files(repo, branch)
    if envs:
        why.append("has its own env file: " + ", ".join(envs))
    return why


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    if not git(repo, "rev-parse", "--git-dir"):
        print(f"not a git repository: {repo}", file=sys.stderr)
        return 2

    local, remote, asked = branches(repo)
    default = default_branch(repo)
    current = git(repo, "branch", "--show-current")
    report = []
    for branch in sorted(set(local) | set(remote)):
        report.append({
            "branch": branch,
            "local": branch in local,
            "remote": branch in remote,
            "current": branch == current,
            "special": reasons(repo, branch, default),
        })
    dirty = bool(git(repo, "status", "--porcelain"))
    out = {
        "current": current, "default": default, "uncommitted_changes": dirty,
        "remote_listed": asked, "branches": report,
    }

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    print(f"current   {current or '(detached)'}")
    print(f"default   {default or '(unknown: no origin/HEAD)'}")
    print(f"changes   {'uncommitted changes in the working tree' if dirty else 'clean'}")
    print()
    for row in report:
        where = "+".join(w for w, on in (("local", row["local"]), ("remote", row["remote"])) if on)
        mark = "SPECIAL" if row["special"] else "plain  "
        print(f"{mark}  {row['branch']}  ({where})")
        for why in row["special"]:
            print(f"         - {why}")
    print()
    if not asked:
        print("The remote did not answer, so remote branches may be missing from this list.")
    print("Not checked: branch protection, hosted environment variables, required reviews.")
    print("Ask the user where this change goes before any push.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
