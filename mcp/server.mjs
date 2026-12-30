// Eloi Gerard MCP — local stdio server (Node 18+, no dependencies).
// Reads the sibling canon.json (the file generated from data.json) and speaks
// MCP over stdin/stdout (newline-delimited JSON-RPC).
// Run:  node mcp/server.mjs
// Wire into any MCP client (Claude Desktop, etc.) with:
//   { "mcpServers": { "eloigerard": { "command": "node", "args": ["/abs/path/mcp/server.mjs"] } } }
import { handleRpc } from "./core.mjs";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
let canon = null;
async function getCanon() {
  if (!canon) canon = JSON.parse(await readFile(join(here, "canon.json"), "utf8"));
  return canon;
}

const write = (obj) => process.stdout.write(JSON.stringify(obj) + "\n");

let buf = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", async (chunk) => {
  buf += chunk;
  let nl;
  while ((nl = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, nl).trim();
    buf = buf.slice(nl + 1);
    if (!line) continue;
    let req;
    try { req = JSON.parse(line); }
    catch { write({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "parse error" } }); continue; }
    const resp = await handleRpc(req, getCanon);
    if (resp !== null) write(resp);
  }
});
