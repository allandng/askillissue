---
name: design-record
description: Keeps a frontend from drifting. Creates and maintains a committed record of the design as it is - the theme and tokens, every button, widget and component with its variants and states - and checks each change against it, so an agent reuses what exists instead of inventing a new shade, a new spacing value or a second button. Includes a drift scanner that flags raw colors, arbitrary values, inline styles and duplicate components and names the token to use. Use this before any frontend work in a repo, when the user says the design is drifting or inconsistent, "use our existing components", "stick to the theme", "record the design system", "what buttons do we have", when a UI change is being reviewed, or when setting up lint and hooks to enforce a design system.
---

# Design record

An agent building a screen does not remember the last screen. Without a record it invents: a blue close to the brand blue, a 13px gap, a second card component. Each is small. Together they are drift.

The fix has two parts. A record the agent reads before it builds, and a check that fails when it builds something the record does not have. The check matters more. A document asks. A linter that names the fix corrects.

## The record

Three files in the app's repo, under `docs/design/`. `assets/design-record-template.md` has the layout of each.

| File | Holds | Source of truth |
|---|---|---|
| `tokens.json` | Colors, type, spacing, radii, shadows, motion, in the Design Tokens format | Only if the theme does not already live in code. If it lives in a Tailwind `@theme` block or a theme file, that file is the truth and this one is exported from it |
| `components.md` | Every component: path, variants, sizes, states, when to use it | Generated from the code, then annotated by hand |
| `DESIGN.md` | One page for agents: what the product looks like in words, the rules, how to ask for something new | Written by hand |

One source of truth per fact. Never keep the same value in two files by hand: export it.

## Route

| Job | Trigger |
|---|---|
| **Create** | The repo has no `docs/design/`, or the record is stale |
| **Use** | Any task that adds or changes a screen or a component |
| **Check** | A diff with frontend files, before review |
| **Enforce** | The team wants drift blocked, not just reported |

### Create

1. Find where the theme lives now: a Tailwind `@theme` block, a Tailwind config, CSS variables, a theme object. That file is the source of truth. Do not move it.
2. Extract what exists. With `design-suite` installed, run `design-dna` on the codebase: it writes the tokens, counts unused tokens and raw values, and lists components with their accidental variants. Without it, read the theme file and scan the component folders.
3. Write `tokens.json` in the Design Tokens format, or record that tokens are exported from the theme file and how.
4. Write `components.md`. One row per component. For a shadcn project, `shadcn info --json` lists what is installed. With Storybook, its component manifest does. Mark accidental duplicates: two things that do one job.
5. Write `DESIGN.md`. Under one page.
6. Take a baseline: `python3 scripts/design_drift.py <source folders> --tokens docs/design/tokens.json --theme-file <theme file>`. Record the counts in `DESIGN.md`. Existing drift is a backlog to work down. New drift is what the check stops.
7. Show the user the duplicates and the baseline. They decide which button is the real one.

### Use

1. Read `DESIGN.md` and `components.md` before designing or writing anything.
2. Build from what is listed. A component that almost fits gets a variant proposed, not a copy made.
3. Use tokens only. No hex values, no pixel values outside the scale, no inline styles.
4. If the screen needs something the record lacks, finish with what exists, then propose the addition to the user in one line: the token or variant, why, and where else it would apply. Add it only on a yes.
5. A change that adds a token, a variant or a component updates the record in the same PR.

For a brief to an `implementer`, put the path of the record on the DESIGN RECORD line. The implementer does not need the whole design system, only the instruction to read those files and use nothing else.

### Check

1. `python3 scripts/design_drift.py --base <base> --tokens docs/design/tokens.json --theme-file <theme file> --inventory docs/design/components.md`. Add `--semantic-only` if the project uses semantic color names and never raw palette classes.
2. Fix each finding with the token or component it names. A finding that is right to keep, such as a one-off chart color, is listed with its reason. It is not silenced.
3. Run the project's design lint if it has one.
4. Look at the result. A clean scan says nothing about layout, alignment or contrast. Take screenshots at the sizes the product supports and compare with the neighbors of the changed screen. With `design-suite`, `ui-ux-studio`'s visual-parity playbook does this against baselines.
5. Check what the diff did to the guardrails themselves: a new token, a new variant, a lint rule disabled, an allow-list entry added. Each needs the user's yes.

### Enforce

`references/enforcement.md` has the lint, the hook and the CI job. In order of how much they catch for the effort: a lint whose errors name the fix, a hook that runs it after every edit, a CI job that fails the PR, and required review on the token file.

## Non-negotiables

1. **Read the record before building.** Every time. It is two short files.
2. **Reuse before create.** A new component needs a reason the existing ones cannot meet.
3. **New tokens and variants are proposed, never slipped in.** Adding a token to make a lint pass is drift with paperwork.
4. **The record changes in the same PR as the design.** A record that lags is worse than none: it is confidently wrong.
5. **A clean scan is not a good screen.** Look at it.
6. **Disabling a rule needs a person.** An agent that silences a finding has not fixed it.

## Reference map

| File | Read it when |
|---|---|
| `assets/design-record-template.md` | Creating or updating the three files |
| `scripts/design_drift.py` | Taking a baseline, or checking a diff |
| `references/enforcement.md` | Setting up lint, hooks and CI |

**Reply:** for create - the three files, the duplicates found, the baseline counts, and what needs the user's decision. For check - findings fixed, findings kept with reasons, anything that changed a guardrail, and the screenshots looked at.
