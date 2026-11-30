# Báo cáo Kiểm định Toàn diện — OZPanel SDK 5.0.0 (Đồng bộ OZPanel v10.0.0 · `OZV10-QuantumGuard`)

- **Phiên bản đồng bộ**: `OZPanel v10.0.0` (`OZV10-QuantumGuard` / Cloud Lease 12h `43200s` / `OzonFS 10.0.0`) · `Addon SDK 5.0.0` (`schema: 1`)
- **Bộ kiểm thử tự động**: `tests/test_sdk.py` (`python3 -m unittest discover -s tests -p "test_*.py" -v`)
- **Kiểm tra cú pháp Bash (`bash -n`), chữ ký Ed25519 (`OpenSSL 3+`), SHA-256 Sidecars & Giao diện Web (`consistency.mjs`)**: Đạt 100%.

## Danh mục Kiểm định & Đồng bộ Kỹ thuật (Rev 10.0.0)

1. **Đồng bộ `OZV10-QuantumGuard` & Cloud Lease 12 giờ (`43200s`, `<Q` Little-Endian):**
   - Cả `ozsdk.py:inspect_lease_status()` và `lib/ozaddon.py:Context.lease_status()` giải mã đồng nhất little-endian `<Q` tại `runtime.lease[32:40]` (giữ fallback `>Q` cho test fixture cũ).
   - Đồng bộ `LEASE_TTL_SECONDS = 43200` (12 giờ), `SHIELD_ENGINE = 'OZV10-QuantumGuard'`, `PANEL = '10.0.0'`, `MCP_TOOLS_V1000` (9 công cụ kèm `panel_security_posture`).
2. **Đồng bộ `API_V1000_CATALOG` đầy đủ `125` Resources / `967` Operations & định tuyến `GET`:**
   - Bổ sung toàn bộ 35 thao tác v10.0.0 (`domains/{workspaces_*,site_mod_*}`, `database/sso_fast`, `mail/{bimi_*,cf_dns_push,deliverability}`, `docker/{compose_validate,container_limits,security_audit,store_catalog,store_deploy}`, `loadbalancer/{algorithms,sticky_set}`, `securefolder/{timed_unlock,integrity_*}`, `waf/{l7_shield,whitelist_*}`, `ddos/{proxy_toggle,purge_urls,sync_real_ip}`, `fleet/{matrix,batch_request}`, `automation/templates`, `notifications/{history,diagnostics,extended_configure}`, `ai/security_posture`), giữ bí danh tương thích `API_V914_CATALOG`.
   - Bổ sung 4 helpers mới cho `lib/ozaddon.py` & `lib/ozaddon.sh`: `oz_workspaces`, `oz_bimi`, `oz_mail_cf_push`, `oz_security_posture`.
3. **Toàn vẹn Chữ ký Ed25519 & Sidecar SHA-256 của Gói Mẫu `addon_9002.ozaddon`:**
   - Giữ nguyên tuyệt đối gói mẫu đã ký số `addon_9002.ozaddon`, `addon_9002.sh`, `addon_demo_9001.sh` cùng `publisher-demo-public.pem` và các tệp `.sha256` khớp 100%.
4. **Tài liệu Web Tương tác `GUIDE_10.0.0_SDK_5.0.0.html`:**
   - Lưu trữ `GUIDE_9.1.4_SDK_5.0.0.html` vào `archive/`, phát hành `GUIDE_10.0.0_SDK_5.0.0.html` đạt kiểm định `consistency.mjs` (0 lỗi tràn khung ở 1440px & 390px, độ tương phản chuẩn AA Sáng/Tối).
5. **Phạm vi Unit Test Mới (`test_v1000_*` trong `tests/test_sdk.py`):**
   - `test_v1000_quantumguard_mcp9_and_new_api_helpers` cùng toàn bộ các test vòng đời v7.2.x -> v9.1.4 -> v10.0.0.
