// Eloi Gerard MCP — Cloudflare Worker (Streamable HTTP transport).
// Stateless, read-only proxy over the published mcp/canon.json.
// Deploy: create a Worker, paste this + core.mjs, set CANON_URL (optional,
// defaults to the live site). No secrets, no database, nothing to babysit.
import { handleRpc, SERVER_INFO } from "./core.mjs";

const DEFAULT_CANON = "https://eloigerard.github.io/mcp/canon.json";
let cache = { at: 0, data: null };

async function getCanon(env) {
  const url = (env && env.CANON_URL) || DEFAULT_CANON;
  const now = Date.now();
  if (cache.data && now - cache.at < 5 * 60 * 1000) return cache.data;
  const res = await fetch(url, { headers: { "user-agent": "eloigerard-mcp" } });
  if (!res.ok) throw new Error("canon fetch failed: " + res.status);
  cache = { at: now, data: await res.json() };
  return cache.data;
}

const CORS = {
  "access-control-allow-origin": "*",
  "access-control-allow-headers": "content-type, mcp-session-id, mcp-protocol-version",
  "access-control-allow-methods": "GET,POST,OPTIONS",
  "access-control-expose-headers": "mcp-session-id",
};

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", ...CORS } });

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
    if (request.method === "GET")
      return new Response(`${SERVER_INFO.name} ${SERVER_INFO.version} — POST JSON-RPC to ${pathname} (read-only).`,
        { headers: { ...CORS, "content-type": "text/plain" } });
    if (request.method !== "POST") return json({ jsonrpc: "2.0", error: { code: -32600, message: "use POST" } }, 405);

    let body;
    try { body = await request.json(); }
    catch { return json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "parse error" } }, 400); }

    const resp = await handleRpc(body, () => getCanon(env));
    if (resp === null) return new Response(null, { status: 202, headers: CORS });
    return json(resp);
  },
};
