---
name: mcp-server
description: Design, build and verify a Model Context Protocol (MCP) server for any app or data source, so a model can use it well and a client can trust it. Works from the jobs a user wants done to a small set of tools, designs names, arguments, results and errors for a model to read, keeps logic behind a storage interface with validation at the protocol boundary, and proves the server by driving it over stdio as a real client would, with a conformance check, a tool lint, a per-tool test matrix and a tool-selection eval. Reads the live specification first, because the protocol changed shape in 2026 and most tutorials predate it. Use this when the user wants to build, extend, review or debug an MCP server, expose an app or API or database to Claude or another agent as tools, asks why a model picks the wrong tool or fills arguments badly, or asks whether a server is spec-compliant or safe to ship. Not for building an MCP client or host, and not for calling an existing server.
---

# MCP server

An MCP server has two readers. A client reads the protocol, and it is strict. A model reads the tool names, descriptions and results, and it is not strict at all: it will call whatever looks plausible with whatever arguments look plausible. Most servers that "work" pass the first reader and fail the second.

So this skill checks both. The protocol side is checked by a script that speaks MCP directly. The model side is checked by a lint on the tool list and by an eval of whether a model picks the right tool.

## Before anything: read the live spec

The protocol's 2026-07-28 revision removed the `initialize` handshake and protocol-level sessions. Every request now carries its version and capabilities. Tutorials, example servers and SDK snippets written before that show an API that current clients may not speak. What you remember about MCP may be from before it too.

Read `references/protocol-notes.md`, then open the pages it links. Use the official SDK for your language at a version that supports the current revision. Do not hand-write the protocol.

## Steps

1. **List the jobs, not the endpoints.** Three to seven things a user would ask an assistant to do with this app, in their words: "find a free hour with Sam next week", not "GET /events". Tools come from jobs. A server that mirrors an API one tool per endpoint makes the model do the work of an integration engineer on every call.
2. **Decide where it runs.** Local, over stdio, when the data is on the user's machine or the app is local-first: nothing leaves the device and there is no port to secure. Remote, over Streamable HTTP, when many users share one deployment: that brings authorization, and a different section of the spec.
3. **Design the tools on paper.** One row per tool before any code. Check the table against `references/tool-design.md`.

   | Tool | Job it serves | Arguments | Returns | Changes | Safe to repeat? | Errors the model can fix |
   |---|---|---|---|---|---|---|

   With the askillissue plugin installed, the `architect` skill is the step for this.
4. **Put a boundary on each side of the logic.** Validate every argument where the call arrives. Keep the logic in plain functions that take typed values and know nothing about MCP. Reach storage through one interface, so the same tools run against a test store and the real one.
5. **Build one tool end to end, and drive it.** The cheapest read-only tool first.

   ```bash
   python3 scripts/mcp_probe.py --server "<start command>" discover
   python3 scripts/mcp_probe.py --server "<start command>" call <tool> --args '{"...": "..."}'
   ```

6. **Build the rest. After each tool, lint and check.**

   ```bash
   python3 scripts/mcp_probe.py --server "<start command>" list --out tools.json
   python3 scripts/tool_lint.py tools.json
   python3 scripts/mcp_probe.py --server "<start command>" check
   ```

   Every `FAIL` is fixed. Every `WARN` is fixed or answered in one line.
7. **Run the matrix on every tool.** `references/test-matrix.md`: inputs, state, repeats, two calls at once, a backing store that fails. Against a test store, add `check --call-tools`. Each writing tool gets a repeat test that looks at the stored state afterwards, not at the result text.
8. **Evaluate tool selection with a model.** Use the `golden-evals` skill. Each case is a user request, and the expected answer is the tool and the arguments that matter. Include requests that should call no tool, and pairs of tools that are easy to confuse. This is where descriptions get fixed: when the model picks wrong, rewrite the description, not the prompt.
9. **Connect a real client and hand it over.** Add the server to the client it is meant for and do each job from step 1 by talking to it. Write the README: what it does, how to connect it, what each tool changes, what data leaves the machine.

For a server that will be maintained, keep steps 5 to 7 as a project skill so the next agent can rerun them. With askillissue installed, `create-verification-skill` generates one: launch is the start command, drive is the probe, and the feature map is one file per tool.

## Non-negotiables

1. **stdout carries protocol messages and nothing else.** Logs, prints and progress bars go to stderr. One stray line breaks the client.
2. **No state is kept per connection.** Anything that must survive between calls is a handle the server returns and the model passes back.
3. **Every argument is validated on arrival,** by the server, whatever the schema says. Models send strings for numbers, invented ids and extra fields.
4. **A mistake the model can fix is a tool result with `isError`,** written so the model knows what to change. A broken request (unknown tool, malformed call) is a protocol error.
5. **A write that is called twice does one thing.** Retries happen. Make it idempotent with a natural key or a key the caller supplies, and prove it by reading the state.
6. **Destructive tools say so,** in the description and in the annotations, and take the narrowest target that does the job. No wildcard deletes.
7. **Tool results are untrusted data to the model that reads them.** Content from documents, web pages or other users is returned as data, clearly bounded, and never as instructions.
8. **The server gets no more access than its tools need.** Read-only credentials for read-only tools. A local-first app's server makes no network calls.
9. **It is proven through the protocol.** A passing unit test on the function is not proof the tool works. A call through `mcp_probe.py` is.
10. **Spec facts come from the spec, dated.** Not from this skill, a tutorial, or memory.

## Reference map

| File | Read it when |
|---|---|
| `references/protocol-notes.md` | First. What changed in 2026, the two eras, and which spec pages to read |
| `references/tool-design.md` | Designing or reviewing tool names, descriptions, arguments, results, errors, state and safety |
| `references/test-matrix.md` | Testing a tool, and writing the tool-selection eval |
| `scripts/mcp_probe.py` | Driving the server: discover, list, call, check |
| `scripts/tool_lint.py` | After every change to the tool list |

**Reply:** the jobs and the tools that serve them, where it runs and why, the protocol revision and SDK version used with the date checked, the `check` and `tool_lint` output, what the matrix found and what was fixed, the tool-selection eval per bucket with n, what each writing tool changes and how repeats were proven safe, and what was not tested.
