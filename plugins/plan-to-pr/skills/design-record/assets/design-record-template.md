# Design record templates

Three files under `docs/design/` in the app's repo.

## DESIGN.md

Under one page. An agent reads it at the start of every frontend task.

```markdown
# Design

Last checked against the code: <date>, at <commit>

## What it looks like

Three or four sentences. The feel in plain words, and the one or two things
that make it this product and not a template: "dense tables, one accent
color used only for the primary action, no shadows, 4px radius everywhere".

## Where things live

- Theme, the source of truth: <path, such as app/globals.css @theme>
- Tokens, exported: docs/design/tokens.json
- Components: <path, such as components/ui>. Inventory: docs/design/components.md
- Icons: <the one icon set, and its import>

## Rules

- Colors, spacing, radii and type sizes come from tokens. No raw values.
- One primary action per screen. It uses <the primary button variant>.
- <the spacing rule, such as "gaps are 2, 4, 6 or 8 on the scale">
- <the type rule, such as "two weights, four sizes">
- <states every data view must have: empty, loading, error>

## Do not

- Add a color, a spacing value or a font size.
- Make a second version of a component that exists. Propose a variant.
- Use inline styles or arbitrary values.
- Disable a design lint rule.

## Asking for something new

Finish the screen with what exists. Then say what is missing in one line:
the token or variant, why, and where else it would be used. Wait for a yes.

## Baseline

Drift in the code when this record was made, from the drift scan:
<n raw colors, n arbitrary values, n inline styles>. This is the backlog.
New work adds none.
```

## components.md

One row per component. The first column is the component's name in backticks: the drift scan reads it to spot duplicates.

```markdown
# Components

| Component | Path | Variants | Sizes | States | Use it for |
|---|---|---|---|---|---|
| `Button` | components/ui/button.tsx | primary, secondary, ghost, danger | sm, md | hover, focus, disabled, loading | Any action. One primary per screen |
| `Card` | components/ui/card.tsx | default, interactive | - | hover (interactive) | A grouped block of content |
| `EmptyState` | components/empty-state.tsx | - | - | - | A list or table with nothing in it |

## Widgets

Larger pieces built from the components above.

| Widget | Path | Built from | Used on |
|---|---|---|---|
| `SearchFilters` | components/search/filters.tsx | Select, DatePicker, Button | /search |

## Duplicates to resolve

| Keep | Remove | Used in | Decision |
|---|---|---|---|
| `Button` | `PrimaryBtn` in components/old/primary-btn.tsx | 3 files | pending |
```

## tokens.json

The Design Tokens format: each token is an object with `$value`, and usually `$type`. Group by kind. Use semantic names for what a thing is for, not what it looks like.

```json
{
  "color": {
    "$type": "color",
    "background": { "$value": "#ffffff" },
    "foreground": { "$value": "#0f172a" },
    "primary": { "$value": "#2563eb" },
    "danger": { "$value": "#dc2626" },
    "border": { "$value": "#e2e8f0" }
  },
  "space": {
    "$type": "dimension",
    "1": { "$value": { "value": 4, "unit": "px" } },
    "2": { "$value": { "value": 8, "unit": "px" } },
    "4": { "$value": { "value": 16, "unit": "px" } }
  },
  "radius": {
    "$type": "dimension",
    "md": { "$value": { "value": 6, "unit": "px" } }
  }
}
```

If the theme already lives in code, do not hand-write this file. Say in `DESIGN.md` how it is exported, and export it. A token file edited by hand next to a theme file edited by hand is two sources of truth, and they will disagree.
