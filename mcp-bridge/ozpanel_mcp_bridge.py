#!/usr/bin/env python3
"""
OZPanel v11.0.0 — Zero-Dependency Remote MCP Bridge (stdio <-> Streamable HTTP / Legacy SSE)
Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
Open-Source Component — Licensed under the MIT License (see mcp-bridge/LICENSE).
Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM

Lets any stdio-only MCP client (Claude Desktop, older CLI agents, IDEs) connect securely
to a remote OZPanel API Gateway MCP endpoint (`/mcp` or `/mcp/sse`).

Diagnostics are strictly written to stderr so stdout carries only valid JSON-RPC 2.0 frames.
Requires Python 3.8+ standard library only.
"""

import argparse
import json
import os
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request


def log_err(msg: str) -> None:
    sys.stderr.write(f"[ozpanel-mcp-bridge] {msg}\n")
    sys.stderr.flush()


class StdioIO:
    """Reads/writes JSON-RPC 2.0 messages using either newline-delimited or Content-Length framing."""

    def __init__(self) -> None:
        self._in = sys.stdin.buffer
        self._out = sys.stdout.buffer
        self._lock = threading.Lock()
        self.last_framed = False

    def read_message(self):
        while True:
            first = self._in.readline()
            if not first:
                return None, False
            stripped = first.strip()
            if not stripped:
                continue
            if stripped.lower().startswith(b"content-length:"):
                try:
                    length = int(stripped.split(b":", 1)[1].strip())
                except ValueError:
                    log_err("Invalid Content-Length header")
                    continue
                if length < 0 or length > 8 * 1024 * 1024:
                    log_err(f"Rejected out-of-range Content-Length: {length}")
                    continue
                while True:
                    hdr = self._in.readline()
                    if not hdr or hdr in (b"\r\n", b"\n"):
                        break
                payload = self._in.read(length)
                if len(payload) != length:
                    return None, True
                self.last_framed = True
                return payload, True
            self.last_framed = False
            return stripped, False

    def write_raw(self, raw: bytes, framed=None) -> None:
        data = raw.strip()
        if not data:
            return
        use_framed = self.last_framed if framed is None else framed
        with self._lock:
            if use_framed:
                header = f"Content-Length: {len(data)}\r\n\r\n".encode("ascii")
                self._out.write(header + data)
            else:
                self._out.write(data + b"\n")
            self._out.flush()

    def write_error(self, req_id, code: int, message: str, framed=None) -> None:
        if req_id is None:
            return
        obj = {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}
        self.write_raw(json.dumps(obj, ensure_ascii=False).encode("utf-8"), framed=framed)


def parse_req_id(payload: bytes):
    try:
        obj = json.loads(payload.decode("utf-8"))
        if isinstance(obj, dict) and "id" in obj and obj["id"] is not None:
            return obj["id"]
    except Exception:
        pass
    return None


def make_ssl_context(insecure: bool):
    if insecure:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx
    return None


import base64


class AuthProvider:
    """Universal auth provider: Bearer token (--token / --token-env), OAuth 2.1 client_credentials, or HTTP Basic."""
    def __init__(self, url: str, token: str = "", basic_auth: str = "", oauth_client_id: str = "", oauth_client_secret: str = "", oauth_token_url: str = "", oauth_scope: str = "*", ssl_ctx=None) -> None:
        self.url = url
        self.token = (token or "").strip()
        self.basic_auth = (basic_auth or "").strip()
        self.oauth_client_id = (oauth_client_id or "").strip()
        self.oauth_client_secret = (oauth_client_secret or "").strip()
        self.oauth_scope = (oauth_scope or "*").strip() or "*"
        self.ssl_ctx = ssl_ctx
        if oauth_token_url:
            self.oauth_token_url = oauth_token_url.strip()
        else:
            pu = urllib.parse.urlsplit(url)
            self.oauth_token_url = urllib.parse.urlunsplit((pu.scheme, pu.netloc, "/oauth/token", "", ""))
        self._oauth_access_token = ""
        self._oauth_expires_at = 0.0
        self._lock = threading.Lock()

    def is_oauth(self) -> bool:
        return bool(self.oauth_client_id and self.oauth_client_secret)

    def _fetch_oauth_token(self) -> str:
        payload = json.dumps({
            "grant_type": "client_credentials",
            "client_id": self.oauth_client_id,
            "client_secret": self.oauth_client_secret,
            "scope": self.oauth_scope,
        }).encode("utf-8")
        req = urllib.request.Request(
            self.oauth_token_url,
            data=payload,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20, context=self.ssl_ctx) as resp:
            obj = json.loads(resp.read().decode("utf-8", "ignore") or "{}")
            tok = str(obj.get("access_token") or "").strip()
            if not tok:
                raise RuntimeError(f"OAuth token response missing access_token: {obj}")
            exp = float(obj.get("expires_in") or 3600)
            self._oauth_access_token = tok
            self._oauth_expires_at = time.time() + max(30.0, exp - 60.0)
            return tok

    def invalidate(self) -> None:
        with self._lock:
            self._oauth_access_token = ""
            self._oauth_expires_at = 0.0

    def header_value(self, force_refresh: bool = False) -> str:
        if self.is_oauth():
            with self._lock:
                if force_refresh or not self._oauth_access_token or time.time() >= self._oauth_expires_at:
                    self._fetch_oauth_token()
                return f"Bearer {self._oauth_access_token}"
        if self.token:
            return f"Bearer {self.token}"
        if self.basic_auth:
            raw = self.basic_auth if ":" in self.basic_auth else f"ozpanel:{self.basic_auth}"
            enc = base64.b64encode(raw.encode("utf-8")).decode("ascii")
            return f"Basic {enc}"
        return ""


