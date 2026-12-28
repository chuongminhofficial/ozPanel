<div align="center">

<a href="https://ozpanel.top">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/brand/ozpanel-logo-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/brand/ozpanel-logo-light.png" />
    <img alt="OZPanel — AI-Native Linux Control Panel" src=".github/assets/brand/ozpanel-logo-dark.png" height="58" />
  </picture>
</a>

<br/><br/>

<a href="https://chgm.in/oz">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.png" />
    <img alt="OZPanel v11.0.0 — AI-Native Linux Control Panel & Self-Hosted PaaS" src=".github/assets/hero-dark.png" width="100%" />
  </picture>
</a>

<br/>

<p>
  <a href="https://github.com/chuongminhofficial/ozPanel/releases/latest"><img alt="Release v11.0.0" src="https://img.shields.io/badge/release-v11.0.0-0f766e?style=flat-square&logo=github&logoColor=white" /></a>
  <a href="LICENSE"><img alt="Freeware 46/46" src="https://img.shields.io/badge/freeware-46%2F46-10b981?style=flat-square" /></a>
  <a href="docs/MCP_COMPLETE_REFERENCE_VI.md"><img alt="MCP 2025-11-25" src="https://img.shields.io/badge/MCP-2025--11--25-6366f1?style=flat-square" /></a>
  <a href="docs/FEATURES.md"><img alt="OpenAPI 3.1" src="https://img.shields.io/badge/OpenAPI%203.1-967%20ops-0284c7?style=flat-square" /></a>
  <a href="SECURITY.md"><img alt="Ed25519 Signed" src="https://img.shields.io/badge/signed-Ed25519-0f172a?style=flat-square" /></a>
</p>

<p>
  <a href="https://ozpanel.top"><strong>ozpanel.top</strong></a> ·
  <a href="https://chgm.in/oz"><strong>Portal</strong></a> ·
  <a href="#quick-install"><strong>Install</strong></a> ·
  <a href="https://github.com/chuongminhofficial/ozPanel/releases/latest"><strong>Releases</strong></a> ·
  <a href="#ai-agent-mcp"><strong>MCP &amp; AI</strong></a> ·
  <a href="#developer-sdk-600"><strong>SDK 6.0</strong></a> ·
  <a href="docs/DOCUMENTATION_VI.md"><strong>Docs (VI)</strong></a>
</p>

</div>

