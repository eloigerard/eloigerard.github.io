# A2A endpoint — Eloi Gerard (discovery only, mute)

**https://eloi-a2a.citylayertours-site.workers.dev/**

A deliberately mute A2A endpoint. It exists so agents can discover Eloi
through the standard route — `GET /.well-known/agent-card.json` — and get
the canonical card generated from `../data.json` (no copy lives in the
Worker; it fetches `https://eloigerard.github.io/agent-card.json`).

**Messages are not stored, forwarded or read.** `message/send` returns an
honest automated reply saying exactly that, and points to the real contact
routes (email reveal on the site, LinkedIn) and to the MCP endpoint
(`../mcp/`) for structured public information. There is no inbox, no task
lifecycle and no streaming: `tasks/get` returns a JSON-RPC task-not-found
error, unknown methods return method-not-found.

Decided by Eloi on 2026-12-30, after a live test showed the previous
version answered every POST with a canned success while implying messages
were reviewed in batches. They were not; now the endpoint says so.

Deploy: Cloudflare Worker `eloi-a2a`, single module `worker.js`, no
bindings, no secrets. Redeploy only when `worker.js` changes — card
content updates flow through `agent-card.json` automatically.
