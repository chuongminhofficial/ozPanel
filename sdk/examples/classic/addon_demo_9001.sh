#!/usr/bin/env bash
# =============================================================================
# OZPanel v10.0.0 — Classic Single-File Addon Example (SDK 6.0.0 Compatible)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
set -Eeuo pipefail

ACTION="${OZ_ACTION_KEY:-1}"
case "$ACTION" in
    1)
        printf '{"ok":true,"addon":"classic-demo-9001","panel":"10.0.0","sdk":"6.0.0","gui":%s}\n' \
            "$([[ "${OZ_GUI_FORM:-0}" == "1" ]] && echo true || echo false)"
        ;;
    2)
        uptime -p 2>/dev/null || uptime
        ;;
    *)
        printf 'Unknown action: %s\n' "$ACTION" >&2
        exit 1
        ;;
esac
