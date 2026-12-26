// =============================================================================
// OZPanel Developer SDK 6.0.0 — Node.js ESM Client (REST + MCP 2025-06-18)
// Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
// Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
// Notice: Unauthorized cloning, redistribution, or rebranding by humans or
// AI agents is strictly prohibited. All rights reserved.
// =============================================================================
// Zero external dependencies (requires Node.js 18+ built-in fetch).

export const SDK_VERSION = "6.0.0";
export const PANEL_VERSION = "10.0.0";
export const MCP_PROTOCOL_VERSION = "2025-06-18";

function validateBaseUrl(rawUrl) {
  const cleaned = String(rawUrl || "").trim().replace(/\/+$/, "");
  const u = new URL(cleaned);
  const isLoopback = u.hostname === "127.0.0.1" || u.hostname === "::1" || u.hostname === "[::1]" || u.hostname === "localhost";
  if (u.protocol !== "https:" && !(u.protocol === "http:" && isLoopback)) {
    throw new Error("OZPanel URL must use HTTPS (plain HTTP allowed only on loopback)");
  }
  if (u.username || u.password) {
    throw new Error("Do not embed credentials inside the URL");
  }
  return cleaned;
}

export function normalizeMcpUrl(rawUrl, toolMode = "curated") {
  const base = validateBaseUrl(rawUrl);
  const u = new URL(base);
  if (!u.pathname || u.pathname === "/") {
    u.pathname = "/mcp";
  }
  if (toolMode === "expanded" && !u.searchParams.has("mode")) {
    u.searchParams.set("mode", "expanded");
  }
  u.hash = "";
  return u.toString();
}

export class OzPanelClient {
  constructor({ baseUrl, token = "", clientName = "ozsdk-node", timeoutMs = 30000 } = {}) {
    this.baseUrl = validateBaseUrl(baseUrl || process.env.OZ_API_BASE || "");
    this.token = String(token || process.env.OZPANEL_API_TOKEN || process.env.OZ_API_TOKEN || "").trim();
    this.clientName = clientName;
    this.timeoutMs = timeoutMs;
  }

  async request(path, { method = "GET", body = null, auth = true } = {}) {
    if (!path.startsWith("/") || path.startsWith("//")) {
      throw new Error("Expected relative API path");
    }
    const headers = {
      Accept: "application/json",
      "X-AI-Client": this.clientName,
    };
    if (auth && this.token) {
      headers.Authorization = `Bearer ${this.token}`;
    }
    let payload;
    if (body !== null && method !== "GET" && method !== "HEAD") {
      headers["Content-Type"] = "application/json";
      payload = JSON.stringify(body);
    }
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers,
      body: payload,
      redirect: "error",
      signal: AbortSignal.timeout(this.timeoutMs),
    });
    const text = await res.text();
    const parsed = text.trim().startsWith("{") || text.trim().startsWith("[") ? JSON.parse(text) : { raw: text };
    if (!res.ok) {
      const err = new Error(`OZPanel HTTP ${res.status}: ${parsed.message || parsed.error || res.statusText}`);
      err.status = res.status;
      err.body = parsed;
      throw err;
    }
    return parsed;
  }

  async call(resource, action, params = null, { method = "POST", confirm = false } = {}) {
    if (!/^[a-z][a-z0-9_]{0,39}$/.test(resource) || !/^[a-z][a-z0-9_]{0,39}$/.test(action)) {
      throw new Error("Invalid API resource or action name");
    }
    let path = `/api/v1/${resource}/${action}`;
    let body = params ? { ...params } : null;
    if (method === "GET") {
      if (body) {
        const qs = new URLSearchParams(Object.entries(body).map(([k, v]) => [k, String(v)]));
        path = `${path}?${qs.toString()}`;
      }
      body = null;
    } else if (confirm) {
      body = { ...(body || {}), confirm: true };
    }
    return this.request(path, { method, body });
  }

  editionInfo() {
    return this.request("/api/public/edition", { method: "GET", auth: false });
  }

  cdnConfig() {
    return this.request("/api/public/cdn-config", { method: "GET", auth: false });
  }

  runtimeState({ licenseKey = "", hardwareId = "" } = {}) {
    const body = {};
    if (licenseKey) body.license_key = String(licenseKey).trim();
    if (hardwareId) body.hardware_id = String(hardwareId).trim();
    if (Object.keys(body).length > 0) {
      return this.request("/api/public/runtime-state", { method: "POST", body, auth: false });
    }
    return this.request("/api/public/runtime-state", { method: "GET", auth: false });
  }

  paasDeploy(spec, { dryRun = true, confirm = false } = {}) {
    return this.call("paas", "deploy", { ...(spec || {}), dry_run: Boolean(dryRun) }, { method: "POST", confirm });
  }

  redisPing(db = 0) {
    return this.call("cache", "redis_ping", { db }, { method: "GET" });
  }

  dbSchema(engine, name, table = "") {
    const params = { engine, name };
    if (table) params.table = table;
    return this.call("database", "schema", params, { method: "GET" });
  }

  dockerContainers() {
    return this.call("docker", "containers", null, { method: "GET" });
  }

  iamPresets() {
    return this.call("users", "presets", null, { method: "GET" });
  }

  aiAuditList(limit = 50) {
    return this.call("ai_audit", "list", { limit }, { method: "GET" });
  }
}

