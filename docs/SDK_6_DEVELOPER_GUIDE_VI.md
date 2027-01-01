# Hướng dẫn Phát triển Bên thứ ba — OZPanel Developer SDK 6.0.0

> **Phiên bản SDK:** `6.0.0` (tương thích ngược `manifest.json` Schema `1` của **OZPanel v11.0.0 Core**)  
> **Nền tảng:** `OZPanel v11.0.0` · **MCP:** `2025-06-18` · **Runtime:** Python 3.8+ stdlib · Bash · Node.js 18+ ESM (zero external deps)  
> **Bản quyền:** © **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com)

---

## 1. Có gì mới trong SDK 6.0.0 (so với SDK 5.0.0)

| Hạng mục | SDK 5.0.0 (Cũ) | SDK 6.0.0 (`sdk/`) |
| :--- | :--- | :--- |
| Kiến trúc mã nguồn | 1 tệp đơn `ozsdk.py` (~212 KB) | Tách lớp sạch trong `sdk/ozsdk_pkg/` (`catalog`, `manifest`, `crypto`, `audit`, `packaging`, `mcp_tools`, `lifecycle`, `inspect`) |
| Ngôn ngữ client | Python + Bash | **Python + Bash + Node.js 18+ ESM** (`sdk/lib/ozaddon.mjs`) |
| Tích hợp MCP | Chỉ liệt kê 9 tool cũ | Chuẩn **MCP `2025-06-18`**: 23 remote / 21 local tools, `MCPClient`, `OzMCPClient`, `mcp-catalog`, `mcp-export`, `mcp-config`, `mcp-probe` |
| Khai báo Addon | `manifest.json` cơ bản | Giữ `"schema": 1`, bổ sung trường tùy chọn `editions`, `iam_scopes`, `api_routes`, `mcp_tools` |
| Chạy thử cục bộ | Phải cài vào `/etc/ozon` | **`ozsdk.py dev-run`** chạy sandbox cô lập không cần root |
| Kiểm toán tĩnh | Boundary + syntax | Bổ sung phát hiện token `ozt_...` cứng, `localStorage` lưu secret, `node --check`, bắt buộc `confirm: boolean` cho MCP tool phá hủy |
| SBOM | `ozpanel.sdk.sbom/1` | **`ozpanel.sdk.sbom/2`** gồm `mcp_tools`, `api_routes`, `editions`, `iam_scopes` |
| Templates `init` | 1 mẫu mặc định | 5 mẫu: `standard`, `mcp`, `paas`, `python`, `node` |

---

## 2. Cấu trúc `manifest.json` Schema 1 (Mở rộng SDK 6.0.0)

Tất cả các trường mới đều là **tùy chọn** để giữ tương thích 100% với trình cài đặt trong `panel.sh`:

```json
{
  "schema": 1,
  "id": 9010,
  "publisher": "oz-demo",
  "name": "OZ MCP Demo Addon (SDK 6.0.0)",
  "version": "6.0.0",
  "min_panel_version": "11.0.0",
  "category": "mcp",
  "editions": ["freeware", "freemium", "enterprise"],
  "iam_scopes": {
    "required_features": [15, 31],
    "allow_destructive": false,
    "scopes": ["system.read", "ai.read", "mcp.use"]
  },
  "entrypoint": "bin/main.sh",
  "architectures": ["any"],
  "permissions": ["system.read", "ai.read", "mcp.use"],
  "hooks": {
    "install": "hooks/install.sh",
    "upgrade": "hooks/upgrade.sh",
    "health": "hooks/health.sh",
    "rollback": "hooks/rollback.sh",
    "uninstall": "hooks/uninstall.sh"
  },
  "locales": { "vi": "locales/vi.json", "en": "locales/en.json" },
  "gui_workbench": {
    "actions": [{ "key": "1", "label": "Kiểm tra hệ thống" }]
  },
  "api_routes": {
    "addon_oz_demo": {
      "status": { "method": "GET", "permission": "system.read", "confirm": false, "desc": "Addon status" }
    }
  },
  "mcp_tools": [
    {
      "name": "oz_addon_demo_status",
      "title": "OZ Demo Addon Status",
      "description": "Return live OS release and addon health.",
      "action_key": "1",
      "resource": "addon_oz_demo",
      "action": "status",
      "permission": "system.read",
      "read_only": true,
      "destructive": false,
      "idempotent": true,
      "input_schema": { "type": "object", "properties": {} }
    }
  ]
}
```

