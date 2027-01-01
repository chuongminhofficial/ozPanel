<div align="center">

# OZPanel v11.0.0

**Enterprise Linux Control Plane · Multi-Server Stack · AI-Native MCP Server**

*High-performance Linux server control plane with a streamlined Web GUI and native **MCP `2025-11-25` + OAuth 2.1** support — architected and maintained for the Linux & DevOps community at **[ozpanel.top](https://ozpanel.top)**.*

[![English](https://img.shields.io/badge/lang-English-0969da?style=flat-square)](./README.md)
[![Tiếng Việt](https://img.shields.io/badge/lang-Ti%E1%BA%BFng%20Vi%E1%BB%87t-20a53a?style=flat-square)](./README.vi.md)

[![Version](https://img.shields.io/badge/version-v11.0.0-20a53a?style=flat-square)](https://github.com/chuongminhofficial/ozPanel)
[![Platform](https://img.shields.io/badge/linux-x86__64%20%7C%20arm64-1c222b?style=flat-square)](https://ozpanel.top)
[![Windows](https://img.shields.io/badge/Windows-Microsoft%20Store%20(Free)-0078D4?style=flat-square&logo=windows)](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN)
[![Security](https://img.shields.io/badge/verified-Ed25519%20%2B%20SHA--256-0969da?style=flat-square)](./release.manifest.json)
[![MCP](https://img.shields.io/badge/MCP-2025--11--25%20%7C%20OAuth%202.1-8250df?style=flat-square)](./docs/MCP_COMPLETE_REFERENCE_VI.md)
[![SDK](https://img.shields.io/badge/SDK-v6.0.0%20(MIT)-0ea5e9?style=flat-square)](./sdk/)
[![License](https://img.shields.io/badge/license-Hybrid%20(Proprietary%20%2B%20MIT)-orange?style=flat-square)](./LICENSE)

[Official Website](https://ozpanel.top) · [Windows (Free)](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN) · [Quick Install](#-quick-install-one-command) · [Core Strengths](#-core-strengths) · [Sponsors & Partners](#-seeking-sponsors--partners) · [SDK & Docs](#-sdk--documentation)

<br/>

<img src="./assets/ozpanel-gui-dark-v11.webp" alt="OZPanel v11.0.0 Web GUI Studio (Sky Blue & Earth)" width="820" />

<br/>

<details>
<summary><b>More Live Screenshots: Master-Detail 1:1 CLI Workbench &amp; CLI Control Plane</b></summary>
<br/>
<img src="./assets/ozpanel-gui-workbench-v11.webp" alt="OZPanel v11.0.0 Master-Detail 1:1 CLI Workbench" width="820" />
<br/><br/>
<img src="./assets/ozpanel-cli-v11.webp" alt="OZPanel v11.0.0 CLI Control Plane" width="820" />
</details>

</div>

---

## Overview

**OZPanel** is a modern Linux server control plane built for **SysAdmins, DevOps engineers, agencies, and SaaS teams** who need a fast, low-overhead, security-first control plane ready for the AI-agent era.

Designed around **Zero-Bloat, Security-First & Production-Ready** principles, OZPanel pairs a standalone **Web GUI Studio `[27]`** (Sky Blue & Earth palette, offline Phosphor Icons, 1:1 Master-Detail CLI Workbench across all 46 modules, minimalist auto-language Login, and persistent 1-Click SSO) with multi-server **Nginx + OpenLiteSpeed** stacks, centralized **PostgreSQL, MySQL/MariaDB, MongoDB, and Redis** management, and an **Enterprise AI-Native MCP Server** (`2025-11-25` + OAuth 2.1) so Antigravity, Gemini, Claude, ChatGPT, Cursor, or VS Code can operate infrastructure safely under Atomic IAM sandboxes.

---

## Quick Install (One Command)

Supports **Ubuntu, Debian, RHEL, CentOS, AlmaLinux, Rocky Linux, Alpine, and Arch Linux** (`x86_64` / `arm64`). The bootstrap installer verifies the **Ed25519** signature, checks **SHA-256** checksums, enforces anti-rollback protection, and commits updates atomically.

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash
```

All-in-one install including **Developer SDK 6.0.0 (MIT)**, **MCP Bridge**, and **Offline Docs**:

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash -s -- --full
```

Or when already logged in as `root`:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh)
```

Once installed, run `oz` to launch the control panel.

### Windows Edition (100% Free)

Need OZPanel on **Windows**? The official Windows edition is available **completely free** on the Microsoft Store:

- **Microsoft Store (Free):** [Get OZPanel for Windows](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN)

---

## Core Strengths

| Pillar | Highlights in v11.0.0 |
|---|---|
| **Web GUI Studio `[27]`** | Standalone responsive Studio UI (Sky Blue & Earth, offline Phosphor Icons, Light/Dark modes), **Master-Detail 1:1 CLI Workbench** covering all **46/46** modules, minimalist auto-language Login, and **Persistent 1-Click SSO** (survives restarts + sliding cookies). |
| **Multi-Server Web Stack** | Flexible **Nginx Frontend + OpenLiteSpeed Backend**, vhost management, reverse proxy, load balancing, HTTP/3, and automatic GUI port-conflict prevention. |
| **AI-Native MCP Server** | **27 curated tools + `oz_shell_exec`**, **MCP `2025-11-25`**, **OAuth 2.1 + PKCE S256**, Streamable HTTP (`https://1.2.3.4:2083/mcp`), and Legacy SSE (`https://1.2.3.4:2083/mcp/sse`) on HTTPS admin port `:2083`. |
| **App PaaS & Containers** | Fast deployment for **Go, Node.js, Python**, **Docker & Docker Compose** (store catalog, volume backups, security audits, resource limits). |
| **Database & Cache Suite** | Manage **PostgreSQL, MySQL/MariaDB, MongoDB, and Redis** with schema browsing, AdminNeo 1-Click SSO, backups, and cloud sync. |
| **DevSecOps & IAM** | UFW/iptables firewall, ModSecurity WAF, **Cloudflare Anti-DDoS / DNS** sync, automated SSL (Let's Encrypt / ZeroSSL), and scoped Atomic IAM `[34]` sandboxes. |
| **OzonFS File Manager** | Fast web-based file manager optimized for desktop & mobile with persistent 8h SSO sessions and safe config syntax checking. |
| **Signed Distribution** | Static stripped binaries for `x86_64` and `aarch64`, **Ed25519** signed manifests, **SHA-256** integrity checks, and monotonic anti-rollback. |
| **Open Ecosystem (SDK v6.0)** | Open-source **Add-on SDK v6.0.0** and **MCP Bridge** (MIT) so developers can build custom integrations and add-ons freely. |

---

## Seeking Sponsors & Partners

OZPanel is expanding its ecosystem and actively welcoming **organizations, hosting providers, and communities** across three sponsorship tracks:

- **Technology & Infrastructure Sponsors:** Provide `x86_64`/`arm64` VPS or dedicated nodes, CDN/Object Storage, CI/CD compute, or security tooling to power multi-distro automated testing, high-speed global mirrors, and reproducible benchmarks.
- **Media & Community Sponsors:** Help introduce OZPanel to SysAdmin, DevOps, hosting provider, and tech-review communities globally and across Vietnam.
- **Open-Source & Ecosystem Sponsors:** Fund ongoing development of the open SDK (`sdk/`), AI bridge (`mcp-bridge/`), multilingual documentation, independent security audits, and long-term maintenance of the free edition.

**Sponsor benefits:** Prominent logo and backlink placement on this README, [ozpanel.top](https://ozpanel.top), and documentation; priority support for custom integrations/add-ons; early access to preview builds; and permanent recognition in **Founding Sponsors**.

> Sponsorship inquiries, partnerships, or custom architecture / DevSecOps consulting: **[ozpanel.top/sponsors](https://ozpanel.top/sponsors)** · **[ozpanel.top](https://ozpanel.top)**

---

## Direct Raw Links (v11.0.0)

| Artifact | Raw URL |
|---|---|
| Universal Installer | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh` |
| Client Binary (`x86_64 / amd64`) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi` |
| Client Binary (`aarch64 / arm64`) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi-arm64` |
| Signed Release Manifest | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.json` |
| Ed25519 Signature | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.sig` |
| Current Version | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/version.txt` |

---

## Connect AI Agents via MCP (Port `:2083`)

Issue an AI Bearer Token in **`[27]` Web GUI Studio → `[31]` API Gateway & MCP Hub** (or CLI `oz` → `[31]`), then connect over HTTPS port **`:2083`**:

```bash
# 1-Line Auto-Connect for Claude Code, Cursor, VS Code, Windsurf, Codex & Gemini CLI
curl -fsSL "https://1.2.3.4:2083/api/mcp/connect.sh" | bash -s -- \
  --url "https://1.2.3.4:2083/mcp" \
  --token "YOUR_API_TOKEN" \
  --all --verify
```

- **Streamable HTTP Endpoint:** `https://1.2.3.4:2083/mcp` *(or `https://1.2.3.4.nip.io:2083/mcp` / `https://panel.example.com:2083/mcp`)*
- **Legacy SSE Endpoint:** `https://1.2.3.4:2083/mcp/sse`
- **MCP Server Card & OAuth 2.1:** `https://1.2.3.4:2083/.well-known/mcp.json` · `https://1.2.3.4:2083/.well-known/oauth-protected-resource`

---

## SDK & Documentation

- **Add-on SDK v6.0.0 (MIT):** [`sdk/`](./sdk/) — Python, Node.js, and Bash libraries, MCP add-on examples, and test suite.
- **MCP Bridge (MIT):** [`mcp-bridge/`](./mcp-bridge/) — `ozpanel_mcp_bridge.py` and quick registration helper.
- **Complete MCP & OAuth 2.1 Reference:** [`docs/MCP_COMPLETE_REFERENCE_VI.md`](./docs/MCP_COMPLETE_REFERENCE_VI.md)
- **Features, Docs & SDK Guide:** [`docs/FEATURES.md`](./docs/FEATURES.md) · [`docs/DOCUMENTATION_VI.md`](./docs/DOCUMENTATION_VI.md) · [`docs/SDK_6_DEVELOPER_GUIDE_VI.md`](./docs/SDK_6_DEVELOPER_GUIDE_VI.md)
- **Changelog, Security & Support:** [`CHANGELOG.md`](./CHANGELOG.md) · [`SECURITY.md`](./SECURITY.md) · [`SUPPORT.md`](./SUPPORT.md) · [`CONTRIBUTING.md`](./CONTRIBUTING.md)

---

## Licensing (Hybrid Model)

This repository follows a **Proprietary Binaries + Open Ecosystem (MIT)** model (see [`LICENSE`](./LICENSE)) to balance community transparency with core IP protection:

- **Open Source (MIT):** The bootstrap installer (`install.sh`), Add-on SDK (`sdk/`), AI bridge (`mcp-bridge/`), and public documentation (`docs/`, `README*.md`) may be freely used, modified, and integrated under the MIT License.
- **Proprietary Binaries (All Rights Reserved):** Compiled executables (`oz_installer_vi`, `oz_installer_vi-arm64`) and core runtime engines belong exclusively to **[Chương Minh](https://chgm.in)**. Reverse engineering or redistributing modified binaries is prohibited without written permission.

---

<div align="center">

**SEO Keywords:** *OZPanel · Linux Control Plane · Hosting Control Panel · Nginx OpenLiteSpeed Multi-Server · AI-Native MCP Server · OAuth 2.1 DevOps · aaPanel Alternative · Docker PaaS · VPS Management Tool · OzonFS*

**Architected & Developed by [Chương Minh](https://chgm.in)** · [ozpanel.top](https://ozpanel.top) · [chuongminh.com/ozpanel](https://chuongminh.com/ozpanel) · © 2026 All Rights Reserved

</div>