class StreamableHTTPBridge:
    def __init__(self, url: str, token: str, tool_mode: str, client_hint: str, insecure: bool, stdio: StdioIO, auth_provider: AuthProvider = None) -> None:
        self.url = url.strip()
        self.token = token.strip()
        self.tool_mode = tool_mode.strip()
        self.client_hint = client_hint.strip() or "ozpanel-mcp-bridge"
        self.ssl_ctx = make_ssl_context(insecure)
        self.stdio = stdio
        self.session_id = ""
        self.protocol_version = ""

    def _headers(self, extra=None) -> dict:
        h = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "X-AI-Client": self.client_hint,
        }
        if self.tool_mode:
            h["X-MCP-Tool-Mode"] = self.tool_mode
        auth_val = self.auth_provider.header_value()
        if auth_val:
            h["Authorization"] = auth_val
        if self.session_id:
            h["Mcp-Session-Id"] = self.session_id
        if self.protocol_version:
            h["MCP-Protocol-Version"] = self.protocol_version
        if extra:
            h.update(extra)
        return h

    def send(self, payload: bytes, framed: bool):
        """Returns 'ok', 'fallback_sse', or 'error'."""
        req_id = parse_req_id(payload)
        req = urllib.request.Request(self.url, data=payload, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120, context=self.ssl_ctx) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    self.session_id = sid.strip()
                status = getattr(resp, "status", 200)
                if status in (202, 204):
                    return "ok"
                ct = (resp.headers.get("Content-Type") or "").lower()
                raw = resp.read()
                if "text/event-stream" in ct:
                    self._emit_sse_body(raw, framed)
                else:
                    self._track_protocol_version(raw)
                    self.stdio.write_raw(raw, framed=framed)
                return "ok"
        except urllib.error.HTTPError as he:
            body = b""
            try:
                body = he.read()
            except Exception:
                pass
            if he.code == 401 and self.auth_provider.is_oauth():
                try:
                    self.auth_provider.invalidate()
                    retry_req = urllib.request.Request(self.url, data=payload, headers=self._headers(), method="POST")
                    with urllib.request.urlopen(retry_req, timeout=120, context=self.ssl_ctx) as r2:
                        sid2 = r2.headers.get("Mcp-Session-Id")
                        if sid2:
                            self.session_id = sid2.strip()
                        raw2 = r2.read()
                        if "text/event-stream" in (r2.headers.get("Content-Type") or "").lower():
                            self._emit_sse_body(raw2, framed)
                        else:
                            self._track_protocol_version(raw2)
                            self.stdio.write_raw(raw2, framed=framed)
                        return "ok"
                except Exception as rexc:
                    log_err(f"OAuth 401 retry failed: {rexc}")
            if he.code in (404, 405) and not self.session_id:
                log_err(f"Streamable HTTP returned {he.code}; candidate for legacy SSE fallback")
                return "fallback_sse"
            detail = body.decode("utf-8", "ignore").strip()[:400] or str(he.reason)
            log_err(f"HTTP {he.code}: {detail}")
            self.stdio.write_error(req_id, -32000, f"HTTP {he.code}: {detail}", framed=framed)
            return "error"
        except Exception as exc:
            log_err(f"HTTP request failed: {exc}")
            self.stdio.write_error(req_id, -32603, f"Remote MCP connection error: {exc}", framed=framed)
            return "error"

    def _track_protocol_version(self, raw: bytes) -> None:
        try:
            obj = json.loads(raw.decode("utf-8"))
            pv = obj.get("result", {}).get("protocolVersion") if isinstance(obj, dict) else None
            if isinstance(pv, str) and pv:
                self.protocol_version = pv
        except Exception:
            pass

    def _emit_sse_body(self, raw: bytes, framed: bool) -> None:
        data_lines = []
        for line in raw.decode("utf-8", "ignore").splitlines():
            if not line.strip():
                if data_lines:
                    joined = "\n".join(data_lines).strip()
                    if joined:
                        self._track_protocol_version(joined.encode("utf-8"))
                        self.stdio.write_raw(joined.encode("utf-8"), framed=framed)
                    data_lines = []
                continue
            if line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
        if data_lines:
            joined = "\n".join(data_lines).strip()
            if joined:
                self._track_protocol_version(joined.encode("utf-8"))
                self.stdio.write_raw(joined.encode("utf-8"), framed=framed)

    def close(self) -> None:
        if not self.session_id:
            return
        req = urllib.request.Request(self.url, headers=self._headers(), method="DELETE")
        try:
            with urllib.request.urlopen(req, timeout=5, context=self.ssl_ctx):
                pass
        except Exception:
            pass


