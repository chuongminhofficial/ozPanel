# Tài liệu Toàn tập OZPanel v11.0.0

> **Phiên bản nền tảng:** `OZPanel v11.0.0` · **Website chính thức:** [https://chgm.in/oz](https://chgm.in/oz) · **Developer SDK:** `6.0.0` · **Chuẩn AI:** `MCP 2025-06-18` & `OpenAPI 3.1`  
> **Bản quyền:** © **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com)  
> **Watermark:** `OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM`

---

## Bản đồ Tài liệu

| Tài liệu | Nội dung chính |
| :--- | :--- |
| **[`../landing/index.html`](../landing/index.html)** | Trang giới thiệu sản phẩm tinh gọn (interactive showcase, 46 mô-đun, 3 chế độ, SDK 6.0.0) |
| **[`index.html`](index.html)** | Cổng tài liệu tương tác ngoại tuyến (trình tạo cấu hình MCP 10 client, bảng tra cứu tools/resources/prompts/OpenAPI) |
| **[`MCP_COMPLETE_REFERENCE_VI.md`](MCP_COMPLETE_REFERENCE_VI.md)** | Đặc tả toàn tập **MCP `2025-06-18`**: 23 remote tools, 21 local tools, 8 resources, 5 templates, 13 prompts, 30 OpenAPI AI ops, SSL/`nip.io` & IAM Pre-Flight |
| **[`SDK_6_DEVELOPER_GUIDE_VI.md`](SDK_6_DEVELOPER_GUIDE_VI.md)** | Hướng dẫn phát triển bên thứ ba **SDK 6.0.0**: `manifest.json` Schema 1 mở rộng, Python/Bash/Node.js ESM, `dev-run`, `mcp-export`, `mcp-probe`, Ed25519 |
| **[`../README.md`](../README.md)** | Hướng dẫn cài đặt 1 lệnh, cấu trúc gói Raw đã ký số Ed25519, xác minh SHA-256 và danh sách artifact phát hành |
| **[`ai-native/PAAS_DEPLOY_PLAYBOOK.md`](ai-native/PAAS_DEPLOY_PLAYBOOK.md)** | Playbook thực chiến triển khai kiểu Vercel + Supabase (`oz_oneclick_deploy`, `.env`, PostgreSQL, Redis, Docker) |

---

## 1. Cài đặt nhanh trên VPS Linux

OZPanel hỗ trợ **37 cấu hình Linux** (`Ubuntu 18.04–26.04`, `Debian 10–14`, `AlmaLinux / Rocky / RHEL / Oracle / CentOS Stream 8–10`, `CloudLinux 7–9`) trên cả `x86_64` và `ARM64`.

```bash
# Cài đặt trực tiếp 1 lệnh (tự kiểm tra SHA-256 + chữ ký Ed25519)
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash

# Kiểm tra nhanh sau cài đặt
oz --health-json
oz --gui-sso
oz --mcp-connect
```

- **CLI/TUI đáp ứng đa thiết bị:** tự động co giãn bố cục trên điện thoại, tablet và máy tính cho cả terminal truyền thống lẫn hiện đại.
- **Studio Web GUI `[27]`:** vận hành độc lập đủ 46/46 tính năng mà không cần mở cửa sổ SSH.

---

## 2. 46 Mô-đun Quản trị Lõi

| Nhóm | Phạm vi ID | Chức năng chính |
| :--- | :--- | :--- |
| **Website & PaaS** | `01–07, 09, 14, 19, 22–25, 28` | OpenLiteSpeed/Nginx/Apache2/Multi, Domain & Workspaces, SSL/ZeroSSL/IP SSL, MySQL/MariaDB/PostgreSQL/MongoDB/AdminNeo, OzonFS, FTP/FTPS, PHP 7.4–8.5, Mail DKIM/SPF/DMARC/BIMI, Node.js, Redis/Memcached/Meilisearch, Reverse Proxy, Go, Python, Website Config, URL Redirect |
| **Hệ thống & Bảo mật** | `08, 10–13, 15–18, 20–21, 26, 29–30` | SSH Ed25519, Docker Engine & Compose (**35 ops**), System Logs, Cronjob, UFW/Fail2Ban, Addon Store (`SDK 6.0.0`), Swap, ClamAV, Resource Monitor, Access Analytics 3D, System File Manager, Migration, BIND9 Authoritative DNS, Multi-Channel Notifications |
| **Nâng cao (Sponsored / ELITE)** | `31–40` | API Gateway & MCP Hub, AI DevOps 24/7, Load Balancer, OzonIAM (`[34]`), Immutable Folders (`chattr +i`), WAF ModSecurity & L7 Shield, OzonBackup + Rclone/S3, Cloudflare Anti-DDoS, Multi-Server Fleet, n8n Workflow Automation |
| **Quản trị & Hệ thống** | `27, 41–46` | ZenUI Web GUI, Help Center, 8 Ngôn ngữ, Safe Uninstaller, Core Updater, License Manager, About & Copyright |

