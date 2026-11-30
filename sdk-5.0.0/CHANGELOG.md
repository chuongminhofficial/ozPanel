# Changelog — OZPanel Addon Developer Kit

## [5.0.0 — Rev 10.0.0] — Đồng bộ Toàn diện OZPanel v10.0.0 (`OZV10-QuantumGuard`) (2026)
### Nâng cấp kiến trúc bảo mật, mở rộng 967 API Operations, Studio GUI App Store & 9-Tool MCP
- **Đồng bộ nền tảng v10.0.0 (`OZV10-QuantumGuard`):**
  - Cập nhật `PANEL = '10.0.0'`, `OZONFS_VERSION = '10.0.0'`, `SHIELD_ENGINE = 'OZV10-QuantumGuard'`, `SHIELD_STACK = ['OZV10-QuantumGuard', 'OZV8-Fortress+', 'OZV7-Fortress', 'OZV6-ZeroTrust-CloudSplit', 'OZV5-Shield']`, `LEASE_TTL_SECONDS = 43200` (12 giờ).
  - Sửa triệt để `inspect_lease_status()` trong `ozsdk.py` để đọc chuẩn little-endian `<Q` (tương thích ngược `>Q`) và cập nhật giao thức `ozv10-quantumguard/1`.
  - Mở rộng `audit_project()` chặn thêm các cờ nội bộ `--ozv10-helper` / `--ozv10-quantum-ipc`.
- **Đồng bộ `API_V1000_CATALOG` đầy đủ (`125` resources / `967` operations, giữ bí danh `API_V914_CATALOG`):**
  - Bổ sung trọn bộ 35 thao tác mới của v10.0.0: `domains/{workspaces_list,workspace_create,workspace_adopt,workspace_remove,site_mod_get,site_mod_save}`, `database/sso_fast` (<50ms AdminNeo SSO), `mail/{bimi_get,bimi_set,bimi_disable,cf_dns_push,deliverability}` (BIMI + Cloudflare `smart_merge`/`overwrite`), `docker/{compose_validate,container_limits,security_audit,store_catalog,store_deploy}`, `loadbalancer/{algorithms,sticky_set}`, `securefolder/{timed_unlock,integrity_snapshot,integrity_verify}`, `waf/{l7_shield,whitelist_list,whitelist_add,whitelist_remove}`, `ddos/{proxy_toggle,purge_urls,sync_real_ip}`, `fleet/{matrix,batch_request}`, `automation/templates`, `notifications/{history,diagnostics,extended_configure}`, `ai/security_posture`.
  - Bổ sung MCP Tool thứ 9 `panel_security_posture` vào `MCP_TOOLS_V1000` (`register_mcp_v1000.sh`).
- **Mở rộng Helper v10.0.0 trong `lib/ozaddon.py` & `lib/ozaddon.sh`:**
  - Thêm `oz_workspaces`, `oz_bimi`, `oz_mail_cf_push`, `oz_security_posture` (cùng phương thức Python và tự động định tuyến HTTP `GET` tương ứng).
- **Tài liệu tương tác mới & Lưu trữ chuẩn:**
  - Phát hành `GUIDE_10.0.0_SDK_5.0.0.html` và lưu trữ bản cũ `GUIDE_9.1.4_SDK_5.0.0.html` vào `archive/`.

## [5.0.0 — Rev 9.1.4] — Đồng bộ OZPanel v9.1.4 (`OZV8-Fortress+`) (2026)
- Đồng bộ `API_V914_CATALOG` (`125` resources / `932` operations), 8-Tool MCP (`panel_config_surgeon`), các helper `oz_health_json`, `oz_ai_cache_stats`, `oz_config_inspect`, `oz_app_pulse`, `oz_webhooks`, `oz_db_tables`, và ký số `addon_9002.ozaddon`.

## [5.0.0] — OZPanel v9.1.2 (2026)
- Đồng bộ `SDK VERSION = 5.0.0`, `PANEL = 9.1.2`, bảo vệ `fcntl` đa nền tảng Linux/macOS/Windows và lưu trữ `GUIDE_9.1.2_SDK_5.0.0.html` vào `archive/`.

## [4.0.0] — OZPanel Cloud 8.6.0
- Hỗ trợ OZV7-Fortress, Omni-Channel AI ChatOps 46-Function Engine và OzonFS 8.6.0.

## [3.0.0] — OZPanel 7.3.2
- Bổ sung Web GUI Workbench actions (`gui_workbench.actions`), 72-Byte Boot-Bound Cloud Lease và đa ngôn ngữ `locales/vi.json` & `en.json`.

## [1.0.0 – 2.0.0] — OZPanel 7.2.x
- Ra mắt định dạng `.ozaddon`, 5 lifecycle hooks, ký số Ed25519 và `ozsdk.py`.
