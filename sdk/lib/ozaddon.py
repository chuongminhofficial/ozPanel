#!/usr/bin/env python3
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Python Runtime & MCP 2025-06-18 Client
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# Notice: Unauthorized cloning, redistribution, or rebranding by humans or
# AI agents is strictly prohibited. All rights reserved.
# =============================================================================
"""Zero-dependency Python runtime for OZPanel v10.0.0 Addons, REST API [31], and MCP 2025-06-18."""

import json
import os
import re
import ssl
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None

EDITION = "apt"
SDK_VERSION = "6.0.0"
PANEL_VERSION = "10.0.0"
OZONFS_VERSION = "10.0.0"
SHIELD_ENGINE = "OZV10-QuantumGuard"
SHIELD_STACK = ("OZV10-QuantumGuard", "OZV8-Fortress+", "OZV7-Fortress", "OZV6-ZeroTrust-CloudSplit", "OZV5-Shield")
MCP_PROTOCOL_VERSION = "2025-06-18"
LEASE_BYTES = 72
LEASE_TTL_SECONDS = 43200

_GET_ACTIONS = frozenset((
    "list", "status", "read", "get", "metrics", "services", "domains", "mailboxes", "dkim_dns", "dns_records",
    "deliverability_check", "accounts", "queue", "audit", "zones", "records", "policy", "export", "preview",
    "query", "channels", "logs", "workflows", "hostnames", "detect", "diagnose", "users", "roles", "installed",
    "output", "info", "features", "feature", "websites", "runtime", "security", "api_coverage", "language",
    "inventory", "history", "version", "versions", "extensions", "probe", "runtimes", "ports", "sites", "modules",
    "health", "cluster", "autoscale", "diagnostics", "catalog", "jobs", "schedule_list", "capabilities", "parity",
    "check", "ping", "collect", "tokens", "get_config", "routes", "rules", "nodes", "threats", "sources", "tail",
    "processes", "disk", "network", "stats", "report", "me", "permissions", "effective_permissions", "members",
    "certificates", "vhost_get", "preflight", "backups", "stacks", "images", "volumes", "networks", "search",
    "config", "skills", "watchdog_cursors", "validate", "trash_list", "download_chunk",
    "groups", "group_status", "group_detail", "shift_report", "advice", "providers", "selftest", "cache_stats",
    "config_inspect", "bootstrap", "pulse", "deliveries", "packages", "usage", "tables_list", "table_preview",
    "schema", "connection_info", "health_probe", "inspect_cert", "aliases_list", "zones_list", "records_list",
    "banned_list", "ext_list", "client_config", "service_journal", "security_posture", "workspaces_list",
    "site_mod_get", "bimi_get", "deliverability", "security_audit", "store_catalog", "algorithms",
    "integrity_verify", "whitelist_list", "matrix", "templates", "redis_ping", "redis_keys", "redis_get",
    "presets", "effective_policy", "env_get",
))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def no_links(path) -> Path:
    p = Path(path).absolute()
    if any(part.is_symlink() for part in (p, *p.parents)):
        raise ValueError("Symlink in addon state path")
    return p


def _validate_base_url(base: str) -> str:
    cleaned = str(base or "").strip().rstrip("/")
    u = urllib.parse.urlsplit(cleaned)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("127.0.0.1", "::1", "localhost")):
        raise ValueError("API requires HTTPS or loopback HTTP")
    if not u.hostname or u.username or u.password or u.query or u.fragment:
        raise ValueError("Invalid API base URL")
    return cleaned


def normalize_mcp_url(raw_url: str, tool_mode: str = "curated") -> str:
    u = str(raw_url or "").strip()
    parts = urllib.parse.urlsplit(u)
    if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in ("127.0.0.1", "::1", "localhost")):
        raise ValueError("MCP endpoint requires HTTPS or loopback HTTP")
    if not parts.netloc or parts.username or parts.password:
        raise ValueError("Invalid MCP URL")
    path = parts.path if parts.path and parts.path != "/" else "/mcp"
    query = parts.query
    if tool_mode == "expanded" and "mode=" not in query:
        query = (query + "&" if query else "") + "mode=expanded"
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, ""))


