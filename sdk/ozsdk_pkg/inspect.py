# =============================================================================
# OZPanel Developer SDK 6.0.0 — System, Shield, Lease & Edition Inspector
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Inspects host doctor status, OZV10-QuantumGuard, 72-byte lease, core status, AI watchdog, and edition."""

import hashlib
import json
import os
import re
import shlex
import shutil
import struct
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

from . import (
    CORE_PROTOCOL,
    EDITION,
    LEASE_BYTES,
    LEASE_TTL_SECONDS,
    MCP_DEFAULT_PROTOCOL,
    OZONFS_VERSION,
    PANEL,
    RELEASE_PRODUCT,
    SHIELD_ENGINE,
    SHIELD_STACK,
    VERSION,
)
from .catalog import API_CATALOG, LOCAL_STDIO_MCP_TOOLS, PLATFORM_ROWS, REMOTE_MCP_TOOLS
from .crypto import crypto_backend, verify_ed25519_public_pem
from .lifecycle import registry
from .manifest import addon_id
from .packaging import load_json


def _unpack_lease_expiry(raw_slice: bytes, now_ts: int) -> int:
    le_val = struct.unpack("<Q", raw_slice)[0]
    be_val = struct.unpack(">Q", raw_slice)[0]
    max_plausible = now_ts + 86400 * 3650
    if 1_600_000_000 <= le_val <= max_plausible:
        return le_val
    if 1_600_000_000 <= be_val <= max_plausible:
        return be_val
    return le_val


def inspect_lease_status(root: Path, now=None) -> dict:
    lease_path = Path(root) / "native" / "runtime.lease"
    boot_id = None
    try:
        boot_id = Path("/proc/sys/kernel/random/boot_id").read_text(encoding="utf-8").strip()
    except OSError:
        pass
    now_ts = int(time.time() if now is None else now)
    base = {
        "present": lease_path.is_file(),
        "valid_size": False,
        "sealed": False,
        "protocol": "ozv10-quantumguard/1",
        "expected_bytes": LEASE_BYTES,
        "actual_bytes": 0,
        "expires_at": None,
        "ttl_remaining": 0,
        "lease_ttl_policy_seconds": LEASE_TTL_SECONDS,
        "expired": True,
        "boot_id": boot_id,
    }
    if not lease_path.is_file():
        return base
    raw = lease_path.read_bytes()
    base["actual_bytes"] = len(raw)
    if len(raw) == LEASE_BYTES:
        exp = _unpack_lease_expiry(raw[32:40], now_ts)
        base.update(
            valid_size=True,
            expires_at=exp,
            ttl_remaining=max(0, int(exp - now_ts)),
            expired=now_ts > exp,
            sealed=now_ts <= exp,
        )
    return base


def inspect_shield_status(root: Path) -> dict:
    oz_bin = Path(os.environ.get("OZ_LAUNCHER_EXE", "/usr/bin/oz"))
    native_elf = False
    if oz_bin.is_file():
        try:
            native_elf = oz_bin.read_bytes()[:4] == b"\x7fELF"
        except OSError:
            pass
    ndir = Path(root) / "native"
    device_id = None
    if (ndir / "device.json").is_file():
        try:
            device_id = load_json(ndir / "device.json", {}).get("device_id")
        except Exception:
            pass
    preload = Path("/etc/ld.so.preload")
    ld_clean = not (preload.exists() and (preload.is_symlink() or preload.stat().st_size > 0))
    client_py = Path(root) / "core-api" / "client.py"
    client_sig = False
    if client_py.is_file():
        try:
            client_sig = b"# OZV5-SIG:" in client_py.read_bytes()
        except OSError:
            pass
    vdoc = load_json(Path(root) / "version.json", {}) if (Path(root) / "version.json").is_file() else {}
    return {
        "sdk_version": VERSION,
        "panel_baseline": PANEL,
        "ozonfs_version": OZONFS_VERSION,
        "installed_version": vdoc.get("version", PANEL),
        "shield_engine": SHIELD_ENGINE,
        "shield_stack": list(SHIELD_STACK),
        "core_client_protocol": CORE_PROTOCOL,
        "release_product": RELEASE_PRODUCT,
        "mcp_default_protocol": MCP_DEFAULT_PROTOCOL,
        "mcp_remote_tools": len(REMOTE_MCP_TOOLS),
        "mcp_local_stdio_tools": len(LOCAL_STDIO_MCP_TOOLS),
        "launcher_path": str(oz_bin),
        "native_elf_launcher": native_elf,
        "device_enrolled": (ndir / "enrolled").is_file(),
        "device_id": device_id,
        "device_revoked": (ndir / "revoked.lock").is_file(),
        "release_pub_pinned": (ndir / "release.pub.pem").is_file(),
        "client_py_ozv5_signed": client_sig,
        "ram_only_helper": not Path("/opt/ozon-runtime/bin/oz-native").exists(),
        "ld_preload_clean": ld_clean,
        "lease": inspect_lease_status(Path(root)),
    }


def doctor_report() -> dict:
    try:
        backend = crypto_backend()
    except ValueError:
        backend = "unavailable (install OpenSSL 3+ or python3-cryptography)"
    return {
        "sdk_version": VERSION,
        "panel_compatibility": PANEL,
        "ozonfs_version": OZONFS_VERSION,
        "shield_engine": SHIELD_ENGINE,
        "shield_stack": list(SHIELD_STACK),
        "core_client_protocol": CORE_PROTOCOL,
        "edition": EDITION,
        "supported_os_profiles": len(PLATFORM_ROWS),
        "mcp_default_protocol": MCP_DEFAULT_PROTOCOL,
        "mcp_remote_tools": len(REMOTE_MCP_TOOLS),
        "mcp_local_stdio_tools": len(LOCAL_STDIO_MCP_TOOLS),
        "api_resources": API_CATALOG["total_resources"],
        "api_operations": API_CATALOG["total_operations"],
        "python": sys.version.split()[0],
        "bash": shutil.which("bash"),
        "node": shutil.which("node"),
        "openssl": shutil.which("openssl"),
        "package_manager": shutil.which("dnf" if EDITION == "el" else "apt-get"),
        "signature_backend": backend,
        "permissions_enforced": False,
    }


def core_status(root: Path) -> dict:
    vdoc = load_json(root / "version.json", {}) if (root / "version.json").is_file() else {}
    mail_domains = []
    if (root / "mail/domains.list").is_file():
        mail_domains = [ln.split("|")[0] for ln in (root / "mail/domains.list").read_text(errors="ignore").splitlines() if "|" in ln]
    internal_records = []
    rec_dir = root / "addons/.internal/records"
    if rec_dir.is_dir():
        for rp in sorted(rec_dir.glob("*.json")):
            try:
                internal_records.append(load_json(rp, {}))
            except Exception:
                pass
    sh = inspect_shield_status(root)
    return {
        "sdk_version": VERSION,
        "panel_baseline": PANEL,
        "ozonfs_version": OZONFS_VERSION,
        "installed_version": vdoc.get("version", PANEL),
        "shield_engine": SHIELD_ENGINE,
        "core_client_protocol": CORE_PROTOCOL,
        "native_enrolled": sh["device_enrolled"],
        "device_revoked": sh["device_revoked"],
        "lease_sealed": sh["lease"]["sealed"],
        "lease_ttl_remaining": sh["lease"]["ttl_remaining"],
        "root": str(root),
        "gui_configured": (root / "gui/config.json").is_file(),
        "api_configured": any((root / p).is_file() for p in ("api/routes.json", "api_gateway/routes.json", "api_gateway/hosting_core.py")),
        "mail_domains": mail_domains,
        "installed_addons": list(registry(root).keys()),
        "internal_addons": [r.get("id") for r in internal_records if r.get("id")],
        "quarantined_addons": [r.get("id") for r in internal_records if r.get("status") == "quarantined"],
    }


def core_trust_cmd(aid_val, pub_path, product: str) -> dict:
    aid = int(addon_id(aid_val))
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", product):
        raise ValueError("Invalid product identifier")
    raw = verify_ed25519_public_pem(pub_path)
    pub = Path(pub_path).resolve()
    return {
        "addon_id": aid,
        "product": product,
        "public_key_sha256": hashlib.sha256(raw).hexdigest(),
        "commands": {
            "core_trust": f"sudo /usr/bin/oz --addon-license-trust {aid} {shlex.quote(str(pub))} {shlex.quote(product)} --confirm",
            "core_import": f"sudo /usr/bin/oz --addon-license-import {aid} /path/to/license.json /path/to/license.json.sig",
            "core_check": f"sudo /usr/bin/oz --addon-entitlement {aid}",
        },
    }


def inspect_ai_watchdog(root: Path) -> dict:
    st_dir = Path(root) / "ai_assistant" / "state"
    cursors = load_json(st_dir / "log_cursors.json", {}) if (st_dir / "log_cursors.json").is_file() else {}
    reported = load_json(st_dir / "reported_signatures.json", {}) if (st_dir / "reported_signatures.json").is_file() else {}
    skills = load_json(Path(root) / "ai_assistant" / "skills_registry.json", []) if (Path(root) / "ai_assistant" / "skills_registry.json").is_file() else []
    return {
        "panel_version": PANEL,
        "sdk_version": VERSION,
        "incremental_log_cursor_enabled": True,
        "dedup_ttl_seconds": 21600,
        "tracked_logs": list(cursors.keys()),
        "active_suppressed_signatures": len(reported) if isinstance(reported, dict) else 0,
        "registered_open_skills": len(skills) if isinstance(skills, list) else 0,
    }


def inspect_edition_status(root: Path, public_url: str = "") -> dict:
    if public_url:
        base = public_url.rstrip("/")
        if not base.startswith("https://") and not base.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]")):
            raise ValueError("Edition URL must use HTTPS or loopback HTTP")
        req = urllib.request.Request(f"{base}/api/public/edition", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read(256 * 1024).decode("utf-8"))
    marker_file = Path(root) / "edition.json"
    if marker_file.is_file():
        return load_json(marker_file, {})
    return {
        "edition": "freeware",
        "tier_badge": "Được tài trợ (Sponsored)",
        "source": "default-local",
        "note": "Pass --url https://your-backend to query live /api/public/edition.",
    }


def _validate_public_base(public_url: str) -> str:
    base = str(public_url or "").strip().rstrip("/")
    if not base.startswith("https://") and not base.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]")):
        raise ValueError("Backend URL must use HTTPS or loopback HTTP")
    return base


def inspect_cdn_config(public_url: str = "") -> dict:
    if public_url:
        base = _validate_public_base(public_url)
        req = urllib.request.Request(f"{base}/api/public/cdn-config", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read(256 * 1024).decode("utf-8"))
    raw_base = "https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main"
    fallback = "https://usercontent.chgm.in/ozpanel"
    return {
        "ok": True,
        "source": "default-local",
        "config": {
            "schema_version": 1,
            "mode": "raw",
            "primary_base_url": raw_base,
            "fallback_base_urls": [fallback],
            "files": {},
            "revision": 1,
        },
        "install_command": f"curl -fsSL {raw_base}/install.sh | sudo bash",
        "note": "Pass --url https://your-backend to query live /api/public/cdn-config.",
    }


def inspect_runtime_state(public_url: str = "", license_key: str = "", hardware_id: str = "") -> dict:
    if public_url:
        base = _validate_public_base(public_url)
        if license_key or hardware_id:
            payload = {}
            if license_key:
                payload["license_key"] = license_key.strip()
            if hardware_id:
                payload["hardware_id"] = hardware_id.strip()
            req = urllib.request.Request(
                f"{base}/api/public/runtime-state",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Accept": "application/json", "Content-Type": "application/json"},
                method="POST",
            )
        else:
            req = urllib.request.Request(f"{base}/api/public/runtime-state", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read(256 * 1024).decode("utf-8"))
    return {
        "ok": True,
        "source": "default-local",
        "edition": "freeware",
        "license": {"present": False, "valid": False, "status": "none"},
        "note": "Pass --url https://your-backend (and optional --license-key / --hardware-id via POST body) to query live /api/public/runtime-state.",
    }


def simulate_chatops(message: str) -> dict:
    raw = str(message or "").strip()
    low = raw.lower()
    asc = "".join(c for c in unicodedata.normalize("NFD", low) if unicodedata.category(c) != "Mn").replace("đ", "d")
    doms = re.findall(r"\b([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+)\b", low)
    dom = doms[0] if doms else ""
    if "deploy" in asc or "trien khai" in asc:
        return {"handled": True, "intent": "ONECLICK_FULLSTACK_DEPLOY", "function_ids": [2, 3, 4, 14, 19, 22], "domain": dom, "mcp_tool": "oz_oneclick_deploy", "endpoint": "POST /api/v1/paas/deploy"}
    if any(k in asc for k in ("xoa ban ghi", "xoa dns")) and "cloudflare" in asc:
        return {"handled": True, "intent": "CLOUDFLARE_DNS_ONLY_DELETE", "function_ids": [2, 29, 38], "domain": dom, "preserves_local_vhost": True, "endpoint": "POST /api/v1/cloudflare/delete_records"}
    if "sso" in asc:
        target = "database" if any(x in asc for x in ("db", "database", "csdl")) else ("webmail" if "mail" in asc else ("gui" if "gui" in asc else "ozonfs"))
        return {"handled": True, "intent": "ONE_CLICK_SSO_LINK", "sso_target": target, "domain": dom, "endpoint": "POST /api/v1/ai/sso_generate"}
    if any(k in asc for k in ("backup", "sao luu", "restore")):
        return {"handled": True, "intent": "OZONBACKUP_ENTERPRISE", "function_ids": [37], "domain": dom, "mcp_tool": "oz_backup_manage", "endpoint": "POST /api/v1/backup/create"}
    if "redis" in asc:
        return {"handled": True, "intent": "REDIS_KV_MANAGE", "function_ids": [19], "mcp_tool": "oz_redis_manage", "endpoint": "GET /api/v1/cache/redis_ping"}
    if "docker" in asc:
        return {"handled": True, "intent": "DOCKER_PAAS", "function_ids": [10], "mcp_tool": "oz_docker_manage", "endpoint": "GET /api/v1/docker/containers"}
    return {"handled": True, "intent": "AGENTIC_46_DISPATCH", "function_ids": [32], "domain": dom, "mcp_tool": "oz_panel_workflow", "endpoint": "POST /api/v1/ai/chatops"}
