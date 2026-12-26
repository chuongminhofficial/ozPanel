# =============================================================================
# OZPanel Developer SDK 6.0.0 — Manifest Validator (Schema 1 + MCP/IAM/Edition)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Validates manifest.json Schema 1 (100% backward-compatible with panel.sh) plus optional SDK 6.0 declarations."""

import json
import re
from pathlib import PurePosixPath

from . import EDITIONS, MAX_COUNT
from .catalog import RESERVED_MCP_NAMES, VALID_CATEGORIES, VALID_PLATFORM_DISTROS

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,46}[a-z0-9]$")
_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
_PERM_RE = re.compile(r"^[a-z][a-z0-9_.:-]{0,79}$")
_LOCALE_RE = re.compile(r"^[a-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$")
_RES_ACT_RE = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
_MCP_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{2,63}$")
_PLATFORM_RE = re.compile(
    r"^(" + "|".join(sorted(VALID_PLATFORM_DISTROS)) + r"):[0-9.]+$"
)
_HTTP_METHODS = frozenset(("GET", "POST", "PUT", "PATCH", "DELETE"))
_ARCHS = frozenset(("any", "x86_64", "aarch64", "amd64", "arm64"))
_HOOKS = frozenset(("install", "upgrade", "health", "rollback", "uninstall"))
_CORE_MCP_PREFIXES = ("oz_", "panel_")
_ALLOWED_ADDON_MCP_PREFIXES = ("oz_addon_", "addon_")


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def safe_name(value: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value or len(value) > 240:
        raise ValueError("Bad path")
    p = PurePosixPath(value)
    if (
        any(ord(c) < 32 or ord(c) == 127 for c in value)
        or p.is_absolute()
        or any(part in ("..", ".", "") for part in value.split("/"))
    ):
        raise ValueError("Unsafe path: " + value)
    return value


def slug(value: str) -> str:
    if not isinstance(value, str) or not _SLUG_RE.match(value):
        raise ValueError("Publisher must be 2–48 lowercase letters, digits, or hyphens")
    return value


def addon_id(value) -> str:
    if isinstance(value, bool):
        raise ValueError("ID must not be boolean")
    num = int(value)
    if not 1 <= num <= 999999:
        raise ValueError("ID out of range (1..999999)")
    return str(num)


def _check_api_routes(routes):
    if not isinstance(routes, dict):
        raise ValueError("api_routes must be an object")
    for res, actions in routes.items():
        if not isinstance(res, str) or not _RES_ACT_RE.match(res):
            raise ValueError(f"Invalid api_routes resource name: {res!r}")
        if res == "cli" or res.startswith("feature_"):
            raise ValueError(f"Reserved api_routes resource: {res}")
        if not isinstance(actions, dict) or not actions:
            raise ValueError(f"api_routes.{res} must be a non-empty object")
        for act, spec in actions.items():
            if not isinstance(act, str) or not _RES_ACT_RE.match(act):
                raise ValueError(f"Invalid api_routes action name: {res}.{act}")
            if not isinstance(spec, dict):
                raise ValueError(f"api_routes.{res}.{act} must be an object")
            method = str(spec.get("method", "POST")).upper()
            if method not in _HTTP_METHODS:
                raise ValueError(f"Invalid HTTP method in api_routes.{res}.{act}: {method}")
            perm = spec.get("permission", "")
            if not isinstance(perm, str) or not _PERM_RE.match(perm):
                raise ValueError(f"Invalid permission in api_routes.{res}.{act}")
            if "confirm" in spec and not isinstance(spec["confirm"], bool):
                raise ValueError(f"api_routes.{res}.{act}.confirm must be boolean")


def _check_mcp_tools(tools):
    if not isinstance(tools, list):
        raise ValueError("mcp_tools must be a list")
    seen = set()
    for idx, tool in enumerate(tools):
        if not isinstance(tool, dict):
            raise ValueError(f"mcp_tools[{idx}] must be an object")
        name = tool.get("name", "")
        if not isinstance(name, str) or not _MCP_NAME_RE.match(name):
            raise ValueError(f"Invalid mcp_tools[{idx}].name: {name!r}")
        if name in seen:
            raise ValueError(f"Duplicate mcp_tools name: {name}")
        seen.add(name)
        if name in RESERVED_MCP_NAMES:
            raise ValueError(f"mcp_tools name collides with built-in core tool: {name}")
        if name.startswith(_CORE_MCP_PREFIXES) and not name.startswith(_ALLOWED_ADDON_MCP_PREFIXES):
            raise ValueError(
                f"Third-party mcp_tools name {name!r} must use prefix 'oz_addon_' or 'addon_' instead of reserved 'oz_'/'panel_'"
            )
        for req_k in ("title", "description"):
            val = tool.get(req_k)
            if not isinstance(val, str) or not val.strip() or any(ord(c) < 32 for c in val):
                raise ValueError(f"mcp_tools[{idx}].{req_k} must be a non-empty single-line string")
        for opt_slug in ("resource", "action"):
            if opt_slug in tool and (not isinstance(tool[opt_slug], str) or not _RES_ACT_RE.match(tool[opt_slug])):
                raise ValueError(f"Invalid mcp_tools[{idx}].{opt_slug}")
        if "permission" in tool and (not isinstance(tool["permission"], str) or not _PERM_RE.match(tool["permission"])):
            raise ValueError(f"Invalid mcp_tools[{idx}].permission")
        for bfield in ("read_only", "destructive", "idempotent"):
            if bfield in tool and not isinstance(tool[bfield], bool):
                raise ValueError(f"mcp_tools[{idx}].{bfield} must be boolean")
        if "input_schema" in tool:
            sc = tool["input_schema"]
            if not isinstance(sc, dict) or sc.get("type") != "object":
                raise ValueError(f"mcp_tools[{idx}].input_schema must be an object with type='object'")
            if "properties" in sc and not isinstance(sc["properties"], dict):
                raise ValueError(f"mcp_tools[{idx}].input_schema.properties must be an object")


def check_manifest(m: dict, packed: bool = False) -> dict:
    if not isinstance(m, dict) or type(m.get("schema")) is not int or m.get("schema") != 1:
        raise ValueError("schema must be integer 1 (panel.sh compatible)")
    if isinstance(m.get("id"), bool) or not isinstance(m.get("id"), int):
        raise ValueError("id must be an integer")
    addon_id(m["id"])
    slug(m.get("publisher"))
    for key in ("version", "min_panel_version"):
        if not isinstance(m.get(key), str) or not _SEMVER_RE.match(m[key]):
            raise ValueError("Invalid " + key)
    for key in ("name", "entrypoint"):
        if not isinstance(m.get(key), str) or not m[key] or any(ord(c) < 32 for c in m[key]):
            raise ValueError("Invalid " + key)
    safe_name(m["entrypoint"])

    arches = m.get("architectures")
    if not isinstance(arches, list) or not arches or any(x not in _ARCHS for x in arches):
        raise ValueError("Invalid architectures")

    perms = m.get("permissions")
    if not isinstance(perms, list) or any(not isinstance(x, str) or not _PERM_RE.match(x) for x in perms):
        raise ValueError("permissions must be a list of valid scope strings")

    hooks = m.get("hooks", {})
    locales = m.get("locales", {})
    if not isinstance(hooks, dict) or not isinstance(locales, dict):
        raise ValueError("hooks/locales must be objects")
    for hk, hv in hooks.items():
        if hk not in _HOOKS:
            raise ValueError("Unknown hook: " + str(hk))
        safe_name(hv)
    for lk, lv in locales.items():
        if not _LOCALE_RE.match(lk):
            raise ValueError("Invalid locale key: " + str(lk))
        safe_name(lv)

    if "platforms" in m:
        plats = m["platforms"]
        if not isinstance(plats, list) or not plats or any(not isinstance(x, str) or not _PLATFORM_RE.match(x) for x in plats):
            raise ValueError("Invalid platforms list")

    if "category" in m:
        if not isinstance(m["category"], str) or m["category"] not in VALID_CATEGORIES:
            raise ValueError("Invalid category: " + str(m["category"]))

    if "gui_workbench" in m:
        gw = m["gui_workbench"]
        if not isinstance(gw, dict) or not isinstance(gw.get("actions", []), list):
            raise ValueError("Invalid gui_workbench")
        for act in gw.get("actions", []):
            if not isinstance(act, dict) or not isinstance(act.get("key"), str) or not isinstance(act.get("label"), str):
                raise ValueError("Invalid gui_workbench action entry")

    # SDK 6.0 optional backward-compatible fields
    if "editions" in m:
        eds = m["editions"]
        if not isinstance(eds, list) or not eds or any(e not in EDITIONS for e in eds):
            raise ValueError("editions must be a non-empty subset of ['freeware', 'freemium', 'enterprise']")

    if "iam_scopes" in m:
        isc = m["iam_scopes"]
        if not isinstance(isc, dict):
            raise ValueError("iam_scopes must be an object")
        if "required_features" in isc:
            rf = isc["required_features"]
            if not isinstance(rf, list) or any(isinstance(x, bool) or not isinstance(x, int) or not 1 <= x <= 46 for x in rf):
                raise ValueError("iam_scopes.required_features must contain integers 1..46")
        if "allow_destructive" in isc and not isinstance(isc["allow_destructive"], bool):
            raise ValueError("iam_scopes.allow_destructive must be boolean")
        if "scopes" in isc:
            sc_list = isc["scopes"]
            if not isinstance(sc_list, list) or any(not isinstance(x, str) or not _PERM_RE.match(x) for x in sc_list):
                raise ValueError("iam_scopes.scopes must be valid permission strings")

    if "api_routes" in m:
        _check_api_routes(m["api_routes"])

    if "mcp_tools" in m:
        _check_mcp_tools(m["mcp_tools"])

    if packed:
        files = m.get("files")
        if not isinstance(files, dict) or len(files) > MAX_COUNT:
            raise ValueError("Invalid file manifest")
        for name, digest in files.items():
            safe_name(name)
            if name in ("manifest.json", "manifest.sig") or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("Invalid file checksum/name: " + str(name))
        declared = [m["entrypoint"]] + list(hooks.values()) + list(locales.values())
        for name in declared:
            if name not in files:
                raise ValueError("Declared payload missing: " + name)

    return m