def _unpack_lease_expiry(raw_slice: bytes, now_ts: int) -> int:
    le_val = struct.unpack("<Q", raw_slice)[0]
    be_val = struct.unpack(">Q", raw_slice)[0]
    max_plausible = now_ts + 86400 * 3650
    if 1_600_000_000 <= le_val <= max_plausible:
        return le_val
    if 1_600_000_000 <= be_val <= max_plausible:
        return be_val
    return le_val


class MCPClient:
    """Zero-dependency Streamable HTTP client for OZPanel MCP 2025-06-18."""

    def __init__(self, url: str = "", token: str = "", tool_mode: str = "curated", client_name: str = "ozsdk-python", insecure: bool = False, timeout: int = 30):
        raw_url = url or os.environ.get("OZPANEL_MCP_URL") or os.environ.get("OZ_API_BASE", "")
        if not raw_url:
            raise ValueError("MCP URL is required (pass url= or set OZPANEL_MCP_URL)")
        self.url = normalize_mcp_url(raw_url, tool_mode=tool_mode)
        self.token = (token or os.environ.get("OZPANEL_API_TOKEN") or os.environ.get("OZ_API_TOKEN", "")).strip()
        self.tool_mode = tool_mode
        self.client_name = client_name
        self.timeout = timeout
        self.session_id = ""
        self.protocol_version = MCP_PROTOCOL_VERSION
        self._next_id = 1
        self._ssl_ctx = None
        if insecure:
            self._ssl_ctx = ssl.create_default_context()
            self._ssl_ctx.check_hostname = False
            self._ssl_ctx.verify_mode = ssl.CERT_NONE

    def _headers(self) -> dict:
        h = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": self.protocol_version,
            "X-AI-Client": self.client_name,
            "X-MCP-Tool-Mode": self.tool_mode,
        }
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"
        if self.session_id:
            h["Mcp-Session-Id"] = self.session_id
        return h

    def rpc(self, method: str, params=None) -> dict:
        req_id = self._next_id
        self._next_id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}).encode("utf-8")
        req = urllib.request.Request(self.url, data=body, method="POST", headers=self._headers())
        opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=self._ssl_ctx))
        with opener.open(req, timeout=self.timeout) as resp:
            sid = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
            if sid:
                self.session_id = sid
            raw = resp.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                raise ValueError("MCP response exceeded 2 MiB")
            text = raw.decode("utf-8", errors="replace").strip()
            if resp.headers.get("Content-Type", "").startswith("text/event-stream"):
                for line in text.splitlines():
                    if line.startswith("data:"):
                        chunk = line[5:].strip()
                        if chunk.startswith("{"):
                            doc = json.loads(chunk)
                            break
                else:
                    raise ValueError("Empty SSE response from MCP server")
            else:
                doc = json.loads(text)
        if "error" in doc and doc["error"]:
            err = doc["error"]
            raise RuntimeError(f"MCP error {err.get('code')}: {err.get('message')}")
        return doc.get("result", {})

    def initialize(self) -> dict:
        res = self.rpc(
            "initialize",
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": self.client_name, "version": SDK_VERSION},
            },
        )
        if res.get("protocolVersion"):
            self.protocol_version = res["protocolVersion"]
        return res

    def list_tools(self) -> list:
        return self.rpc("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments=None) -> dict:
        return self.rpc("tools/call", {"name": name, "arguments": arguments or {}})

    def list_resources(self) -> list:
        return self.rpc("resources/list", {}).get("resources", [])

    def read_resource(self, uri: str) -> dict:
        return self.rpc("resources/read", {"uri": uri})

    def list_prompts(self) -> list:
        return self.rpc("prompts/list", {}).get("prompts", [])

    def whoami(self) -> dict:
        res = self.read_resource("ozpanel://whoami")
        contents = res.get("contents") or []
        if contents and contents[0].get("text"):
            return json.loads(contents[0]["text"])
        return res

    def discover_capabilities(self, query: str = "", resource: str = "", tag: str = "", limit: int = 50) -> dict:
        args = {"limit": limit}
        if query:
            args["query"] = query
        if resource:
            args["resource"] = resource
        if tag:
            args["tag"] = tag
        return self.call_tool("oz_discover_capabilities", args)

    def invoke_capability(self, resource: str, action: str, params=None, confirm: bool = False) -> dict:
        return self.call_tool(
            "oz_invoke_capability",
            {"resource": resource, "action": action, "params": params or {}, "confirm": bool(confirm)},
        )


class Context:
    """Addon runtime context with REST API [31], PaaS, DB, Redis, IAM, Edition, and MCP 2025-06-18 helpers."""

    def __init__(self):
        self.id = os.environ["OZ_ADDON_ID"]
        if not self.id.isdigit() or not 1 <= int(self.id) <= 999999:
            raise ValueError("Bad addon ID")
        self.data = no_links(os.environ["OZ_ADDON_DATA"])
        self.data.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.config = self.data / "config.json"
        self.root = Path(os.environ.get("OZON_ROOT_DIR", "/etc/ozon"))

    def is_gui_form(self) -> bool:
        return os.environ.get("OZ_GUI_FORM", "0") == "1" or os.environ.get("OZ_GUI_INTERNAL", "0") == "1"

    def lease_status(self, now=None) -> dict:
        lease_path = self.root / "native" / "runtime.lease"
        now_ts = int(time.time() if now is None else now)
        if not lease_path.is_file():
            return {"present": False, "sealed": False, "valid_size": False, "expires_at": None, "ttl_remaining": 0, "lease_ttl_policy_seconds": LEASE_TTL_SECONDS, "expired": True}
        raw = lease_path.read_bytes()
        if len(raw) != LEASE_BYTES:
            return {"present": True, "sealed": False, "valid_size": False, "expires_at": None, "ttl_remaining": 0, "lease_ttl_policy_seconds": LEASE_TTL_SECONDS, "expired": True}
        exp = _unpack_lease_expiry(raw[32:40], now_ts)
        return {"present": True, "sealed": now_ts <= exp, "valid_size": True, "expires_at": exp, "ttl_remaining": max(0, int(exp - now_ts)), "lease_ttl_policy_seconds": LEASE_TTL_SECONDS, "expired": now_ts > exp}

    def shield_status(self) -> dict:
        oz_bin = Path(os.environ.get("OZ_LAUNCHER_EXE", "/usr/bin/oz"))
        native_elf = False
        if oz_bin.is_file():
            try:
                native_elf = oz_bin.read_bytes()[:4] == b"\x7fELF"
            except OSError:
                pass
        ndir = self.root / "native"
        vdoc = json.loads((self.root / "version.json").read_text()) if (self.root / "version.json").is_file() else {}
        ls = self.lease_status()
        return {
            "sdk_version": SDK_VERSION,
            "shield_engine": SHIELD_ENGINE,
            "shield_stack": list(SHIELD_STACK),
            "panel_version": vdoc.get("version", PANEL_VERSION),
            "ozonfs_version": OZONFS_VERSION,
            "native_elf": native_elf,
            "enrolled": (ndir / "enrolled").is_file(),
            "revoked": (ndir / "revoked.lock").is_file(),
            "ram_only_helper": not Path("/opt/ozon-runtime/bin/oz-native").exists(),
            "lease_sealed": ls["sealed"],
            "lease_ttl_remaining": ls["ttl_remaining"],
            "lease_ttl_policy_seconds": LEASE_TTL_SECONDS,
        }

    def health_json(self) -> dict:
        oz_bin = Path(os.environ.get("OZ_LAUNCHER_EXE", "/usr/bin/oz"))
        if oz_bin.is_file():
            try:
                r = subprocess.run([str(oz_bin), "--health-json"], capture_output=True, text=True, timeout=5)
                if r.returncode == 0 and r.stdout.strip().startswith("{"):
                    return json.loads(r.stdout)
            except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
                pass
        ls = self.lease_status()
        vdoc = json.loads((self.root / "version.json").read_text()) if (self.root / "version.json").is_file() else {}
        return {
            "ok": ls["sealed"] and not (self.root / "native" / "revoked.lock").is_file(),
            "version": vdoc.get("version", PANEL_VERSION),
            "sdk_version": SDK_VERSION,
            "shield_engine": SHIELD_ENGINE,
            "lease_sealed": ls["sealed"],
            "ttl_remaining": ls["ttl_remaining"],
            "source": "sdk-fallback",
        }

    def get(self, key: str, default=None):
        p = no_links(self.config)
        doc = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        if not isinstance(doc, dict):
            raise ValueError("Invalid addon config")
        return doc.get(key, default)

    def set(self, key: str, value) -> None:
        if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", key):
            raise ValueError("Invalid config key")
        no_links(self.config)
        fd = os.open(self.data / ".config.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "a") as lock_fh:
            if fcntl:
                fcntl.flock(lock_fh, fcntl.LOCK_EX)
            data = json.loads(self.config.read_text(encoding="utf-8")) if self.config.exists() else {}
            if not isinstance(data, dict):
                raise ValueError("Invalid addon config")
            data[key] = value
            tmp_fd, tmp = tempfile.mkstemp(dir=self.data)
            try:
                with os.fdopen(tmp_fd, "w", encoding="utf-8") as fh:
                    os.fchmod(fh.fileno(), 0o600)
                    json.dump(data, fh, ensure_ascii=False)
                    fh.flush()
                    os.fsync(fh.fileno())
                os.replace(tmp, self.config)
            finally:
                Path(tmp).unlink(missing_ok=True)

    def log(self, message: str) -> None:
        fd = os.open(self.data / "addon.log", os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as fh:
            os.fchmod(fh.fileno(), 0o600)
            if fcntl:
                fcntl.flock(fh, fcntl.LOCK_EX)
            fh.write(str(message).replace("\n", " ").replace("\r", " ") + "\n")

    def t(self, key: str, default=None) -> str:
        locale = os.environ.get("OZ_LOCALE", "en")
        if not re.fullmatch(r"[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*", locale):
            raise ValueError("Invalid locale")
        root = Path(os.environ["OZ_SDK_RELEASE"])
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        locales = manifest.get("locales", {})
        for cand in dict.fromkeys([locale, locale.split("_")[0].split("-")[0], "en", "vi"]):
            name = locales.get(cand)
            if name is None:
                continue
            lp = root / name
            if not isinstance(name, str) or Path(name).is_absolute() or ".." in Path(name).parts or not lp.resolve().is_relative_to(root.resolve()):
                raise ValueError("Invalid locale file path")
            if lp.is_file():
                doc = json.loads(lp.read_text(encoding="utf-8"))
                if key in doc:
                    return doc[key]
        return default if default is not None else key

    def api(self, path: str, method: str = "GET", payload=None) -> dict:
        base = _validate_base_url(os.environ["OZ_API_BASE"])
        rel = urllib.parse.urlsplit(path)
        if not path.startswith("/") or path.startswith("//") or rel.scheme or rel.netloc or rel.fragment or any(ord(c) < 32 for c in path):
            raise ValueError("Expected relative API path")
        method = method.upper()
        if method not in ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"):
            raise ValueError("Invalid HTTP method")
        token = os.environ.get("OZ_API_TOKEN") or os.environ.get("OZPANEL_API_TOKEN", "")
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json", "X-AI-Client": f"ozaddon-{self.id}"}
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(base + path, data=data, method=method, headers=headers)
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as resp:
            raw = resp.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                raise ValueError("API response too large")
            return json.loads(raw.decode("utf-8"))

    def api_call(self, resource: str, action: str, payload=None, method=None, confirm: bool = False) -> dict:
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", resource) or not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", action):
            raise ValueError("Invalid API resource/action")
        if method is None:
            method = "GET" if action in _GET_ACTIONS else "POST"
        body = dict(payload or {})
        if confirm and method != "GET":
            body["confirm"] = True
        path = f"/api/v1/{resource}/{action}"
        if method == "GET" and body:
            qs = urllib.parse.urlencode({k: ("true" if v is True else ("false" if v is False else str(v))) for k, v in body.items()})
            path = f"{path}?{qs}"
            body = None
        return self.api(path, method=method, payload=body if method != "GET" else None)

    def mcp_client(self, url: str = "", token: str = "", tool_mode: str = "curated", insecure: bool = False) -> MCPClient:
        return MCPClient(url=url or os.environ.get("OZ_API_BASE", ""), token=token or os.environ.get("OZ_API_TOKEN", ""), tool_mode=tool_mode, client_name=f"ozaddon-{self.id}", insecure=insecure)

    # --- Legacy SDK 5.0.0 Compatible Domain / Mail / Security Helpers ---
    def mail_antispam_dns(self, domain: str): return self.api_call("mail", "dkim_dns", {"domain": domain.lower()}, method="GET")
    def mail_deliverability_audit(self, domain: str = ""): return self.api_call("mail", "audit", {"domain": domain.lower()} if domain else {}, method="GET")
    def file_action(self, operation: str, path: str, destination=None, content=None, conflict="rename", confirm=True):
        body = {"operation": operation, "path": str(path), "conflict": conflict}
        if destination is not None: body["destination"] = str(destination)
        if content is not None: body["content"] = str(content)
        return self.api_call("fileops", "action", body, method="POST", confirm=confirm)
    def ssl_issue(self, domain: str, provider="letsencrypt", confirm=True): return self.api_call("ssl", "issue", {"domain": domain.lower(), "provider": provider}, method="POST", confirm=confirm)
    def hosting_action(self, kind: str, action: str, payload=None, confirm=False):
        res = {"all": "hosting", "hosting": "hosting", "node": "node_apps", "go": "go_apps", "python": "python_apps"}.get(kind)
        if not res: raise ValueError("Invalid hosting kind")
        return self.api_call(res, action, payload=payload, confirm=confirm)
    def dns_record(self, action: str, zone: str, payload=None, confirm=False): return self.api_call("dns", action, payload=dict(payload or {}, zone=zone.lower()), confirm=confirm)
    def notify_event(self, event: str, message: str, confirm=True): return self.api_call("notifications", "event", {"event": str(event), "message": str(message)}, method="POST", confirm=confirm)
    def control_job(self, action: str, params=None, idempotency_key=None, confirm=True):
        body = {"params": params or {}}
        if idempotency_key: body["idempotency_key"] = str(idempotency_key)
        return self.api_call("control", action, payload=body, confirm=confirm)
    def panel_feature(self, feature_id=None):
        if feature_id is None: return self.api_call("panel", "features", method="GET")
        return self.api_call("panel", "feature", {"id": int(feature_id)}, method="GET")
    def webserver_action(self, action: str, payload=None, confirm=False): return self.api_call("webserver", action, payload=payload, confirm=confirm)
    def database_action(self, action: str, payload=None, confirm=False): return self.api_call("database", action, payload=payload, confirm=confirm)
    def db_tables_list(self, name: str, engine="mysql"): return self.api_call("database", "tables_list", {"name": str(name), "engine": engine}, method="GET")
    def docker_action(self, action: str, payload=None, confirm=False): return self.api_call("docker", action, payload=payload, confirm=confirm)
    def swap_action(self, action: str, payload=None, confirm=False): return self.api_call("swap", action, payload=payload, confirm=confirm)
    def waf_action(self, action: str, payload=None, confirm=False): return self.api_call("waf", action, payload=payload, confirm=confirm)
    def backup_action(self, action: str, payload=None, confirm=False): return self.api_call("backup", action, payload=payload, confirm=confirm)
    def ai_action(self, action: str, payload=None, confirm=False): return self.api_call("ai", action, payload=payload, confirm=confirm)
    def ai_cache_stats(self, clear=False): return self.api_call("ai", "cache_stats", {"clear": bool(clear)} if clear else None, method="GET")
    def ai_config_inspect(self, path: str): return self.api_call("ai", "config_inspect", {"path": path}, method="GET")
    def ai_config_repair(self, path: str, old_text: str, new_text: str, confirm=True): return self.api_call("ai", "config_repair", {"path": path, "old_text": str(old_text), "new_text": str(new_text)}, method="POST", confirm=confirm)
    def app_pulse(self): return self.api_call("app", "pulse", method="GET")
    def app_bootstrap(self): return self.api_call("app", "bootstrap", method="GET")
    def webhooks_action(self, action="list", payload=None, confirm=False): return self.api_call("webhooks", action, payload=payload, confirm=confirm)
    def workspaces(self, action="workspaces_list", name="", confirm=False): return self.api_call("domains", action, payload={"name": str(name)} if name else None, confirm=confirm)
    def mail_bimi(self, action="bimi_get", domain="", svg_url="", vmc_url="", dmarc_policy="quarantine", confirm=False):
        body = {"domain": domain.lower()}
        if action == "bimi_set": body.update({"svg_url": str(svg_url), "vmc_url": str(vmc_url), "dmarc_policy": dmarc_policy})
        return self.api_call("mail", action, payload=body, confirm=confirm)
    def mail_cf_push(self, domain: str, mode="smart_merge", extra_spf="", confirm=True):
        body = {"domain": domain.lower(), "mode": mode}
        if extra_spf: body["extra_spf"] = str(extra_spf)
        return self.api_call("mail", "cf_dns_push", payload=body, method="POST", confirm=confirm)
    def security_posture(self, auto_remediate=False): return self.api_call("ai", "security_posture", {"auto_remediate": bool(auto_remediate)} if auto_remediate else None, method="GET")
    def iam_action(self, resource: str, action: str, payload=None, confirm=False): return self.api_call(resource, action, payload=payload, confirm=confirm)
    def chatops_command(self, message: str, channel="sdk", actor="addon", confirm=True): return self.api_call("ai", "chatops", payload={"message": message, "channel": channel, "actor": actor}, method="POST", confirm=confirm)
    def sso_link(self, target: str, name="", user="", confirm=True): return self.api_call("ai", "sso_generate", payload={"target": target, "name": name, "user": user}, method="POST", confirm=confirm)

    # --- New SDK 6.0.0 AI-Native PaaS / Redis / DB / IAM / Audit / Edition Helpers ---
    def paas_deploy(self, spec: dict, dry_run: bool = True, confirm: bool = False):
        body = dict(spec or {})
        body["dry_run"] = bool(dry_run)
        return self.api_call("paas", "deploy", payload=body, method="POST", confirm=confirm)

    def paas_code_edit(self, edits: list, app_id: str = "", container: str = "", compose_dir: str = "", confirm: bool = True):
        body = {"edits": list(edits or [])}
        if app_id: body["app_id"] = app_id
        if container: body["container"] = container
        if compose_dir: body["compose_dir"] = compose_dir
        return self.api_call("paas", "code_edit", payload=body, method="POST", confirm=confirm)

    def paas_db_migrate(self, engine: str, name: str, sql: str, backup_first: bool = True, dry_run: bool = False, confirm: bool = True):
        return self.api_call("paas", "db_migrate", payload={"engine": engine, "name": name, "sql": sql, "backup_before": backup_first, "dry_run": dry_run}, method="POST", confirm=confirm)

    def redis_ping(self, db: int = 0): return self.api_call("cache", "redis_ping", {"db": int(db)}, method="GET")
    def redis_keys(self, pattern: str = "*", db: int = 0, limit: int = 50): return self.api_call("cache", "redis_keys", {"db": int(db), "pattern": pattern, "limit": int(limit)}, method="GET")
    def redis_get(self, key: str, db: int = 0): return self.api_call("cache", "redis_get", {"db": int(db), "key": key}, method="GET")
    def redis_set(self, key: str, value: str, ttl: int = 0, db: int = 0, confirm: bool = True): return self.api_call("cache", "redis_set", {"db": int(db), "key": key, "value": value, "ttl": int(ttl)}, method="POST", confirm=confirm)
    def redis_del(self, keys: list, db: int = 0, confirm: bool = True): return self.api_call("cache", "redis_del", {"db": int(db), "keys": list(keys)}, method="POST", confirm=confirm)

    def db_schema(self, engine: str, name: str, table: str = ""):
        body = {"engine": engine, "name": name}
        if table: body["table"] = table
        return self.api_call("database", "schema", body, method="GET")

    def db_table_preview(self, engine: str, name: str, table: str, limit: int = 50, offset: int = 0):
        return self.api_call("database", "table_preview", {"engine": engine, "name": name, "table": table, "limit": int(limit), "offset": int(offset)}, method="GET")

    def db_query_readonly(self, engine: str, name: str, query: str):
        return self.api_call("database", "query_readonly", {"engine": engine, "name": name, "query": query}, method="POST")

    def db_migrate(self, engine: str, name: str, sql: str, backup_first: bool = True, dry_run: bool = False, confirm: bool = True):
        return self.api_call("database", "migrate", {"engine": engine, "name": name, "sql": sql, "backup_first": backup_first, "dry_run": dry_run}, method="POST", confirm=confirm)

    def db_connection_info(self, engine: str, name: str):
        return self.api_call("database", "connection_info", {"engine": engine, "name": name}, method="GET")

    def iam_user_presets(self): return self.api_call("users", "presets", method="GET")
    def iam_set_scope(self, user_id: str, scope: dict, confirm: bool = True):
        body = dict(scope or {}, user_id=user_id)
        return self.api_call("users", "set_scope", body, method="POST", confirm=confirm)

    def ai_audit_list(self, limit: int = 50): return self.api_call("ai_audit", "list", {"limit": int(limit)}, method="GET")
    def ai_tools_catalog(self, query: str = "", limit: int = 50):
        body = {"limit": int(limit)}
        if query: body["query"] = query
        return self.api_call("ai_tools", "catalog", body, method="GET")

    def ai_tools_invoke(self, resource: str, action: str, params=None, confirm: bool = False):
        return self.api_call("ai_tools", "invoke", {"target_resource": resource, "target_action": action, "params": params or {}}, method="POST", confirm=confirm)

    def edition_info(self, public_url: str = "") -> dict:
        if public_url:
            base = _validate_base_url(public_url)
            req = urllib.request.Request(f"{base}/api/public/edition", headers={"Accept": "application/json"})
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as resp:
                return json.loads(resp.read(256 * 1024).decode("utf-8"))
        return self.api("/api/public/edition", method="GET")

    def cdn_config(self, public_url: str = "") -> dict:
        if public_url:
            base = _validate_base_url(public_url)
            req = urllib.request.Request(f"{base}/api/public/cdn-config", headers={"Accept": "application/json"})
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as resp:
                return json.loads(resp.read(256 * 1024).decode("utf-8"))
        return self.api("/api/public/cdn-config", method="GET")

    def runtime_state(self, public_url: str = "", license_key: str = "", hardware_id: str = "") -> dict:
        body = {}
        if license_key:
            body["license_key"] = license_key.strip()
        if hardware_id:
            body["hardware_id"] = hardware_id.strip()
        if public_url:
            base = _validate_base_url(public_url)
            if body:
                req = urllib.request.Request(
                    f"{base}/api/public/runtime-state",
                    data=json.dumps(body).encode("utf-8"),
                    headers={"Accept": "application/json", "Content-Type": "application/json"},
                    method="POST",
                )
            else:
                req = urllib.request.Request(f"{base}/api/public/runtime-state", headers={"Accept": "application/json"})
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as resp:
                return json.loads(resp.read(256 * 1024).decode("utf-8"))
        if body:
            return self.api("/api/public/runtime-state", method="POST", payload=body)
        return self.api("/api/public/runtime-state", method="GET")

    def local_ops(self, subcommand: str, *args, payload=None):
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}", subcommand):
            raise ValueError("Invalid local-ops subcommand")
        oz_bin = "/usr/bin/oz"
        if not Path(oz_bin).is_file():
            raise ValueError("/usr/bin/oz is not installed")
        inp = None if payload is None else (json.dumps(payload) if isinstance(payload, (dict, list)) else str(payload))
        r = subprocess.run([oz_bin, "--local-ops", subcommand, *map(str, args)], input=inp, capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise ValueError(r.stderr.strip() or f"local-ops {subcommand} failed with exit {r.returncode}")
        try:
            return json.loads(r.stdout)
        except json.JSONDecodeError:
            return {"ok": True, "output": r.stdout.strip()}

    def os(self) -> dict:
        release = {}
        for line in Path("/etc/os-release").read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                release[k] = v.strip("\"'")
        return release

    def license_path(self) -> str:
        return str(self.root / "addons" / f"license_{self.id}.key")


def main() -> int:
    c = Context()
    args = sys.argv[1:]
    if not args:
        raise ValueError("Expected helper operation")
    op = args[0]
    if op == "get": print(json.dumps(c.get(args[1]), ensure_ascii=False))
    elif op == "set":
        val = sys.stdin.read(1024 * 1024 + 1)
        if len(val) > 1024 * 1024: raise ValueError("Config value too large")
        c.set(args[1], json.loads(val))
    elif op == "os": print(json.dumps(c.os(), ensure_ascii=False))
    elif op == "shield-status": print(json.dumps(c.shield_status(), ensure_ascii=False))
    elif op == "lease-status": print(json.dumps(c.lease_status(), ensure_ascii=False))
    elif op == "health-json": print(json.dumps(c.health_json(), ensure_ascii=False))
    elif op == "edition": print(json.dumps(c.edition_info(args[1] if len(args) > 1 else ""), ensure_ascii=False))
    elif op == "cdn-config": print(json.dumps(c.cdn_config(args[1] if len(args) > 1 else ""), ensure_ascii=False))
    elif op == "runtime-state": print(json.dumps(c.runtime_state(args[1] if len(args) > 1 else "", args[2] if len(args) > 2 else "", args[3] if len(args) > 3 else ""), ensure_ascii=False))
    elif op == "t": print(c.t(args[1], args[2] if len(args) > 2 else None))
    elif op == "log": c.log(" ".join(args[1:]))
    elif op == "redis-ping": print(json.dumps(c.redis_ping(int(args[1]) if len(args) > 1 else 0), ensure_ascii=False))
    elif op == "db-preview": print(json.dumps(c.db_table_preview(args[1], args[2], args[3], int(args[4]) if len(args) > 4 else 20), ensure_ascii=False))
    elif op == "ai-audit": print(json.dumps(c.ai_audit_list(int(args[1]) if len(args) > 1 else 50), ensure_ascii=False))
    elif op == "paas-deploy":
        spec = json.loads(sys.stdin.read(1024 * 1024))
        print(json.dumps(c.paas_deploy(spec, dry_run="--confirm" not in args[1:], confirm="--confirm" in args[1:]), ensure_ascii=False))
    elif op == "mcp-tools":
        mc = c.mcp_client()
        mc.initialize()
        print(json.dumps(mc.list_tools(), ensure_ascii=False))
    elif op == "mcp-whoami":
        mc = c.mcp_client()
        mc.initialize()
        print(json.dumps(mc.whoami(), ensure_ascii=False))
    elif op == "mcp-call":
        mc = c.mcp_client()
        mc.initialize()
        raw = sys.stdin.read(1024 * 1024) if not sys.stdin.isatty() else ""
        payload = json.loads(raw) if raw.strip() else {}
        print(json.dumps(mc.call_tool(args[1], payload), ensure_ascii=False))
    elif op == "api-call":
        raw = sys.stdin.read(1024 * 1024) if not sys.stdin.isatty() else ""
        payload = json.loads(raw) if raw.strip() else None
        print(json.dumps(c.api_call(args[1], args[2], payload=payload, confirm="--confirm" in args[3:]), ensure_ascii=False))
    elif op == "local-ops":
        raw = sys.stdin.read(1024 * 1024) if not sys.stdin.isatty() else None
        print(json.dumps(c.local_ops(args[1], *args[2:], payload=raw), ensure_ascii=False))
    else:
        raise ValueError("Unknown helper operation: " + op)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, IndexError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print("[OZ SDK 6.0] " + str(exc), file=sys.stderr)
        sys.exit(1)
