#!/usr/bin/env python3
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Automated Unit & Integration Test Suite
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# =============================================================================
import contextlib
import importlib.util
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

SDK_DIR = Path(__file__).resolve().parent.parent
if str(SDK_DIR) not in sys.path:
    sys.path.insert(0, str(SDK_DIR))

from ozsdk_pkg import LEASE_TTL_SECONDS, MCP_DEFAULT_PROTOCOL, PANEL, SHIELD_ENGINE, VERSION  # noqa: E402
from ozsdk_pkg.audit import audit_project  # noqa: E402
from ozsdk_pkg.catalog import (  # noqa: E402
    FEATURE_GROUPS,
    LOCAL_STDIO_MCP_TOOLS,
    MCP_PROMPTS,
    MCP_RESOURCES,
    MCP_RESOURCE_TEMPLATES,
    OPENAPI_AI_PROFILE_OPS,
    REMOTE_MCP_TOOLS,
    get_mcp_catalog,
)
from ozsdk_pkg.crypto import generate_keypair, sign_offline_license, verify_offline_license  # noqa: E402
from ozsdk_pkg.inspect import inspect_lease_status  # noqa: E402
from ozsdk_pkg.lifecycle import (  # noqa: E402
    dev_run,
    init_project,
    install_archive,
    registry,
    run_lifecycle,
    trust_publisher,
)
from ozsdk_pkg.manifest import check_manifest  # noqa: E402
from ozsdk_pkg.mcp_tools import mcp_config, mcp_export, mcp_probe, normalize_mcp_url  # noqa: E402
from ozsdk_pkg.packaging import generate_sbom, pack_project, project_files, store_payload, unpack_archive  # noqa: E402

_spec = importlib.util.spec_from_file_location("ozaddon_v6", SDK_DIR / "lib" / "ozaddon.py")
ozaddon = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ozaddon)


class _MockMCPAndAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, code: int, obj: dict, headers=None):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if headers:
            for k, v in headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/.well-known/mcp.json":
            return self._json(200, {"name": "OZPanel MCP", "protocolVersion": "2025-06-18"})
        if self.path == "/api/public/edition":
            return self._json(200, {"edition": "freeware", "tier_badge": "Được tài trợ (Sponsored)"})
        if self.path == "/api/public/cdn-config":
            return self._json(200, {
                "ok": True,
                "config": {"mode": "raw", "primary_base_url": "https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main", "fallback_base_urls": ["https://usercontent.chgm.in/ozpanel"], "files": {}, "revision": 1},
                "resolved_files": {"install.sh": ["https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh"]},
                "install_command": "curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash",
            }, headers={"ETag": '"cdn-mock-1"'})
        if self.path == "/api/public/runtime-state":
            return self._json(200, {"ok": True, "edition": "freeware", "state_etag": "rts-mock-1", "license": {"present": False, "valid": False, "status": "none"}}, headers={"ETag": '"rts-mock-1"'})
        if self.path.startswith("/api/v1/cache/redis_ping"):
            return self._json(200, {"ok": True, "reply": "PONG"})
        if self.path.startswith("/api/v1/database/schema"):
            return self._json(200, {"ok": True, "tables": ["users"]})
        if self.path.startswith("/api/v1/users/presets"):
            return self._json(200, {"ok": True, "presets": ["app_developer", "viewer"]})
        if self.path.startswith("/api/v1/ai_audit/list"):
            return self._json(200, {"ok": True, "entries": []})
        return self._json(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        if self.path == "/api/public/runtime-state":
            has_key = bool(body.get("license_key"))
            return self._json(200, {
                "ok": True,
                "edition": "enterprise" if has_key else "freeware",
                "state_etag": "rts-mock-post",
                "license": {"present": has_key, "valid": has_key, "status": "active" if has_key else "none"},
            }, headers={"ETag": '"rts-mock-post"'})
        if self.path.startswith("/mcp"):
            method = body.get("method")
            rid = body.get("id", 1)
            if method == "initialize":
                return self._json(
                    200,
                    {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}}},
                    headers={"Mcp-Session-Id": "sess-test-123", "MCP-Protocol-Version": "2025-06-18"},
                )
            if method == "tools/list":
                return self._json(200, {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{"name": "oz_oneclick_deploy"}, {"name": "oz_discover_capabilities"}]}})
            if method == "resources/read":
                uri = (body.get("params") or {}).get("uri")
                if uri == "ozpanel://whoami":
                    return self._json(200, {"jsonrpc": "2.0", "id": rid, "result": {"contents": [{"uri": uri, "text": json.dumps({"actor": "tok_test", "role": "operator", "owner": "none", "iam_sandbox": {"restricted": False}})}]}})
            if method == "tools/call":
                name = (body.get("params") or {}).get("name")
                return self._json(200, {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"ok": True, "tool": name})}]}})
            return self._json(400, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "unknown method"}})
        if self.path.startswith("/api/v1/paas/deploy"):
            return self._json(200, {"ok": True, "dry_run": bool(body.get("dry_run"))})
        return self._json(404, {"error": "not found"})


