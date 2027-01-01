<div align="center">

# OZPanel v11.0.0

**Enterprise Linux Control Plane · Multi-Server Stack · AI-Native MCP Server**

*Nền tảng quản trị máy chủ Linux hiệu năng cao, tích hợp Web GUI tinh gọn và chuẩn kết nối **MCP `2025-11-25` + OAuth 2.1** — thiết kế & kiến trúc độc lập bởi **[ozpanel.top](https://ozpanel.top)**.*

[![English](https://img.shields.io/badge/lang-English-0969da?style=flat-square)](./README.md)
[![Tiếng Việt](https://img.shields.io/badge/lang-Ti%E1%BA%BFng%20Vi%E1%BB%87t-20a53a?style=flat-square)](./README.vi.md)

[![Version](https://img.shields.io/badge/version-v11.0.0-20a53a?style=flat-square)](https://github.com/chuongminhofficial/ozPanel)
[![Platform](https://img.shields.io/badge/linux-x86__64%20%7C%20arm64-1c222b?style=flat-square)](https://ozpanel.top)
[![Windows](https://img.shields.io/badge/Windows-Microsoft%20Store%20(Mi%E1%BB%85n%20ph%C3%AD)-0078D4?style=flat-square&logo=windows)](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN)
[![Security](https://img.shields.io/badge/verified-Ed25519%20%2B%20SHA--256-0969da?style=flat-square)](./release.manifest.json)
[![MCP](https://img.shields.io/badge/MCP-2025--11--25%20%7C%20OAuth%202.1-8250df?style=flat-square)](./docs/MCP_COMPLETE_REFERENCE_VI.md)
[![SDK](https://img.shields.io/badge/SDK-v6.0.0%20(MIT)-0ea5e9?style=flat-square)](./sdk/)
[![License](https://img.shields.io/badge/license-Hybrid%20(Proprietary%20%2B%20MIT)-orange?style=flat-square)](./LICENSE)

[Trang chủ](https://ozpanel.top) · [Bản Windows (Miễn phí)](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN) · [Cài đặt nhanh](#-cài-đặt-nhanh-1-lệnh) · [Điểm mạnh cốt lõi](#-điểm-mạnh-cốt-lõi) · [Nhà tài trợ](#-tìm-kiếm-nhà-tài-trợ--đối-tác) · [SDK & Tài liệu](#-sdk--tài-liệu-tích-hợp)

<br/>

<img src="./assets/ozpanel-gui-dark-v11.webp" alt="Giao diện Web GUI Studio OZPanel v11.0.0 (Xanh da trời & Màu đất)" width="820" />

<br/>

<details>
<summary><b>Xem thêm ảnh thực tế: Master-Detail 1:1 CLI Workbench &amp; Giao diện CLI</b></summary>
<br/>
<img src="./assets/ozpanel-gui-workbench-v11.webp" alt="Master-Detail 1:1 CLI Workbench OZPanel v11.0.0" width="820" />
<br/><br/>
<img src="./assets/ozpanel-cli-v11.webp" alt="Giao diện dòng lệnh OZPanel v11.0.0 CLI" width="820" />
</details>

</div>

---

## Tổng quan

**OZPanel** là bảng điều khiển máy chủ Linux thế hệ mới dành cho **SysAdmin, DevOps, Agency và đội ngũ SaaS** cần một Control Plane nhẹ, bảo mật cao, dễ tự động hóa và sẵn sàng cho kỷ nguyên AI Agent.

Được xây dựng theo triết lý **Zero-Bloat, Security-First & Production-Ready**, OZPanel kết hợp **Web GUI Studio `[27]`** (tông màu Xanh da trời & Đất, Phosphor Icons offline, 1:1 Master-Detail CLI Workbench đủ 46/46 hàm, trang Login tối giản tự động nhận ngôn ngữ trình duyệt, Persistent 1-Click SSO) với cụm multi-server **Nginx + OpenLiteSpeed**, quản trị dữ liệu tập trung (**PostgreSQL, MySQL/MariaDB, MongoDB, Redis**) và cổng **Enterprise AI-Native MCP Server** (`2025-11-25` + OAuth 2.1) giúp Antigravity, Gemini, Claude, ChatGPT, Cursor hay VS Code thao tác hạ tầng an toàn qua phân quyền Atomic IAM.

---

## Cài đặt nhanh 1 lệnh

Hỗ trợ **Ubuntu, Debian, RHEL, CentOS, AlmaLinux, Rocky Linux, Alpine và Arch Linux** (`x86_64` / `arm64`). Trình cài đặt tự động xác thực chữ ký số **Ed25519**, đối chiếu **SHA-256** và hỗ trợ rollback nguyên tử khi có lỗi.

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash
```

Cài trọn bộ gồm **Developer SDK 6.0.0 (MIT)**, **MCP Bridge** và **Tài liệu Offline**:

```bash
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash -s -- --full
```

Hoặc khi đã đăng nhập trực tiếp bằng quyền `root`:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh)
```

Sau khi hoàn tất, gõ `oz` để mở bảng điều khiển.


### Phiên bản Windows (Hoàn toàn miễn phí)

Nếu cần dùng OZPanel trên **Windows**, phiên bản chính thức đã có trên Microsoft Store và **hoàn toàn miễn phí**:

- **Microsoft Store (Miễn phí):** [Tải OZPanel cho Windows](https://apps.microsoft.com/detail/xpfcc9clwd2v7c?hl=vi-VN&gl=VN)

---

## Điểm mạnh cốt lõi

| Trụ cột | Năng lực nổi bật trong v11.0.0 |
|---|---|
| **Web GUI Studio `[27]`** | Giao diện Studio độc lập đáp ứng PC/Tablet/Mobile (Xanh da trời & Màu đất, Phosphor Icons offline, Sáng/Tối), **Master-Detail 1:1 CLI Workbench** đủ **46/46 hàm**, trang Login tối giản tự đổi ngôn ngữ trình duyệt và **Persistent 1-Click SSO** không bị văng phiên. |
| **Multi-Server Web Stack** | Hỗ trợ linh hoạt **Nginx Frontend + OpenLiteSpeed Backend**, quản lý vhost, reverse proxy, load balancing, HTTP/3 và chống xung đột cổng GUI tự động. |
| **AI-Native MCP Server** | Tích hợp **27 curated tools + `oz_shell_exec`**, chuẩn **MCP `2025-11-25`**, xác thực **OAuth 2.1 + PKCE S256**, Streamable HTTP (`https://1.2.3.4:2083/mcp`) và SSE (`https://1.2.3.4:2083/mcp/sse`) trên cổng HTTPS quản trị `:2083`. |
| **App PaaS & Containers** | Triển khai nhanh **Go, Node.js, Python**, **Docker & Docker Compose** (store catalog, backup volume, security audit, giới hạn tài nguyên). |
| **Database & Cache Suite** | Quản trị **PostgreSQL, MySQL/MariaDB, MongoDB, Redis** trực quan: xem schema, AdminNeo 1-Click SSO, tối ưu, sao lưu và đồng bộ cloud. |
| **DevSecOps & IAM** | Tường lửa UFW/iptables, ModSecurity WAF, đồng bộ **Cloudflare Anti-DDoS / DNS**, SSL tự động (Let's Encrypt / ZeroSSL), cách ly sub-user theo Atomic IAM `[34]`. |
| **OzonFS File Manager** | Trình quản lý tệp tốc độ cao trên nền web, tối ưu cho cả desktop lẫn mobile, hỗ trợ SSO 8 giờ và kiểm tra cú pháp cấu hình an toàn. |
| **Phân phối ký số** | Binary biên dịch tĩnh (`stripped`) cho `x86_64` và `aarch64`, ký số **Ed25519**, kiểm tra toàn vẹn **SHA-256** và chống hạ phiên bản trái phép. |
| **Mở rộng bằng SDK v6.0** | Hệ sinh thái **Add-on SDK v6.0.0** + **MCP Bridge** mã nguồn mở (MIT) cho phép lập trình viên tự do xây dựng tích hợp và add-on riêng. |

---

## Tìm kiếm Nhà tài trợ & Đối tác

OZPanel đang ở giai đoạn mở rộng hệ sinh thái và tìm kiếm sự đồng hành từ các doanh nghiệp, tổ chức và cộng đồng công nghệ qua **3 nhóm tài trợ trọng tâm**:

- **Nhà tài trợ Công nghệ (Infrastructure & Cloud Sponsors):** Tài trợ VPS/Dedicated server đa kiến trúc (`x86_64` / `arm64`), CDN / Object Storage, tài nguyên CI/CD hoặc công cụ bảo mật để vận hành phòng lab kiểm thử tự động, mirror tải nhanh và benchmark đa distro Linux.
- **Nhà tài trợ Truyền thông & Cộng đồng (Media & Growth Sponsors):** Đồng hành lan tỏa OZPanel tới cộng đồng SysAdmin, DevOps, hosting provider, reviewer công nghệ và các kênh tin tức chuyên ngành tại Việt Nam & quốc tế.
- **Nhà tài trợ Mã nguồn mở & Hệ sinh thái (Open-Source Sponsors):** Tài trợ kinh phí phát triển SDK mở (`sdk/`), cầu nối AI (`mcp-bridge/`), tài liệu đa ngôn ngữ, kiểm toán bảo mật độc lập (security audit) và duy trì lâu dài phiên bản miễn phí cho cộng đồng.

**Quyền lợi dành cho đối tác & nhà tài trợ:** Gắn logo và liên kết nổi bật trên README, [ozpanel.top](https://ozpanel.top) và tài liệu chính thức; ưu tiên hỗ trợ tích hợp/add-on theo yêu cầu; quyền truy cập sớm các bản phát hành thử nghiệm và ghi danh vĩnh viễn tại mục **Founding Sponsors**.

> Liên hệ hợp tác, tài trợ hoặc tư vấn kiến trúc hệ thống / DevSecOps riêng: **[ozpanel.top](https://ozpanel.top)** · **[ozpanel.top/sponsors](https://ozpanel.top/sponsors)**

---

## Liên kết Raw trực tiếp (v11.0.0)

| Thành phần | Liên kết Raw |
|---|---|
| Script cài đặt đa năng | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh` |
| Binary máy khách (`x86_64 / amd64`) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi` |
| Binary máy khách (`aarch64 / arm64`) | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/oz_installer_vi-arm64` |
| Manifest phát hành | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.json` |
| Chữ ký số Ed25519 | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/release.manifest.sig` |
| Phiên bản hiện tại | `https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/version.txt` |

---

## Kết nối AI Agent qua MCP (Cổng `:2083`)

Tạo Bearer Token trong **`[27]` Web GUI Studio → `[31]` API Gateway & MCP Hub** (hoặc CLI `oz` → `[31]`), sau đó kết nối qua cổng HTTPS quản trị **`:2083`**:

```bash
# Kết nối tự động 1 dòng cho Claude Code, Cursor, VS Code, Windsurf, Codex & Gemini CLI
curl -fsSL "https://1.2.3.4:2083/api/mcp/connect.sh" | bash -s -- \
  --url "https://1.2.3.4:2083/mcp" \
  --token "YOUR_API_TOKEN" \
  --all --verify
```

- **MCP Streamable HTTP (chính):** `https://1.2.3.4:2083/mcp` *(hoặc `https://1.2.3.4.nip.io:2083/mcp` / `https://panel.example.com:2083/mcp`)*
- **MCP Legacy SSE:** `https://1.2.3.4:2083/mcp/sse`
- **MCP Server Card & OAuth 2.1:** `https://1.2.3.4:2083/.well-known/mcp.json` · `https://1.2.3.4:2083/.well-known/oauth-protected-resource`

---

## SDK & Tài liệu tích hợp

- **Add-on SDK v6.0.0 (MIT):** [`sdk/`](./sdk/) — thư viện Python/Node/Bash, ví dụ add-on MCP và bộ kiểm thử.
- **MCP Bridge (MIT):** [`mcp-bridge/`](./mcp-bridge/) — cầu nối `ozpanel_mcp_bridge.py` và script đăng ký nhanh.
- **Tài liệu MCP Server & OAuth 2.1:** [`docs/MCP_COMPLETE_REFERENCE_VI.md`](./docs/MCP_COMPLETE_REFERENCE_VI.md)
- **Tài liệu đầy đủ & Hướng dẫn SDK:** [`docs/FEATURES.md`](./docs/FEATURES.md) · [`docs/DOCUMENTATION_VI.md`](./docs/DOCUMENTATION_VI.md) · [`docs/SDK_6_DEVELOPER_GUIDE_VI.md`](./docs/SDK_6_DEVELOPER_GUIDE_VI.md)
- **Nhật ký phiên bản, Bảo mật & Hỗ trợ:** [`CHANGELOG.md`](./CHANGELOG.md) · [`SECURITY.md`](./SECURITY.md) · [`SUPPORT.md`](./SUPPORT.md) · [`CONTRIBUTING.md`](./CONTRIBUTING.md)

---

## Mô hình Bản quyền (Hybrid License)

Repo này áp dụng mô hình **Proprietary Binaries + Open Ecosystem (MIT)** (chi tiết tại [`LICENSE`](./LICENSE)) nhằm vừa đảm bảo minh bạch cho cộng đồng, vừa bảo vệ quyền sở hữu trí tuệ của lõi hệ thống:

- **Phần mã nguồn mở (MIT):** Trình cài đặt (`install.sh`), bộ Add-on SDK (`sdk/`), cầu nối AI (`mcp-bridge/`) và tài liệu công khai (`docs/`, `README*.md`) được phép sử dụng, chỉnh sửa và tích hợp tự do theo giấy phép MIT.
- **Phần nhị phân độc quyền (All Rights Reserved):** Các tệp thực thi đã biên dịch (`oz_installer_vi`, `oz_installer_vi-arm64`) và lõi hệ thống thuộc bản quyền của **[ozpanel.top](https://ozpanel.top)** — được phép cài đặt và vận hành theo điều khoản Freeware/Enterprise; nghiêm cấm dịch ngược, phân phối lại bản chỉnh sửa hoặc gỡ bỏ cơ chế bảo vệ bản quyền.

---

<div align="center">

**Từ khóa SEO:** *OZPanel · Linux Control Plane · Hosting Control Panel · Nginx OpenLiteSpeed Multi-Server · AI-Native MCP Server · OAuth 2.1 DevOps · aaPanel Alternative · Docker PaaS · VPS Management Tool · OzonFS*

**Phát triển & Kiến trúc bởi [ozpanel.top](https://ozpanel.top)** · [ozpanel.top](https://ozpanel.top) · [chuongminh.com/ozpanel](https://ozpanel.top) · © 2026 All Rights Reserved

</div>
