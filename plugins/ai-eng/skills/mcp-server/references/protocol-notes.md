# Protocol notes

Checked against the specification on 2026-12-09. The current revision then was `2026-07-28`. Before relying on anything below, open the changelog of whatever revision is current today:

- Specification, current revision: https://modelcontextprotocol.io/specification/latest/server/tools
- Page index for agents: https://modelcontextprotocol.io/llms.txt
- 2026-07-28 changelog: https://modelcontextprotocol.io/specification/2026-07-28/changelog.md
- Tools: https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md
- stdio transport: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio.md
- Versioning and compatibility: https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning.md
- Deprecated features: https://modelcontextprotocol.io/specification/2026-07-28/deprecated.md

## Two eras

| | Legacy: `2025-11-25` and earlier | Modern: `2026-07-28` and later |
|---|---|---|
| Opening | `initialize` request, then `notifications/initialized` | None. Any request can be the first |
| Version and capabilities | Agreed once, in the handshake | Sent on every request, in `params._meta` |
| Session | Per connection, with a session id over HTTP | None in the protocol |
| Finding out what a server supports | The `initialize` result | `server/discover`, which every server must implement |
| Server asks the client for something | The server sends a request | The server returns a result that says input is required, and the client retries with it |

A server can serve both. A client that opens with `initialize` gets legacy behavior, and a request that carries the modern `_meta` is served statelessly.

## What a modern request looks like

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/list",
 "params": {"_meta": {
   "io.modelcontextprotocol/protocolVersion": "2026-07-28",
   "io.modelcontextprotocol/clientInfo": {"name": "ExampleClient", "version": "1.0.0"},
   "io.modelcontextprotocol/clientCapabilities": {}}}}
```

The version and the capabilities are required on every request. The client's identity is optional.

## What changed for a server author in 2026-07-28

| Change | What to do |
|---|---|
| No handshake, no sessions | Keep nothing per connection. State that must outlive a call is a handle you return and accept back as an argument |
| `server/discover` is required | The SDK provides it. Confirm with `mcp_probe.py discover` |
| Every result has `resultType` | `"complete"` normally. The SDK sets it |
| A version the server does not support | Error `-32022` with the list of supported versions |
| `tools/list` results carry `ttlMs` and `cacheScope` | Say how long the list can be cached and whether it is the same for every caller |
| `tools/list` should be in a stable order | Do not build it from an unordered set |
| The tool list must not vary per connection | It may vary by the caller's authorization. It may not vary by what was called earlier |
| Server-to-client requests are gone | To ask the user something mid-call, return an input-required result. Read the multi round-trip page first |
| `ping` and `logging/setLevel` are removed. Roots, sampling and protocol logging are deprecated | Do not build on them. Log to stderr |
| HTTP+SSE transport is deprecated | Remote servers use Streamable HTTP |
| Input and output schemas may use any JSON Schema 2020-12 keyword | `inputSchema` still needs `"type": "object"` at the root |

## stdio rules

- One JSON-RPC message per line. No newlines inside a message.
- The server writes nothing to stdout except protocol messages. Logging goes to stderr.
- The server exits when its stdin closes.
- A modern server writes no requests to stdout: only responses and notifications.

`mcp_probe.py check` tests each of these.

## Choosing an SDK

Use the official SDK for your language, listed at https://modelcontextprotocol.io/docs/2026-07-28/sdk.md. Then:

1. Check which protocol revisions the installed SDK version supports. It is in its README or changelog.
2. Read the SDK's own quickstart for that version. SDK major versions changed alongside the spec, and import paths and server classes from older tutorials may no longer exist.
3. If the server must also work with clients that have not upgraded, confirm the SDK serves both eras, and test both by passing `--era legacy` and then `--era modern` to `mcp_probe.py` before `check`.

Write the SDK version and the protocol revision in the README, with the date you checked.

## What the probe does

`mcp_probe.py` sends `server/discover` first with the modern `_meta`. A discovery result means a modern server. An unsupported-version error means a modern server on another revision, and the probe retries with one it offers. Any other error, or silence, means a legacy server, and the probe falls back to `initialize`. That is the detection order the stdio page of the spec describes for clients.

The probe is a test client written from the spec pages above. It is not the authority. If it and the current spec disagree, the spec is right and the probe needs updating.
