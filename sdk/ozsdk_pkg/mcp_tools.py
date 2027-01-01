# =============================================================================
# OZPanel Developer SDK 6.0.0 — MCP 2025-06-18 Exporter, Config Generator & Probe
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""MCP 2025-06-18 tooling: catalog export, routes.json hot-reload patches, client config builder, and live probe."""

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import MCP_DEFAULT_PROTOCOL, PANEL, VERSION
from .catalog import get_mcp_catalog
from .packaging import project_files


def normalize_mcp_url(raw_url: str, tool_mode: str = "curated") -> str:
    """Normalize an OZPanel URL or bare origin like https://1.2.3.4:2083 or https://1.2.3.4.nip.io:2083 to /mcp."""
    u = str(raw_url or "").strip()
    parts = urllib.parse.urlsplit(u)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("MCP URL must start with http:// or https://")
    if parts.scheme != "https" and parts.hostname not in ("127.0.0.1", "::1", "localhost"):
        raise ValueError("Remote MCP endpoints must use HTTPS (plain HTTP allowed only on loopback)")
    path = parts.path if parts.path and parts.path != "/" else "/mcp"
    query = parts.query
    if tool_mode == "expanded" and "mode=" not in query:
        query = (query + "&" if query else "") + "mode=expanded"
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, ""))


def base_origin_url(raw_url: str) -> str:
    parts = urllib.parse.urlsplit(str(raw_url or "").strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("Invalid URL")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, "", "", "")).rstrip("/")


def mcp_export(project_dir) -> dict:
    """Export hot-reloadable routes.json patch and MCP 2025-06-18 tool definitions from a validated addon."""
    m, _ = project_files(project_dir)
    routes_patch = {"resources": {}}
    expanded_names = []

    for res, actions in m.get("api_routes", {}).items():
        routes_patch["resources"][res] = {}
        for act, spec in actions.items():
            method = str(spec.get("method", "POST")).upper()
            routes_patch["resources"][res][act] = {
                "method": method,
                "permission": spec["permission"],
                "confirm": bool(spec.get("confirm", method != "GET")),
                "tag": f"Addon {m['id']} · {m['publisher']}",
                "desc": spec.get("desc", f"{m['name']} — {res}.{act}"),
            }
            expanded_names.append(f"oz_cap_{res}__{act}")

    mcp_defs = []
    discovery_samples = []
    for tool in m.get("mcp_tools", []):
        schema = tool.get("input_schema") or {
            "type": "object",
            "properties": {
                "confirm": {"type": "boolean", "description": "Required true for mutating operations."}
            },
        }
        ro = bool(tool.get("read_only", False))
        dest = bool(tool.get("destructive", not ro))
        idem = bool(tool.get("idempotent", ro))
        mcp_defs.append({
            "name": tool["name"],
            "title": tool["title"],
            "description": tool["description"],
            "inputSchema": schema,
            "annotations": {
                "title": tool["title"],
                "readOnlyHint": ro,
                "destructiveHint": dest,
                "idempotentHint": idem,
                "openWorldHint": False,
            },
            "_ozpanel": {
                "addon_id": m["id"],
                "publisher": m["publisher"],
                "action_key": tool.get("action_key", "1"),
                "resource": tool.get("resource", ""),
                "action": tool.get("action", ""),
                "permission": tool.get("permission", ""),
                "editions": m.get("editions", ["freeware", "freemium", "enterprise"]),
            },
        })
        if tool.get("resource") and tool.get("action"):
            discovery_samples.append({
                "discover": {"tool": "oz_discover_capabilities", "arguments": {"resource": tool["resource"]}},
                "invoke": {
                    "tool": "oz_invoke_capability",
                    "arguments": {
                        "resource": tool["resource"],
                        "action": tool["action"],
                        "params": {},
                        "confirm": dest,
                    },
                },
            })

    return {
        "schema": "ozpanel.mcp.export/1",
        "sdk_version": VERSION,
        "panel_baseline": PANEL,
        "mcp_protocol": MCP_DEFAULT_PROTOCOL,
        "addon": {"id": m["id"], "name": m["name"], "publisher": m["publisher"], "version": m["version"]},
        "routes_patch": routes_patch,
        "expanded_mode_tools": sorted(expanded_names),
        "mcp_tools": mcp_defs,
        "discovery_examples": discovery_samples,
        "install_note": "Merge routes_patch.resources into /etc/ozon/api_gateway/routes.json; ozon-api hot-reloads automatically.",
    }


