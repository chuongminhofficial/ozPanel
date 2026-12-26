<div align="center">

# OZPanel v10.0.0

**AI-Native Linux Control Panel, Self-Hosted PaaS & MCP Server**

*Deploy websites, apps, PostgreSQL, Redis, Docker, DNS, SSL, and Mail like **Vercel + Supabase** — from a standalone Studio Web GUI, an adaptive Mobile/Tablet/PC CLI, a **967-operation OpenAPI 3.1 Gateway**, or any **MCP `2025-06-18`** AI agent.*

<p>
  <a href="#signed-raw-artifacts"><img alt="Release" src="https://img.shields.io/badge/release-v10.0.0-0ea5e9?style=flat-square"></a>
  <a href="LICENSE"><img alt="Edition" src="https://img.shields.io/badge/edition-100%25%20Freeware%20(46%2F46%20Modules)-10b981?style=flat-square"></a>
  <a href="docs/MCP_COMPLETE_REFERENCE_VI.md"><img alt="MCP" src="https://img.shields.io/badge/MCP-2025--06--18-6366f1?style=flat-square"></a>
  <a href="docs/FEATURES.md"><img alt="OpenAPI" src="https://img.shields.io/badge/OpenAPI%203.1-967%20Ops-0284c7?style=flat-square"></a>
  <a href="sdk/README_EN.md"><img alt="SDK" src="https://img.shields.io/badge/SDK-6.0.0-f59e0b?style=flat-square"></a>
  <a href="#cryptographic-verification"><img alt="Security" src="https://img.shields.io/badge/signed-Ed25519%20%7C%20OZV10--QuantumGuard-111827?style=flat-square"></a>
  <img alt="Arch" src="https://img.shields.io/badge/linux-x86__64%20%7C%20ARM64-475569?style=flat-square">
</p>

<p>
  <a href="#quick-install"><strong>Quick Install</strong></a> ·
  <a href="#ai-agent-quickstart"><strong>Connect AI (MCP)</strong></a> ·
  <a href="#signed-raw-artifacts"><strong>Signed Downloads</strong></a> ·
  <a href="#developer-sdk-600"><strong>SDK 6.0.0</strong></a> ·
  <a href="docs/FEATURES.md"><strong>46 Modules</strong></a> ·
  <a href="docs/DOCUMENTATION_VI.md"><strong>Tài liệu (VI)</strong></a> ·
  <a href="CHANGELOG.md"><strong>Changelog</strong></a>
</p>

</div>

---

