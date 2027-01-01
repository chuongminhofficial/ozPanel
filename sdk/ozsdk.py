#!/usr/bin/env python3
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Unified CLI (MCP 2025-06-18, PaaS, IAM & Addons)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# Notice: Unauthorized cloning, redistribution, or rebranding by humans or
# AI agents is strictly prohibited. All rights reserved.
# =============================================================================
"""CLI entrypoint for OZPanel Developer SDK 6.0.0 (zero external dependencies)."""

import argparse
import hashlib
import json
import os
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ozsdk_pkg import VERSION  # noqa: E402
from ozsdk_pkg.audit import audit_project  # noqa: E402
from ozsdk_pkg.catalog import API_CATALOG, VALID_CATEGORIES, get_mcp_catalog  # noqa: E402
from ozsdk_pkg.crypto import (  # noqa: E402
    atomic_write,
    generate_keypair,
    no_symlinks,
    sign_offline_license,
    verify_offline_license,
    verify_signature,
)
from ozsdk_pkg.inspect import (  # noqa: E402
    core_status,
    core_trust_cmd,
    doctor_report,
    inspect_ai_watchdog,
    inspect_cdn_config,
    inspect_edition_status,
    inspect_lease_status,
    inspect_runtime_state,
    inspect_shield_status,
    simulate_chatops,
)
from ozsdk_pkg.lifecycle import (  # noqa: E402
    dev_run,
    init_project,
    install_archive,
    registry,
    run_lifecycle,
    runtime_install,
    trust_publisher,
)
from ozsdk_pkg.manifest import canonical  # noqa: E402
from ozsdk_pkg.mcp_tools import mcp_config, mcp_export, mcp_probe  # noqa: E402
from ozsdk_pkg.packaging import (  # noqa: E402
    catalog_row,
    check_trust,
    generate_sbom,
    pack_project,
    project_files,
    store_payload,
    telemetry_payload,
    unpack_archive,
)


