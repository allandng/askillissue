# Models

Which model does which job, how Claude Code decides, and what to check when a spawn runs on the wrong one.

## Roles

| Role | Agent | Model | Effort | Why this tier |
|---|---|---|---|---|
| Lead: plan, brief, decide | the session | Opus, or Fable | session setting | The plan and the review are where quality comes from |
| Research | `researcher` | `sonnet` | `medium` | Reading and summarizing. Runs in parallel, so rate matters |
| Build | `implementer` | `sonnet` | `high` | Works from a brief with contracts and checks already decided |
| Edge cases | `edge-tester` | `sonnet` | `high` | Many short runs against a state matrix |
| Persona run | `persona` | `sonnet` | `medium` | One per persona, each in its own context |
| Review | `reviewer` | `opus` | `high` | Judgment against the plan. Pass `fable` for contested or cross-subsystem work |
| PR draft | `pr-writer` | `haiku` | `medium` | Rewriting a plan and a diff into two sections. The lead checks it |

**Opus or Fable for the lead.** Start on Opus. Move to Fable for long-horizon work, a contested design, or when Opus at higher effort still falls short. Difficulty alone is not the reason: a hard task with a clear plan runs fine on Opus.

**Set effort explicitly.** The official pages have disagreed on the default effort per model. Every agent file in this plugin sets it, and every spawn should pass it.

## How Claude Code picks a subagent's model

In order, first match wins:

1. the `model` passed on the `Agent` call
2. the `model` in the agent's own file
3. `CLAUDE_CODE_SUBAGENT_MODEL` in the environment
4. the model of the session that spawned it

`model` takes `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit`. Aliases resolve to the newest version on the Anthropic API. On Bedrock and some other providers they can resolve to older versions: check before trusting "sonnet" to mean the one you expect.

## Traps

- **`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`** overrides both the call and the agent file. Every subagent, the Haiku writer included, runs on one model.
- **Plugin agents ignore `hooks`, `mcpServers` and `permissionMode`** in their frontmatter. A guardrail that depends on a hook goes in the project's settings, not in an agent file here.
- **A skill's `model` becomes the call's model** when the skill runs with `context: fork`. It then beats the agent file. Leave it unset on any skill that spawns these agents.
- **Agent teams change what a named subagent is.** With the experimental teams flag on, a subagent you name launches as a teammate, and its `skills` field is not applied. This plugin assumes plain subagents.
- **`askillissue` passes a model on every spawn**, read from its role lines, and its defaults are Opus for every code role. Until **setup-models** rewrites those lines, anything `allan-mode` delegates runs on Opus whatever this file says.
- **Subagents do not make an answer better.** They make it cheaper, parallel, or independent. Spawn one for those reasons only.

## What it costs

List prices per million tokens, input then output, from Anthropic's pricing page in December 2026. Prices change. Check the page before quoting these.

| Model | Price | Against Sonnet |
|---|---|---|
| Fable 5.2 | $8 / $40 | 4x |
| Opus 5.5 | $4 / $20 | 2x |
| Sonnet 5.5 | $2 / $10 | 1x |
| Haiku 5.5 | $0.10 / $0.50 under 100K-token prompts | a twentieth |

The rate is the small part. A multi-agent run uses several times the tokens of one session doing the same work, because every subagent rebuilds context from its brief. The saving comes from short briefs and short reports back. A 300-word report from an implementer costs the lead almost nothing. A pasted test log costs it on every later turn.

Keep the PR writer's prompt under 100K tokens so it stays on Haiku's lower rate: give it the diff stat and the changed hunks, not whole files.

## Not yet verified

Test each once in your setup. Each takes a few minutes.

| Question | How to find out |
|---|---|
| Do `sonnet` and `haiku` role values work through the `askillissue` adapter? | **setup-models** step 5 |
| Do project hooks fire for tool calls made inside subagents? | Add a `PreToolUse` hook that blocks one path, have an `implementer` try to edit it |
| Does a spawn report the model it ran on? | Read the subagent's transcript after a proof spawn |

Sources for this page are in `references/sources.md`.
