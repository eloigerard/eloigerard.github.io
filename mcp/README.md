# MCP server — Eloi Gerard canon

A **read-only, stateless** [Model Context Protocol](https://modelcontextprotocol.io) server
that exposes the deep, structured career + portfolio detail (`canon.json`) as MCP **tools**
and **resources**. It is not an agent — there is nothing to keep alive, no database, no
secrets. It just serves one JSON file.

## Single source

`canon.json` is **generated** by `../generate.py` from `../data.json`. Never hand-edit it.
Edit `data.json`, run `python3 generate.py`, and every MCP response updates automatically.

## Remote endpoint (deployed)

**https://eloi-mcp.citylayertours-site.workers.dev/** — Streamable HTTP, read-only,
no auth. Point any MCP client at it:

```json
{ "mcpServers": { "eloigerard": { "url": "https://eloi-mcp.citylayertours-site.workers.dev/" } } }
```

It runs as the `eloi-mcp` Cloudflare Worker (`worker.mjs` + `core.mjs`, optional env
`CANON_URL`, defaults to `https://eloigerard.github.io/mcp/canon.json`, cached 5 min).
The endpoint is declared once in `data.json → mcp.endpoint`; `generate.py` advertises
it on the site, in `llms.txt`, `profile.json`, `canon.json` and the A2A agent card.
Redeploy the Worker only when `worker.mjs`/`core.mjs` change — content updates flow
through `canon.json` automatically.

## Local stdio (alternative, zero hosting)
```
node mcp/server.mjs
```
No dependencies (Node 18+). Point any MCP client at it:
```json
{ "mcpServers": { "eloigerard": { "command": "node", "args": ["/ABS/PATH/mcp/server.mjs"] } } }
```

## Tools
`get_profile` · `list_projects` · `get_project(id)` · `get_experience` · `get_skills` ·
`get_recognition` · `get_contact` · `search(query)`

## Resources
`canon://profile` · `canon://portfolio` · `canon://experience` · `canon://skills` · `canon://recognition`

## Verify

Remote:
```
curl -s https://eloi-mcp.citylayertours-site.workers.dev/ \
  -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_projects"}}'
```

Locally:
```
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_projects"}}' \
  | node mcp/server.mjs
```

## Disclosure
Only the **public + qualified** layer is served. Private career data (offers, salary,
referral network) never leaves the `perso` canon and is not in `canon.json`.
