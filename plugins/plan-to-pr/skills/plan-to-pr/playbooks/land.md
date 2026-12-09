### Land

**You own asking. The user owns where it goes.**

Nothing is committed to, pushed to, or opened against a branch the user has not named, in this conversation, for this change. An answer from an earlier change does not carry over. Neither does a default.

1. Run `python3 scripts/branch_check.py <repo>`. It prints the current branch, the default branch, every local and remote branch, and which of them are special and why.
2. A branch is special when something other than code review depends on it. The script flags a branch that:
   - is the default branch, or has a name like `main`, `dev`, `develop`, `staging`, `preview`, `qa`, `prod`, `production`, `release/*`, `hotfix/*`
   - is named in a CI workflow, so a push starts a build or a deploy
   - is named in a deploy config (Vercel, Netlify, Fly, Render, Supabase branching)
   - has its own env file, such as `.env.staging`

   The script reads names and config. It cannot see branch protection rules, hosted environment variables or required reviews. Say that, and ask the user when a flagged branch is one of the options.
3. For each special branch that is a candidate, say in one line what a push to it does: "a push to `dev` deploys to the preview project and uses `.env.development`", or "named in `deploy.yml`; I could not tell what it deploys".
4. Ask the user where this change goes. Offer exactly these:
   - the default branch, directly
   - an existing branch, named, with what is special about it
   - a new branch, with a suggested name, and whether to open a PR from it
5. Wait for the answer. With nobody to ask, stop here: leave the work committed locally on a new branch, push nothing, and report.
6. Before the push: the working tree holds only this change, the commits are small and ordered, and the repo's own checks pass. Commit trailers and attribution follow the repo's own rule. Add none it does not ask for.
7. Push to the branch named. Never force-push a branch other people use. If the push is rejected, report it. Do not rebase or reset a shared branch to make it go through.
8. If a PR was asked for, open it with the body from the `pr-writer` skill, and attach the feature video when `ready-check` recorded one.

**Reply:** where it went, the commit range, the PR link if there is one, what a push to that branch set off if anything, and anything left local.