class LegacySSEBridge:
    def __init__(self, url: str, token: str, tool_mode: str, client_hint: str, insecure: bool, stdio: StdioIO, auth_provider: AuthProvider = None) -> None:
        self.sse_url = self._derive_sse_url(url)
        self.token = token.strip()
        self.tool_mode = tool_mode.strip()
        self.client_hint = client_hint.strip() or "ozpanel-mcp-bridge"
        self.ssl_ctx = make_ssl_context(insecure)
        self.stdio = stdio
        self.post_url = ""
        self.ready = threading.Event()
        self.stop_event = threading.Event()
        self._thread = None

    @staticmethod
    def _derive_sse_url(url: str) -> str:
        u = url.strip()
        parsed = urllib.parse.urlsplit(u)
        path = parsed.path.rstrip("/")
        if path.endswith("/sse"):
            return u
        if path.endswith("/mcp"):
            new_path = path + "/sse"
        elif path == "":
            new_path = "/mcp/sse"
        else:
            new_path = path + "/sse"
        return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, new_path, parsed.query, parsed.fragment))

    def _headers(self, accept: str, content_type: str = "") -> dict:
        h = {"Accept": accept, "X-AI-Client": self.client_hint}
        if self.tool_mode:
            h["X-MCP-Tool-Mode"] = self.tool_mode
        auth_val = self.auth_provider.header_value()
        if auth_val:
            h["Authorization"] = auth_val
        if content_type:
            h["Content-Type"] = content_type
        return h

    def start(self, timeout: float = 15.0) -> bool:
        self._thread = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()
        return self.ready.wait(timeout=timeout) and bool(self.post_url)

    def _listen(self) -> None:
        req = urllib.request.Request(self.sse_url, headers=self._headers("text/event-stream"), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=3600, context=self.ssl_ctx) as resp:
                event_type = "message"
                data_lines = []
                while not self.stop_event.is_set():
                    raw_line = resp.readline()
                    if not raw_line:
                        break
                    line = raw_line.decode("utf-8", "ignore").rstrip("\r\n")
                    if not line:
                        if data_lines:
                            data = "\n".join(data_lines).strip()
                            if event_type == "endpoint" and data:
                                cand_url = urllib.parse.urljoin(self.sse_url, data)
                                base_p = urllib.parse.urlsplit(self.sse_url)
                                cand_p = urllib.parse.urlsplit(cand_url)
                                if cand_p.scheme == base_p.scheme and cand_p.netloc.lower() == base_p.netloc.lower():
                                    self.post_url = cand_url
                                else:
                                    log_err(f"Rejected cross-origin SSE endpoint event: {cand_url}")
                                    self.post_url = ""
                                self.ready.set()
                            elif event_type == "message" and data:
                                self.stdio.write_raw(data.encode("utf-8"))
                        event_type = "message"
                        data_lines = []
                        continue
                    if line.startswith(":"):
                        continue
                    if line.startswith("event:"):
                        event_type = line[6:].strip() or "message"
                    elif line.startswith("data:"):
                        data_lines.append(line[5:].lstrip())
        except Exception as exc:
            if not self.stop_event.is_set():
                log_err(f"SSE stream error ({self.sse_url}): {exc}")
        finally:
            self.ready.set()

    def send(self, payload: bytes, framed: bool) -> None:
        req_id = parse_req_id(payload)
        if not self.post_url:
            self.stdio.write_error(req_id, -32603, "SSE endpoint not ready", framed=framed)
            return
        req = urllib.request.Request(
            self.post_url,
            data=payload,
            headers=self._headers("application/json, text/event-stream", "application/json"),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120, context=self.ssl_ctx) as resp:
                status = getattr(resp, "status", 200)
                if status in (202, 204):
                    return
                body = resp.read().strip()
                if body:
                    # Server normally pushes result on SSE stream; emit only if JSON-RPC body returned inline.
                    try:
                        parsed = json.loads(body.decode("utf-8"))
                        if isinstance(parsed, dict) and parsed.get("jsonrpc") == "2.0" and ("result" in parsed or "error" in parsed):
                            self.stdio.write_raw(body, framed=framed)
                    except Exception:
                        pass
        except urllib.error.HTTPError as he:
            detail = ""
            try:
                detail = he.read().decode("utf-8", "ignore").strip()[:300]
            except Exception:
                pass
            log_err(f"SSE POST HTTP {he.code}: {detail or he.reason}")
            self.stdio.write_error(req_id, -32000, f"HTTP {he.code}: {detail or he.reason}", framed=framed)
        except Exception as exc:
            log_err(f"SSE POST failed: {exc}")
            self.stdio.write_error(req_id, -32603, f"SSE POST error: {exc}", framed=framed)

    def close(self) -> None:
        self.stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)


