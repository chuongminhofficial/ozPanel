<div align="center">

<a href="https://chgm.in/oz">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.svg" />
    <img alt="OZPanel v10.0.0 — AI-Native Linux Control Panel, Self-Hosted PaaS & MCP Server" src=".github/assets/hero-dark.svg" width="100%" />
  </picture>
</a>

<br/>

<p>
  <a href="https://chgm.in/oz"><img alt="Website" src="https://img.shields.io/badge/website-chgm.in%2Foz-0ea5e9?style=flat-square&logo=googlechrome&logoColor=white"></a>
  <a href="https://github.com/chuongminhofficial/ozPanel/releases/latest"><img alt="Latest Release" src="https://img.shields.io/badge/release-v10.0.0-6366f1?style=flat-square&logo=github&logoColor=white"></a>
  <a href="LICENSE"><img alt="Edition" src="https://img.shields.io/badge/edition-100%25%20Freeware%20(46%2F46)-10b981?style=flat-square"></a>
  <a href="docs/MCP_COMPLETE_REFERENCE_VI.md"><img alt="MCP" src="https://img.shields.io/badge/MCP-2025--06--18-4f46e5?style=flat-square"></a>
  <a href="docs/FEATURES.md"><img alt="OpenAPI" src="https://img.shields.io/badge/OpenAPI%203.1-967%20Ops-0284c7?style=flat-square"></a>
  <a href="sdk/README_EN.md"><img alt="SDK" src="https://img.shields.io/badge/SDK-6.0.0-f59e0b?style=flat-square"></a>
  <a href="SECURITY.md"><img alt="Security" src="https://img.shields.io/badge/signed-Ed25519%20%7C%20OZV10--QuantumGuard-0f172a?style=flat-square"></a>
  <img alt="Architecture" src="https://img.shields.io/badge/linux-x86__64%20%7C%20ARM64-475569?style=flat-square">
</p>

<p>
  <a href="https://chgm.in/oz"><strong>Website</strong></a> ·
  <a href="#quick-install"><strong>Quick Install</strong></a> ·
  <a href="https://github.com/chuongminhofficial/ozPanel/releases/latest"><strong>Releases v10.0.0</strong></a> ·
  <a href="#system-architecture"><strong>Architecture</strong></a> ·
  <a href="#ai-agent-mcp"><strong>AI &amp; MCP</strong></a> ·
  <a href="#developer-sdk-600"><strong>SDK 6.0.0</strong></a> ·
  <a href="#46-modules"><strong>46 Modules</strong></a> ·
  <a href="docs/DOCUMENTATION_VI.md"><strong>Tài liệu (VI)</strong></a>
</p>

</div>

