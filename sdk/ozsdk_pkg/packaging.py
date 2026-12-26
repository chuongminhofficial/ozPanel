# =============================================================================
# OZPanel Developer SDK 6.0.0 — Reproducible Packaging, Store Payload & SBOM v2
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Deterministic .ozaddon tar.gz packaging, legacy Bash bundles, Store SQL/JSON, and SBOM v2."""

import base64
import gzip
import hashlib
import io
import json
import shlex
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from . import (
    MAX_ARCHIVE,
    MAX_COUNT,
    MAX_FILE,
    MAX_TOTAL,
    OZONFS_VERSION,
    PANEL,
    SHIELD_ENGINE,
    SHIELD_STACK,
    VERSION,
)
from .audit import audit_project
from .crypto import atomic_write, no_symlinks, sign, verify_signature
from .manifest import addon_id, canonical, check_manifest, safe_name

_SKIP_DIRS = frozenset((".git", "dist", "__pycache__", "node_modules"))


def load_json(path, default=None):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def project_files(folder):
    root = Path(folder).resolve()
    m = check_manifest(load_json(root / "manifest.json"))
    files = {}
    total = 0
    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if any(part in _SKIP_DIRS for part in rel_parts):
            continue
        rel = p.relative_to(root).as_posix()
        if p.is_symlink():
            raise ValueError("Symlinks forbidden: " + rel)
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError("Only regular files allowed: " + rel)
        if rel in ("manifest.json", "manifest.sig"):
            continue
        safe_name(rel)
        if (p.name.startswith(".env") and p.name != ".env.example") or p.name in ("id_rsa", "id_ed25519") or p.name.endswith((".key", ".p12", ".pfx")):
            raise ValueError("Sensitive file forbidden in package: " + rel)
        if p.stat().st_size > MAX_FILE:
            raise ValueError("File exceeds 16 MiB limit: " + rel)
        data = p.read_bytes()
        total += len(data)
        if b"PRIVATE KEY-----" in data:
            raise ValueError("Private key material forbidden in package: " + rel)
        if total > MAX_TOTAL or len(files) >= MAX_COUNT:
            raise ValueError("Payload limits exceeded")
        if p.suffix == ".sh":
            subprocess.run(["bash", "-n", str(p)], check=True, capture_output=True)
        if rel in m.get("locales", {}).values():
            locale_doc = json.loads(data.decode("utf-8"))
            if not isinstance(locale_doc, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in locale_doc.items()):
                raise ValueError("Locale file must map strings to strings: " + rel)
        files[rel] = data
    m["files"] = {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}
    check_manifest(m, packed=True)
    return m, files


def archive_bytes(m: dict, files: dict, private_key=None) -> bytes:
    entries = dict(files)
    entries["manifest.json"] = canonical(m)
    if private_key:
        sig = sign(canonical(m), private_key)
        if len(sig) != 64:
            raise ValueError("Ed25519 signature must be 64 bytes")
        entries["manifest.sig"] = sig
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as tf:
        for name in sorted(entries):
            payload = entries[name]
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            info.mode = 0o700 if name.endswith(".sh") else 0o600
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            tf.addfile(info, io.BytesIO(payload))
    return gzip.compress(raw.getvalue(), mtime=0)


def unpack_archive(archive_path):
    p = Path(archive_path)
    if p.stat().st_size > MAX_ARCHIVE:
        raise ValueError("Compressed archive exceeds 24 MiB")
    data = {}
    total = 0
    with tarfile.open(p, "r:gz") as tf:
        for member in tf:
            name = safe_name(member.name)
            if not member.isfile() or name in data:
                raise ValueError("Duplicate or non-regular archive member: " + name)
            if member.size > MAX_FILE or member.size < 0 or len(data) >= MAX_COUNT + 2:
                raise ValueError("Archive member limit exceeded")
            total += member.size
            if total > MAX_TOTAL:
                raise ValueError("Uncompressed archive exceeds 64 MiB")
            content = tf.extractfile(member).read(MAX_FILE + 1)
            if len(content) != member.size:
                raise ValueError("Archive size mismatch: " + name)
            data[name] = content
    if "manifest.json" not in data:
        raise ValueError("Missing manifest.json in archive")
    m = check_manifest(json.loads(data["manifest.json"].decode("utf-8")), packed=True)
    expected = set(m["files"]) | {"manifest.json"} | ({"manifest.sig"} if "manifest.sig" in data else set())
    if set(data) != expected:
        raise ValueError("Unlisted or missing archive content")
    for name, digest in m["files"].items():
        if hashlib.sha256(data[name]).hexdigest() != digest:
            raise ValueError("Checksum mismatch: " + name)
    return m, data


def check_trust(m: dict, data: dict, root: Path, unsigned: bool = False) -> None:
    sig = data.get("manifest.sig")
    key = no_symlinks(root / "sdk-trust" / m["publisher"] / "public.pem")
    if not sig:
        if unsigned and not key.exists():
            return
        raise ValueError("Unsigned package: developer mode requires --allow-unsigned")
    if not key.is_file() or key.is_symlink():
        raise ValueError("Publisher not trusted: " + m["publisher"])
    verify_signature(canonical(m), sig, key)


def legacy_bundle(m: dict, archive: bytes, runtime_py: str) -> bytes:
    encoded = base64.b64encode(archive).decode("ascii")
    aid = addon_id(m["id"])
    rt = shlex.quote(runtime_py)
    return (
        "#!/usr/bin/env bash\nset -Eeuo pipefail\numask 077\n"
        f"runtime={rt}\n"
        '[ -f "$runtime" ] || { echo "Install SDK 6.0 runtime: python3 ozsdk.py runtime-install --confirm" >&2; exit 1; }\n'
        'work="$(mktemp -d)"\ntrap \'rm -rf -- "$work"\' EXIT\n'
        "base64 -d > \"$work/release.ozaddon\" <<'OZ_SIGNED_PACKAGE'\n"
        + encoded
        + "\nOZ_SIGNED_PACKAGE\n"
        'root="${OZON_ROOT_DIR:-/etc/ozon}"\n'
        'python3 "$runtime" --root "$root" verify "$work/release.ozaddon"\n'
        f'read -r -p "Install/upgrade SDK addon {aid} {m["version"]}? [y/N]: " answer\n'
        '[[ "$answer" =~ ^[Yy]$ ]] || exit 0\n'
        'python3 "$runtime" --root "$root" install "$work/release.ozaddon" --confirm --legacy\n'
        f'python3 "$runtime" --root "$root" run {aid}\n'
    ).encode("utf-8")


def pack_project(project_dir, out_path, private_key=None, legacy: bool = False, runtime_py: str = "/usr/local/lib/ozpanel/sdk/ozsdk.py") -> Path:
    m, files = project_files(project_dir)
    out = Path(out_path).absolute()
    project_root = Path(project_dir).resolve()
    try:
        rel = out.relative_to(project_root)
    except ValueError:
        rel = None
    if rel is not None and rel.parts[0] != "dist":
        raise ValueError("Place generated output under project/dist/ or outside the project")
    archive = archive_bytes(m, files, private_key)
    if len(archive) > MAX_ARCHIVE:
        raise ValueError("Compressed archive exceeds 24 MiB limit")
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "release.ozaddon"
        probe.write_bytes(archive)
        unpack_archive(probe)
    if legacy:
        if out.suffix != ".sh":
            raise ValueError("Legacy bundle output must end in .sh")
        if not private_key:
            raise ValueError("Legacy bundles require --private / --sign-key")
        payload = legacy_bundle(m, archive, runtime_py)
        subprocess.run(["bash", "-n"], input=payload, check=True, capture_output=True)
    else:
        payload = archive
    atomic_write(out, payload, 0o700 if legacy else 0o600)
    atomic_write(str(out) + ".sha256", f"{hashlib.sha256(payload).hexdigest()}  {out.name}\n", 0o644)
    return out


def catalog_row(source_path, url_str: str, author=None, company=None, size="N/A", license_name="Miễn phí", description="SDK addon") -> str:
    src = Path(source_path)
    m = project_files(src)[0] if src.is_dir() else unpack_archive(src)[0]
    u = urlsplit(url_str)
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.fragment or not u.path.endswith((".sh", ".bin", ".ozaddon")):
        raise ValueError("Catalog URL must be HTTPS ending in .sh, .bin, or .ozaddon")
    values = [
        str(m["id"]),
        m["name"],
        author or m["publisher"],
        company or m["publisher"],
        m["version"],
        time.strftime("%Y-%m-%d", time.gmtime()),
        size,
        license_name,
        description,
        url_str,
    ]
    if any("|" in v or any(ord(c) < 32 for c in v) for v in values):
        raise ValueError("Catalog fields must not contain pipes or control characters")
    return "|".join(values) + "\n"


def store_payload(source_path, download_url: str, cdn_url=None, author=None, distributor=None, size="18KB", license_type="Miễn phí (Free)", verify_api="none", description=None) -> dict:
    src = Path(source_path)
    m = project_files(src)[0] if src.is_dir() else unpack_archive(src)[0]
    for ustr in [download_url] + ([cdn_url] if cdn_url else []):
        u = urlsplit(ustr)
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.fragment or not u.path.endswith((".sh", ".bin", ".ozaddon")):
            raise ValueError("Store URL must be HTTPS ending in .sh, .bin, or .ozaddon")
    author_v = author or m["publisher"]
    dist_v = distributor or m["publisher"]
    desc_v = description or m["name"]
    effective_dl = cdn_url or download_url
    row = "|".join([str(m["id"]), m["name"], author_v, dist_v, m["version"], time.strftime("%Y-%m-%d", time.gmtime()), size, license_type, desc_v, effective_dl])

    def sql_q(val):
        return "NULL" if val is None else "'" + str(val).replace("'", "''") + "'"

    sql = (
        'INSERT INTO "addons" ("id", "name", "author", "distributor", "version", "file_size", "license_type", "verify_api", "download_url", "status", "cdn_url", "description") '
        f"VALUES ({int(m['id'])}, {sql_q(m['name'])}, {sql_q(author_v)}, {sql_q(dist_v)}, {sql_q(m['version'])}, {sql_q(size)}, {sql_q(license_type)}, {sql_q(verify_api)}, {sql_q(download_url)}, 'active', {sql_q(cdn_url)}, {sql_q(desc_v)}) "
        'ON CONFLICT ("id") DO UPDATE SET "name"=EXCLUDED."name", "author"=EXCLUDED."author", "distributor"=EXCLUDED."distributor", "version"=EXCLUDED."version", "file_size"=EXCLUDED."file_size", "license_type"=EXCLUDED."license_type", "verify_api"=EXCLUDED."verify_api", "download_url"=EXCLUDED."download_url", "cdn_url"=EXCLUDED."cdn_url", "description"=EXCLUDED."description", "status"=\'active\', "updated_at"=CURRENT_TIMESTAMP;'
    )
    return {
        "panel_baseline": PANEL,
        "sdk_version": VERSION,
        "redis_cache_key": "oz:store:v10",
        "admin_api_endpoint": "POST /api/admin/addons",
        "client_list_endpoint": "GET /api/client/addons/list",
        "admin_payload": {
            "id": int(m["id"]),
            "name": m["name"],
            "author": author_v,
            "distributor": dist_v,
            "version": m["version"],
            "file_size": size,
            "license_type": license_type,
            "verify_api": verify_api,
            "download_url": download_url,
            "cdn_url": cdn_url,
            "description": desc_v,
            "status": "active",
        },
        "catalog_row_10_fields": row,
        "postgres_upsert_sql": sql,
    }


def telemetry_payload(aid_val, action="install", addon_version="1.0.0", installation_id=None, ip="127.0.0.1") -> dict:
    aid = int(addon_id(aid_val))
    if action not in ("install", "uninstall"):
        raise ValueError("Telemetry action must be install or uninstall")
    inst = installation_id or ("inst_" + hashlib.sha256(f"{aid}:{addon_version}".encode()).hexdigest()[:24])
    shard = int(hashlib.sha256(f"{inst}:{aid}".encode()).hexdigest()[:8], 16) % 64
    return {
        "endpoint": "POST /api/client/addons/event",
        "tables": ["addon_events", "addon_totals", "addon_counter_shards", "addon_machine_usage"],
        "shard_index": shard,
        "payload": {
            "installation_id": inst,
            "addon_id": aid,
            "action": action,
            "ip_address": ip,
            "version": addon_version,
        },
    }


def generate_sbom(project_dir) -> dict:
    m, files = project_files(project_dir)
    audit_rep = audit_project(project_dir)
    return {
        "sbom_schema": "ozpanel.sdk.sbom/2",
        "generated_at": int(time.time()),
        "sdk_version": VERSION,
        "panel_baseline": PANEL,
        "ozonfs_version": OZONFS_VERSION,
        "shield_engine": SHIELD_ENGINE,
        "shield_stack": list(SHIELD_STACK),
        "addon": {
            "id": m["id"],
            "name": m["name"],
            "publisher": m["publisher"],
            "version": m["version"],
            "min_panel_version": m["min_panel_version"],
            "category": m.get("category", "general"),
            "editions": m.get("editions", ["freeware", "freemium", "enterprise"]),
            "iam_scopes": m.get("iam_scopes", {}),
            "architectures": m["architectures"],
            "permissions": m["permissions"],
            "platforms": m.get("platforms", ["all-37-profiles"]),
            "mcp_tools": [t["name"] for t in m.get("mcp_tools", [])],
            "api_routes": {r: list(a.keys()) for r, a in m.get("api_routes", {}).items()},
        },
        "files": [
            {"path": rel, "size": len(content), "sha256": hashlib.sha256(content).hexdigest()}
            for rel, content in sorted(files.items())
        ],
        "manifest_canonical_sha256": hashlib.sha256(canonical(m)).hexdigest(),
        "audit": audit_rep,
    }