def verify_remote(url: str, token: str, tool_mode: str, client_hint: str, insecure: bool, auth_provider: AuthProvider = None) -> int:
    ctx = make_ssl_context(insecure)
    hdrs = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "X-AI-Client": client_hint or "ozpanel-mcp-bridge-verify",
    }
    if tool_mode:
        hdrs["X-MCP-Tool-Mode"] = tool_mode
    ap_obj = auth_provider or AuthProvider(url, token=token, ssl_ctx=ctx)
    auth_val = ap_obj.header_value()
    if auth_val:
        hdrs["Authorization"] = auth_val

    def rpc(payload: dict, sid: str = "", pv: str = ""):
        h = dict(hdrs)
        if sid:
            h["Mcp-Session-Id"] = sid
        if pv:
            h["MCP-Protocol-Version"] = pv
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=h, method="POST")
        with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
            nsid = (resp.headers.get("Mcp-Session-Id") or sid).strip()
            raw = resp.read().decode("utf-8", "ignore").strip()
            if "text/event-stream" in (resp.headers.get("Content-Type") or "").lower():
                data_lines = [ln[5:].lstrip() for ln in raw.splitlines() if ln.startswith("data:")]
                raw = data_lines[-1] if data_lines else "{}"
            return json.loads(raw or "{}"), nsid

    t0 = time.time()
    try:
        init_r, sid = rpc({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": client_hint or "verify", "version": "1.0"}},
        })
        pv = str((init_r.get("result") or {}).get("protocolVersion") or "2025-06-18")
        tools_r, _ = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, sid, pv)
        tools = ((tools_r.get("result") or {}).get("tools")) or []
        tmpls_r, _ = rpc({"jsonrpc": "2.0", "id": 3, "method": "resources/templates/list", "params": {}}, sid, pv)
        tmpls = ((tmpls_r.get("result") or {}).get("resourceTemplates")) or []
        ms = int((time.time() - t0) * 1000)
        if sid:
            try:
                dh = dict(hdrs); dh["Mcp-Session-Id"] = sid
                urllib.request.urlopen(urllib.request.Request(url, headers=dh, method="DELETE"), timeout=5, context=ctx).close()
            except Exception:
                pass
        print(json.dumps({
            "ok": True,
            "url": url,
            "protocolVersion": pv,
            "toolCount": len(tools),
            "resourceTemplateCount": len(tmpls),
            "latencyMs": ms,
            "toolsSample": [t.get("name") for t in tools[:10] if isinstance(t, dict)],
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"ok": False, "url": url, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="OZPanel v11.0.0 Remote MCP stdio bridge (Streamable HTTP + Legacy SSE)")
    ap.add_argument("--url", default=os.environ.get("OZPANEL_MCP_URL", ""), help="Remote MCP URL (e.g. https://panel.example.com/mcp)")
    ap.add_argument("--token", default="", help="OZPanel Bearer API Token (prefer --token-env or OZPANEL_API_TOKEN)")
    ap.add_argument("--token-env", default="OZPANEL_API_TOKEN", help="Environment variable holding the Bearer API Token (default: OZPANEL_API_TOKEN)")
    ap.add_argument("--basic-auth", default=os.environ.get("OZPANEL_BASIC_AUTH", ""), help="Optional HTTP Basic credentials (user:token)")
    ap.add_argument("--oauth-client-id", default=os.environ.get("OZPANEL_OAUTH_CLIENT_ID", ""), help="OAuth 2.1 Client ID for client_credentials grant")
    ap.add_argument("--oauth-client-secret", default=os.environ.get("OZPANEL_OAUTH_CLIENT_SECRET", ""), help="OAuth 2.1 Client Secret (or OZPanel API token)")
    ap.add_argument("--oauth-token-url", default=os.environ.get("OZPANEL_OAUTH_TOKEN_URL", ""), help="OAuth 2.1 token endpoint (default: <origin>/oauth/token)")
    ap.add_argument("--oauth-scope", default=os.environ.get("OZPANEL_OAUTH_SCOPE", "*"), help="OAuth 2.1 requested scopes (default: *)")
    ap.add_argument("--tool-mode", default=os.environ.get("OZPANEL_MCP_TOOL_MODE", ""), help="Optional X-MCP-Tool-Mode: curated or expanded")
    ap.add_argument("--client", default=os.environ.get("OZPANEL_AI_CLIENT", "ozpanel-mcp-bridge"), help="Optional X-AI-Client header value")
    ap.add_argument("--transport", choices=("auto", "http", "sse"), default="auto", help="Transport mode (default: auto)")
    ap.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification (development only)")
    ap.add_argument("--verify", action="store_true", help="Verify remote MCP initialize + tools/list + resource templates and exit")
    args = ap.parse_args()

    url = args.url.strip()
    if not url:
        log_err("Missing --url or OZPANEL_MCP_URL environment variable")
        return 2
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        log_err(f"Invalid remote MCP URL: {url}")
        return 2
    if parsed.path in ("", "/"):
        url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, "/mcp", parsed.query, parsed.fragment))

    resolved_token = (args.token or os.environ.get(args.token_env, "") or os.environ.get("OZPANEL_API_TOKEN", "")).strip()
    ssl_ctx = build_ssl_context(args.insecure)
    auth_provider = AuthProvider(
        url,
        token=resolved_token,
        basic_auth=args.basic_auth,
        oauth_client_id=args.oauth_client_id,
        oauth_client_secret=args.oauth_client_secret,
        oauth_token_url=args.oauth_token_url,
        oauth_scope=args.oauth_scope,
        ssl_ctx=ssl_ctx,
    )
    if args.verify:
        return verify_remote(url, resolved_token, args.tool_mode.strip(), args.client.strip(), args.insecure, auth_provider=auth_provider)

    stdio = StdioIO()
    if args.transport == "sse":
        sse = LegacySSEBridge(url, resolved_token, args.tool_mode, args.client, args.insecure, stdio, auth_provider=auth_provider)
        if not sse.start():
            log_err(f"Failed to establish legacy SSE session at {sse.sse_url}")
            return 1
        try:
            while True:
                payload, framed = stdio.read_message()
                if payload is None:
                    break
                sse.send(payload, framed)
        finally:
            time.sleep(0.05)
            sse.close()
        return 0

    http_bridge = StreamableHTTPBridge(url, resolved_token, args.tool_mode, args.client, args.insecure, stdio, auth_provider=auth_provider)
    sse_bridge = None
    try:
        while True:
            payload, framed = stdio.read_message()
            if payload is None:
                break
            if sse_bridge is not None:
                sse_bridge.send(payload, framed)
                continue
            status = http_bridge.send(payload, framed)
            if status == "fallback_sse" and args.transport == "auto":
                log_err("Switching transparently to legacy SSE transport...")
                sse_bridge = LegacySSEBridge(url, resolved_token, args.tool_mode, args.client, args.insecure, stdio, auth_provider=auth_provider)
                if not sse_bridge.start():
                    req_id = parse_req_id(payload)
                    stdio.write_error(req_id, -32603, f"Failed both Streamable HTTP and SSE at {url}", framed=framed)
                    return 1
                sse_bridge.send(payload, framed)
    finally:
        if sse_bridge is not None:
            time.sleep(0.05)
            sse_bridge.close()
        http_bridge.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
