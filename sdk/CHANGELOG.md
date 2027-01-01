# Changelog — OZPanel Developer SDK

## [6.0.0] — Redesigned Modular SDK (OZPanel v11.0.0 · MCP 2025-06-18 · PaaS)
- Split monolithic 212 KB `ozsdk.py` into clean zero-dependency modules under `sdk/ozsdk_pkg/` (`catalog`, `manifest`, `crypto`, `audit`, `packaging`, `mcp_tools`, `lifecycle`, `inspect`).
- Kept `manifest.json` `"schema": 1` 100% compatible with `oz-backend/panel.sh` installer while adding optional `editions`, `iam_scopes`, `api_routes`, and `mcp_tools` declarations.
- Added exact synced catalogs for **23 remote MCP tools**, **21 local `stdio` MCP tools**, **8 resources**, **5 resource templates**, **13 prompts**, **30 OpenAPI 3.1 AI ops**, **6 AI RBAC presets**, **6 IAM user presets**, and **46 feature groups**.
- Added new CLI developer workflows: `mcp-catalog`, `mcp-export` (`routes.json` hot-reload patch), `mcp-config` (10 clients incl. port `:2083` MCP endpoints e.g. `https://1.2.3.4:2083/mcp` and `nip.io:2083`), `mcp-probe` (live JSON-RPC `2025-06-18` verification), `dev-run` (rootless sandbox), `edition-status`, and `init --template standard|mcp|paas|python|node`.
- Added Node.js 18+ ESM client (`sdk/lib/ozaddon.mjs` exporting `OzPanelClient` & `OzMCPClient`) alongside expanded Python `MCPClient` + PaaS/DB/Redis/IAM/Edition helpers and Bash wrappers.
- Expanded static auditor (`audit.py`) to catch hardcoded `ozt_` tokens, browser `localStorage` secret persistence, JS syntax errors (`node --check`), and destructive MCP tools missing a boolean `confirm` schema property.
- Upgraded SBOM output to `ozpanel.sdk.sbom/2` and added pre-signed demo package `sdk/dist/addon_9010.ozaddon`.
- Added `cdn-config` & `runtime-state` CLI commands (`ozsdk.py`) and runtime helpers across Python (`Context.cdn_config`, `Context.runtime_state`), Node.js ESM (`cdnConfig`, `runtimeState`), and Bash (`oz_cdn_config`, `oz_runtime_state`) matching `/api/public/cdn-config` (GitHub Raw default + per-file/bulk fallback chain) and `/api/public/runtime-state` (POST-only `license_key`, ETag `304`, zero-lag SWR startup sync).
- Preserved legacy SDK 5.0.0 tree under `OZPanel_Addon_Developer_Kit_9.1.4_SDK_5.0.0/sdk-5.0.0/` for historical reference.
