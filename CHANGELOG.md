# Changelog — OZPanel

All notable releases of **OZPanel Cloud & OzonFS** ([https://chgm.in/oz](https://chgm.in/oz)) are documented in this file.

## [10.0.0] — 2026-12-26 (Sequence `#1798280752461`) — Freeware Full 46/46, AI-Native MCP `2025-06-18`, SDK 6.0.0 & Zero-Lag SWR Sync

### Highlights
- **100% Freeware Full Suite (Default Edition) + 3 Distribution Modes**:
  - **Freeware (default)**: All **46/46** modules unlocked at zero cost (advanced modules badged **Sponsored**), closed-source proprietary distribution by © Chương Minh (`https://chuongminh.com`).
  - **Freemium**: Granular checklist-controlled feature & sub-feature visibility (`schema_version: 2`) designed to stay resilient across continuous future updates.
  - **Enterprise**: Commercial `OZP-...` license key enforcement with **ELITE** badges, preserving full backward compatibility for existing licensed servers.
- **AI-Native Control Panel & MCP `2025-06-18`**:
  - Parallel support for **Streamable HTTP** (`/mcp`), **Legacy SSE** (`/mcp/sse` + `/mcp/messages`), and **Local `stdio`** (`aiagent --mcp`).
  - **23 remote curated tools** (plus dynamic `?mode=expanded` hot-reload exposure from `routes.json`), **21 local stdio tools**, **8 resources**, **5 resource templates**, **13 prompts**, and a curated **30-operation OpenAPI 3.1 profile** (`/api/openapi.ai.json`) for ChatGPT Custom GPT Actions.
  - Full HTTPS/SSL support including `https://1.2.3.4.nip.io` and custom ports (e.g. `:8443`), secret-masked `ai_audit.jsonl`, and copy-paste configs for 10 AI clients under [`docs/ai-native/configs/`](docs/ai-native/configs/).
- **Self-Hosted PaaS (`Vercel + Supabase` Experience) & Atomic IAM `[34]`**:
  - One-command full-stack deploys (`oz_oneclick_deploy` / `oz --deploy`): Git build, `.env` masking, PostgreSQL/MySQL schema & guarded migrations, Redis KV operations, **35 Docker actions**, and automatic SSL.
  - Atomic IAM pre-flight scoping (`403 USER_SCOPE_DENIED`, `executed_steps: 0`) enforcing per-user permissions across functions, domains, directories, databases, and projects.
- **ChatOps Webhook Fail-Closed Hardening & Test Isolation (`[31]` / `[32]`)**:
  - Hardened `/api/ai/chatops` across Go gateway, PHP fallback, and `webhook_ingest.py` to reject unauthenticated external POSTs with HTTP `401` before any side effects or queueing, and isolated `AIDir`/`OZBin` during Go gateway self-tests so live VPS configs never interfere when enabling `[31]`.
- **Developer SDK 6.0.0 (`sdk/`)**:
  - Redesigned modular architecture (`ozsdk_pkg/`), zero external dependencies across **Python 3.8+**, **Bash**, and **Node.js 18+ ESM** (`sdk/lib/ozaddon.mjs`).
  - Added `dev-run` sandbox, `mcp-export`, `mcp-config`, `mcp-probe`, `cdn-config`, `runtime-state`, `ozpanel.sdk.sbom/2`, and signed demo addon [`sdk/dist/addon_9010.ozaddon`](sdk/dist/addon_9010.ozaddon). Legacy [`sdk-5.0.0/`](sdk-5.0.0/) retained for compatibility.
- **GitHub Raw + Fallback CDN & Zero-Lag SWR Startup Sync**:
  - Default release distribution switched to **GitHub Raw** (`https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main`) with automatic HTTPS fallback (`https://usercontent.chgm.in/ozpanel`), per-file overrides across all 13 release artifacts, and bulk-prefix updates.
  - Smart **Stale-While-Revalidate (SWR)** startup state sync via `GET/POST /api/public/runtime-state` with `ETag`/`304`: `<60s` = `0ms`, `60–899s` = instant launch + single-flight background refresh, post-update `.force_state_sync` clears stale caches and syncs cleanly (`<=1.8s`).
  - Fixed ARM64 fallback asset selection in updater and refined responsive **Mobile / Tablet / PC** CLI/TUI banners showing active Mode and License status clearly.
- **Signed Public Documentation & Showcase**:
  - Added interactive offline docs portal ([`docs/index.html`](docs/index.html)), responsive landing page ([`landing/index.html`](landing/index.html)), complete MCP reference, PaaS playbook, and SDK 6.0.0 developer guide.

### Verified Signed Raw Artifacts (`sequence: 1798280752461`)
- `install.sh` (`19,409` B) — SHA-256 `1ee727c4ef62a2a55de02ea3e5583e995b1ca22fefbd64cd78d65c2d189ca09e`
- `oz_installer_vi` (`x86_64`, `9,760,504` B) — SHA-256 `b67fdef4db98a0a72aa69947b229051dcdc8640e34a6af533c2cb0f73610ab64`
- `oz_installer_vi-arm64` (`ARM64`, `9,221,696` B) — SHA-256 `1cd04050dde1fb548c48a645bacfd0517852470165360f5c33a02596435dd2c7`
- `release.manifest.json` (`450` B) — SHA-256 `d21e68bdab745f7f42c9916ded34dd76d510298a0f9ea958a73d9aba07e73a8d`
- `release.manifest.sig` (`64` B, Ed25519) — SHA-256 `3a585392ea8d12f4eaca4af854300ad0c400eafc9f1b159d9d4e2ee4649f58d3`

## [10.0.0] — Initial Build (Sequence `#1796054923014`) — Studio Web GUI, Mail BIMI & Cloudflare Smart-Merge, 967-Op API, 9-Tool MCP & OZV10-QuantumGuard
- **Studio Web Admin GUI `[27]` (100% Standalone)**: Complete Light & Dark Studio interface with 4-ring Home Sys Status & concentric Disk chart, Website multi-project tabs + 16-tab `Site modification` modal, multi-chart `System Monitor`, `App Store` (`Official App` / `Third-party Plug-ins` + live `Display on Home` switch), and 6-card `Settings` — 100% independent of CLI.
- **Top-Table Workspaces `[2]` & `<50ms` Database SSO `[4]`**: Promoted isolated Workspaces (`[W1..WN]`) directly into the top overview table of `[2]` Domain Management; upgraded AdminNeo 1-Click SSO to `<50ms` stateless HMAC handoff.
- **100% Anti-Spam Mail `[9]` + BIMI + Cloudflare Smart-Merge**: Added full BIMI SVG Tiny PS + VMC brand logo record support, multi-domain SPF/DKIM-2048/DMARC/MTA-STS/TLS-RPT deliverability hardening, and automated Cloudflare DNS sync with `smart_merge` and `overwrite` modes.
- **Docker Studio `[10]` & Commercial Suite `[30]`–`[40]`**: Expanded 1-Click Docker Store to 12 apps + live `docker update` CPU/RAM limits + container security audit; upgraded HMAC-SHA256 Notifications `[30]`, Sticky/URI-Hash Load Balancer `[33]`, Timed Immutable Folders + SHA-256 tamper verification `[35]`, Native Nginx L7 WAF Shield `[36]`, Selective URL Purge & Real-IP Cloudflare Sync `[38]`, Parallel Multi-Server Matrix `[39]`, and DevOps n8n Templates `[40]`.
- **Enterprise API Gateway `[31]` (967 Operations / 125 Resources) & 9-Tool MCP `[32]`**: Added 35 v10.0.0 REST operations, `panel_security_posture`, and Addon SDK 5.0.0.
- **OZV10-QuantumGuard & Signed Raw Distribution**: Hardware-derived S-Box protection + 12h (`43200s`) boot-bound Cloud Lease; initial signed raw binaries (`sequence: 1796054923014`).

## [9.1.4] — Addon SDK 5.0.0, 932-Operation API Gateway, 8-Tool MCP & OZV8-Fortress+
- Published public Addon Developer Kit (`sdk-5.0.0/`), expanded OpenAPI 3.1 gateway (`125` resources / `932` ops), 8-tool MCP, and signed raw artifacts (`sequence: 1795816267586`).

## [9.1.3] — Enterprise Standalone GUI, 854-Endpoint API, Multi-Task AI DevOps & OZV8-Fortress
- Standalone Web Admin GUI `[27]`, 854-endpoint API Gateway `[31]`, 7-tool MCP server, and `OZV8-Fortress` hardening.

## [9.1.1] — Zero-Gap Cross-Layer Parity
- Top-level CLI flags (`--gui-sso`, `--license-status`, `--malware-scan-auto`) and 830/830 REST operations across 118 resources.

## [9.1.0] — Autonomous AI DevOps Engineer & Multi-Task DAG
- Added Multi-Task DAG Orchestrator and proactive SRE Shift Reporting across Telegram/Zalo/Slack/WhatsApp/Discord.

## [9.0.9] — Performance, Security & API/GUI Overhaul
- Hardened API broker against path traversal, arbitrary log reads, SQL/shell injection, and heartbeat replay; added metrics caching and HSTS.
