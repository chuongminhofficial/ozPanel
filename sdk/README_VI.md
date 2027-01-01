# OZPanel Developer SDK 6.0.0

> Bộ công cụ phát triển bên thứ ba được thiết kế lại toàn diện cho **OZPanel v11.0.0** — hỗ trợ Addon `.ozaddon` (tương thích ngược `manifest.json` Schema 1), **MCP `2025-06-18`**, **REST API Gateway `[31]` (125 resources / 967 operations)**, **PaaS (Node/Go/Python/Docker/PostgreSQL/Redis)**, **3 Chế độ (`Freeware` / `Freemium` / `Enterprise`)** và thư viện **Python · Bash · Node.js ESM** (zero external dependencies).
>
> **Bản quyền:** © **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com) · Watermark: `OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM`.

---

## Cấu trúc thư mục `sdk/`

| Đường dẫn | Vai trò |
| :--- | :--- |
| `ozsdk.py` | CLI thống nhất (`--version`, `doctor`, `init`, `dev-run`, `validate`, `audit`, `mcp-catalog`, `mcp-export`, `mcp-config`, `mcp-probe`, `keygen`, `pack`, `verify`, `trust`, `install`, `run`, `health`, `rollback`, `remove`, `sbom`, `store-payload`, `catalog`, `edition-status`, `cdn-config`, `runtime-state`, `runtime-install`) |
| `ozsdk_pkg/` | Core Python module tách lớp rõ ràng: `catalog.py`, `manifest.py`, `crypto.py`, `audit.py`, `packaging.py`, `mcp_tools.py`, `lifecycle.py`, `inspect.py` |
| `lib/ozaddon.py` | Runtime Python + `MCPClient` (Streamable HTTP `2025-06-18`, auto-`/mcp`, `Mcp-Session-Id`) + `Context` (REST, PaaS, DB, Redis, IAM, Edition, CDN Config, Runtime State, AI Audit) |
| `lib/ozaddon.sh` | Helper Bash (`oz_mcp_tools`, `oz_mcp_call`, `oz_mcp_whoami`, `oz_paas_deploy`, `oz_redis_ping`, `oz_db_preview`, `oz_edition_info`, `oz_cdn_config`, `oz_runtime_state`, `oz_ai_audit`, ...) |
| `lib/ozaddon.mjs` | Client **Node.js 18+ ESM** (zero deps, built-in `fetch`): `OzPanelClient` (`cdnConfig()`, `runtimeState()`, ...) & `OzMCPClient` |
| `examples/mcp-addon/` | Addon mẫu Native SDK 6.0.0 (`id: 9010`) khai báo `api_routes`, `mcp_tools`, `editions`, `iam_scopes`, `gui_workbench` |
| `examples/python-mcp-client/` | Script mẫu kết nối remote MCP `2025-06-18` bằng Python |
| `examples/node-mcp-client/` | Script mẫu kết nối remote MCP `2025-06-18` bằng Node.js ESM |
| `examples/classic/` | Script mẫu đơn tệp Bash (`addon_demo_9001.sh`) |
| `dist/` | Gói demo đã ký Ed25519: `addon_9010.ozaddon`, `.sha256`, `publisher-demo-public.pem` |
| `tests/test_sdk_v6.py` | Bộ kiểm thử tự động toàn diện (Python + Bash + live mock HTTP/MCP + Node.js ESM) |

---

## Bắt đầu nhanh trong 60 giây

```bash
# 1. Kiểm tra môi trường SDK 6.0.0
python3 sdk/ozsdk.py doctor
python3 sdk/ozsdk.py mcp-catalog --transport all

# 2. Khởi tạo Addon có khai báo MCP Tool & REST Route (template: standard | mcp | paas | python | node)
python3 sdk/ozsdk.py init ./my-mcp-addon --id 9020 --publisher my-studio --name "My MCP Addon" --template mcp

# 3. Chạy thử trong sandbox cục bộ (không cần root)
python3 sdk/ozsdk.py dev-run ./my-mcp-addon --gui --action 1

# 4. Kiểm tra schema, rà soát bảo mật OZV10-QuantumGuard & xuất bản vá routes.json cho MCP hot-reload
python3 sdk/ozsdk.py validate ./my-mcp-addon
python3 sdk/ozsdk.py audit ./my-mcp-addon
python3 sdk/ozsdk.py mcp-export ./my-mcp-addon --out ./my-mcp-addon/dist/mcp-export.json

# 5. Ký số Ed25519 & đóng gói .ozaddon
python3 sdk/ozsdk.py keygen --out /tmp/my-keys
python3 sdk/ozsdk.py pack ./my-mcp-addon --out ./my-mcp-addon/dist/addon_9020.ozaddon --sign-key /tmp/my-keys/publisher-private.pem
python3 sdk/ozsdk.py verify ./my-mcp-addon/dist/addon_9020.ozaddon --pub-key /tmp/my-keys/publisher-public.pem

# 6. Tạo cấu hình MCP client & kiểm thử kết nối live tới VPS (kèm cổng HTTPS :2083)
python3 sdk/ozsdk.py mcp-config --url https://1.2.3.4:2083/mcp --client antigravity
python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4:2083/mcp --token "$OZPANEL_API_TOKEN"
```

---

## Tài liệu đầy đủ
- **Hướng dẫn phát triển SDK 6.0.0:** [`../docs/SDK_6_DEVELOPER_GUIDE_VI.md`](../docs/SDK_6_DEVELOPER_GUIDE_VI.md)
- **Đặc tả MCP `2025-06-18` toàn tập:** [`../docs/MCP_COMPLETE_REFERENCE_VI.md`](../docs/MCP_COMPLETE_REFERENCE_VI.md)
- **Cổng tài liệu tương tác HTML:** [`../docs/index.html`](../docs/index.html)
- **Trang giới thiệu sản phẩm:** [`../landing/index.html`](../landing/index.html)