> **Official Binary Distribution Repository** — This public repository distributes **verified, Ed25519-signed release binaries**, **Developer SDK 6.0.0**, **interactive documentation**, and **landing showcase** for **OZPanel v10.0.0**. All 46/46 modules are unlocked free of charge in the default **Freeware** edition (closed-source proprietary software, © [Chương Minh](https://chuongminh.com)). Source code, database dumps, and private signing keys are never published here.

---

<a id="quick-install"></a>
## Quick Install (Single Command)

Install or upgrade OZPanel on any clean or existing Linux VPS (`x86_64` or `ARM64`). The installer enforces HTTPS, verifies the **Ed25519** publisher signature, monotonic anti-rollback `sequence`, byte size, and **SHA-256** digest before atomic installation under `flock`.

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash
```

### Checksum-Verified Manual Install

```bash
curl -fsSL -o install.sh https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh
curl -fsSL -o install.sh.sha256 https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh.sha256
sha256sum -c install.sh.sha256
sudo bash install.sh
```

### First Commands After Installation

```bash
oz                  # Open adaptive CLI/TUI (auto-fits Mobile, Tablet & PC terminals)
oz --health-json    # Fast system & stack health telemetry
oz --gui-sso        # Generate 1-click SSO link for Studio Web GUI [27]
oz --mcp-connect    # Register local stdio MCP server (21 tools) on this VPS
```

### Custom Mirror / Fallback CDN Overrides

By default, `install.sh` downloads from **GitHub Raw** (`https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main`) and automatically fails over to `https://usercontent.chgm.in/ozpanel` if unreachable. You can override both with environment variables:

```bash
OZ_RELEASE_BASE_URL="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main" \
OZ_RELEASE_FALLBACK_URLS="https://usercontent.chgm.in/ozpanel" \
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo -E bash
```

### System Requirements

| Requirement | Specification |
| :--- | :--- |
| **Operating Systems** | 37 Linux targets: Ubuntu 18.04–26.04 LTS, Debian 10–14, AlmaLinux / Rocky / RHEL / Oracle / CentOS Stream 8–10, CloudLinux 7–9 |
| **Architectures** | `x86_64` (`amd64`) and `ARM64` (`aarch64` — AWS Graviton, Oracle Ampere, etc.) |
| **Privileges** | `root` or `sudo` |
| **Minimum Resources** | 1 vCPU, 1 GB RAM (2+ GB recommended for Mail/Docker/AI), 10 GB free disk |
| **Network** | Outbound HTTPS (TLS 1.2+) to `raw.githubusercontent.com` (or configured mirror) |

---

## Why OZPanel v10.0.0?

| Pillar | Capabilities |
| :--- | :--- |
| **100% Free Full Suite (`46/46`)** | Default **Freeware** edition unlocks every module — including API Gateway, MCP Server, WAF, Load Balancer, Fleet, IAM, Mail BIMI, and n8n — labeled **Sponsored**. Also supports `Freemium` and commercial `Enterprise` (`ELITE` with `OZP-...` license key). |
| **AI-Native MCP `2025-06-18`** | Native **Streamable HTTP** (`/mcp`), **Legacy SSE** (`/mcp/sse` + `/mcp/messages`), and **Local `stdio`** (`aiagent --mcp`). **23 remote curated tools** (auto-expanding with `?mode=expanded`), **21 local stdio tools**, **8 resources**, **5 templates**, **13 prompts**, and secret-masked `ai_audit.jsonl`. |
| **Vercel + Supabase PaaS Flow** | One-command full-stack deploys (`oz_oneclick_deploy` / `oz --deploy`): Git build, Node/Go/Python/Docker (35 actions), PostgreSQL/MySQL schema & guarded migrations, Redis KV, masked `.env`, Reverse Proxy, and Let's Encrypt / `nip.io` HTTPS. |
| **967-Op OpenAPI 3.1 & Atomic IAM** | Enterprise REST API Gateway `[31]` (**125 resources / 967 ops**), curated **30-op AI profile** (`/api/openapi.ai.json`) for ChatGPT Custom GPT Actions, and atomic subaccount scoping `[34]` (`403 USER_SCOPE_DENIED`, `executed_steps: 0`). |
| **Studio Web GUI & Adaptive CLI** | 100% standalone Light/Dark **Studio Web Admin GUI `[27]`** (16-tab Site Modification, `<50ms` AdminNeo DB SSO, System Monitor, App Store) paired with a responsive **Mobile / Tablet / PC** terminal UI and **Zero-Lag SWR** startup sync (`ETag`/`304`, `<60s` = `0ms`). |
| **Ed25519 Signed & Hardened** | **OZV10-QuantumGuard** integrity: 64-byte Ed25519 manifest signatures, anti-rollback `sequence`, hardware-derived S-Boxes, 12-hour boot-bound leases, and automatic stale-cache clearing on update. |

---

<a id="ai-agent-quickstart"></a>
## Connect AI Agents in 30 Seconds (MCP `2025-06-18`)

Create a scoped Bearer token (`ozt_...`) in **OZPanel `[31]` / `[32]`** (works with domains, custom HTTPS ports like `:8443`, and `https://1.2.3.4.nip.io`), then add OZPanel to your AI client:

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

- **ChatGPT Custom GPT Actions:** Import `https://panel.example.com/api/openapi.ai.json` (curated **30 operations**) with Bearer authentication.
- **Ready-to-paste configs for 10 clients:** Antigravity, Claude Code, Claude Desktop, VS Code, Cursor, Windsurf, Gemini CLI, ChatGPT, and Nginx MCP gateway templates are included in [`docs/ai-native/configs/`](docs/ai-native/configs/).
- **Live probe:** `python3 sdk/ozsdk.py mcp-probe --url https://panel.example.com/mcp --token "ozt_YOUR_TOKEN"`
- **Full MCP & PaaS docs:** [`docs/MCP_COMPLETE_REFERENCE_VI.md`](docs/MCP_COMPLETE_REFERENCE_VI.md) · [`docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md`](docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md) · [`docs/ai-native/USER_SETUP_GUIDE.md`](docs/ai-native/USER_SETUP_GUIDE.md)

---

<a id="signed-raw-artifacts"></a>
## Signed Raw Distribution Artifacts (`v10.0.0` · `sequence: 1798258872477`)

Every binary and installer artifact is hosted directly on `main` for reliable `raw.githubusercontent.com` downloads:

| Artifact | Size (bytes) | Raw Download URL | SHA-256 Digest |
| :--- | ---: | :--- | :--- |
| `install.sh` | `19,409` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh) | `1ee727c4ef62a2a55de02ea3e5583e995b1ca22fefbd64cd78d65c2d189ca09e` |
| `oz_installer_vi` (`x86_64`) | `9,753,208` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi) | `8b7cc538348ec234b98996a6d98478d8fdb52982fedc2657a1d8077526296a19` |
| `oz_installer_vi-arm64` (`ARM64`) | `9,214,464` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi-arm64) | `aaf258561deeb4a98fb99578b90518e17684fcc6548e973b5537413af8aba380` |
| `release.manifest.json` | `450` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.json) | `7a55a3a9d115a4561cdb7070daeb6660111fbf1c8ab4529d387d1fa2a33f2597` |
| `release.manifest.sig` (Ed25519) | `64` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.sig) | `c846d9b812e5a7e5943227024f15798bf0dfe68e0aed830e5bd7a6ff2d69811a` |
| `version.txt` | `7` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/version.txt) | `21653d2744fdd071f9ef138c805393901bb9547cf3e777ebf50215a191f986ea` |
| `release.json` | `76` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.json) | `e55a50988bb212b503279b1c595bcedc0e0b98ddffe0128fe70b066d2b46ada8` |
| `oz_installer_vi.manifest.json` | `76` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi.manifest.json) | `e55a50988bb212b503279b1c595bcedc0e0b98ddffe0128fe70b066d2b46ada8` |
| `installer/install.sh` (legacy alias) | `19,409` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/installer/install.sh) | `1ee727c4ef62a2a55de02ea3e5583e995b1ca22fefbd64cd78d65c2d189ca09e` |
| `sdk/dist/addon_9010.ozaddon` | `14,216` | [Raw](https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/sdk/dist/addon_9010.ozaddon) | `e9103b586276a2a7380c07389b6339188f375acc904b3b7001d3d0abd1e7141a` |

