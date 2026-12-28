# OZPanel Addon Developer Kit — v11.0.0 (SDK 5.0.0 — Legacy Archive)

> **New projects should use [SDK 6.0.0 (`../sdk/`)](../sdk/README_EN.md)** — redesigned modular architecture with Python, Bash & Node.js 18+ ESM runtimes, full **MCP `2025-06-18`** tool export, `dev-run` sandbox, `cdn-config` & `runtime-state` helpers. This `sdk-5.0.0/` directory is kept for backward compatibility.

Official SDK, packaging toolchain, runtime libraries, and documentation for building and distributing addons for **OZPanel v11.0.0** (backward-compatible with `v9.1.x` · `OZV10-QuantumGuard`, 12h Cloud Lease `43200s`, 125 REST API resources / 967 operations, Standalone Studio Web GUI `[27]`, 24/7 Autonomous AI SecOps/DevOps `[32]`, and 9-Tool MCP Server).

## What's New in SDK 5.0.0 (OZPanel v11.0.0 Sync)
- **OZPanel v11.0.0 Baseline**: Synced `PANEL='11.0.0'`, `OZONFS_VERSION='11.0.0'`, `SHIELD_ENGINE='OZV10-QuantumGuard'`, `LEASE_TTL_SECONDS=43200` (12h lease window), and `MCP_TOOLS_V1000` (`9` MCP tools including `panel_security_posture` via `register_mcp_v1000.sh`).
- **Native Little-Endian Lease Inspection**: Both `ozsdk.py:inspect_lease_status()` and `lib/ozaddon.py:Context.lease_status()` unpack `<Q` (little-endian) written by `launcher.rs` / `ozbackend` while preserving fallback compatibility.
- **Full `API_V1000_CATALOG` (125 Resources / 967 Operations)**: Includes `domains/{workspaces_list,workspace_create,workspace_adopt,workspace_remove,site_mod_get,site_mod_save}`, `database/sso_fast` (<50ms AdminNeo SSO), `mail/{bimi_get,bimi_set,bimi_disable,cf_dns_push,deliverability}` (BIMI + Cloudflare `smart_merge`/`overwrite`), `docker/{compose_validate,container_limits,security_audit,store_catalog,store_deploy}`, `loadbalancer/{algorithms,sticky_set}`, `securefolder/{timed_unlock,integrity_snapshot,integrity_verify}`, `waf/{l7_shield,whitelist_*}`, `ddos/{proxy_toggle,purge_urls,sync_real_ip}`, `fleet/{matrix,batch_request}`, `automation/templates`, `notifications/{history,diagnostics,extended_configure}`, `ai/security_posture`, and all 46 CLI feature bridges.
- **v11.0.0 Runtime Helpers (`lib/ozaddon.sh` & `lib/ozaddon.py`)**: Added `oz_workspaces`, `oz_bimi`, `oz_mail_cf_push`, and `oz_security_posture` alongside `oz_health_json`, `oz_ai_cache_stats`, `oz_config_inspect`, `oz_app_pulse`, `oz_webhooks`, and `oz_db_tables`.
- **Studio Web GUI `[27]` & Core Panel Integration**: SSH `[15] -> [6]` and Studio Web GUI `[27]` (`App Store` `Official App` / `Third-party Plug-ins` with `Display on Home` toggle + `[15]` SDK Workbench) natively inspect, verify, install, and run `.ozaddon` packages.
- **Interactive Offline Guide**: Open [`GUIDE_11.0.0_SDK_5.0.0.html`](GUIDE_11.0.0_SDK_5.0.0.html) in any browser (prior `GUIDE_9.1.4_SDK_5.0.0.html` archived in `archive/`).

## 5-Minute Quickstart

```bash
python3 ozsdk.py --version
python3 ozsdk.py init ./my-addon --id 9010 --publisher my-studio --name "My Addon" --category automation
python3 ozsdk.py validate ./my-addon
python3 ozsdk.py audit ./my-addon
python3 ozsdk.py keygen --out ./keys
python3 ozsdk.py pack ./my-addon --out ./dist/addon_9010.ozaddon --sign-key ./keys/publisher-private.pem
python3 ozsdk.py verify ./dist/addon_9010.ozaddon --pub-key ./keys/publisher-public.pem
```

## Distribution via GitHub Raw URL
Commit `addon_<ID>.ozaddon`, `addon_<ID>.ozaddon.sha256`, and `publisher-public.pem` to your public repository's `main` branch and share the direct `https://raw.githubusercontent.com/<owner>/<repo>/main/addon_<ID>.ozaddon` URL for 1-click installation in OZPanel `[15] -> [6]` or Web GUI `[27]`.

© 2026 Chương Minh Studio · https://github.com/chuongminhofficial/ozPanel