> [!IMPORTANT]
> **OZPanel v10.0.0 is 100% Free with all 46/46 modules unlocked** in the default **Freeware** edition — including the **Studio Web Admin GUI `[27]`**, **967-operation OpenAPI 3.1 Gateway `[31]`**, **MCP `2025-06-18` Server `[32]`**, **Atomic IAM `[34]`**, **WAF `[36]`**, **Load Balancer `[33]`**, and **Fleet Matrix `[39]`**.  
> Visit **[chgm.in/oz](https://chgm.in/oz)** for the official product portal. Signed release binaries, checksums, and release notes are published on **[GitHub Releases (`v10.0.0`)](https://github.com/chuongminhofficial/ozPanel/releases/latest)**.

---

<a id="quick-install"></a>
## Quick Install

Deploy or upgrade **OZPanel v10.0.0** on any Linux VPS (`x86_64` or `ARM64`) with a single verified command. The bootstrapper enforces TLS 1.2+, validates the **64-byte Ed25519 signature**, checks anti-rollback `sequence`, verifies **SHA-256**, and swaps atomically under `flock`.

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash
```

```bash
oz                  # Launch adaptive CLI/TUI (auto-fits Mobile, Tablet & PC)
oz --health-json    # Instant stack & service health telemetry
oz --gui-sso        # Generate 1-click SSO link for Studio Web GUI [27]
oz --mcp-connect    # Register local stdio MCP server (21 tools) on this VPS
```

<details>
<summary><strong>Manual checksum-verified install</strong></summary>

```bash
curl -fsSL -o install.sh https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh
curl -fsSL -o install.sh.sha256 https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh.sha256
sha256sum -c install.sh.sha256
sudo bash install.sh
```

</details>

<details>
<summary><strong>Custom mirror &amp; fallback CDN overrides</strong></summary>

By default, `install.sh` fetches signed artifacts from GitHub Raw and automatically fails over to `https://usercontent.chgm.in/ozpanel` if unreachable. Override either source via environment variables:

```bash
OZ_RELEASE_BASE_URL="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main" \
OZ_RELEASE_FALLBACK_URLS="https://usercontent.chgm.in/ozpanel" \
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo -E bash
```

</details>

<details>
<summary><strong>Supported OS &amp; hardware matrix (37 Linux configurations)</strong></summary>

| Dimension | Specification |
| :--- | :--- |
| **Operating Systems** | Ubuntu 18.04–26.04 LTS · Debian 10–14 · AlmaLinux / Rocky / RHEL / Oracle / CentOS Stream 8–10 · CloudLinux 7–9 |
| **CPU Architectures** | `x86_64` (`amd64`) and `ARM64` (`aarch64` — AWS Graviton, Oracle Ampere, Hetzner CAX) |
| **Privileges** | `root` or `sudo` |
| **Minimum Hardware** | 1 vCPU · 1 GB RAM (2+ GB recommended for Docker/Mail/AI) · 10 GB disk |
| **Outbound Network** | HTTPS (TLS 1.2+) to `raw.githubusercontent.com` or your configured mirror |

</details>

---

## Built for Modern Cloud &amp; AI Teams

<table>
<tr>
<td width="50%" valign="top">

### Freeware Full Suite (46 / 46 Modules)
Every production module — websites, SSL, PostgreSQL/MySQL/MongoDB, Redis, Mail BIMI, Docker, WAF, Load Balancer, Backups, Fleet, API Gateway &amp; MCP — ships **unlocked at zero cost** (badged **Sponsored**).

</td>
<td width="50%" valign="top">

### AI-Native MCP `2025-06-18` Server
Native **Streamable HTTP** (`/mcp`), **Legacy SSE** (`/mcp/sse`), and **Local `stdio`** (`aiagent --mcp`). **23 remote curated tools** (auto-expanding with `?mode=expanded`), **21 local tools**, **8 resources**, **5 templates**, and **13 prompts**.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Self-Hosted Vercel + Supabase Experience
Deploy full-stack Node.js, Go, Python, PHP, or Docker apps (`35` actions) from Git with one command (`oz_oneclick_deploy` / `oz --deploy`), including PostgreSQL/MySQL migrations, Redis KV, masked `.env`, and automatic SSL.

</td>
<td width="50%" valign="top">

### 967-Op OpenAPI 3.1 &amp; Atomic IAM
Headless infrastructure control across **125 resources / 967 operations**, plus a curated **30-op AI profile** (`/api/openapi.ai.json`). Subaccount scopes enforce pre-flight checks (`403 USER_SCOPE_DENIED`, `executed_steps: 0`).

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Studio Web GUI &amp; Adaptive CLI/TUI
100% standalone Light/Dark **Studio Web Admin GUI `[27]`** (16-tab Site Modification, `<50ms` AdminNeo DB SSO, App Store, System Monitor) paired with a responsive **Mobile / Tablet / PC** terminal interface.

</td>
<td width="50%" valign="top">

### Ed25519 Supply Chain &amp; Zero-Lag SWR
Protected by **OZV10-QuantumGuard**: 64-byte Ed25519 signatures, anti-rollback `sequence`, hardware-derived S-Boxes, 12h boot-bound leases, and `ETag`/`304` **Stale-While-Revalidate** startup sync (`<60s` = `0ms`).

</td>
</tr>
</table>

---

<a id="system-architecture"></a>
## System Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/architecture-light.svg" />
  <img alt="OZPanel v10.0.0 Zero-Trust AI-Native System Architecture" src=".github/assets/architecture-dark.svg" width="100%" />
</picture>

<details>
<summary><strong>Interactive Mermaid flow — AI Agent to Infrastructure Execution</strong></summary>

```mermaid
flowchart LR
  A["AI Agent / IDE\n(MCP 2025-06-18)"] -->|HTTPS Bearer ozt_...| B["MCP Hub / Gateway\n(/mcp · /api/v1)"]
  B --> C{"Atomic IAM [34]\nPre-Flight Scope Check"}
  C -->|Denied| D["403 USER_SCOPE_DENIED\n(executed_steps: 0)"]
  C -->|Allowed| E["PaaS / Docker / DB / SSL\nOrchestrator"]
  E --> F["Nginx · OLS · PostgreSQL\nRedis · Docker · Mail"]
  C --> G["Secret-Masked\nai_audit.jsonl"]
  E --> G
```

</details>

---

## OZPanel v10.0.0 vs. Traditional Control Panels

| Capability | OZPanel v10.0.0 | Traditional Panels |
| :--- | :---: | :---: |
| **All 46 Core + Advanced Modules Free** | Yes (`Freeware` default) | Paid tiers / add-ons |
| **Native MCP `2025-06-18` (HTTP / SSE / stdio)** | Built-in (`23 + 21` tools) | Not supported |
| **Curated OpenAPI 3.1 + ChatGPT Actions (30 ops)** | `967` ops / `30` AI ops | Limited REST API |
| **One-Command PaaS Deploy (Git + DB + Redis + SSL)** | Built-in (`oz_oneclick_deploy`) | Manual multi-step setup |
| **Atomic Per-User Domain/Dir/DB IAM Pre-Flight** | Zero side-effects (`403`) | Coarse-grained roles |
| **Ed25519 Signed Releases + Anti-Rollback** | 5-step cryptographic gate | Checksum only |
| **Adaptive Mobile / Tablet / PC CLI + Web GUI** | Both included | Desktop web only |
| **Zero-Dependency Multi-Language SDK (`Py/Sh/MJS`)** | SDK `6.0.0` included | Heavy / single-language |

---

<a id="ai-agent-mcp"></a>
## Connect Any AI Agent in 30 Seconds (`MCP 2025-06-18`)

Create a scoped Bearer token (`ozt_...`) in **OZPanel `[31]` / `[32]`** (supports custom domains, `:8443`, and `https://1.2.3.4.nip.io`), then add:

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
<summary><strong>Supported AI clients &amp; ready-to-paste templates (10 clients)</strong></summary>

| Client | Protocol | Config Template |
| :--- | :--- | :--- |
| **Antigravity** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/antigravity.mcp.json`](docs/ai-native/configs/antigravity.mcp.json) |
| **Claude Code** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/claude-code.mcp.json`](docs/ai-native/configs/claude-code.mcp.json) |
| **Claude Desktop / Web** | Streamable HTTP / Bridge | [`docs/ai-native/configs/claude-desktop.mcp.json`](docs/ai-native/configs/claude-desktop.mcp.json) |
| **Cursor** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/cursor.mcp.json`](docs/ai-native/configs/cursor.mcp.json) |
| **VS Code** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/vscode.mcp.json`](docs/ai-native/configs/vscode.mcp.json) |
| **Windsurf** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/windsurf.mcp.json`](docs/ai-native/configs/windsurf.mcp.json) |
| **Gemini CLI** | Streamable HTTP `/mcp` | [`docs/ai-native/configs/gemini-cli.settings.json`](docs/ai-native/configs/gemini-cli.settings.json) |
| **OpenAI Codex CLI** | Streamable HTTP `/mcp` | See [`docs/ai-native/USER_SETUP_GUIDE.md`](docs/ai-native/USER_SETUP_GUIDE.md) |
| **ChatGPT Custom GPT** | OpenAPI 3.1 (`/api/openapi.ai.json`) | [`docs/ai-native/configs/chatgpt-custom-gpt-instructions.md`](docs/ai-native/configs/chatgpt-custom-gpt-instructions.md) |
| **Nginx TLS Gateway** | Reverse Proxy (`/mcp`) | [`docs/ai-native/configs/nginx-mcp-gateway.conf`](docs/ai-native/configs/nginx-mcp-gateway.conf) |

Verify live connectivity at any time:
```bash
python3 sdk/ozsdk.py mcp-probe --url https://panel.example.com/mcp --token "ozt_YOUR_TOKEN"
```

</details>

---

<a id="46-modules"></a>
## 46 Production Modules

| Domain | Module IDs | Highlights |
| :--- | :---: | :--- |
| **Web, Domains &amp; SSL** | `01–03, 22, 25, 28` | Nginx, OpenLiteSpeed, Apache2, Multi-stack, isolated `[W1..WN]` Workspaces, `*.sslip.io`, Let's Encrypt, ZeroSSL, `nip.io` HTTPS, Reverse Proxy &amp; Redirects |
| **Databases, Cache &amp; PaaS** | `04, 07, 10, 14, 19, 23–24` | PostgreSQL, MariaDB/MySQL, MongoDB, `<50ms` AdminNeo SSO, PHP 7.4–8.5, **Docker (35 actions)**, Node.js, Go, Python, Redis KV, Memcached, Meilisearch |
| **Files, Mail &amp; DNS** | `05–06, 09, 21, 29` | OzonFS Web IDE &amp; Anti-Hotlink DMCA Shield, Pure-FTPd/FTPS, 10/10 Anti-Spam Mail with **BIMI SVG+VMC** &amp; Cloudflare `smart_merge`, BIND9 DNS |
| **Security, Ops &amp; Backup** | `08, 11–13, 16–18, 20, 26, 30` | SSH Ed25519, System Logs, Cronjob/Timers, UFW/Fail2Ban, Swap, ClamAV, Resource Monitor, 3D Analytics, Migration, HMAC Multi-Channel Alerts |
| **Enterprise &amp; AI Suite** | `31–40` | OpenAPI 3.1 Gateway (`967` ops), **MCP `2025-06-18`**, Load Balancer, **Atomic IAM**, Immutable Folders (`chattr +i`), WAF L7 Shield, Backup/S3, Cloudflare Anti-DDoS, Fleet Matrix, n8n |
| **GUI, SDK &amp; Platform** | `15, 27, 41–46` | **Studio Web Admin GUI**, **SDK 6.0.0**, 8 Languages, Adaptive CLI/TUI, Signed Raw+Fallback Updater, Zero-Lag SWR Sync &amp; Edition Manager |

Explore the full breakdown in **[`docs/FEATURES.md`](docs/FEATURES.md)**.

---

## Distribution Editions

| Mode | Default | License Key | Advanced Badge | Description |
| :--- | :---: | :---: | :---: | :--- |
| **Freeware** | Yes | Not required | **Sponsored** | 100% free with all **46/46 modules** unlocked; closed-source proprietary software. |
| **Freemium** | Optional | Optional | Admin-defined | Granular per-module &amp; sub-feature visibility (`schema_version: 2`), update-resilient. |
| **Enterprise** | Optional | Required (`OZP-...`) | **ELITE** | Commercial licensing with full backward compatibility for existing licensed servers. |

---

<a id="developer-sdk-600"></a>
## Developer SDK 6.0.0

Build **Ed25519-signed `.ozaddon` extensions** and declarative **MCP `2025-06-18` tools** with zero external dependencies across **Python 3.8+**, **Bash**, and **Node.js 18+ ESM**:

```bash
python3 sdk/ozsdk.py doctor
python3 sdk/ozsdk.py init ./my-addon --id 9020 --publisher my-studio --template mcp
python3 sdk/ozsdk.py dev-run ./my-addon --action 1
python3 sdk/ozsdk.py audit ./my-addon
python3 sdk/ozsdk.py mcp-export ./my-addon --out ./my-addon/dist/mcp-export.json
python3 sdk/ozsdk.py keygen --out ./my-keys
python3 sdk/ozsdk.py pack ./my-addon --out ./dist/addon_9020.ozaddon --sign-key ./my-keys/publisher-private.pem
python3 sdk/ozsdk.py verify ./dist/addon_9020.ozaddon --pub-key ./my-keys/publisher-public.pem
```

- **SDK 6.0.0 Docs:** [`sdk/README_EN.md`](sdk/README_EN.md) · [`sdk/README_VI.md`](sdk/README_VI.md) · [`docs/SDK_6_DEVELOPER_GUIDE_VI.md`](docs/SDK_6_DEVELOPER_GUIDE_VI.md) · [`sdk/CHANGELOG.md`](sdk/CHANGELOG.md)
- **Signed Demo Addon:** [`sdk/dist/addon_9010.ozaddon`](sdk/dist/addon_9010.ozaddon) (with `publisher-demo-public.pem`) · Legacy [`sdk-5.0.0/`](sdk-5.0.0/) preserved for compatibility.

---

## Official Releases &amp; Supply-Chain Integrity

All versioned release binaries (`oz_installer_vi`, `oz_installer_vi-arm64`, `install.sh`), Ed25519 manifests (`release.manifest.json`, `release.manifest.sig`), companion SHA-256 digests, and release notes are published on:

- **[GitHub Releases — v10.0.0 (Latest)](https://github.com/chuongminhofficial/ozPanel/releases/latest)** *(sequence `#1798258872477`)*
- **[Release History (`CHANGELOG.md`)](CHANGELOG.md)**