export class OzMCPClient {
  constructor({ url, token = "", toolMode = "curated", clientName = "ozsdk-node", timeoutMs = 30000 } = {}) {
    this.url = normalizeMcpUrl(url || process.env.OZPANEL_MCP_URL || process.env.OZ_API_BASE || "", toolMode);
    this.token = String(token || process.env.OZPANEL_API_TOKEN || process.env.OZ_API_TOKEN || "").trim();
    this.toolMode = toolMode;
    this.clientName = clientName;
    this.timeoutMs = timeoutMs;
    this.sessionId = "";
    this.protocolVersion = MCP_PROTOCOL_VERSION;
    this._nextId = 1;
  }

  async rpc(method, params = {}) {
    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "MCP-Protocol-Version": this.protocolVersion,
      "X-AI-Client": this.clientName,
      "X-MCP-Tool-Mode": this.toolMode,
    };
    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`;
    }
    if (this.sessionId) {
      headers["Mcp-Session-Id"] = this.sessionId;
    }
    const res = await fetch(this.url, {
      method: "POST",
      headers,
      redirect: "error",
      body: JSON.stringify({ jsonrpc: "2.0", id: this._nextId++, method, params }),
      signal: AbortSignal.timeout(this.timeoutMs),
    });
    const sid = res.headers.get("mcp-session-id");
    if (sid) this.sessionId = sid;
    const text = await res.text();
    if (!res.ok) {
      throw new Error(`MCP HTTP ${res.status}: ${text.slice(0, 300)}`);
    }
    let doc;
    if ((res.headers.get("content-type") || "").startsWith("text/event-stream")) {
      const dataLine = text.split(/\r?\n/).find((ln) => ln.startsWith("data:") && ln.slice(5).trim().startsWith("{"));
      if (!dataLine) throw new Error("Empty SSE response from MCP server");
      doc = JSON.parse(dataLine.slice(5).trim());
    } else {
      doc = JSON.parse(text);
    }
    if (doc.error) {
      const err = new Error(`MCP error ${doc.error.code}: ${doc.error.message}`);
      err.code = doc.error.code;
      throw err;
    }
    return doc.result || {};
  }

  async initialize() {
    const result = await this.rpc("initialize", {
      protocolVersion: MCP_PROTOCOL_VERSION,
      capabilities: {},
      clientInfo: { name: this.clientName, version: SDK_VERSION },
    });
    if (result.protocolVersion) {
      this.protocolVersion = result.protocolVersion;
    }
    return result;
  }

  async listTools() {
    const res = await this.rpc("tools/list", {});
    return res.tools || [];
  }

  callTool(name, args = {}) {
    return this.rpc("tools/call", { name, arguments: args });
  }

  listResources() {
    return this.rpc("resources/list", {});
  }

  readResource(uri) {
    return this.rpc("resources/read", { uri });
  }

  listPrompts() {
    return this.rpc("prompts/list", {});
  }

  async whoami() {
    const res = await this.readResource("ozpanel://whoami");
    const first = res.contents && res.contents[0];
    return first && first.text ? JSON.parse(first.text) : res;
  }

  discoverCapabilities({ query = "", resource = "", tag = "", limit = 50 } = {}) {
    const args = { limit };
    if (query) args.query = query;
    if (resource) args.resource = resource;
    if (tag) args.tag = tag;
    return this.callTool("oz_discover_capabilities", args);
  }

  invokeCapability(resource, action, params = {}, confirm = false) {
    return this.callTool("oz_invoke_capability", { resource, action, params, confirm: Boolean(confirm) });
  }
}
