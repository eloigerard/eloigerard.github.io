// Eloi Gerard — read-only MCP server core (Model Context Protocol).
// Dependency-free. Serves the published mcp/canon.json as MCP tools + resources.
// The same handlers power the Cloudflare Worker (worker.mjs, Streamable HTTP)
// and the local stdio server (server.mjs). No agent, no state, no upkeep:
// edit data.json -> regenerate canon.json -> the server follows automatically.

export const SERVER_INFO = { name: "eloigerard-canon", version: "1.0.0" };
export const PROTOCOL_VERSION = "2025-06-18";

export const TOOLS = [
  { name: "get_profile", description: "Identity, headline, summary, location, languages, keywords, links, highlights.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "list_projects", description: "All portfolio projects: id, index, title, subtitle, period, place, role, kind.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "get_project", description: "Full detail for one project by id (immersia | anna | bhutan | drift-king | under-the-skin): summary, problem, decision, built, status, surfaces, principles, links.",
    inputSchema: { type: "object", properties: { id: { type: "string" } }, required: ["id"], additionalProperties: false } },
  { name: "get_experience", description: "Complete career timeline: role, place, period, detail.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "get_skills", description: "Areas of expertise with description and tags.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "get_recognition", description: "Awards / festival selections, affiliations, education.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "get_contact", description: "How to reach Eloi (LinkedIn, A2A) plus the deferred-contact / representative policy and disclosure levels.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false } },
  { name: "search", description: "Keyword search across projects and experience.",
    inputSchema: { type: "object", properties: { query: { type: "string" } }, required: ["query"], additionalProperties: false } },
];

export const RESOURCES = [
  { uri: "canon://profile", name: "Profile", description: "Person identity + summary", mimeType: "application/json" },
  { uri: "canon://portfolio", name: "Portfolio", description: "All projects with full detail", mimeType: "application/json" },
  { uri: "canon://experience", name: "Experience", description: "Career timeline", mimeType: "application/json" },
  { uri: "canon://skills", name: "Skills", description: "Areas of expertise", mimeType: "application/json" },
  { uri: "canon://recognition", name: "Recognition", description: "Awards, affiliations, education", mimeType: "application/json" },
];

const text = (obj) => ({ content: [{ type: "text", text: JSON.stringify(obj, null, 2) }] });
const err = (msg) => ({ isError: true, content: [{ type: "text", text: msg }] });

function callTool(name, args, c) {
  args = args || {};
  const projects = (c.portfolio && c.portfolio.projects) || [];
  switch (name) {
    case "get_profile":
      return text({ name: c.name, jobTitle: c.jobTitle, headline: c.headline, description: c.description,
        url: c.url, location: c.address, languages: c.languages, keywords: c.keywords,
        sameAs: c.sameAs, highlights: c.highlights, links: c.links });
    case "list_projects":
      return text(projects.map((p) => ({ id: p.id, index: p.index, title: p.title, subtitle: p.subtitle,
        period: p.period, place: p.place, role: p.role, kind: p.kind })));
    case "get_project": {
      const p = projects.find((x) => x.id === args.id);
      return p ? text(p) : err("no project with id: " + args.id);
    }
    case "get_experience": return text(c.experience || []);
    case "get_skills": return text(c.skills || []);
    case "get_recognition": return text({ recognition: c.recognition || [], affiliations: c.affiliations || [], education: c.education || [] });
    case "get_contact": return text({ contact: c.contact, representative: c.representative, disclosure: c.disclosure });
    case "search": {
      const q = String(args.query || "").toLowerCase();
      if (!q) return err("query required");
      const hit = (o) => JSON.stringify(o).toLowerCase().includes(q);
      return text({ query: args.query,
        projects: projects.filter(hit).map((p) => ({ id: p.id, title: p.title, subtitle: p.subtitle })),
        experience: (c.experience || []).filter(hit).map((e) => ({ role: e.role, period: e.period, place: e.place })) });
    }
    default: return err("unknown tool: " + name);
  }
}

function readResource(uri, c) {
  const key = String(uri || "").replace("canon://", "");
  const map = {
    profile: c,
    portfolio: c.portfolio,
    experience: c.experience,
    skills: c.skills,
    recognition: { recognition: c.recognition, affiliations: c.affiliations, education: c.education },
  };
  if (!(key in map)) return null;
  return { contents: [{ uri, mimeType: "application/json", text: JSON.stringify(map[key], null, 2) }] };
}

// Handle one JSON-RPC request. Returns a response object, or null for notifications.
export async function handleRpc(req, getCanon) {
  if (!req || typeof req.method !== "string")
    return { jsonrpc: "2.0", id: (req && req.id) ?? null, error: { code: -32600, message: "invalid request" } };
  const { id = null, method } = req;
  if (method.startsWith("notifications/")) return null;
  try {
    switch (method) {
      case "initialize":
        return { jsonrpc: "2.0", id, result: {
          protocolVersion: (req.params && req.params.protocolVersion) || PROTOCOL_VERSION,
          capabilities: { tools: { listChanged: false }, resources: { listChanged: false } },
          serverInfo: SERVER_INFO } };
      case "ping": return { jsonrpc: "2.0", id, result: {} };
      case "tools/list": return { jsonrpc: "2.0", id, result: { tools: TOOLS } };
      case "resources/list": return { jsonrpc: "2.0", id, result: { resources: RESOURCES } };
      case "tools/call": {
        const canon = await getCanon();
        return { jsonrpc: "2.0", id, result: callTool(req.params && req.params.name, req.params && req.params.arguments, canon) };
      }
      case "resources/read": {
        const canon = await getCanon();
        const r = readResource(req.params && req.params.uri, canon);
        return r ? { jsonrpc: "2.0", id, result: r }
                 : { jsonrpc: "2.0", id, error: { code: -32002, message: "resource not found" } };
      }
      default: return { jsonrpc: "2.0", id, error: { code: -32601, message: "method not found: " + method } };
    }
  } catch (e) {
    return { jsonrpc: "2.0", id, error: { code: -32603, message: String((e && e.message) || e) } };
  }
}
