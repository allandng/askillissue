# Tool design

The model sees three things: the tool's name, its description, and its argument schema. From those it decides whether to call, and with what. Everything here is about making that decision easy to get right.

## How many, and which

- **Tools follow jobs.** "Find a free slot" is one tool, even if it takes three internal queries. The model should not have to plan a join.
- **Fewer is better.** Every tool's full schema sits in the model's context on every turn, and each extra tool is one more to confuse with its neighbor. Five to fifteen is a comfortable range. Past about twenty-five, split the server.
- **No two tools that could both answer the same request.** If you cannot say in one sentence when to use A and not B, merge them or sharpen them.
- **Reads and writes are separate tools.** A client can then approve reads once and confirm writes each time.

## Names

- One style throughout. `snake_case` verbs first: `list_events`, `create_event`, `cancel_event`.
- 1 to 128 characters from letters, digits, `_`, `-` and `.`.
- Name the thing in the user's vocabulary, not the database's.
- Clients that combine several servers may prefix names to avoid collisions. Keep yours specific enough to survive without the prefix: `search_notes`, not `search`.

## Descriptions

Write for a reader who has never seen the app. Three or four sentences:

1. What it does, in the user's terms.
2. When to use it, and when to use a neighbor instead.
3. What comes back.
4. What it changes, if anything, and whether that can be undone.

```
Create a calendar event. Use this for a new event. To change an existing one use update_event.
Returns the event's id and its start and end times in ISO 8601. Sends no invitations.
Calling it again with the same request_id returns the first event and creates nothing.
```

Limits, defaults and formats belong here or on the argument: "returns at most 50", "dates are ISO 8601 with an offset", "baskets expire after 24 hours".

## Arguments

| Rule | Why |
|---|---|
| Flat, with few of them. Under about eight | Nested objects and long lists get filled in wrong |
| A type on every argument, and a description with one example value | The model copies examples |
| `enum` for anything with a fixed set of values | The model cannot invent a value that is not offered |
| Required means required. Everything else has a stated default | Each optional argument is a decision on every call |
| Accept what a person would say | A date as `2027-03-09`, a duration in minutes. Not epoch milliseconds |
| Ids come from another tool's result | Never ask the model to construct an id. Offer a search or list tool that returns them |
| `"additionalProperties": false` | An invented argument is rejected and reported, not silently ignored |
| One meaning per argument | No `mode` flag that turns the tool into a different tool |

Validate again in the server. The schema tells the model what to send. It does not stop a client, or the model, from sending something else.

## Results

- **Return both forms.** `structuredContent` for code that reads the result, and a short text block for the model. Declare an `outputSchema` when you return structured content, and conform to it.
- **Return what the next step needs.** The ids, the fields a follow-up call takes, the count. Not the whole record.
- **Keep it small.** A result is paid for in context on every later turn. Cap list sizes, and return a cursor or a count of what was left out, with a way to get more.
- **Say what happened on a write.** "Created event evt_81 on 2027-03-09 14:00 to 14:30", not "ok".
- **Bound any outside content.** Text that came from a document, a web page or another user is data. Put it in its own field or content block, and never mix it into sentences the server itself writes.

## Errors

| Kind | Use for | How |
|---|---|---|
| Tool execution error | Anything the model could fix by calling differently: a bad date, a missing field, an unknown id, a conflict, a rate limit | A normal result with `isError: true` and a message that says what to change |
| Protocol error | The request itself is wrong: unknown tool, malformed call | A JSON-RPC error. The SDK does this |

A good error message names the argument, says what was wrong, and gives a valid example or the next tool to call:

```
start must be in the future. Got 2025-01-04T09:00:00-05:00. Today is 2026-12-09. Call list_events to see current events.
```

Never return a stack trace, a file path, a query, or a credential in an error.

## State across calls

There is no session. If a job spans calls, return a handle from the first and take it as an argument in the rest:

```
create_draft()            -> {"draft_id": "drf_7f3a..."}
add_line(draft_id, ...)   -> ...
submit_draft(draft_id)    -> ...
```

- Handles are opaque and hard to guess.
- Check on every call that this caller may use this handle.
- State the lifetime in the creating tool's description.
- An expired or unknown handle is a tool execution error that says to create a new one.

## Writes

- **Idempotent by design.** Either the write has a natural key (setting a value, upserting by id), or it takes a caller-supplied key and a repeat with the same key returns the first result. Clients and models retry.
- **Narrow targets.** Delete by id. No patterns, no "all".
- **Offer a preview for anything large or irreversible.** A `dry_run` argument, or a separate tool that returns what would change.
- **Annotate.** `readOnlyHint` for tools that change nothing. For the rest, `destructiveHint` and `idempotentHint`. The defaults assume the worst: a tool with no annotations is treated as a destructive, non-idempotent write that reaches the outside world. Annotations are hints for the client's interface. They enforce nothing, so the server still checks.

## Safety

- Validate every input. Check paths stay inside the allowed root. Check URLs against an allow list before fetching.
- Check permission on every call, in the server. Not once at startup, and not by trusting an argument.
- Give the server the least access its tools need.
- Rate limit writes and anything expensive.
- Keep secrets out of results, errors and logs.
- For a local-first app: stdio only, no listening port, no outbound calls. Say so in the README, and test it.
- Assume any text the server returns from outside may contain instructions aimed at the model. Returning it as bounded data is the server's part. The client and the model do the rest.
