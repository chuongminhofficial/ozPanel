# Changelog — OZPanel

All notable releases of **OZPanel Cloud & OzonFS** ([https://chgm.in/oz](https://chgm.in/oz)) are documented in this file.

## [11.0.0] — 2026-12-29 (Sequence `#1798535780607`) — Web GUI Studio [27] Redesign, Master-Detail 1:1 CLI Workbench, Minimalist Auto-i18n Login & Persistent SSO

### Highlights
- **Thiết kế lại toàn bộ Web GUI Studio `[27]` (Sky Blue & Earth · Offline Phosphor Icons):**
  - Ánh xạ 1:1 đầy đủ **46/46 hàm CLI** theo nhóm menu & sub-tab trực quan trên Desktop, Tablet và Mobile; chế độ Sáng/Tối mượt mà, sửa triệt để lỗi mờ đen góc trái ở Light Mode và tràn nút/topbar trên iPhone (`390×844`), mở rộng nút hamburger lên `42×42px`.
  - **Master-Detail 1:1 CLI Workbench:** Các mô-đun giàu thao tác (`[14]` Node.js, `[23]` Go, `[24]` Python, `[2]` Website, `[4]` Database, `[9]` Mail, `[27]` GUI, `[36]` WAF...) hiển thị danh sách thao tác dọc có ô tìm kiếm bên trái + form bên phải trên Desktop và `<select>` + quick-chips trên Mobile, kèm thẻ 1-Click SSO Launch Card tự động.
- **Trang Đăng nhập Tối giản & Tự động chuyển ngôn ngữ trình duyệt:**
  - Nền sáng sạch, wordmark **`ozPanel`** in nghiêng màu xanh da trời, banner trạng thái trượt mượt (`?logged_out=1` / `?expired=1`), tự nhận diện `navigator.languages` tức thì (VI/EN/JA/KO/ZH/FR/DE/ES + hộp thoại chọn toàn bộ ngôn ngữ).
- **Sửa triệt để lỗi đăng nhập SSO một lúc là bị đăng xuất (GUI, AdminNeo, OzonFS):**
  - Lưu phiên bền vững xuống `sessions.json` (`0600`) sống sót qua restart dịch vụ, gia hạn sliding activity trên mọi `GET`/`POST`, làm mới `Set-Cookie` định kỳ mỗi 5 phút (`Max-Age=86400`), xử lý an toàn reload URL `/?oz_sso=...` trên Safari/iOS và nâng phiên SSO AdminNeo/OzonFS lên 8 giờ.

### Verified Signed Raw Artifacts (`sequence: 1798535780607`)
- `install.sh` (`25,017` B) — SHA-256 `7f16a1a8a5ae93bbab1415bda843e3fdc56959b58ba601f780f4b65a0f0a124a`
- `oz_installer_vi` (`x86_64`, `9,852,856` B) — SHA-256 `298adb335acef658ec70fa1067d405c2ea1eb5b09c207f8a080ae9ca718399c0`
- `oz_installer_vi-arm64` (`ARM64`, `9,314,112` B) — SHA-256 `a0fb8a70b89dacd9e5e9b148e04ce00be915bd1541d0723310d3eeb34882c72f`
- `release.manifest.json` (`450` B) & `release.manifest.sig` (`64` B, Ed25519 Verified)

## [11.0.0] — 2026-12-28 (Sequence `#1798446925055`) — Web GUI Pro, Zero-502 1-Click SSO, MCP `2025-11-25` + OAuth 2.1, Universal Installer & Open-Core MIT

### Highlights
- **Khắc phục triệt để lỗi 502 Đăng nhập GUI 1-Click SSO (Hàm `[27]`):**
  - Đồng bộ cổng HTTPS động thực tế (`https_port`) trong `create_sso_token` và broker `sso:gui`, loại bỏ hoàn toàn tình trạng trỏ nhầm cổng cũ/loopback `18880`.
  - Tự động kiểm tra và khởi chạy `ozon-gui.service` trước khi xuất link 1-Click SSO (cả CLI, API và MCP).
  - Bắt trọn ngoại lệ trong `do_GET /?oz_sso=...`, dùng `c.get('auth_epoch', 1)` an toàn và đổi `SameSite=Lax` để mở link 1-Click SSO mượt mà từ trình duyệt/terminal/Telegram.
- **Rà soát Toàn diện 155.000+ dòng mã & Nâng cấp Web GUI chuẩn aaPanel Pro:**
  - Kiểm toán AST 100% (159/159 khối `PY_*` heredoc + 23/23 khối `python3 -c` PASS 0 lỗi, `bash -n` PASS, 52/52 Go `-race` PASS), sửa 4 lỗi cú pháp tiềm ẩn trên Python 3.10/3.11.
  - Tinh gọn giao diện Web GUI (`#1c222b`, điểm nhấn `#20a53a`, `tabular-nums`, tối ưu Light/Dark mode & di động).
- **Mở rộng Enterprise AI-Native MCP Server (`2025-11-25` + OAuth 2.1 + 26 Curated Tools + 8 Playbooks):**
  - Bổ sung tool `oz_webgui_sso` (`gui_status`, `gui_restart`, `sso_gui`, `sso_ozonfs`, `sso_adminneo`, `sso_roundcube`).
  - Hỗ trợ đầy đủ chuẩn OAuth 2.1 (RFC 9728, RFC 8414, RFC 7591 DCR, PKCE S256, RFC 8628 Device Flow, RFC 7009/7662) và Multi-Task v2 với 8 Playbooks tích hợp sẵn.
- **Lệnh cài đặt Đa năng 1 Lần Duy Nhất (`install.sh --full`) & Mở Mã Nguồn (Open-Core MIT):**
  - Nâng cấp `install.sh` giữ nguyên 100% bảo mật Ed25519 + SHA-256 + anti-rollback + atomic swap, đồng thời bổ sung các cờ `--full` / `--with-sdk` / `--with-mcp-bridge` / `--with-docs` tải trực tiếp từ GitHub Raw v11.0.0.
  - Mở mã nguồn theo **MIT License** cho [`install.sh`](install.sh), [`sdk/`](sdk/) (Developer SDK 6.1 kèm OAuth 2.1 discovery), [`mcp-bridge/`](mcp-bridge/) (`ozpanel_mcp_bridge.py` & `register_mcp.sh`), [`scripts/`](scripts/) và [`docs/`](docs/), đồng thời bảo vệ tuyệt đối chất xám lõi `OZV11-QuantumGuard` và cấu hình bản quyền.

### Verified Signed Raw Artifacts (`sequence: 1798446925055`)
- `install.sh` (`25,017` B) — SHA-256 `7f16a1a8a5ae93bbab1415bda843e3fdc56959b58ba601f780f4b65a0f0a124a`
- `oz_installer_vi` (`x86_64`, `9,818,168` B) — SHA-256 `e4de30f555133ae82ef77904cb75ef30ff3045d7b05c31df982c463fdb244286`
- `oz_installer_vi-arm64` (`ARM64`, `9,279,424` B) — SHA-256 `b768f1289cdee13fa014b7c5ae52e85d610276ba5e324b9ca4ea966a2a2acbc5`
- `release.manifest.json` (`450` B) — SHA-256 `5118909016ffc7e07879d8e826d1c613a956f5485619a0533cb6a5f1416bc9e4`
- `release.manifest.sig` (`64` B, Ed25519) — SHA-256 `c271aab32a31af9750f80da6a4b3a9d8d52c5e5c93dbab648b54607eef050a96`

## [11.0.0] — 2026-12-26 (Sequence `#1798280752461`) — Freeware Full 46/46, AI-Native MCP `2025-06-18`, SDK 6.0.0 & Zero-Lag SWR Sync

### Highlights
- **100% Freeware Full Suite (Default Edition) + 3 Distribution Modes**:
  - **Freeware (default)**: All **46/46** modules unlocked at zero cost (advanced modules badged **Sponsored**), closed-source proprietary distribution by © Chương Minh (`https://chuongminh.com`).
  - **Freemium**: Granular checklist-controlled feature & sub-feature visibility (`schema_version: 2`) designed to stay resilient across continuous future updates.
  - **Enterprise**: Commercial `OZP-...` license key enforcement with **ELITE** badges, preserving full backward compatibility for existing licensed servers.
- **AI-Native Control Panel & MCP `2025-06-18`**:
  - Parallel support for **Streamable HTTP** (`/mcp`), **Legacy SSE** (`/mcp/sse` + `/mcp/messages`), and **Local `stdio`** (`aiagent --mcp`).
  - **23 remote curated tools** (plus dynamic `?mode=expanded` hot-reload exposure from `routes.json`), **21 local stdio tools**, **8 resources**, **5 resource templates**, **13 prompts**, and a curated **30-operation OpenAPI 3.1 profile** (`/api/openapi.ai.json`) for ChatGPT Custom GPT Actions.
  - Full HTTPS/SSL support on admin & MCP port `:2083` (e.g. `https://1.2.3.4:2083/mcp` and `https://1.2.3.4.nip.io:2083/mcp`), secret-masked `ai_audit.jsonl`, and copy-paste configs for 10 AI clients under [`docs/ai-native/configs/`](docs/ai-native/configs/).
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

## [11.0.0] — Initial Build (Sequence `#1796054923014`) — Studio Web GUI, Mail BIMI & Cloudflare Smart-Merge, 967-Op API, 9-Tool MCP & OZV10-QuantumGuard
- **Studio Web Admin GUI `[27]` (100% Standalone)**: Complete Light & Dark Studio interface with 4-ring Home Sys Status & concentric Disk chart, Website multi-project tabs + 16-tab `Site modification` modal, multi-chart `System Monitor`, `App Store` (`Official App` / `Third-party Plug-ins` + live `Display on Home` switch), and 6-card `Settings` — 100% independent of CLI.
- **Top-Table Workspaces `[2]` & `<50ms` Database SSO `[4]`**: Promoted isolated Workspaces (`[W1..WN]`) directly into the top overview table of `[2]` Domain Management; upgraded AdminNeo 1-Click SSO to `<50ms` stateless HMAC handoff.
- **100% Anti-Spam Mail `[9]` + BIMI + Cloudflare Smart-Merge**: Added full BIMI SVG Tiny PS + VMC brand logo record support, multi-domain SPF/DKIM-2048/DMARC/MTA-STS/TLS-RPT deliverability hardening, and automated Cloudflare DNS sync with `smart_merge` and `overwrite` modes.
- **Docker Studio `[10]` & Commercial Suite `[30]`–`[40]`**: Expanded 1-Click Docker Store to 12 apps + live `docker update` CPU/RAM limits + container security audit; upgraded HMAC-SHA256 Notifications `[30]`, Sticky/URI-Hash Load Balancer `[33]`, Timed Immutable Folders + SHA-256 tamper verification `[35]`, Native Nginx L7 WAF Shield `[36]`, Selective URL Purge & Real-IP Cloudflare Sync `[38]`, Parallel Multi-Server Matrix `[39]`, and DevOps n8n Templates `[40]`.
- **Enterprise API Gateway `[31]` (967 Operations / 125 Resources) & 9-Tool MCP `[32]`**: Added 35 v11.0.0 REST operations, `panel_security_posture`, and Addon SDK 5.0.0.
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
