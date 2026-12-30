# MCP server — Eloi Gerard canon

A **read-only, stateless** [Model Context Protocol](https://modelcontextprotocol.io) server
that exposes the deep, structured career + portfolio detail (`canon.json`) as MCP **tools**
and **resources**. It is not an agent — there is nothing to keep alive, no database, no
secrets. It just serves one JSON file.

## Single source

`canon.json` is **generated** by `../generate.py` from `../data.json`. Never hand-edit it.
Edit `data.json`, run `python3 generate.py`, and every MCP response updates automatically.

## Two ways to run

### 1. Local stdio (zero hosting)
```
node mcp/server.mjs
```
No dependencies (Node 18+). Point any MCP client at it:
```json
{ "mcpServers": { "eloigerard": { "command": "node", "args": ["/ABS/PATH/mcp/server.mjs"] } } }
```

### 2. Remote (Cloudflare Worker — Streamable HTTP)
Create a Worker, paste `worker.mjs` **and** `core.mjs` (or bundle them), optional env
`CANON_URL` (defaults to `https://eloigerard.github.io/mcp/canon.json`). Then set the
endpoint in `data.json → mcp.endpoint` and regenerate, so the site, `llms.txt` and the
A2A agent card advertise the live URL.

## Tools
`get_profile` · `list_projects` · `get_project(id)` · `get_experience` · `get_skills` ·
`get_recognition` · `get_contact` · `search(query)`

## Resources
`canon://profile` · `canon://portfolio` · `canon://experience` · `canon://skills` · `canon://recognition`

## Verify locally
```
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_projects"}}' \
  | node mcp/server.mjs
```

## Disclosure
Only the **public + qualified** layer is served. Private career data (offers, salary,
referral network) never leaves the `perso` canon and is not in `canon.json`.
