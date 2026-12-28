#!/usr/bin/env bash
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Bash Runtime Helpers (v10.0.0 · MCP 2025-06-18)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
# Source this file from addon scripts; never auto-install packages on menu entry.

oz_require() {
    local name
    for name in "$@"; do
        command -v "$name" >/dev/null 2>&1 || { printf 'Missing tool: %s\n' "$name" >&2; return 1; }
    done
}
oz_confirm() {
    local reply
    read -r -p "${1:-Continue?} [y/N]: " reply && [[ "$reply" =~ ^[Yy]$ ]]
}
oz_menu() { printf '%s\n' "$@"; }
oz_is_gui_form() { [[ "${OZ_GUI_FORM:-0}" == "1" || "${OZ_GUI_INTERNAL:-0}" == "1" ]]; }

_oz_py() { python3 "${OZ_SDK_RELEASE:?}/lib/ozaddon.py" "$@"; }

oz_get() { _oz_py get "$1"; }
oz_set() { _oz_py set "$1"; }
oz_os() { _oz_py os; }
oz_shield_status() { _oz_py shield-status; }
oz_lease_status() { _oz_py lease-status; }
oz_health_json() { _oz_py health-json; }
oz_t() { _oz_py t "$@"; }
oz_log() { _oz_py log "$*"; }
oz_api_call() { _oz_py api-call "$@"; }
oz_local_ops() { _oz_py local-ops "$@"; }
oz_edition_info() { _oz_py edition "${1:-}"; }
oz_cdn_config() { _oz_py cdn-config "${1:-}"; }
oz_runtime_state() { _oz_py runtime-state "$@"; }

# Core API [31] resource wrappers
oz_webserver() { _oz_py api-call webserver "$@"; }
oz_database() { _oz_py api-call database "$@"; }
oz_db_preview() { _oz_py db-preview "$@"; }
oz_docker() { _oz_py api-call docker "$@"; }
oz_waf() { _oz_py api-call waf "$@"; }
oz_backup() { _oz_py api-call backup "$@"; }
oz_ai() { _oz_py api-call ai "$@"; }
oz_ai_audit() { _oz_py ai-audit "${1:-50}"; }
oz_redis_ping() { _oz_py redis-ping "${1:-0}"; }
oz_paas_deploy() { _oz_py paas-deploy "$@"; }

# MCP 2025-06-18 wrappers (requires OZ_API_BASE / OZPANEL_MCP_URL & OZ_API_TOKEN)
oz_mcp_tools() { _oz_py mcp-tools; }
oz_mcp_whoami() { _oz_py mcp-whoami; }
oz_mcp_call() { _oz_py mcp-call "$@"; }

# Extended v10.0.0 wrappers
oz_workspaces() { _oz_py api-call domains "$@"; }
oz_bimi() { _oz_py api-call mail "$@"; }
oz_security_posture() { _oz_py api-call ai security_posture "$@"; }
oz_gui_sso() { _oz_py api-call ai sso_generate --confirm; }
oz_license_path() { printf '%s/addons/license_%s.key\n' "${OZON_ROOT_DIR:-/etc/ozon}" "${OZ_ADDON_ID:?}"; }
oz_core_entitlement() { /usr/bin/oz --addon-entitlement "${OZ_ADDON_ID:?}"; }
