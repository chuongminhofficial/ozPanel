#!/usr/bin/env bash
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Native MCP Addon Example (ID 9010)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# =============================================================================
set -Eeuo pipefail
source "${OZ_SDK_RELEASE:?}/lib/ozaddon.sh"

_run_action() {
    local key="${1:-1}"
    case "$key" in
        1)
            oz_os
            ;;
        2)
            oz_shield_status
            ;;
        3)
            local note="${OZ_INPUT_NOTE:-SDK 6.0.0 Demo Check OK}"
            printf '%s' "$note" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))' | oz_set note
            oz_get note
            ;;
        *)
            printf '{"ok":false,"error":"Unknown action key: %s"}\n' "$key" >&2
            return 1
            ;;
    esac
}

if oz_is_gui_form; then
    _run_action "${OZ_ACTION_KEY:-1}"
    exit $?
fi

printf '=== %s (ID #%s · v%s) ===\n' "$(oz_t title)" "${OZ_ADDON_ID}" "${OZ_ADDON_VERSION}"
_run_action "${1:-1}"
