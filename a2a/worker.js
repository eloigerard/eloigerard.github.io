// A2A endpoint for Eloi Gerard — discovery only, deliberately mute.
//
// It serves the canonical card generated from the single data file at
// https://eloigerard.github.io/agent-card.json (repo eloigerard.github.io);
// no copy of the card lives here.
//
// Messages sent here are NOT stored, forwarded or read. message/send gets
// an honest automated reply saying so and pointing to the real contact
// routes (email reveal on the site, LinkedIn) and to the MCP endpoint for
// structured public information. Unknown methods get proper JSON-RPC
// errors instead of a canned success.
const CANONICAL_CARD = "https://eloigerard.github.io/agent-card.json";
const PROFILE = "https://eloigerard.github.io/profile.json";

async function card() {
  const r = await fetch(CANONICAL_CARD, { cf: { cacheTtl: 300 } });
  if (!r.ok) throw new Error("canonical card unavailable");
  return r.json();
}

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj, null, 2), {
    status, headers: { "Content-Type": "application/json", ...CORS },
  });
}

const rpcError = (id, code, message) =>
  json({ jsonrpc: "2.0", id, error: { code, message } });

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS });
    }
    if (request.method === "GET" &&
        (url.pathname === "/.well-known/agent-card.json" || url.pathname === "/agent-card.json")) {
      return json(await card());
    }
    if (request.method === "GET" && (url.pathname === "/" || url.pathname === "/health")) {
      const c = await card();
      return json({ status: "ok", agent: c.name, card: "/.well-known/agent-card.json",
                    canonical: CANONICAL_CARD, profile: PROFILE,
                    messages: "not stored, forwarded or read — discovery only" });
    }
    if (request.method !== "POST") {
      return json({ error: "not found" }, 404);
    }

    let body;
    try { body = await request.json(); }
    catch { return rpcError(null, -32700, "parse error"); }
    const id = body.id ?? null;
    if (!body || typeof body.method !== "string") {
      return rpcError(id, -32600, "invalid request: method required");
    }

    switch (body.method) {
      case "message/send": {
        const c = await card();
        const mcp = (c["x-mcp"] && c["x-mcp"].endpoint) || "";
        const text =
          `Hello. This is an automated public A2A endpoint for ${c.provider.organization}, ` +
          `not Muse responding live. IMPORTANT: messages sent to this endpoint are not ` +
          `stored, forwarded or read — this endpoint is for discovery only, so please do ` +
          `not consider this an enquiry received. To reach Eloi, use the email reveal on ` +
          `${c.provider.url} or LinkedIn: ${c["x-contact"].linkedin}. Contact there is ` +
          `deferred: Muse prepares replies, Eloi approves them before sending, and Muse ` +
          `does not commit Eloi on price, money, contracts or dates without his explicit ` +
          `approval. For structured public information, connect to the MCP endpoint ` +
          `(${mcp}, read-only) or read ${PROFILE}.`;
        return json({ jsonrpc: "2.0", id, result: {
          kind: "message", role: "agent", messageId: crypto.randomUUID(),
          parts: [{ kind: "text", text }] } });
      }
      case "agent/getCard":
      case "agentCard":
        return json({ jsonrpc: "2.0", id, result: await card() });
      case "tasks/get":
      case "tasks/cancel":
        return rpcError(id, -32001, "task not found: this endpoint creates no tasks");
      case "message/stream":
      case "tasks/resubscribe":
        return rpcError(id, -32004, "unsupported operation: streaming is not supported");
      default:
        return rpcError(id, -32601, "method not found: " + body.method);
    }
  },
};