def mcp_config(raw_url: str, token: str = "", client: str = "antigravity", tool_mode: str = "curated", bridge_path: str = "ozpanel-mcp-bridge") -> dict:
    """Generate copy-paste client configuration for supported MCP 2025-06-18 and OpenAPI 3.1 clients."""
    mcp_url = normalize_mcp_url(raw_url, tool_mode=tool_mode)
    origin = base_origin_url(raw_url)
    tok = token.strip() if token else "YOUR_OZPANEL_BEARER_TOKEN"
    c = client.strip().lower()

    if c == "antigravity":
        return {"client": c, "target": "~/.gemini/antigravity/mcp_config.json", "format": "json", "config": {"mcpServers": {"ozpanel": {"serverUrl": mcp_url, "headers": {"Authorization": f"Bearer {tok}", "X-AI-Client": "antigravity", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c in ("claude", "claude-code"):
        return {"client": "claude-code", "target": ".mcp.json", "format": "json", "cli": f'claude mcp add --transport http ozpanel "{mcp_url}" --header "Authorization: Bearer {tok}"', "config": {"mcpServers": {"ozpanel": {"type": "http", "url": mcp_url, "headers": {"Authorization": f"Bearer {tok}", "X-AI-Client": "claude-code", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c == "vscode":
        return {"client": c, "target": ".vscode/mcp.json", "format": "json", "config": {"inputs": [{"type": "promptString", "id": "ozpanel_token", "description": "OZPanel Bearer Token", "password": True}], "servers": {"ozpanel": {"type": "http", "url": mcp_url, "headers": {"Authorization": "Bearer ${input:ozpanel_token}", "X-AI-Client": "vscode", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c == "cursor":
        return {"client": c, "target": "~/.cursor/mcp.json", "format": "json", "config": {"mcpServers": {"ozpanel": {"url": mcp_url, "headers": {"Authorization": f"Bearer {tok}", "X-AI-Client": "cursor", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c == "windsurf":
        return {"client": c, "target": "~/.codeium/windsurf/mcp_config.json", "format": "json", "config": {"mcpServers": {"ozpanel": {"serverUrl": mcp_url, "headers": {"Authorization": f"Bearer {tok}", "X-AI-Client": "windsurf", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c == "codex":
        return {"client": c, "format": "cli", "cli": f'export OZPANEL_API_TOKEN="{tok}"\ncodex mcp add ozpanel --url "{mcp_url}" --bearer-token-env-var OZPANEL_API_TOKEN'}
    if c == "gemini":
        return {"client": c, "target": "~/.gemini/settings.json", "format": "json", "config": {"mcpServers": {"ozpanel": {"httpUrl": mcp_url, "headers": {"Authorization": f"Bearer {tok}", "X-AI-Client": "gemini-cli", "X-MCP-Tool-Mode": tool_mode}}}}}
    if c == "claude-desktop":
        return {"client": c, "target": "claude_desktop_config.json", "format": "json", "config": {"mcpServers": {"ozpanel": {"command": bridge_path, "args": ["--url", mcp_url, "--token-env", "OZPANEL_API_TOKEN", "--tool-mode", tool_mode], "env": {"OZPANEL_API_TOKEN": tok}}}}}
    if c == "chatgpt":
        return {"client": c, "format": "openapi", "openapi_url": f"{origin}/api/openapi.ai.json", "auth": {"type": "API Key", "auth_type": "Bearer", "token_placeholder": tok}, "note": "Curated OpenAPI 3.1 profile contains exactly 30 operations for ChatGPT Custom GPT Actions."}
    if c == "connect-sh":
        return {"client": c, "format": "cli", "cli": f'curl -fsSL "{origin}/api/mcp/connect.sh" | bash -s -- --url "{origin}" --token "{tok}" --all --verify'}
    raise ValueError(f"Unsupported client '{client}'. Choose: antigravity, claude-code, vscode, cursor, windsurf, codex, gemini, claude-desktop, chatgpt, connect-sh")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _http_json(url: str, method: str = "GET", payload=None, headers=None, ssl_ctx=None, timeout: int = 15):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    opener = urllib.request.build_opener(_NoRedirect(), urllib.request.HTTPSHandler(context=ssl_ctx))
    with opener.open(req, timeout=timeout) as resp:
        raw = resp.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            raise ValueError("MCP response exceeded 2 MiB")
        text = raw.decode("utf-8", errors="replace").strip()
        if resp.headers.get("Content-Type", "").startswith("text/event-stream"):
            # Parse first JSON-RPC data line from SSE response
            for line in text.splitlines():
                if line.startswith("data:"):
                    body = line[5:].strip()
                    if body.startswith("{"):
                        return json.loads(body), resp.headers
        return (json.loads(text) if text.startswith("{") else {"raw": text}), resp.headers


def mcp_probe(raw_url: str, token: str = "", insecure: bool = False, timeout: int = 15) -> dict:
    """Perform a live MCP 2025-06-18 verification probe without leaking the token."""
    mcp_url = normalize_mcp_url(raw_url)
    origin = base_origin_url(raw_url)
    ssl_ctx = None
    if insecure:
        ssl_ctx = ssl.create_default_context()
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE

    result = {
        "ok": False,
        "origin": origin,
        "mcp_url": mcp_url,
        "discovery": None,
        "protocol_version": None,
        "session_id_received": False,
        "tool_count": 0,
        "tools_sample": [],
        "whoami": None,
        "errors": [],
    }

    result["oauth_discovery"] = None
    try:
        card, _ = _http_json(f"{origin}/.well-known/mcp.json", method="GET", headers={"Accept": "application/json"}, ssl_ctx=ssl_ctx, timeout=timeout)
        result["discovery"] = {"name": card.get("name"), "protocol": card.get("protocolVersion") or card.get("protocol_version")}
    except Exception as exc:
        result["errors"].append(f"discovery: {exc}")
    try:
        as_meta, _ = _http_json(f"{origin}/.well-known/oauth-authorization-server", method="GET", headers={"Accept": "application/json"}, ssl_ctx=ssl_ctx, timeout=timeout)
        pr_meta, _ = _http_json(f"{origin}/.well-known/oauth-protected-resource", method="GET", headers={"Accept": "application/json"}, ssl_ctx=ssl_ctx, timeout=timeout)
        result["oauth_discovery"] = {
            "issuer": as_meta.get("issuer"),
            "authorization_endpoint": as_meta.get("authorization_endpoint"),
            "token_endpoint": as_meta.get("token_endpoint"),
            "registration_endpoint": as_meta.get("registration_endpoint"),
            "device_authorization_endpoint": as_meta.get("device_authorization_endpoint"),
            "pkce_methods": as_meta.get("code_challenge_methods_supported"),
            "authorization_servers": pr_meta.get("authorization_servers"),
        }
    except Exception:
        result["oauth_discovery"] = None

    hdrs = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": MCP_DEFAULT_PROTOCOL,
        "X-AI-Client": "ozsdk-6-probe",
    }
    if token:
        hdrs["Authorization"] = f"Bearer {token.strip()}"

    try:
        init_res, init_hdrs = _http_json(
            mcp_url,
            method="POST",
            payload={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": MCP_DEFAULT_PROTOCOL,
                    "capabilities": {},
                    "clientInfo": {"name": "ozsdk-probe", "version": VERSION},
                },
            },
            headers=hdrs,
            ssl_ctx=ssl_ctx,
            timeout=timeout,
        )
        sid = init_hdrs.get("Mcp-Session-Id") or init_hdrs.get("mcp-session-id") or ""
        if sid:
            hdrs["Mcp-Session-Id"] = sid
            result["session_id_received"] = True
        r_obj = init_res.get("result") or {}
        result["protocol_version"] = r_obj.get("protocolVersion") or init_hdrs.get("MCP-Protocol-Version")

        tools_res, _ = _http_json(
            mcp_url,
            method="POST",
            payload={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            headers=hdrs,
            ssl_ctx=ssl_ctx,
            timeout=timeout,
        )
        tlist = (tools_res.get("result") or {}).get("tools") or []
        result["tool_count"] = len(tlist)
        result["tools_sample"] = [t.get("name") for t in tlist[:10] if isinstance(t, dict)]

        try:
            who_res, _ = _http_json(
                mcp_url,
                method="POST",
                payload={"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "ozpanel://whoami"}},
                headers=hdrs,
                ssl_ctx=ssl_ctx,
                timeout=timeout,
            )
            contents = (who_res.get("result") or {}).get("contents") or []
            if contents and isinstance(contents[0], dict) and contents[0].get("text"):
                who_json = json.loads(contents[0]["text"])
                result["whoami"] = {
                    "actor": who_json.get("actor"),
                    "role": who_json.get("role"),
                    "owner": who_json.get("owner"),
                    "iam_restricted": bool((who_json.get("iam_sandbox") or {}).get("restricted")),
                }
        except Exception as exc:
            result["errors"].append(f"whoami: {exc}")

        result["ok"] = bool(result["protocol_version"] and result["tool_count"] > 0)
    except urllib.error.HTTPError as exc:
        result["errors"].append(f"HTTP {exc.code}: {exc.reason}")
    except Exception as exc:
        result["errors"].append(str(exc))

    return result




def mcp_oauth_config(raw_url: str, client: str = "claude-web", name: str = "ozpanel") -> dict:
    """Return OAuth 2.1 zero-config MCP client descriptor (Claude.ai, ChatGPT MCP, Cursor, VS Code, Zed, Cline, MCP Inspector)."""
    mcp_url = normalize_mcp_url(raw_url)
    origin = base_origin_url(raw_url)
    c = (client or "claude-web").strip().lower()
    base = {
        "client": c,
        "auth_mode": "oauth2.1-pkce-dcr",
        "mcp_url": mcp_url,
        "authorization_server_metadata": f"{origin}/.well-known/oauth-authorization-server",
        "protected_resource_metadata": f"{origin}/.well-known/oauth-protected-resource",
        "registration_endpoint": f"{origin}/oauth/register",
        "device_authorization_endpoint": f"{origin}/oauth/device_authorization",
    }
    if c in ("claude-web", "claude.ai", "chatgpt", "chatgpt-mcp"):
        base["config"] = {"server_url": mcp_url, "authentication": "OAuth 2.1 (Auto-Discovery via RFC 9728 / RFC 8414 / RFC 7591 DCR)"}
    elif c == "zed":
        base["config"] = {"context_servers": {name: {"url": mcp_url}}}
    elif c in ("cline", "roo-code"):
        base["config"] = {"mcpServers": {name: {"url": mcp_url, "transportType": "streamableHttp"}}}
    else:
        base["config"] = {"mcpServers": {name: {"url": mcp_url, "type": "http"}}}
    return base

__all__ = ["get_mcp_catalog", "normalize_mcp_url", "base_origin_url", "mcp_export", "mcp_config", "mcp_oauth_config", "mcp_probe"]
