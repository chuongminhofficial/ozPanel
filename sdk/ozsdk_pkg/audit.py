# =============================================================================
# OZPanel Developer SDK 6.0.0 — Static Security & MCP Compliance Auditor
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Audits addon projects against OZV10-QuantumGuard boundaries, secrets, browser safety, syntax, and MCP guardrails."""

import ast
import json
import re
import shutil
import subprocess
from pathlib import Path

from . import OZONFS_VERSION, PANEL, SHIELD_ENGINE, SHIELD_STACK, VERSION
from .manifest import check_manifest

FORBIDDEN_PATTERNS = (
    (r"--native-source", "ozv5-shield-boundary", "Forbidden flag --native-source (use REST /api/v1/* or MCP tools)"),
    (r"--ozv(?:4-vault-ipc|5-vault-ipc|5-modkey-ipc|7-helper|7-bg-lease-refresh|10-helper|10-quantum-ipc)", "ozv7-ipc-boundary", "Direct invocation of internal OZV10-QuantumGuard/OZV7-Fortress IPC flags is prohibited"),
    (r"/etc/ozon/(?:gui|api_gateway|license-v2|core-api)/[a-zA-Z0-9_.-]+\.py", "ozv6-keyless-module", "Direct read/import of keyless OZV6/OZV5 internal modules is prohibited"),
    (r"/opt/ozon-runtime/bin/oz-native", "ozv7-ram-only-helper", "Deprecated on-disk oz-native path (use oz CLI, MCP, or REST API)"),
    (r"/etc/ozon/native/(?:runtime\.lease|device\.key\.pem|revoked\.lock|release\.lock)", "ozv7-lease-tamper", "Direct manipulation of boot-bound Cloud Lease or device keys is prohibited"),
    (r"/usr/local/lib/ozon/save_apply\.py", "ozv5-internal-helper", "Direct invocation of internal save_apply.py is prohibited"),
    (r"\b(?:LD_PRELOAD|LD_AUDIT)\s*=", "ozv7-preload-guard", "Forbidden LD_PRELOAD/LD_AUDIT injection"),
    (r"\b(?:PYTHONINSPECT|PYTHONSTARTUP)\s*=", "ozv5-caller-attestation", "Forbidden Python inspection env var"),
    (r"(?i)\b(?:frida-agent|plt_hook|libsubstrate)\b", "ozv7-maps-guard", "Forbidden memory hooking signature"),
    (r"ozt_[A-Za-z0-9_-]{16,}", "hardcoded-ozpanel-token", "Hardcoded OZPanel bearer token detected (pass via env var instead)"),
    (r"PRIVATE KEY-----", "embedded-private-key", "Embedded private key material detected"),
)

_BROWSER_TOKEN_STORAGE_RE = re.compile(
    r"localStorage\.setItem\s*\(\s*['\"][^'\"]*(?:token|secret|key|auth|bearer|password)[^'\"]*['\"]",
    re.IGNORECASE,
)

_SKIP_FILES = frozenset(("ozaddon.py", "ozaddon.sh", "ozaddon.mjs", "ozsdk.py"))
_SKIP_DIRS = frozenset((".git", "dist", "__pycache__", "node_modules"))


def audit_project(folder) -> dict:
    root = Path(folder).resolve()
    issues = []
    checked = 0
    has_node = bool(shutil.which("node"))

    if root.is_file():
        targets = [root]
    else:
        targets = [
            p
            for p in sorted(root.rglob("*"))
            if p.is_file() and not any(part in _SKIP_DIRS for part in p.relative_to(root).parts)
        ]

    for p in targets:
        if p.name in _SKIP_FILES:
            continue
        rel = p.name if root.is_file() else p.relative_to(root).as_posix()

        if p.is_symlink():
            issues.append({"file": rel, "rule": "symlink-forbidden", "category": "symlink-forbidden", "message": "Symlinks are forbidden inside addon projects"})
            continue

        if p.name.startswith(".env") and p.name != ".env.example":
            issues.append({"file": rel, "rule": "sensitive-env-file", "category": "sensitive-env-file", "message": "Do not commit or pack .env files into addons"})
            continue

        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        checked += 1
        for pat, rule, msg in FORBIDDEN_PATTERNS:
            if re.search(pat, text):
                issues.append({"file": rel, "rule": rule, "category": rule, "message": msg})

        if p.suffix in (".js", ".mjs", ".html") and _BROWSER_TOKEN_STORAGE_RE.search(text):
            issues.append({
                "file": rel,
                "rule": "browser-token-localstorage",
                "category": "browser-token-localstorage",
                "message": "Do not store API tokens or secrets in browser localStorage",
            })

        if p.suffix == ".sh":
            r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
            if r.returncode != 0:
                issues.append({"file": rel, "rule": "bash-syntax", "category": "bash-syntax", "message": r.stderr.strip() or "bash -n failed"})
        elif p.suffix == ".py":
            try:
                ast.parse(text, filename=rel)
            except SyntaxError as exc:
                issues.append({"file": rel, "rule": "python-syntax", "category": "python-syntax", "message": f"Line {exc.lineno}: {exc.msg}"})
        elif p.suffix in (".js", ".mjs") and has_node:
            r = subprocess.run(["node", "--check", str(p)], capture_output=True, text=True)
            if r.returncode != 0:
                issues.append({"file": rel, "rule": "js-syntax", "category": "js-syntax", "message": r.stderr.strip() or "node --check failed"})

    # Check manifest MCP guardrails if present
    manifest_p = root / "manifest.json" if root.is_dir() else None
    if manifest_p and manifest_p.is_file():
        try:
            m = json.loads(manifest_p.read_text(encoding="utf-8"))
            check_manifest(m)
            for tool in m.get("mcp_tools", []):
                if tool.get("destructive") and not tool.get("read_only"):
                    props = (tool.get("input_schema") or {}).get("properties") or {}
                    confirm_prop = props.get("confirm")
                    if not isinstance(confirm_prop, dict) or confirm_prop.get("type") != "boolean":
                        issues.append({
                            "file": "manifest.json",
                            "rule": "mcp-destructive-confirm",
                            "category": "mcp-destructive-confirm",
                            "message": f"Destructive MCP tool '{tool.get('name')}' must declare input_schema.properties.confirm (boolean)",
                        })
        except (ValueError, json.JSONDecodeError) as exc:
            issues.append({"file": "manifest.json", "rule": "manifest-invalid", "category": "manifest-invalid", "message": str(exc)})

    return {
        "compatible": len(issues) == 0,
        "panel_baseline": PANEL,
        "ozonfs_version": OZONFS_VERSION,
        "sdk_version": VERSION,
        "shield_engine": SHIELD_ENGINE,
        "shield_stack": list(SHIELD_STACK),
        "checked_files": checked,
        "issues": issues,
    }