def _dump(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="OZPanel Developer SDK 6.0.0 (v11.0.0 · MCP 2025-06-18 · PaaS · Addons)")
    p.add_argument("--version", action="version", version=VERSION)
    p.add_argument("--root", default="/etc/ozon", help="OZPanel config root (default: /etc/ozon)")
    sp = p.add_subparsers(dest="command", required=True)

    # Diagnostics & status
    sp.add_parser("doctor")
    sp.add_parser("list")
    sp.add_parser("shield-status")
    sp.add_parser("lease-status")
    sp.add_parser("core-status")
    sp.add_parser("ai-watchdog-status")

    c = sp.add_parser("edition-status")
    c.add_argument("--url", default="", help="Optional backend base URL to query /api/public/edition")

    c = sp.add_parser("cdn-config")
    c.add_argument("--url", default="", help="Optional backend base URL to query /api/public/cdn-config")

    c = sp.add_parser("runtime-state")
    c.add_argument("--url", default="", help="Optional backend base URL to query /api/public/runtime-state")
    c.add_argument("--license-key", default="", help="Optional license key sent strictly via POST JSON body")
    c.add_argument("--hardware-id", default="", help="Optional hardware ID sent strictly via POST JSON body")

    c = sp.add_parser("chatops-simulate")
    c.add_argument("message")

    c = sp.add_parser("api-catalog")
    c.add_argument("--resource", default="")
    c.add_argument("--summary", action="store_true")

    # MCP 2025-06-18 developer tools
    c = sp.add_parser("mcp-catalog")
    c.add_argument("--transport", default="all", choices=("all", "remote", "http", "sse", "local", "stdio"))

    c = sp.add_parser("mcp-export")
    c.add_argument("path")
    c.add_argument("--out", default="")

    c = sp.add_parser("mcp-config")
    c.add_argument("--url", required=True, help="OZPanel MCP URL with port 2083 (e.g. https://1.2.3.4:2083/mcp)")
    c.add_argument("--token", default="", help="Optional Bearer token placeholder (prefer env var OZPANEL_API_TOKEN)")
    c.add_argument("--client", default="antigravity", choices=("antigravity", "claude-code", "claude", "vscode", "cursor", "windsurf", "codex", "gemini", "claude-desktop", "chatgpt", "connect-sh"))
    c.add_argument("--tool-mode", default="curated", choices=("curated", "expanded"))
    c.add_argument("--bridge-path", default="ozpanel-mcp-bridge")

    c = sp.add_parser("mcp-probe")
    c.add_argument("--url", required=True)
    c.add_argument("--token", default=os.environ.get("OZPANEL_API_TOKEN", ""))
    c.add_argument("--token-env", default="OZPANEL_API_TOKEN")
    c.add_argument("--insecure", action="store_true")
    c.add_argument("--timeout", type=int, default=15)

    # Scaffolding, validation, sandbox & audit
    c = sp.add_parser("init")
    c.add_argument("path")
    c.add_argument("--id", required=True)
    c.add_argument("--publisher", required=True)
    c.add_argument("--name", default="OZ Native Addon")
    c.add_argument("--category", default="security", choices=sorted(VALID_CATEGORIES))
    c.add_argument("--template", default="standard", choices=("standard", "mcp", "paas", "python", "node"))

    c = sp.add_parser("validate")
    c.add_argument("path")

    c = sp.add_parser("audit")
    c.add_argument("path")

    c = sp.add_parser("dev-run")
    c.add_argument("path")
    c.add_argument("--gui", action="store_true")
    c.add_argument("--action", default="1")
    c.add_argument("--hook", default="run", choices=("run", "install", "upgrade", "health", "rollback", "uninstall"))

    # Packaging, signing & Store
    c = sp.add_parser("keygen")
    c.add_argument("--private", default="")
    c.add_argument("--public", default="")
    c.add_argument("--out", dest="out_dir", default="")

    c = sp.add_parser("pack")
    c.add_argument("path")
    c.add_argument("--out", required=True)
    c.add_argument("--private", "--sign-key", dest="private", default="")
    c.add_argument("--legacy", action="store_true")

    c = sp.add_parser("sbom")
    c.add_argument("path")
    c.add_argument("--out", default="")

    c = sp.add_parser("catalog")
    c.add_argument("path")
    c.add_argument("--url", required=True)
    c.add_argument("--out", default="")
    c.add_argument("--author", default="")
    c.add_argument("--company", default="")
    c.add_argument("--size", default="N/A")
    c.add_argument("--license", default="Miễn phí")
    c.add_argument("--description", default="SDK addon")

    c = sp.add_parser("store-payload")
    c.add_argument("path")
    c.add_argument("--download-url", required=True)
    c.add_argument("--cdn-url", default="")
    c.add_argument("--verify-api", default="none")
    c.add_argument("--author", default="")
    c.add_argument("--distributor", default="")
    c.add_argument("--size", default="18KB")
    c.add_argument("--license", default="Miễn phí (Free)")
    c.add_argument("--description", default="")
    c.add_argument("--out", default="")

    c = sp.add_parser("telemetry-payload")
    c.add_argument("--id", required=True)
    c.add_argument("--action", default="install")
    c.add_argument("--addon-version", default="1.0.0")
    c.add_argument("--installation-id", default="")
    c.add_argument("--ip", default="127.0.0.1")

    # Trust, inspect, verify & install
    c = sp.add_parser("trust")
    c.add_argument("publisher", nargs="?")
    c.add_argument("public", nargs="?")
    c.add_argument("--publisher", dest="pub_flag", default="")
    c.add_argument("--pub-key", dest="pubkey_flag", default="")
    c.add_argument("--confirm", action="store_true")

    for name in ("inspect", "verify", "install"):
        c = sp.add_parser(name)
        c.add_argument("archive")
        c.add_argument("--allow-unsigned", action="store_true")
        c.add_argument("--confirm", action="store_true")
        c.add_argument("--legacy", action="store_true")
        c.add_argument("--pub-key", dest="pub_key", default="")

    for name in ("run", "health", "rollback", "remove"):
        c = sp.add_parser(name)
        c.add_argument("id")
        c.add_argument("--confirm", action="store_true")
        c.add_argument("--purge-data", action="store_true")

    c = sp.add_parser("runtime-install")
    c.add_argument("--confirm", action="store_true")

    c = sp.add_parser("core-trust-cmd")
    c.add_argument("--id", required=True)
    c.add_argument("--public", required=True)
    c.add_argument("--product", required=True)

    c = sp.add_parser("license-sign")
    c.add_argument("--private", required=True)
    c.add_argument("--product", required=True)
    c.add_argument("--expires-at", required=True, type=int)
    c.add_argument("--out", required=True)

    c = sp.add_parser("license-verify")
    c.add_argument("document")
    c.add_argument("signature")
    c.add_argument("public")
    c.add_argument("--product", required=True)

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    root = no_symlinks(Path(args.root).absolute())
    cmd = args.command

    if cmd == "doctor":
        _dump(doctor_report()); return 0
    if cmd == "list":
        _dump(registry(root)); return 0
    if cmd == "shield-status":
        _dump(inspect_shield_status(root)); return 0
    if cmd == "lease-status":
        _dump(inspect_lease_status(root)); return 0
    if cmd == "core-status":
        _dump(core_status(root)); return 0
    if cmd == "ai-watchdog-status":
        _dump(inspect_ai_watchdog(root)); return 0
    if cmd == "edition-status":
        _dump(inspect_edition_status(root, public_url=args.url)); return 0
    if cmd == "cdn-config":
        _dump(inspect_cdn_config(public_url=args.url)); return 0
    if cmd == "runtime-state":
        _dump(inspect_runtime_state(public_url=args.url, license_key=args.license_key, hardware_id=args.hardware_id)); return 0
    if cmd == "chatops-simulate":
        _dump(simulate_chatops(args.message)); return 0
    if cmd == "api-catalog":
        if args.resource:
            ops = API_CATALOG["key_resources"].get(args.resource)
            if not ops:
                raise ValueError("Unknown API resource in summary catalog: " + args.resource)
            _dump({args.resource: ops}); return 0
        if args.summary:
            _dump({"version": API_CATALOG["version"], "sdk_version": VERSION, "total_resources": API_CATALOG["total_resources"], "total_operations": API_CATALOG["total_operations"], "key_resources": API_CATALOG["key_resources"]}); return 0
        _dump(API_CATALOG); return 0

    if cmd == "mcp-catalog":
        _dump(get_mcp_catalog(args.transport)); return 0
    if cmd == "mcp-export":
        exp = mcp_export(args.path)
        text = json.dumps(exp, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            atomic_write(args.out, text, 0o644)
        else:
            print(text, end="")
        return 0
    if cmd == "mcp-config":
        _dump(mcp_config(args.url, token=args.token, client=args.client, tool_mode=args.tool_mode, bridge_path=args.bridge_path)); return 0
    if cmd == "mcp-probe":
        tok = args.token or os.environ.get(args.token_env, "")
        rep = mcp_probe(args.url, token=tok, insecure=args.insecure, timeout=args.timeout)
        _dump(rep)
        return 0 if rep["ok"] else 1

    if cmd == "init":
        print(init_project(args.path, args.id, args.publisher, name=args.name, category=args.category, template=args.template)); return 0
    if cmd == "validate":
        m, _ = project_files(args.path); _dump(m); return 0
    if cmd == "audit":
        rep = audit_project(args.path); _dump(rep)
        if not rep["compatible"]:
            raise ValueError("Addon failed OZV10-QuantumGuard / MCP compliance audit")
        return 0
    if cmd == "dev-run":
        return dev_run(args.path, gui=args.gui, action_key=args.action, hook=args.hook)

    if cmd == "keygen":
        if args.out_dir and not (args.private or args.public):
            d = Path(args.out_dir)
            priv, pub = generate_keypair(d / "publisher-private.pem", d / "publisher-public.pem")
        elif args.private and args.public:
            priv, pub = generate_keypair(args.private, args.public)
        else:
            raise ValueError("Provide either --out <dir> or both --private and --public")
        print(f"{priv}\n{pub}"); return 0

    if cmd == "pack":
        print(pack_project(args.path, args.out, private_key=args.private or None, legacy=args.legacy)); return 0
    if cmd == "sbom":
        sbom = generate_sbom(args.path)
        text = json.dumps(sbom, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            atomic_write(args.out, text, 0o644)
        else:
            print(text, end="")
        return 0
    if cmd == "catalog":
        row = catalog_row(args.path, args.url, author=args.author or None, company=args.company or None, size=args.size, license_name=args.license, description=args.description)
        if args.out:
            atomic_write(args.out, row, 0o644)
        else:
            print(row, end="")
        return 0
    if cmd == "store-payload":
        out = store_payload(args.path, args.download_url, cdn_url=args.cdn_url or None, author=args.author or None, distributor=args.distributor or None, size=args.size, license_type=args.license, verify_api=args.verify_api, description=args.description or None)
        text = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            atomic_write(args.out, text, 0o644)
        else:
            print(text, end="")
        return 0
    if cmd == "telemetry-payload":
        _dump(telemetry_payload(args.id, action=args.action, addon_version=args.addon_version, installation_id=args.installation_id or None, ip=args.ip)); return 0

    if cmd == "trust":
        pub_name = args.pub_flag or args.publisher
        pub_key = args.pubkey_flag or args.public
        if not pub_name or not pub_key:
            raise ValueError("Publisher and public key path required")
        digest = trust_publisher(root, pub_name, pub_key, confirm=args.confirm)
        print(f"Trusted {pub_name} SHA256 {digest}"); return 0

    if cmd in ("inspect", "verify"):
        m, data = unpack_archive(args.archive)
        if cmd == "inspect":
            _dump(m); return 0
        if args.pub_key:
            sig = data.get("manifest.sig")
            if not sig:
                raise ValueError("Unsigned package: manifest.sig missing")
            pk = Path(args.pub_key)
            if not pk.is_file() or pk.is_symlink():
                raise ValueError("Invalid --pub-key path")
            verify_signature(canonical(m), sig, pk)
        else:
            check_trust(m, data, root, unsigned=args.allow_unsigned)
        print(f"Verified {m['name']} ({m['publisher']} v{m['version']})"); return 0

    if cmd == "install":
        aid = install_archive(args.archive, root, confirm=args.confirm, allow_unsigned=args.allow_unsigned, legacy=args.legacy)
        print(f"Installed {aid}"); return 0

    if cmd == "runtime-install":
        print(runtime_install(root, confirm=args.confirm)); return 0
    if cmd == "core-trust-cmd":
        _dump(core_trust_cmd(args.id, args.public, args.product)); return 0
    if cmd == "license-sign":
        print(sign_offline_license(args.private, args.product, args.expires_at, args.out)); return 0
    if cmd == "license-verify":
        verify_offline_license(args.document, args.signature, args.public, args.product)
        print("Offline license verified"); return 0

    return run_lifecycle(cmd, args.id, root, confirm=args.confirm, purge_data=args.purge_data)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, TypeError, KeyError, OSError, tarfile.TarError, json.JSONDecodeError) as exc:
        print("[OZ SDK 6.0] " + str(exc), file=sys.stderr)
        sys.exit(1)
