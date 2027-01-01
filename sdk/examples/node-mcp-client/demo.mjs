#!/usr/bin/env node
// =============================================================================
// OZPanel Developer SDK 6.0.0 — Node.js ESM MCP 2025-06-18 Client Example
// Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
// =============================================================================
import { OzMCPClient } from "../../lib/ozaddon.mjs";

const url = process.env.OZPANEL_MCP_URL || "https://1.2.3.4:2083/mcp";
const token = process.env.OZPANEL_API_TOKEN || "";

if (!token) {
  console.error("Set OZPANEL_MCP_URL and OZPANEL_API_TOKEN environment variables first.");
  process.exit(2);
}

const mcp = new OzMCPClient({ url, token, clientName: "ozsdk-node-demo" });
const init = await mcp.initialize();
console.log("Protocol:", init.protocolVersion, "| Session:", Boolean(mcp.sessionId));

const who = await mcp.whoami();
console.log("IAM Sandbox:", JSON.stringify(who.iam_sandbox || {}, null, 2));

const tools = await mcp.listTools();
console.log(`Permitted tools (${tools.length}):`, tools.slice(0, 10).map((t) => t.name));

const caps = await mcp.discoverCapabilities({ query: "docker", limit: 5 });
console.log("Discovered:", JSON.stringify(caps).slice(0, 400));

const preview = await mcp.callTool("oz_oneclick_deploy", {
  domain: "demo.example.com",
  repo_url: "https://github.com/example/node-app.git",
  db_engine: "postgresql",
  db_name: "demo_db",
  use_redis: true,
  issue_ssl: true,
  dry_run: true,
});
console.log("Dry-run deploy:", JSON.stringify(preview).slice(0, 600));