Every installation and upgrade runs a **5-step cryptographic verification gate** before touching `/usr/bin/oz`:
1. **TLS 1.2+ Transport** with SSRF/origin validation across primary GitHub Raw and fallback mirrors.
2. **Ed25519 Signature Verification** (`release.manifest.sig`, 64 bytes) against pinned `release.pub.pem`.
3. **Monotonic Anti-Rollback Sequence** blocking downgrade attacks against local `release.sequence`.
4. **Exact Size &amp; SHA-256 Digest** checked prior to `--native-check` self-test.
5. **Atomic Swap &amp; Fresh SWR Sync** under exclusive `flock`, clearing stale edition/runtime caches immediately.

*Read [`SECURITY.md`](SECURITY.md) for hardening details and responsible vulnerability disclosure.*

---

## Documentation, Community &amp; Governance

| Resource | Purpose |
| :--- | :--- |
| **[chgm.in/oz](https://chgm.in/oz)** | Official OZPanel website &amp; product portal |
| [`docs/index.html`](docs/index.html) | Interactive offline documentation portal &amp; MCP config generator |
| [`landing/index.html`](landing/index.html) | Standalone Light/Dark product showcase page |
| [`docs/DOCUMENTATION_VI.md`](docs/DOCUMENTATION_VI.md) | Complete Vietnamese platform documentation |
| [`docs/MCP_COMPLETE_REFERENCE_VI.md`](docs/MCP_COMPLETE_REFERENCE_VI.md) | Full **MCP `2025-06-18`** tools, resources, prompts &amp; OpenAPI reference |
| [`docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md`](docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md) | Vercel + Supabase style deployment playbook |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contribution workflow for SDK, MCP configs &amp; docs |
| [`SUPPORT.md`](SUPPORT.md) | Diagnostics, Issue Forms &amp; Enterprise SLA licensing |
| [`SECURITY.md`](SECURITY.md) | Security architecture &amp; private vulnerability reporting |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Contributor Covenant v2.1 community standards |

---

<div align="center">

**OZPanel v10.0.0** · Official Website: **[https://chgm.in/oz](https://chgm.in/oz)**  
© **Chương Minh** (**Chương Minh Studio**) — **[https://chuongminh.com](https://chuongminh.com)**  
Licensed under the [OZPanel Freeware &amp; Commercial Software License](LICENSE) · Watermark: `OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM`

</div>
