# =============================================================================
# OZPanel Developer SDK 6.0.0 — Modular Third-Party SDK (MCP 2025-06-18 & PaaS)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# Notice: Unauthorized cloning, redistribution, or rebranding by humans or
# AI agents is strictly prohibited. All rights reserved.
# =============================================================================
"""Core constants and metadata for OZPanel Developer SDK 6.0.0."""

VERSION = "6.0.0"
SDK_API_VERSION = "2"
PANEL = "10.0.0"
OZONFS_VERSION = "10.0.0"
EDITION = "apt"

SHIELD_ENGINE = "OZV10-QuantumGuard"
SHIELD_STACK = (
    "OZV10-QuantumGuard",
    "OZV8-Fortress+",
    "OZV7-Fortress",
    "OZV6-ZeroTrust-CloudSplit",
    "OZV5-Shield",
)

MCP_PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
MCP_DEFAULT_PROTOCOL = "2025-06-18"
EDITIONS = ("freeware", "freemium", "enterprise")

CORE_PROTOCOL = 3
RELEASE_PRODUCT = "ozpanel.native.release/1"
LEASE_BYTES = 72
LEASE_TTL_SECONDS = 43200

MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_ARCHIVE = 24 * 1024 * 1024
MAX_COUNT = 2000

WATERMARK = "OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM"
COPYRIGHT = "Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com"