### Quy tắc đặt tên an toàn cho MCP Tool bên thứ ba
- `mcp_tools[].name` khớp `^[a-z][a-z0-9_]{2,63}$`.
- Không được trùng với 23 tool remote hoặc 21 tool local gốc.
- Nếu bắt đầu bằng `oz_` hoặc `panel_`, **bắt buộc** dùng tiền tố **`oz_addon_`** hoặc **`addon_`**.
- Nếu `destructive: true` (và `read_only: false`), **`audit` yêu cầu** khai báo `"confirm": {"type": "boolean"}` trong `input_schema.properties`.

---

## 3. Tự động Expose Addon thành MCP Tool (`mcp-export` → `routes.json`)

```bash
python3 sdk/ozsdk.py mcp-export ./my-mcp-addon --out ./my-mcp-addon/dist/mcp-export.json
```

File đầu ra gồm:
- `routes_patch.resources`: trộn vào `/etc/ozon/api_gateway/routes.json` — `ozon-api` tự động **hot-reload** không cần khởi động lại hay sửa code Go.
- `expanded_mode_tools`: danh sách tool dạng `oz_cap_<resource>__<action>` khi kết nối với `?mode=expanded`.
- `mcp_tools`: định nghĩa chuẩn MCP `2025-06-18` (gồm `inputSchema` & `annotations`).
- `discovery_examples`: mẫu gọi qua `oz_discover_capabilities` và `oz_invoke_capability`.

---

## 4. Thư viện Runtime Đa ngôn ngữ

### 4.1. Python (`sdk/lib/ozaddon.py`)
- **`MCPClient`:** `initialize()`, `list_tools()`, `call_tool()`, `list_resources()`, `read_resource()`, `list_prompts()`, `whoami()`, `discover_capabilities()`, `invoke_capability()` (tự nối `/mcp`, theo dõi `Mcp-Session-Id`, chặn redirect, bắt buộc HTTPS hoặc loopback HTTP).
- **`Context` (Addon runtime):** kế thừa toàn bộ helper v11.0.0 (`get`, `set`, `log`, `t`, `os`, `api`, `api_call`, `shield_status`, `lease_status`, `health_json`, `workspaces`, `mail_bimi`, `mail_cf_push`, `security_posture`, `sso_link`) và bổ sung:
  - `paas_deploy()`, `paas_code_edit()`, `paas_db_migrate()`
  - `redis_ping()`, `redis_keys()`, `redis_get()`, `redis_set()`, `redis_del()`
  - `db_schema()`, `db_table_preview()`, `db_query_readonly()`, `db_migrate()`, `db_connection_info()`
  - `iam_user_presets()`, `iam_set_scope()`, `ai_audit_list()`, `ai_tools_catalog()`, `ai_tools_invoke()`, `edition_info()`

### 4.2. Node.js 18+ ESM (`sdk/lib/ozaddon.mjs`)
- Export `OzPanelClient` và `OzMCPClient` (zero deps, built-in `fetch`, `redirect: "error"`, HTTPS/loopback check).
- Xem ví dụ chạy thật tại [`../sdk/examples/node-mcp-client/demo.mjs`](../sdk/examples/node-mcp-client/demo.mjs).

### 4.3. Bash (`sdk/lib/ozaddon.sh`)
- Giữ toàn bộ helper SDK 5.0.0 và bổ sung: `oz_mcp_tools`, `oz_mcp_call`, `oz_mcp_whoami`, `oz_paas_deploy`, `oz_redis_ping`, `oz_db_preview`, `oz_edition_info`, `oz_ai_audit`.