Companion checksum files (`install.sh.sha256`, `oz_installer_vi.sha256`, `oz_installer_vi-arm64.sha256`, `installer/install.sh.sha256`, `sdk/dist/addon_9010.ozaddon.sha256`) are published alongside each artifact.

---

<a id="cryptographic-verification"></a>
## Cryptographic Release Verification

Every install and update automatically runs a 5-step integrity gate before modifying `/usr/bin/oz`:

1. **HTTPS Transport** — TLS 1.2+ enforced with SSRF/origin validation on dynamic CDN responses and fallbacks.
2. **Ed25519 Signature** — `release.manifest.sig` (`64 bytes`) verified against the pinned `release.pub.pem` publisher key.
3. **Anti-Rollback Sequence** — Manifest `sequence` (`1798258872477`) must be strictly monotonic relative to local `release.sequence`.
4. **Size & SHA-256 Digest** — Exact byte length and SHA-256 hash verified before execution.
5. **Atomic Install & Fresh State Sync** — Self-checked via `--native-check`, swapped under exclusive `flock`, stale edition/runtime caches purged, and `.force_state_sync` written so the next `oz` launch reflects current mode & license immediately with zero lag.

See [`SECURITY.md`](SECURITY.md) for disclosure and hardening details.

---

<a id="developer-sdk-600"></a>
## Developer SDK 6.0.0

Build Ed25519-signed `.ozaddon` extensions and **MCP `2025-06-18`** tools using zero-dependency **Python 3.8+**, **Bash**, and **Node.js 18+ ESM** runtimes:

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

- **New SDK 6.0.0 Docs:** [`sdk/README_EN.md`](sdk/README_EN.md) · [`sdk/README_VI.md`](sdk/README_VI.md) · [`docs/SDK_6_DEVELOPER_GUIDE_VI.md`](docs/SDK_6_DEVELOPER_GUIDE_VI.md) · [`sdk/CHANGELOG.md`](sdk/CHANGELOG.md)
- **Key additions:** `cdn-config` & `runtime-state` inspection commands, `oz_addon_demo` signed sample (`sdk/dist/addon_9010.ozaddon`), `MCPClient` (Python) & `OzMCPClient` (Node.js ESM), `ozpanel.sdk.sbom/2`.
- **Legacy archive:** [`sdk-5.0.0/`](sdk-5.0.0/) is retained for backward compatibility.

---

## Documentation & Repository Map

| Resource | Description |
| :--- | :--- |
| [`docs/FEATURES.md`](docs/FEATURES.md) | Complete **46-module** feature matrix (EN) |
| [`docs/index.html`](docs/index.html) | Interactive offline documentation portal & 10-client MCP config generator |
| [`landing/index.html`](landing/index.html) | Product showcase landing page (Light/Dark, Responsive) |
| [`docs/DOCUMENTATION_VI.md`](docs/DOCUMENTATION_VI.md) | Full Vietnamese platform documentation |
| [`docs/MCP_COMPLETE_REFERENCE_VI.md`](docs/MCP_COMPLETE_REFERENCE_VI.md) | Complete **MCP `2025-06-18`** specification (tools, resources, prompts, OpenAPI) |
| [`docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md`](docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md) | Vercel + Supabase style deployment playbook |
| [`docs/SDK_6_DEVELOPER_GUIDE_VI.md`](docs/SDK_6_DEVELOPER_GUIDE_VI.md) | Third-party **SDK 6.0.0** developer guide |
| [`CHANGELOG.md`](CHANGELOG.md) | Full release history |
| [`SECURITY.md`](SECURITY.md) | Security architecture & responsible disclosure policy |

---

## License & Copyright

© **Chương Minh** (**Chương Minh Studio**) — [https://chuongminh.com](https://chuongminh.com)  
Distributed under the **OZPanel Freeware & Commercial Software License** ([`LICENSE`](LICENSE)).  
Watermark: `OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM`.

*All 46 modules are free to use in the default Freeware edition. Unauthorized reverse engineering, redistribution of modified binaries, or tampering with Ed25519 signatures and copyright notices is strictly prohibited.*
