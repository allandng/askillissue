### Setup models

**You own a setup where each role runs on the model it was meant to, and you can show it.**

Two places decide the model. The agents in this plugin pin their own (`sonnet`, `opus`, `haiku`). The `askillissue` plugin reads role lines from a rules file and passes a model on every spawn, and its defaults put every role on Opus. Both need setting.

1. Read `references/models.md`.
2. Check what the session offers: the `model` and `effort` values the `Agent` tool lists. If `sonnet` or `haiku` is missing, stop and tell the user. Do not substitute silently.
3. Check for `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` in the environment and in settings. If it is set, every subagent runs on one model and nothing below takes effect. Tell the user.
4. If `askillissue` is installed, show the user these role lines and ask before writing them to `~/.claude/rules/askillissue-models.md`. If the file exists, show the difference first and keep any line the user changed by hand.

   ```
   # askillissue model configuration. One line per role. Delete a line to fall back to the skill default.
   # `inherit-parent` or `auto` as a value: the role runs on the parent chat model.
   # defaults: 3
   # budget: large (xhigh)
   feature, refactoring: sonnet high
   bug-fix: sonnet high
   perf-issue: sonnet high
   hillclimb: sonnet high
   judgment and prose: opus xhigh
   arena runners: fable high, opus high, inherit-parent
   arena cross-judge pool: opus high, inherit-parent
   swarm workers: sonnet high
   interrogate reviewers: fable high, opus high, inherit-parent
   ```

   The four code roles and `swarm workers` move to Sonnet. The other five lines are `askillissue`'s own defaults in Claude Code form, unchanged. Keep the `# defaults: 3` line: without it `/askillissue:setup-askillissue` treats the file as an old setup and replaces values. `allan-mode` runs verification on the `swarm workers` model, so verification moves to Sonnet too. If the user wants it on Opus, set that line back to `opus high`.
5. Prove it. Spawn the `implementer` agent with a one-line task ("reply with the word ready") and `model: "sonnet"`, and the `pr-writer` agent the same way with `model: "haiku"`. Read the model each one ran on from the result or the transcript. A role that ran on the wrong model is a failed setup, not a detail.
6. Tell the user which model the lead should be. Start a session on Opus. Use Fable for long-horizon work, a contested design, or when Opus at higher effort still falls short.

**Reply:** the role table as it now stands, what was written and where, the two proof spawns and the model each ran on, and anything that could not be set.