---

## 3. Ba Chế độ Phân phối (`Freeware` / `Freemium` / `Enterprise`)

- **`freeware` (mặc định):** miễn phí hoàn toàn, mã nguồn đóng kèm watermark **Chương Minh (`https://chuongminh.com`)**, mở khóa đủ **46/46 tính năng** không cần License Key. Tính năng nâng cao hiển thị nhãn **Được tài trợ (Sponsored)**.
- **`freemium`:** chế độ phân phối linh hoạt theo danh sách hàm `1..46` và từng chức năng con (`schema_version: 2`, an toàn qua mọi bản cập nhật tương lai).
- **`enterprise`:** yêu cầu License Key `OZP-...` hợp lệ để kích hoạt các tính năng nâng cao và hiển thị nhãn **ELITE** thay cho nhãn Được tài trợ.

Xem trạng thái công khai:
```bash
curl -sS https://api.example.com/oz/api/public/edition | python3 -m json.tool
```

---

## 4. Kiến trúc Quản trị, CDN Phát hành & Đồng bộ Không Lag

- **CDN & Cập nhật (`GET /api/public/cdn-config`):** mặc định dùng **GitHub Raw** (`https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main`) kèm nguồn dự phòng tự động (`https://usercontent.chgm.in/ozpanel`). Hỗ trợ ghi đè URL HTTPS trực tiếp hoặc fallback riêng cho từng file trong 13 artifact phát hành, hoặc đổi qua biến môi trường `OZ_RELEASE_BASE_URL` / `OZ_RELEASE_FALLBACK_URLS`.
- **Đồng bộ trạng thái khởi động không lag (`GET/POST /api/public/runtime-state`):** khi gõ `oz`, hệ thống áp dụng **Stale-While-Revalidate (SWR)**: cache `< 60s` = `0ms`, cache `60–899s` = mở ngay `0ms` và đồng bộ nền bằng `ETag`/`304`, sau khi cập nhật (`.force_state_sync`) đồng bộ gọn 1 request (`≤ 1.8s`) và hiển thị tách bạch **Chế độ (`Freeware` / `Freemium` / `Enterprise`)** cùng **Trạng thái License**.
- **Bảo mật & Chống spam nhiều lớp:** CSRF, Same-Origin, CSP nonce, session `HttpOnly`/`SameSite=Strict`, giới hạn tần suất & khóa lũy tiến `60s / 300s / 1800s`, xác thực chữ ký **Ed25519** cho toàn bộ bản phát hành. Xem chi tiết tại [`../SECURITY.md`](../SECURITY.md).

---

## 5. Kết nối AI qua MCP `2025-06-18` & SDK `6.0.0`

- Xem toàn bộ **23 remote tools**, **21 local `stdio` tools**, **8 resources**, **5 templates**, **13 prompts** và **30 OpenAPI 3.1 AI ops** tại **[`MCP_COMPLETE_REFERENCE_VI.md`](MCP_COMPLETE_REFERENCE_VI.md)**.
- Xem hướng dẫn thiết kế Addon, tự động expose `api_routes` / `mcp_tools` và client **Python / Bash / Node.js ESM** tại **[`SDK_6_DEVELOPER_GUIDE_VI.md`](SDK_6_DEVELOPER_GUIDE_VI.md)**.
- Xem chi tiết triển khai ứng dụng & cơ sở dữ liệu tại **[`ai-native/PAAS_DEPLOY_PLAYBOOK.md`](ai-native/PAAS_DEPLOY_PLAYBOOK.md)**.