---

## 5. Tham chiếu Lệnh `sdk/ozsdk.py`

| Lệnh | Mục đích |
| :--- | :--- |
| `doctor` | Kiểm tra Python, Bash, Node.js, OpenSSL/cryptography, số lượng MCP tools & API ops |
| `init <dir> --id <id> --publisher <slug> --template <standard\|mcp\|paas\|python\|node>` | Khởi tạo dự án Addon mới |
| `dev-run <dir> [--gui] [--action 1] [--hook run]` | Chạy thử trong sandbox tạm (không cần root) |
| `validate <dir>` / `audit <dir>` | Kiểm tra `manifest.json` Schema 1 & kiểm toán bảo mật `OZV10-QuantumGuard` + MCP |
| `mcp-catalog [--transport all\|remote\|local]` | Xuất danh mục MCP `2025-06-18` đồng bộ lõi |
| `mcp-export <dir> [--out file.json]` | Sinh bản vá `routes.json` & định nghĩa MCP tool |
| `mcp-config --url <url> --client <client>` | Sinh cấu hình copy-paste cho 10 AI client (kèm cổng `:2083`, ví dụ `https://1.2.3.4:2083/mcp`) |
| `mcp-probe --url <url> --token <tok>` | Kiểm thử live `/.well-known/mcp.json`, `initialize`, `tools/list`, `ozpanel://whoami` |
| `keygen --out <dir>` | Tạo cặp khóa Ed25519 (tuyệt đối không commit private key!) |
| `pack <dir> --out <file.ozaddon> --sign-key <priv.pem>` | Đóng gói tái lập (deterministic `tar.gz`) + ký Ed25519 + `.sha256` |
| `verify <file.ozaddon> --pub-key <pub.pem>` | Xác minh toàn vẹn SHA-256 & chữ ký Ed25519 |
| `trust --publisher <slug> --pub-key <pub.pem> --confirm` | Ghim khóa công khai publisher trên VPS |
| `install / run / health / rollback / remove` | Quản lý vòng đời atomic (`flock`), tự rollback khi hook lỗi |
| `sbom <dir> [--out sbom.json]` | Xuất hóa đơn phần mềm `ozpanel.sdk.sbom/2` |
| `store-payload` / `catalog` / `telemetry-payload` | Tạo dữ liệu xuất bản lên Kho Tiện ích `[15]` (API JSON + PostgreSQL upsert SQL) |
| `edition-status [--url <url>]` | Kiểm tra chế độ phân phối `freeware` / `freemium` / `enterprise` |
| `cdn-config [--url <url>]` | Đọc cấu hình CDN phát hành (`/api/public/cdn-config`: GitHub Raw mặc định, per-file override & chuỗi fallback) |
| `runtime-state [--url <url>] [--license-key <k>] [--hardware-id <h>]` | Kiểm tra gộp Edition + Freemium + License + CDN (`POST /api/public/runtime-state`, ETag `304`, chỉ gửi key qua body POST) |
| `runtime-install --confirm` | Cài đặt `ozsdk.py`, `ozsdk_pkg/*.py` và `lib/ozaddon.*` vào `/usr/local/lib/ozpanel/sdk/` |

---

## 6. Kiểm thử Tự động & Xuất bản

```bash
python3 -m unittest discover -s sdk/tests -p "test_*.py" -v
```

- Khi cài đặt **OZPanel v11.0.0**, hệ thống tự tích hợp **SDK 6.0.0** (`sdk/`) gồm `ozsdk_pkg/*.py`, thư viện đa ngôn ngữ `lib/ozaddon.*` và khóa công khai demo `sdk/dist/publisher-demo-public.pem`, đồng thời vẫn giữ tương thích ngược với `sdk-5.0.0/`.
- Gói demo đã ký sẵn nằm tại `sdk/dist/addon_9010.ozaddon` (`.sha256`, `publisher-demo-public.pem`).
