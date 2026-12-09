# PR template

The title is plain words that say what changes for the user: "Buyers can save a search and rerun it". If the repo uses `type(scope): subject` titles, keep that form and make the subject plain.

Drop a `###` heading that has nothing under it, except "Planned, not implemented": when it is empty, write "Nothing. The diff does everything the plan lists."

````markdown
## What this does

Three to six sentences in plain language. What a user can do now, or what
stopped going wrong. Why it was worth doing. What the reviewer should look at
first. No file names, no function names, no backticks.

## What is here

### Features

- One line per feature, in the order a user meets it.

### Functions and components

| Name | Where | What it does |
|---|---|---|
| `name` | `path/to/file` | One line |

### API calls

| Call | When it fires | Sends | If it fails |
|---|---|---|---|
| `METHOD /path` or `functionName` | The user action or event | The fields | What the user sees |

### State

Only when something has a lifecycle.

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> submitted: user submits
    submitted --> approved: reviewer approves
    submitted --> draft: reviewer sends back
    approved --> [*]
```

### Data

Tables, columns and migrations that changed, and what happens to existing rows.

### Tests and checks

- What ran, and the result it printed.
- The readiness verdict: SHIP, SHIP-WITH-FOLLOWUPS or NO-SHIP.
- The video, if the change is one a user can see.

### Planned, not implemented

- Anything the plan lists that this diff does not contain, and where it went.
````

## A filled-in opening, for tone

> Buyers can now save a search and run it again with one tap, so they stop retyping the same filters every week. Saved searches are stored against the account, so they follow the buyer to another device. Nothing changes for people who do not use it. Start with the access policy: it is the part where a mistake would show one buyer another's searches.

Not this:

> This PR implements the saved search feature by adding a new table, a set of server actions and a client component, leveraging the existing schema for validation.

The second says what the code is. The first says what it is for.
