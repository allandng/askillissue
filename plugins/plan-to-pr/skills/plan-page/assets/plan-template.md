# <Feature name> - Plan

Tier: lite | full
Status: draft | approved
Base: <branch or commit this was planned against>

## Part 1 - What we are building

Plain language. No code, file names or library names in this half.

### Goal

One or two sentences: what a user can do afterwards that they cannot do now, and why it matters.

### Who it is for

Who uses it, and the situation they are in when they do.

### What it does

- One line per feature, most important first.

### What it does not do

- One line per non-goal, each with its reason.

### How we will know it works

- **AC-1** Given <a starting situation>, when <the user does something>, then <what they see>.
- **AC-2** Given ..., when ..., then ...

### Needs that are not features

Speed, privacy, accessibility, devices and screen sizes, offline, cost. Only the ones that apply, each as something that could be checked: "loads in under two seconds on a phone", not "fast".

### Assumptions and open questions

- **A-1** <what was assumed, and what changes if it is wrong>
- **Q-1** <a question only the user can answer, and what it blocks>

## Part 2 - How we will build it

### Approach

The shape of the solution in a short paragraph. Then one simpler alternative that was rejected, and why.

*(lite and full)*

### Reuse and libraries

| Need | Use | Why not build it |
|---|---|---|
| <what is needed> | <existing function, component or library, with version> | <one reason> |

Libraries considered and rejected, one line each.

*(lite and full)*

### Contracts

Every endpoint, function and event that crosses a boundary.

```
<name>(<inputs with types>) -> <output with type>
errors: <each error and when it happens>
```

*(lite and full)*

### Data and state

What is stored, what changes shape, how existing data migrates. If something has a lifecycle, the states and the moves between them, as a table or a state diagram.

*(full)*

### Time and space budget

| Thing | Expected size | Cost at that size | Limit |
|---|---|---|---|
| <input, list, table, payload> | <n now, n in a year> | <time or memory, with the complexity> | <the target it must stay under> |

*(full)*

### System and network

Where each piece runs (browser, edge, server, job, database). What calls what. For each call: the timeout, what happens when it is slow, what happens when it fails, what is cached and for how long.

*(full)*

### What breaks first at scale

The first limit this hits at ten times the expected load, and what would be done then. One paragraph.

*(full)*

### Failure list and tests

The inputs and states most likely to break this. Three or more for lite, five or more for full. At least one integration test.

| # | Input or state | What should happen | Test | Kind | Covers |
|---|---|---|---|---|---|
| F-1 | <for example, an empty list> | <what the user sees> | <test name or file> | unit, integration or e2e | AC-1 |

*(lite and full)*

### Files and tasks

| # | Task | May touch | Done when |
|---|---|---|---|
| T-1 | <one task that ends in a checkable state> | <files or folders> | <a command and what passing looks like> |

Will not touch: <files and behavior that stay as they are>.

*(lite and full)*

### Summary for the PR

Three sentences at most, in plain language: what changed for the user, why, and what a reviewer should look at first.

*(lite and full)*
