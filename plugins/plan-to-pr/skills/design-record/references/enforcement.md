# Enforcement

A record nobody checks is a suggestion. These are the checks, cheapest first. Tool names and flags were read in December 2026: check each tool's own docs before wiring it.

## 1. The drift scan

`scripts/design_drift.py` works on any stack and needs nothing installed. It flags raw colors, arbitrary values, inline styles and likely duplicate components on the lines a change added, and names the token to use. Use it from day one. It is a scan of text, so it misses what a real linter catches: values built at run time, classes assembled from strings, a component restyled from outside.

## 2. A lint whose errors name the fix

For Tailwind v4 projects, `@shadcn/lint` is built for coding agents. It works with ESLint or Oxlint and does not need shadcn/ui components. Its rules cover raw palette colors, arbitrary values, inline styles, restyling a component through its class name, unknown classes, and classes built from strings. Its error messages suggest the replacement from your own theme and components, which is what lets an agent correct itself in one round.

Roll it out as warnings with a zero-warnings limit, so existing drift does not block every commit while it is worked down:

```bash
npx eslint . --max-warnings 0
```

For other stacks: stylelint with a rule that requires design tokens for color and spacing, or an ESLint rule that bans hex literals in component files.

What a lint cannot do, from an independent write-up of this setup: it says nothing about whether the screen looks right, and an agent can make it pass by adding a token or disabling a rule. Those two moves are why steps 4 and 5 exist.

## 3. A hook that runs it after every edit

In the project's Claude Code settings, not in a plugin agent's file (plugin agents ignore their own hooks). The hook reads the edited file's path from its input and scans that file:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "f=$(jq -r '.tool_input.file_path'); python3 <path to>/design_drift.py \"$f\" --strict --repo \"$CLAUDE_PROJECT_DIR\" --tokens docs/design/tokens.json --theme-file app/globals.css 1>&2 || exit 2"
          }
        ]
      }
    ]
  }
}
```

A hook that exits with code 2 sends its error output back to the model as feedback, which is what turns a finding into a correction. Check the hooks guide for the current input fields and the current way to return a blocking result from `PostToolUse`, and keep the hook fast: it runs on every edit.

This scans the whole edited file, so a file with old drift fails on every edit until it is cleaned. That is usually what you want for component files. For a codebase with a large backlog, leave the hook off and rely on the diff-scoped run in CI.

Whether project hooks fire for edits made inside subagents was not verified. Test it once with an `implementer`. Either way the scan runs again in step 4.

## 4. A CI job

The same scan and the same lint, on every pull request, against the base branch:

```yaml
- run: python3 <path to>/design_drift.py --base origin/${{ github.base_ref }} --tokens docs/design/tokens.json --theme-file app/globals.css --inventory docs/design/components.md
- run: npx eslint . --max-warnings 0
```

This is the one an agent cannot skip.

## 5. A person on the guardrails

Require review, through CODEOWNERS or branch rules, on:

- the theme file and `docs/design/tokens.json`
- `docs/design/components.md`
- the lint config
- any line that adds a disable comment

A new token is sometimes right. It is never something an agent decides alone.

## 6. Looking

Screenshots of the changed screen and its neighbors, at each supported width, compared with before. A visual regression service does this on every PR. Playwright's screenshot comparison does it for free with more setup. `ui-ux-studio`'s visual-parity playbook does it with baselines, where a difference fails until someone explains it.

## Other inventories worth wiring

- **shadcn projects.** The shadcn skill reads `shadcn info --json` to learn which components are installed and where. Regenerate `components.md` from it.
- **Storybook.** Its MCP addon exposes a components manifest and can list stories for what changed. If Storybook is the inventory, `components.md` points to it and stays short.
- **Figma.** Code Connect maps Figma components to code components, so a design that arrives as a Figma link can be built from the components you have. Its effect on drift was not checked for this page.
- **Google's DESIGN.md format.** A stricter version of the one-page file, with a CLI that lints token references and contrast and exports to a Tailwind theme or the Design Tokens format. Still labeled alpha when this was written.
