# Sources

What this plugin borrowed, and from where. Ideas and structure were borrowed. No text was copied. Read in December 2026: versions, flags and prices move, so check the page before relying on a detail.

## Process and models

| Borrowed | From |
|---|---|
| Fresh implementer per task, a brief per task, status codes, model by task difficulty | [obra/superpowers, subagent-driven-development](https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md) |
| The one-phase brief with an allowlist and stop conditions | `swe-plan`'s **handoff** playbook, in this repo |
| Playbook form, proof labels, review that keeps only proven findings | [pstack by Lauren Tan](https://github.com/backnotprop/pstack) (mirror), via `askillissue` |
| Subagent model resolution, agent frontmatter, plugin-agent limits | [Claude Code: sub-agents](https://code.claude.com/docs/en/sub-agents), [model configuration](https://code.claude.com/docs/en/model-config) |
| A fresh reviewer helps, a second run of the same task does not; tell reviewers to skip style | [Claude Code: best practices](https://code.claude.com/docs/en/best-practices) |
| Brief contents: objective, output format, tools, boundaries. Token cost of multi-agent runs | [Anthropic: how we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) |
| Model lineup and prices | [models overview](https://platform.claude.com/docs/en/models/overview), [pricing](https://platform.claude.com/docs/en/about-claude/pricing) |

## Plan page

| Borrowed | From |
|---|---|
| At most five questions, picked by impact and uncertainty | [spec-kit: clarify command](https://raw.githubusercontent.com/github/spec-kit/main/templates/commands/clarify.md) |
| Technical Context fields, Given/When/Then scenarios | [spec-kit: plan template](https://raw.githubusercontent.com/github/spec-kit/main/templates/plan-template.md), [spec template](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md) |
| Ask only when the answer changes the build. Placeholders are failures. A plan longer than its code is a failure. The top failure inputs, each tied to a test | [superpowers: brainstorming](https://raw.githubusercontent.com/obra/superpowers/main/skills/brainstorming/SKILL.md), [writing-plans](https://raw.githubusercontent.com/obra/superpowers/main/skills/writing-plans/SKILL.md) |
| Lite and full tiers, and what triggers the full one | [OpenSpec: concepts](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md) |
| Stop and ask about scope at 8 or more files | [gstack: plan-eng-review](https://raw.githubusercontent.com/garrytan/gstack/main/plan-eng-review/SKILL.md) |
| Why heavy specs fail on small work | [Martin Fowler's site: exploring spec-driven tools](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) |

## Design record

| Borrowed | From |
|---|---|
| The token file format | [Design Tokens Format Module 2025.10](https://www.designtokens.org/tr/2025.10/) |
| A short agent-facing design file with lint and export | [google-labs-code/design.md](https://github.com/google-labs-code/design.md) |
| A linter for agents whose errors name the fix | [shadcn-ui/lint](https://raw.githubusercontent.com/shadcn-ui/lint/main/README.md) |
| What a clean lint does not tell you, and how agents get around it | [alexop.dev: enforcing a Tailwind design system](https://alexop.dev/posts/enforce-tailwind-design-system-shadcn-lint/) |
| Component inventory from the installed set | [shadcn skills](https://ui.shadcn.com/docs/skills), [Storybook MCP](https://storybook.js.org/docs/ai/mcp/overview) |
| Running a check after every edit | [Claude Code: hooks guide](https://code.claude.com/docs/en/hooks-guide) |

## Persona test

| Borrowed | From |
|---|---|
| Personas that drive a real browser | [ncklrs/claude-chrome-user-testing](https://github.com/ncklrs/claude-chrome-user-testing) |
| Task-by-persona barrier matrix, severity levels | [Owl-Listener/designpowers](https://github.com/Owl-Listener/designpowers) |
| IF/THEN behavior rules per persona | [User Testing Agents](https://dekic648.github.io/user-testing-agents/) |
| Every trait cites evidence or is marked assumed | [Great Question: synthetic user](https://greatquestion.co/resources/claude-skills-library/synthetic-user) |
| Simulated users are too positive and too alike | [NN/g: synthetic users](https://www.nngroup.com/articles/synthetic-users/), [NN/g: synthetic users versus human respondents](https://www.nngroup.com/articles/synthetic-users-vs-human-respondents/) |
| Low first-choice agreement with humans on preference tests, and persona detail does not fix it | [arXiv 2605.18311](https://arxiv.org/html/2605.18311) |
| Finds many real issues and many false ones | [arXiv 2507.02306](https://arxiv.org/pdf/2507.02306) |
| Completes tasks more often than people, finds fewer failure points | [arXiv 2512.03568](https://arxiv.org/abs/2512.03568v1) |
| Grounding a simulated person in a real interview helps, and still falls short of the person | [arXiv 2411.10109](https://arxiv.org/abs/2411.10109) |

## Ready check

| Borrowed | From |
|---|---|
| Recording a video from an agent's browser | [Playwright MCP: video tools](https://playwright.dev/mcp/tools/video) |
| Attaching the video to a PR | [GitHub CLI: attaching files](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli) |
| Record only after the change works, keep it short, skip backend-only changes | [strml/cc-pr-videos](https://github.com/strml/cc-pr-videos) |
| Planner, generator and healer for browser tests. A healed test may be a skipped test | [Playwright Test Agents](https://playwright.dev/docs/test-agents) |
| Mutation testing for JS and TS, scoped by file and line | [StrykerJS](https://stryker-mutator.io/docs/stryker-js/configuration/), [incremental mode](https://stryker-mutator.io/docs/stryker-js/incremental/) |
| Mutation testing for Rust, scoped to a diff | [cargo-mutants: --in-diff](https://mutants.rs/in-diff.html) |
| Mutation testing for Python and C/C++ | [mutmut](https://github.com/boxed/mutmut), [Mull](https://mull.readthedocs.io/en/latest/IncrementalMutationTesting.html) |
| Most agent-written test patches assert little | [arXiv 2606.18168](https://arxiv.org/abs/2606.18168) |
| Survivors as the worklist | [dev.to: coverage lied, mutation testing told the truth](https://dev.to/newellpaul/coverage-lied-mutation-testing-told-the-truth-4f8g) |
| Telling an agent to "do TDD" costs tokens and buys little. Agents told to mutation-test mostly do not | [Martin Fowler's site: TDD inside the agent loop](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html), [Dan Luu: agentic testing](https://danluu.com/agentic-testing/) |
| Freeze test files mechanically | [Flavio Copes: TDD with coding agents](https://flaviocopes.com/tdd-with-coding-agents/) |
| Tell the agent which tests cover the files it touches | [arXiv 2603.17973, Test-Driven Agentic Development](https://arxiv.org/abs/2603.17973) |
| Passing visible tests is not correctness | [arXiv 2605.21384, SpecBench](https://arxiv.org/html/2605.21384v1) |

## PR writer

| Borrowed | From |
|---|---|
| A short opening a reader can stop after. Say each thing once | [gstack: writing PRs](https://raw.githubusercontent.com/garrytan/gstack/main/docs/writing-prs.md) |
| A first line that stands alone. What and why. Name the shortcomings. Recheck before merge | [Google eng-practices: CL descriptions](https://google.github.io/eng-practices/review/developer/cl-descriptions.html) |
| Mermaid diagrams in a PR body | [GitHub docs: creating diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) |
| Generated change descriptions claim things the input does not contain | [arXiv 2508.08661](https://arxiv.org/html/2508.08661v1) |

## Skill upkeep

| Borrowed | From |
|---|---|
| Behavior as tests, a held-out split, deliberately broken variants | [arXiv 2603.08806, Test-Driven AI Agent Definition](https://arxiv.org/abs/2603.08806) |
| Write evaluations before documentation. Test on every model tier | [Anthropic: skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) |

## Not established by any source

These parts are this plugin's own design. Nothing published was found that tests them. Measure them on your own work before trusting them.

- Whether personas that drive a browser find what real usability sessions find.
- Whether Haiku writes accurate PR descriptions. The diff check exists because nobody has measured it.
- The verdict words and what each requires.
- The page budgets in `plan-page`.
- The anti-gaming checks around mutation testing.