class SDKv6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key_tmp = tempfile.TemporaryDirectory()
        cls.priv, cls.pub = generate_keypair(
            Path(cls.key_tmp.name) / "publisher-private.pem",
            Path(cls.key_tmp.name) / "publisher-public.pem",
        )
        cls.server = HTTPServer(("127.0.0.1", 0), _MockMCPAndAPIHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls.key_tmp.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / "ozon"
        self.root.mkdir()
        (self.root / "version.json").write_text(json.dumps({"version": PANEL}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_constants_and_catalog_counts(self):
        self.assertEqual(VERSION, "6.0.0")
        self.assertEqual(PANEL, "11.0.0")
        self.assertEqual(SHIELD_ENGINE, "OZV10-QuantumGuard")
        self.assertEqual(MCP_DEFAULT_PROTOCOL, "2025-06-18")
        self.assertEqual(LEASE_TTL_SECONDS, 43200)
        self.assertEqual(len(REMOTE_MCP_TOOLS), 23)
        self.assertEqual(len(LOCAL_STDIO_MCP_TOOLS), 21)
        self.assertEqual(len(MCP_RESOURCES), 8)
        self.assertEqual(len(MCP_RESOURCE_TEMPLATES), 5)
        self.assertEqual(len(MCP_PROMPTS), 13)
        self.assertEqual(len(OPENAPI_AI_PROFILE_OPS), 30)
        self.assertEqual(len(FEATURE_GROUPS), 46)
        cat = get_mcp_catalog("all")
        self.assertEqual(len(cat["remote_tools"]), 23)
        self.assertEqual(len(cat["local_stdio_tools"]), 21)

    def test_manifest_schema1_mcp_collision_and_validation(self):
        m, _ = project_files(SDK_DIR / "examples" / "mcp-addon")
        self.assertEqual(m["schema"], 1)
        self.assertEqual(m["id"], 9010)
        bad = dict(m, mcp_tools=[{"name": "oz_domain_manage", "title": "Bad", "description": "Collides"}])
        with self.assertRaises(ValueError):
            check_manifest(bad)
        bad_prefix = dict(m, mcp_tools=[{"name": "oz_custom_thing", "title": "Bad", "description": "Wrong prefix"}])
        with self.assertRaises(ValueError):
            check_manifest(bad_prefix)
        bad_ed = dict(m, editions=["invalid"])
        with self.assertRaises(ValueError):
            check_manifest(bad_ed)

    def test_audit_catches_leaked_token_localstorage_and_missing_confirm(self):
        proj = self.base / "audit-proj"
        init_project(proj, 9055, "audit-pub", name="Audit Test", template="mcp")
        (proj / "bin" / "leak.js").write_text(
            "const t = 'ozt_1234567890abcdef123456';\nlocalStorage.setItem('api_token', t);\n",
            encoding="utf-8",
        )
        m = json.loads((proj / "manifest.json").read_text(encoding="utf-8"))
        m["mcp_tools"].append({
            "name": "oz_addon_audit_del",
            "title": "Delete Something",
            "description": "Missing confirm schema",
            "destructive": True,
            "read_only": False,
            "input_schema": {"type": "object", "properties": {}},
        })
        (proj / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
        rep = audit_project(proj)
        self.assertFalse(rep["compatible"])
        cats = {item["category"] for item in rep["issues"]}
        self.assertIn("hardcoded-ozpanel-token", cats)
        self.assertIn("browser-token-localstorage", cats)
        self.assertIn("mcp-destructive-confirm", cats)

    def test_full_lifecycle_sign_verify_install_upgrade_rollback_remove(self):
        proj = self.base / "lc-proj"
        init_project(proj, 9022, "lc-studio", name="LC Addon", template="mcp")
        self.assertTrue(audit_project(proj)["compatible"])
        pkg1 = pack_project(proj, self.base / "lc_v1.ozaddon", private_key=self.priv)
        pkg1_b = pack_project(proj, self.base / "lc_v1b.ozaddon", private_key=self.priv)
        self.assertEqual(pkg1.read_bytes(), pkg1_b.read_bytes())  # reproducible archive
        trust_publisher(self.root, "lc-studio", self.pub, confirm=True)

        with patch("ozsdk_pkg.lifecycle.os_release", return_value={"ID": "ubuntu", "VERSION_ID": "24.04"}):
            install_archive(pkg1, self.root, confirm=True)
            self.assertEqual(registry(self.root)["9022"]["version"], "1.0.0")
            self.assertEqual(run_lifecycle("run", "9022", self.root), 0)
            self.assertEqual(run_lifecycle("health", "9022", self.root), 0)

            m = json.loads((proj / "manifest.json").read_text(encoding="utf-8"))
            m["version"] = "1.1.0"
            (proj / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
            pkg2 = pack_project(proj, self.base / "lc_v2.ozaddon", private_key=self.priv)
            install_archive(pkg2, self.root, confirm=True)
            self.assertEqual(registry(self.root)["9022"]["version"], "1.1.0")
            run_lifecycle("rollback", "9022", self.root, confirm=True)
            self.assertEqual(registry(self.root)["9022"]["version"], "1.0.0")
            run_lifecycle("remove", "9022", self.root, confirm=True, purge_data=True)
            self.assertNotIn("9022", registry(self.root))

    def test_dev_run_and_demo_package_verify(self):
        rc = dev_run(SDK_DIR / "examples" / "mcp-addon", gui=True, action_key="1")
        self.assertEqual(rc, 0)
        m, _ = unpack_archive(SDK_DIR / "dist" / "addon_9010.ozaddon")
        self.assertEqual(m["id"], 9010)
        self.assertEqual(m["publisher"], "oz-demo")

    def test_mcp_export_config_and_sbom_v2(self):
        exp = mcp_export(SDK_DIR / "examples" / "mcp-addon")
        self.assertEqual(exp["schema"], "ozpanel.mcp.export/1")
        self.assertIn("addon_oz_demo", exp["routes_patch"]["resources"])
        self.assertIn("oz_cap_addon_oz_demo__status", exp["expanded_mode_tools"])
        self.assertEqual(len(exp["mcp_tools"]), 2)

        self.assertEqual(normalize_mcp_url("https://1.2.3.4:2083"), "https://1.2.3.4:2083/mcp")
        self.assertEqual(normalize_mcp_url("https://1.2.3.4:2083/mcp"), "https://1.2.3.4:2083/mcp")
        self.assertEqual(normalize_mcp_url("https://1.2.3.4.nip.io:2083", "expanded"), "https://1.2.3.4.nip.io:2083/mcp?mode=expanded")
        for client in ("antigravity", "claude-code", "vscode", "cursor", "windsurf", "codex", "gemini", "claude-desktop", "chatgpt", "connect-sh"):
            cfg = mcp_config("https://1.2.3.4:2083/mcp", client=client)
            self.assertIn("client", cfg)
            self.assertIn(":2083", json.dumps(cfg))

        sbom = generate_sbom(SDK_DIR / "examples" / "mcp-addon")
        self.assertEqual(sbom["sbom_schema"], "ozpanel.sdk.sbom/2")
        self.assertTrue(sbom["audit"]["compatible"])

    def test_live_mock_mcp_probe_and_python_clients(self):
        rep = mcp_probe(self.base_url, token="tok-mock-123")
        self.assertTrue(rep["ok"], rep)
        self.assertEqual(rep["protocol_version"], "2025-06-18")
        self.assertTrue(rep["session_id_received"])
        self.assertEqual(rep["tool_count"], 2)
        self.assertEqual(rep["whoami"]["actor"], "tok_test")

        mc = ozaddon.MCPClient(url=self.base_url, token="tok-mock-123")
        mc.initialize()
        self.assertEqual(mc.session_id, "sess-test-123")
        self.assertEqual(len(mc.list_tools()), 2)
        self.assertEqual(mc.whoami()["actor"], "tok_test")
        call_res = mc.call_tool("oz_oneclick_deploy", {"dry_run": True})
        self.assertIn("oz_oneclick_deploy", call_res["content"][0]["text"])

        with patch.dict(os.environ, {"OZ_ADDON_ID": "9010", "OZ_ADDON_DATA": str(self.base / "data"), "OZ_API_BASE": self.base_url, "OZ_API_TOKEN": "tok-mock-123", "OZON_ROOT_DIR": str(self.root)}):
            ctx = ozaddon.Context()
            self.assertEqual(ctx.edition_info()["edition"], "freeware")
            self.assertEqual(ctx.cdn_config()["config"]["mode"], "raw")
            self.assertEqual(ctx.runtime_state()["state_etag"], "rts-mock-1")
            self.assertTrue(ctx.runtime_state(license_key="OZP-AAAA-BBBB-CCCC")["license"]["valid"])
            self.assertEqual(ctx.redis_ping()["reply"], "PONG")
            self.assertEqual(ctx.db_schema("postgresql", "app_db")["tables"], ["users"])
            self.assertTrue(ctx.paas_deploy({"domain": "a.example.com"}, dry_run=True)["dry_run"])
            self.assertIn("app_developer", ctx.iam_user_presets()["presets"])
            self.assertEqual(ctx.ai_audit_list()["entries"], [])

    def test_lease_little_endian_and_offline_license_and_store(self):
        ndir = self.root / "native"
        ndir.mkdir()
        now = int(time.time())
        exp = now + 43200
        (ndir / "runtime.lease").write_bytes((b"A" * 32) + struct.pack("<Q", exp) + (b"B" * 32))
        ls = inspect_lease_status(self.root, now=now)
        self.assertTrue(ls["sealed"])
        self.assertEqual(ls["ttl_remaining"], 43200)

        lic = sign_offline_license(self.priv, "demo-addon", now + 3600, self.base / "lic.json")
        verify_offline_license(lic, str(lic) + ".sig", self.pub, "demo-addon")

        sp = store_payload(SDK_DIR / "examples" / "mcp-addon", "https://example.com/addon_9010.ozaddon")
        self.assertEqual(sp["redis_cache_key"], "oz:store:v10")
        self.assertEqual(len(sp["catalog_row_10_fields"].split("|")), 10)

    def test_bash_and_node_esm_runtimes(self):
        sh_res = subprocess.run(["bash", "-n", str(SDK_DIR / "lib" / "ozaddon.sh")], capture_output=True, text=True)
        self.assertEqual(sh_res.returncode, 0, sh_res.stderr)
        if not shutil.which("node"):
            self.skipTest("node not installed")
        mjs_url = (SDK_DIR / "lib" / "ozaddon.mjs").resolve().as_uri()
        script = f"""
import {{ OzPanelClient, OzMCPClient, normalizeMcpUrl }} from {json.dumps(mjs_url)};
if (normalizeMcpUrl('https://1.2.3.4.nip.io') !== 'https://1.2.3.4.nip.io/mcp') process.exit(11);
const api = new OzPanelClient({{ baseUrl: {json.dumps(self.base_url)}, token: 'tok-mock-123' }});
const ed = await api.editionInfo();
const cdn = await api.cdnConfig();
const rts = await api.runtimeState();
const rtsLic = await api.runtimeState({{ licenseKey: 'OZP-AAAA-BBBB-CCCC', hardwareId: 'hwid-test-123' }});
const rp = await api.redisPing(0);
const dep = await api.paasDeploy({{ domain: 'a.example.com' }}, {{ dryRun: true }});
if (ed.edition !== 'freeware' || cdn.config.mode !== 'raw' || rts.state_etag !== 'rts-mock-1' || !rtsLic.license.valid || rp.reply !== 'PONG' || !dep.dry_run) process.exit(12);
const mcp = new OzMCPClient({{ url: {json.dumps(self.base_url)}, token: 'tok-mock-123' }});
const init = await mcp.initialize();
const who = await mcp.whoami();
const tools = await mcp.listTools();
if (init.protocolVersion !== '2025-06-18' || !mcp.sessionId || who.actor !== 'tok_test' || tools.length !== 2) process.exit(13);
console.log('NODE_ESM_OK');
"""
        nr = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, timeout=15)
        self.assertEqual(nr.returncode, 0, nr.stdout + nr.stderr)
        self.assertIn("NODE_ESM_OK", nr.stdout)


if __name__ == "__main__":
    unittest.main()
