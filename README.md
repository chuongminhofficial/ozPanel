<div align="center">

# ⚡ OZPanel Cloud & OzonFS — v10.0.0

**Next-Generation Linux Control Panel · Standalone Studio Web Admin GUI · 24/7 Autonomous AI SecOps/DevOps · 967 Enterprise REST API Operations · Addon SDK 5.0.0**

[![Version](https://img.shields.io/badge/version-v10.0.0-2563eb?style=for-the-badge)](https://github.com/chuongminhofficial/ozPanel)
[![Platform](https://img.shields.io/badge/Linux-x86__64%20%7C%20ARM64-10b981?style=for-the-badge)](https://github.com/chuongminhofficial/ozPanel)
[![Security](https://img.shields.io/badge/Security-OZV10--QuantumGuard%20Ed25519-f59e0b?style=for-the-badge)](SECURITY.md)
[![Modules](https://img.shields.io/badge/Modules-46%20Groups%20%C2%B7%20Studio%20GUI-7c3aed?style=for-the-badge)](docs/FEATURES.md)
[![API](https://img.shields.io/badge/OpenAPI%203.1-967%20Operations-0ea5e9?style=for-the-badge)](docs/FEATURES.md)
[![M8ven Score](https://m8ven.ai/badge/mcp/chuongminhofficial/ozpanel)](https://m8ven.ai/mcp/chuongminhofficial/ozpanel?s=readme)
</div>

---

## Tổng quan (Overview)

**OZPanel v10.0.0** là nền tảng quản trị máy chủ Linux tốc độ Native (Ubuntu / Debian / AlmaLinux / Rocky / CentOS / RHEL — hỗ trợ **x86_64 & ARM64**), kết hợp **46 nhóm chức năng thương mại**, giao diện **Studio Web Admin GUI `[27]` hoạt động độc lập 100% không phụ thuộc CLI** (Light/Dark Mode, 16-tab Site Modification, App Store, 6-card Settings), cổng **Enterprise API Gateway `[31]` chuẩn OpenAPI 3.1 (967 operations / 125 resources)**, trình quản lý tệp & IDE **OzonFS `[5]`**, **Kỹ sư Trưởng AI SecOps/DevOps trực 24/7 `[32]`** tích hợp **9-Tool MCP Server**, và bộ phát triển mở rộng **OZPanel Addon SDK 5.0.0** ký số Ed25519.

> **Kho lưu trữ Public này chỉ phân phối các tệp nhị phân đã biên dịch & ký số dạng Raw (`raw.githubusercontent.com`) cùng bộ công cụ công khai `sdk-5.0.0/` — tuyệt đối không chứa mã nguồn lõi.**

---

## Cài đặt nhanh 1 dòng trực tiếp qua GitHub Raw (Direct Raw Install)

Yêu cầu: Máy chủ Linux (`root` / `sudo`), kiến trúc `x86_64` hoặc `ARM64`.

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo OZ_RELEASE_BASE_URL="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main" bash
```

Hoặc tải về và tự xác minh mã băm SHA-256 trước khi chạy:

```bash
curl -fsSLO https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh
curl -fsSLO https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh.sha256
sha256sum -c install.sh.sha256 && sudo OZ_RELEASE_BASE_URL="https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main" bash install.sh
```

Sau khi cài đặt hoàn tất, mở Control Panel bằng lệnh:
```bash
oz
```

---

## Tải trực tiếp tệp thành phẩm dạng Raw (`raw.githubusercontent.com`)

Toàn bộ gói cài đặt nhị phân đã biên dịch và chữ ký số (`sequence: 1796054923014`) nằm trực tiếp trên nhánh `main` để tải thẳng bằng `curl` / `wget`:

| Tệp thành phẩm | Kiến trúc / Vai trò | Link tải trực tiếp (Direct Raw URL) | SHA-256 |
| :--- | :--- | :--- | :--- |
| `install.sh` | Trình cài đặt & xác thực chữ ký Ed25519 tự động (`15566` B) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh` | `855a9691e4bb4c9772bb9ecc1d8c759dfd3f4f2199a46d25a55cd90ad6b510a6` |
| `oz_installer_vi` | Binary Native Launcher `Linux x86_64 / amd64` (`9145944` B) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi` | `fe4a09798b857556afcd0a9db76a2ac37dda774b6c015fd25cde2769be737c57` |
| `oz_installer_vi-arm64` | Binary Native Launcher `Linux ARM64 / aarch64` (`8636496` B) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi-arm64` | `3e1820ad24149ddf9229e816014a1824d98aa4ddf788b70c63a6e111a74db304` |
| `release.manifest.json` | Manifest kích thước, SHA-256 & `sequence: 1796054923014` chống rollback | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.json` | — |
| `release.manifest.sig` | Chữ ký số **Ed25519 (64-byte)** của Publisher | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.sig` | — |
| `oz_installer_vi.sha256` | Checksum SHA-256 cho bản `x86_64` | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi.sha256` | — |
| `oz_installer_vi-arm64.sha256` | Checksum SHA-256 cho bản `ARM64` | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi-arm64.sha256` | — |
| `install.sh.sha256` | Checksum SHA-256 cho `install.sh` | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh.sha256` | — |
| `version.txt` | Phiên bản gói nhị phân đã ký hiện hành (`9.1.4`) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/version.txt` | — |
| `sdk-5.0.0/addon_9002.ozaddon` | Gói Addon mẫu Native ký Ed25519 (SDK 5.0.0) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/sdk-5.0.0/addon_9002.ozaddon` | `0bd4da3cbb82aefce40f5029873d40bb50895154da29d38774e9214013850469` |

---

## Điểm nổi bật hệ sinh thái v10.0.0

| Trụ cột | Tính năng nổi bật |
| :--- | :--- |
| **🖥️ Studio Web Admin GUI `[27]` (Độc lập 100% CLI)** | Giao diện Studio trực quan (Light & Dark Mode), bảng lệnh nhanh `Ctrl+K`, hộp thoại **Site Modification 16-tab**, **App Store** (`Official App` / `Third-party Plug-ins` + `Display on Home`), **System Monitor** đa biểu đồ, **6-card Settings** và **1-Click SSO (<50ms AdminNeo DB)**. |
| **📬 Mail Anti-Spam 10/10, BIMI & Cloudflare `[9]`** | Chống đánh dấu spam đa tên miền (SPF, DKIM 2048-bit, DMARC, MTA-STS, TLS-RPT, rDNS, RBL), hỗ trợ bản ghi **Logo thương hiệu BIMI** (SVG Tiny PS + VMC) và đẩy tự động lên Cloudflare với 2 chế độ **`smart_merge`** (gộp thông minh không làm hỏng bản ghi hiện có) hoặc **`overwrite`** (Elite). |
| **🤖 Kỹ sư AI SecOps/DevOps 24/7 `[32]` & 9-Tool MCP** | Tự động phân tích sâu log & file cấu hình, thực thi chuỗi phức tạp trong **1 prompt duy nhất**, kiểm toán tư thế bảo mật 24/7 (`panel_security_posture`) và cảnh báo thích ứng theo tải hệ thống không gây spam. |
| **🔌 Enterprise API Gateway `[31]`** | Chuẩn **OpenAPI 3.1** với **967 operations / 125 resources** (Workspaces `[W1..WN]`, Mail BIMI & Cloudflare Push, Docker 12-App & Live Limits, Sticky Load Balancer, Timed Immutable Folder, L7 WAF Shield, Parallel Fleet Matrix, HMAC Alerts). |
| **🧩 Addon Store `[15]` & SDK 5.0.0** | Bộ công cụ công khai tại [`sdk-5.0.0/`](sdk-5.0.0/) kèm [tài liệu hướng dẫn tương tác v10.0.0](sdk-5.0.0/GUIDE_10.0.0_SDK_5.0.0.html) và mẫu addon ký số Ed25519 (`addon_9002.ozaddon`). |
| **🛡️ Bảo mật `OZV10-QuantumGuard` & Cloud Lease 12h** | Ký số **Ed25519** chống hạ cấp (`sequence: 1796054923014`), S-Box biến thiên theo thiết bị, Cloud Lease `12h` (`43200s`) giảm >50% tải kết nối về License Server, xóa trắng FD bộ nhớ `<1.5ms`. |

---

## Xác thực tính toàn vẹn gói phát hành (Release Verification)

Mọi bản phát hành trên nhánh `main` đều đi kèm:
- `release.manifest.json` — Danh sách tệp, kích thước byte chính xác, mã băm SHA-256 và số thứ tự `sequence` chống hạ cấp (anti-rollback).
- `release.manifest.sig` — Chữ ký số **Ed25519 (64-byte)** do Publisher ký.
- `*.sha256` — Mã băm SHA-256 riêng cho từng binary (`oz_installer_vi`, `oz_installer_vi-arm64`, `install.sh`).

Xem chi tiết 46 nhóm tính năng tại [docs/FEATURES.md](docs/FEATURES.md) và chính sách bảo mật tại [SECURITY.md](SECURITY.md).

---
<div align="center">
Phát triển bởi Chương Minh® Studio · Commercial Production Edition
</div>