> [!IMPORTANT]
> **OZPanel v11.0.0 is 100% Free with all 46/46 modules unlocked** in the default Freeware edition — including Studio Web GUI `[27]`, OpenAPI 3.1 Gateway `[31]`, MCP `2025-11-25` + OAuth 2.1 Server `[32]`, and Atomic IAM `[34]`.
> Official portal: **[chgm.in/oz](https://chgm.in/oz)** · Signed binaries and checksums: **[GitHub Releases (`v11.0.0`)](https://github.com/chuongminhofficial/ozPanel/releases/latest)**.

---

<a id="quick-install"></a>
## Quick Install

Deploy or upgrade **OZPanel v11.0.0** on Linux (`x86_64` or `ARM64`) with one verified command enforcing TLS 1.2+, Ed25519 signature checks, anti-rollback `sequence`, SHA-256, and atomic `flock` swap.

```bash
# 1. Cài đặt chuẩn siêu nhanh (OZPanel v11.0.0 x86_64 / ARM64)
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash

# 2. Lệnh cài đa năng 1 lần duy nhất (OZPanel v11.0.0 + SDK 6.1 + MCP Bridge + Tài liệu Offline)
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash -s -- --full
```

> **Cài từng thành phần mở rộng (Open-Source MIT):** hỗ trợ các cờ `--with-sdk` (`/usr/local/bin/ozsdk`), `--with-mcp-bridge` (`/usr/local/bin/ozpanel-mcp-bridge` & `ozpanel-register-mcp`), và `--with-docs` (`/usr/local/share/ozpanel/docs/`).
>
> **Mô hình Open-Core:** Toàn bộ [`install.sh`](install.sh), [`sdk/`](sdk/), [`mcp-bridge/`](mcp-bridge/), [`scripts/`](scripts/) và [`docs/`](docs/) được mở mã nguồn theo **MIT License**. Các file nhị phân đã biên dịch cho máy khách (`oz_installer_vi`, `oz_installer_vi-arm64`) và lõi `OZV11-QuantumGuard` giữ nguyên bản quyền © Chương Minh.

```bash
oz                 # Adaptive CLI/TUI (Mobile, Tablet & PC)
oz --health-json   # Instant stack & service health telemetry
oz --gui-sso       # 1-click SSO link for Studio Web GUI [27]
oz --mcp-connect   # Register local stdio MCP server (21 tools)
```

<details>
<summary><strong>Manual checksum-verified install</strong></summary>

```bash
BASE="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main"
curl -fsSL -o install.sh "$BASE/install.sh"
curl -fsSL -o install.sh.sha256 "$BASE/install.sh.sha256"
sha256sum -c install.sh.sha256 && sudo bash install.sh
```

</details>

<details>
<summary><strong>Custom mirror &amp; fallback CDN</strong></summary>

By default, `install.sh` fetches signed artifacts from GitHub Raw and automatically fails over to `https://usercontent.chgm.in/ozpanel`.

```bash
BASE="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main"
OZ_RELEASE_BASE_URL="$BASE" \
OZ_RELEASE_FALLBACK_URLS="https://usercontent.chgm.in/ozpanel" \
curl -fsSL "$BASE/install.sh" | sudo -E bash
```

</details>

<details>
<summary><strong>Supported OS &amp; hardware matrix (37 configs)</strong></summary>

| Dimension | Specification |
| :--- | :--- |
| **OS** | Ubuntu 18.04–26.04 · Debian 10–14 · RHEL / Rocky / Alma / CentOS 8–10 · CloudLinux 7–9 |
| **CPU** | `x86_64` (`amd64`) and `ARM64` (`aarch64`) |
| **Access** | `root` or `sudo` |
| **Minimum** | 1 vCPU · 1 GB RAM (2+ GB recommended) · 10 GB disk |
| **Network** | HTTPS (TLS 1.2+) to `raw.githubusercontent.com` or custom mirror |

</details>

---

## Built for Modern Cloud &amp; AI Teams

<table width="100%">
<tr>
<td width="50%" valign="top">
<strong>Freeware Full Suite</strong><br/>
All 46/46 modules ship unlocked at zero cost (badged <strong>Sponsored</strong>) — web, databases, Redis, mail, Docker, WAF, LB, Fleet, API &amp; MCP.
</td>
<td width="50%" valign="top">
<strong>Native MCP 2025-11-25</strong><br/>
Streamable HTTP (<code>/mcp</code>), SSE, and local <code>stdio</code>. 23 remote tools, 21 local tools, 8 resources, 5 templates, and 13 prompts.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<strong>Vercel + Supabase PaaS</strong><br/>
Deploy Node.js, Go, Python, PHP, or Docker apps (35 actions) from Git with DB migrations, Redis KV, masked <code>.env</code>, and SSL.
</td>
<td width="50%" valign="top">
<strong>967-Op OpenAPI &amp; IAM</strong><br/>
Control 125 resources / 967 ops plus a 30-op AI profile. Pre-flight subaccount scopes block unauthorized calls with <code>403</code>.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<strong>Studio Web GUI &amp; CLI</strong><br/>
Standalone Light/Dark Studio GUI <code>[27]</code> (16-tab Site Mod, &lt;50ms DB SSO) paired with an adaptive Mobile / Tablet / PC terminal.
</td>
<td width="50%" valign="top">
<strong>Ed25519 &amp; Zero-Lag SWR</strong><br/>
QuantumGuard 64-byte Ed25519 signatures, anti-rollback sequence, 12h leases, and ETag/304 startup sync (&lt;60s = 0ms).
</td>
</tr>
</table>

---

<a id="system-architecture"></a>
## System Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/architecture-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/architecture-light.png" />
  <img alt="OZPanel v11.0.0 Zero-Trust AI-Native System Architecture" src=".github/assets/architecture-dark.png" width="100%" />
</picture>

<details>
<summary><strong>Interactive Mermaid flow — AI Agent execution</strong></summary>

```mermaid
flowchart LR
  A["AI Agent / IDE\n(MCP 2025-11-25)"] -->|HTTPS Bearer| B["MCP Hub & Gateway\n(/mcp · /api/v1)"]
  B --> C{"Atomic IAM [34]\nPre-Flight Check"}
  C -->|Denied| D["403 Denied\n(0 side-effects)"]
  C -->|Allowed| E["PaaS / Docker\nDB / SSL Engine"]
  E --> F["Nginx · Postgres\nRedis · Docker"]
  C --> G["ai_audit.jsonl"]
  E --> G
```

</details>

---

## OZPanel v11.0.0 vs. Traditional Panels

| Capability | OZPanel v11.0.0 | Traditional |
| :--- | :---: | :---: |
| **46 Core + Advanced Modules** | Free (default) | Paid add-ons |
| **MCP `2025-11-25` + OAuth 2.1 (HTTP/SSE/stdio)** | 23 + 21 tools | Not included |
| **OpenAPI 3.1 &amp; AI Actions** | 967 / 30 AI ops | Limited REST |
| **1-Cmd PaaS (Git + DB + SSL)** | Built-in | Manual setup |
| **Atomic Per-User IAM Pre-Flight** | 403 zero-effect | Coarse roles |
| **Ed25519 + Anti-Rollback Gate** | 5-step verify | Checksum only |
| **Mobile / Tablet / PC CLI + GUI** | Both included | Desktop web |
| **Zero-Dep SDK (Py / Sh / MJS)** | SDK 6.0.0 | Heavy / single |

---

<a id="ai-agent-mcp"></a>
## Connect Any AI Agent in 30 Seconds

Create a scoped Bearer token (`ozt_...`) in **OZPanel `[31]` / `[32]`** (works with custom domains, `:8443`, and `https://1.2.3.4.nip.io`), then add:

```json
{
  "mcpServers": {
    "ozpanel": {
      "url": "https://panel.example.com/mcp",
      "headers": {
        "Authorization": "Bearer ozt_YOUR_SCOPED_TOKEN"
      }
    }
  }
}
```

<details>
<summary><strong>Supported AI clients &amp; config templates (10)</strong></summary>

| Client | Protocol | Template |
| :--- | :--- | :--- |
| **Antigravity** | HTTP `/mcp` | [antigravity.mcp.json](docs/ai-native/configs/antigravity.mcp.json) |
| **Claude Code** | HTTP `/mcp` | [claude-code.mcp.json](docs/ai-native/configs/claude-code.mcp.json) |
| **Claude Desktop** | HTTP / Bridge | [claude-desktop.mcp.json](docs/ai-native/configs/claude-desktop.mcp.json) |
| **Cursor** | HTTP `/mcp` | [cursor.mcp.json](docs/ai-native/configs/cursor.mcp.json) |
| **VS Code** | HTTP `/mcp` | [vscode.mcp.json](docs/ai-native/configs/vscode.mcp.json) |
| **Windsurf** | HTTP `/mcp` | [windsurf.mcp.json](docs/ai-native/configs/windsurf.mcp.json) |
| **Gemini CLI** | HTTP `/mcp` | [gemini-cli.settings.json](docs/ai-native/configs/gemini-cli.settings.json) |
| **OpenAI Codex CLI** | HTTP `/mcp` | [USER_SETUP_GUIDE.md](docs/ai-native/USER_SETUP_GUIDE.md) |
| **ChatGPT Actions** | OpenAPI 3.1 | [chatgpt-custom-gpt.md](docs/ai-native/configs/chatgpt-custom-gpt-instructions.md) |
| **Nginx TLS Proxy** | Reverse Proxy | [nginx-mcp-gateway.conf](docs/ai-native/configs/nginx-mcp-gateway.conf) |

Verify live connectivity at any time:

```bash
python3 sdk/ozsdk.py mcp-probe \
  --url https://panel.example.com/mcp \
  --token "ozt_YOUR_TOKEN"
```

</details>

---

<a id="46-modules"></a>
## 46 Production Modules

| Domain | IDs | Highlights |
| :--- | :---: | :--- |
| **Web&nbsp;&amp;&nbsp;SSL** | 01–03, 22, 25, 28 | Nginx, OLS, Apache2, Workspaces, `*.sslip.io`, Let's Encrypt, ZeroSSL, `nip.io` HTTPS |
| **DB&nbsp;&amp;&nbsp;PaaS** | 04, 07, 10, 14, 19, 23–24 | PostgreSQL, MySQL, MongoDB, AdminNeo SSO, PHP 7.4–8.5, Docker (35), Node/Go/Python, Redis |
| **Files&nbsp;&amp;&nbsp;Mail** | 05–06, 09, 21, 29 | OzonFS Web IDE, Anti-Hotlink, Pure-FTPd/FTPS, BIMI SVG+VMC Mail, Cloudflare, BIND9 DNS |
| **Ops&nbsp;&amp;&nbsp;Sec** | 08, 11–13, 16–18, 20, 26, 30 | SSH Ed25519, Logs, Cron, UFW/Fail2Ban, Swap, ClamAV, Monitor, 3D Analytics, Alerts |
| **AI&nbsp;&amp;&nbsp;WAF** | 31–40 | OpenAPI 3.1 (967 ops), MCP `2025-11-25` + OAuth 2.1, LB, Atomic IAM, `chattr +i`, WAF L7, S3, Fleet, n8n |
| **GUI&nbsp;&amp;&nbsp;SDK** | 15, 27, 41–46 | Studio Web GUI, SDK 6.0.0, 8 Languages, Adaptive TUI, Raw+Fallback Updater, SWR Sync |

See the full breakdown in **[`docs/FEATURES.md`](docs/FEATURES.md)**.

---

## Distribution Editions

| Edition | License | Badge | Details |
| :--- | :---: | :---: | :--- |
| **Freeware** | None | **Sponsored** | Default · 100% free, all 46/46 modules unlocked. |
| **Freemium** | Optional | Admin-set | Per-module &amp; sub-feature visibility (`schema_version: 2`). |
| **Enterprise** | `OZP-*` | **ELITE** | Commercial tier compatible with licensed servers. |

---

<a id="developer-sdk-600"></a>
## Developer SDK 6.0.0

Build **Ed25519-signed `.ozaddon` extensions** and declarative **MCP `2025-11-25` + OAuth 2.1 tools** with zero external dependencies across Python 3.8+, Bash, and Node.js 18+ ESM:

```bash
python3 sdk/ozsdk.py doctor
python3 sdk/ozsdk.py init ./my-addon --id 9020 --template mcp
python3 sdk/ozsdk.py dev-run ./my-addon --action 1
python3 sdk/ozsdk.py audit ./my-addon
python3 sdk/ozsdk.py mcp-export ./my-addon \
  --out ./my-addon/dist/mcp-export.json
python3 sdk/ozsdk.py keygen --out ./my-keys
python3 sdk/ozsdk.py pack ./my-addon \
  --out ./dist/addon_9020.ozaddon \
  --sign-key ./my-keys/publisher-private.pem
python3 sdk/ozsdk.py verify ./dist/addon_9020.ozaddon \
  --pub-key ./my-keys/publisher-public.pem
```

- **Docs:** [README_EN](sdk/README_EN.md) · [README_VI](sdk/README_VI.md) · [SDK 6 Guide (VI)](docs/SDK_6_DEVELOPER_GUIDE_VI.md) · [CHANGELOG](sdk/CHANGELOG.md)
- **Demo Addon:** [addon_9010.ozaddon](sdk/dist/addon_9010.ozaddon) · Legacy [sdk-5.0.0/](sdk-5.0.0/) preserved for compatibility.

---

## Official Releases &amp; Supply-Chain Integrity

Signed binaries (`oz_installer_vi`, `oz_installer_vi-arm64`, `install.sh`), Ed25519 manifests, SHA-256 digests, and bundle ZIPs are published on **[GitHub Releases — v11.0.0 (Latest)](https://github.com/chuongminhofficial/ozPanel/releases/latest)** *(seq `#1798280752461`)* · **[CHANGELOG.md](CHANGELOG.md)**.

Every install and upgrade runs a **5-step verification gate** before updating `/usr/bin/oz`:

1. **TLS 1.2+ Transport** with origin validation across GitHub Raw and fallback mirrors.
2. **Ed25519 Signature Check** (64-byte `release.manifest.sig`) against pinned `release.pub.pem`.
3. **Anti-Rollback Sequence** blocking downgrade attacks against local `release.sequence`.
4. **Size &amp; SHA-256 Digest** verified prior to `--native-check` self-test.
5. **Atomic Swap &amp; SWR Sync** under exclusive `flock`, clearing stale edition caches.

*Read [SECURITY.md](SECURITY.md) for hardening details and responsible disclosure.*

---

## Documentation, Community &amp; Governance

| Resource | Purpose |
| :--- | :--- |
| **[ozpanel.top](https://ozpanel.top)** | Live commercial site · [Terms](https://ozpanel.top/terms) · [Privacy](https://ozpanel.top/privacy) · [Disclaimer](https://ozpanel.top/disclaimer) · [Cookies](https://ozpanel.top/cookies) · [Security](https://ozpanel.top/security) |
| **[chgm.in/oz](https://chgm.in/oz)** | Official OZPanel product portal |
| **[Brand &amp; Logo Kit](.github/assets/brand/)** | Official O₃ SVG &amp; retina PNG logos (Light, Dark, Mark, Monochrome) |
| [Offline Docs Portal](docs/index.html) | Interactive docs &amp; MCP config generator |
| [Product Landing](landing/index.html) | Standalone Light/Dark showcase page |
| [Vietnamese Docs](docs/DOCUMENTATION_VI.md) | Complete Vietnamese platform guide |
| [MCP Reference (VI)](docs/MCP_COMPLETE_REFERENCE_VI.md) | Tools, resources, prompts &amp; OpenAPI spec |
| [PaaS Deploy Playbook](docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md) | Vercel + Supabase style deploy guide |
| [Contributing](CONTRIBUTING.md) | Workflow for SDK, MCP configs &amp; docs |
| [Support &amp; SLA](SUPPORT.md) | Diagnostics, issues &amp; commercial licensing |
| [Security Policy](SECURITY.md) | Architecture &amp; vulnerability reporting |
| [Code of Conduct](CODE_OF_CONDUCT.md) | Contributor Covenant v2.1 standards |

---

<div align="center">

**OZPanel v11.0.0** · Closed-Source · **100% Freeware (46/46 Modules)**<br/>
Website: **[ozpanel.top](https://ozpanel.top)** · Portal: **[chgm.in/oz](https://chgm.in/oz)** · Owner: **[chuongminh.com](https://chuongminh.com)**<br/>
Contact: [Zalo 0877354321](https://zalo.me/0877354321) · [Facebook](https://www.facebook.com/share/1JMKbpiD4r/?mibextid=wwXIfr) · [Telegram @chuongminhcom](https://t.me/chuongminhcom)<br/>
© **chuongminh.com** · [License](LICENSE) · `OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM`

</div>
