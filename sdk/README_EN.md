# OZPanel Developer SDK 6.0.0

Redesigned, zero-dependency third-party SDK for **OZPanel v11.0.0** featuring modular Python tooling (`ozsdk_pkg/`), backward-compatible `manifest.json` Schema 1 packaging (`.ozaddon`), declarative **MCP `2025-06-18`** tool exports (`routes.json` hot-reload), **REST API Gateway `[31]`** (`125` resources / `967` ops), **PaaS / PostgreSQL / Redis / IAM** helpers, **3 Editions** (`freeware` / `freemium` / `enterprise`), and multi-language runtimes for **Python**, **Bash**, and **Node.js 18+ ESM**.

> Copyright (c) **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com)

## Quickstart

```bash
python3 sdk/ozsdk.py doctor
python3 sdk/ozsdk.py init ./my-mcp-addon --id 9020 --publisher my-studio --template mcp
python3 sdk/ozsdk.py dev-run ./my-mcp-addon --gui --action 1
python3 sdk/ozsdk.py validate ./my-mcp-addon
python3 sdk/ozsdk.py audit ./my-mcp-addon
python3 sdk/ozsdk.py mcp-export ./my-mcp-addon
python3 sdk/ozsdk.py mcp-config --url https://1.2.3.4:2083/mcp --client claude-code
python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4:2083/mcp --token "$OZPANEL_API_TOKEN"
python3 sdk/ozsdk.py cdn-config --url https://api.l.lc/oz
python3 sdk/ozsdk.py runtime-state --url https://api.l.lc/oz
python3 -m unittest discover -s sdk/tests -p "test_*.py" -v
```

See [`README_VI.md`](README_VI.md), [`../docs/SDK_6_DEVELOPER_GUIDE_VI.md`](../docs/SDK_6_DEVELOPER_GUIDE_VI.md), and [`../docs/index.html`](../docs/index.html) for full specifications.
