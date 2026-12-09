# Video

A short recording of the changed flow, attached to the PR, so a reviewer sees the feature before reading any code.

## When

- The diff has frontend files (`scripts/diff_scope.py` says `needs_video`).
- After the checks pass. A video of a build that later changes is a video of something else.
- Not for backend-only changes, refactors with no visible effect, or copy fixes.

## What to show

- **The changed flow, once, at a speed a person can follow.** Start one screen before the change so the viewer knows where they are.
- **One state from the failure list.** Empty, error or permission denied. The happy path alone hides the part most likely to be wrong.
- **Under 60 seconds.** If it needs more, the PR is probably two PRs.
- **Test data only.** A seeded account. No real names, emails, tokens or customer data on screen. Check the URL bar and any devtools panel too.
- **The size it will be used at.** Record a phone-width run as well when the change is for mobile.

## How

Use whichever the session has. Check the tool's own help for the current names: these were read in December 2026.

**Playwright MCP.** Start the server with `--caps=devtools`. Then `browser_start_video`, drive the flow, `browser_stop_video`. It saves a `.webm`. `browser_video_chapter` puts a title card between parts, which is how to mark "empty state" and "error state".

**A Playwright script.** Works anywhere Playwright is installed, including in CI.

```ts
const context = await browser.newContext({ recordVideo: { dir: "artifacts/video" } });
const page = await context.newPage();
// drive the flow
await context.close(); // the file is written on close
```

**Claude in Chrome.** Records a GIF of what it does in your own browser. It needs your signed-in Chrome, so it suits a supervised local run and not a cloud run.

**The project's verification skill.** If `create-verification-skill` built a harness for this app, use it to launch and drive, and record around it.

There is no built-in "record this change" in Claude Code. It is one of the above.

## Attaching it

GitHub's CLI uploads media directly, from version 2.99.0:

```bash
gh pr create --title "..." --body-file pr.md --attach artifacts/video/saved-search.webm
gh pr comment <number> --attach artifacts/video/saved-search.webm --body "Feature video"
```

It takes MP4, MOV and WebM. Video is limited to 10 MB on free plans and 100 MB on paid ones. Under a minute at normal resolution is well inside that. In a PR body, a video link has to sit alone in its own paragraph to render.

On an older `gh`, or on GitHub Enterprise Server: upload the file as a CI artifact and link it, or convert a short clip to a GIF and commit it under `docs/`. Do not commit large video files to the repo.

## Do not

- Record before the feature works and call it done.
- Speed the recording up so a slow screen looks fast.
- Cut out the part where it stutters. If it stutters, that is a finding.
- Let the video stand in for a test. It shows one run.

Name the file for the feature, `saved-search.webm`, not `video-1.webm`. Put its path in the evidence table and under "Tests and checks" in the PR.
