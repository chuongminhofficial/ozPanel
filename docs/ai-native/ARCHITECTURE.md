# Kiến trúc OZPanel v11.0.0 AI-Native Control Panel

Tài liệu thiết kế kiến trúc **Giai đoạn 1 (Khảo sát & Kiến trúc MCP / API Gateway)** và **Giai đoạn 2 (Bảo mật, RBAC, Rate Limit & AI Audit Logs)** cho **OZPanel v11.0.0**.

---

## 1. Tổng quan Kiến trúc (Phase 1 — Dual-Transport MCP & API Gateway)

OZPanel v11.0.0 nâng cấp lớp `ozon-api` (Go 1.20 stdlib) và runtime `stdio` (Go + Python) thành **AI-Native Control Panel** đạt chuẩn **MCP 2025-06-18**, hỗ trợ đồng thời:

- **AI Agents / IDEs (Chuẩn MCP 2025-06-18):** Antigravity, Claude Code, VS Code, Cursor, Windsurf, Codex CLI, Gemini CLI, Claude Desktop.
  - **Local `stdio`:** `aiagent --mcp` / `oz --mcp` (**21 công cụ gốc** gồm `oz_oneclick_deploy`, `oz_multi_task`, `oz_app_deploy`, `oz_database_manage`, `oz_redis_manage`, `oz_docker_manage`, `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`, `oz_user_manage` + mở rộng động qua `oz_discover_capabilities` / `oz_invoke_capability`). Hỗ trợ `annotations`, `structuredContent`, `resources/templates/list`, `ozpanel://whoami`, `logging/setLevel`, `completion/complete`, và 7 prompts.
  - **Remote Streamable HTTP:** `POST/GET/DELETE /mcp` (và `/api/mcp`) theo dõi `Mcp-Session-Id`, trả header `MCP-Protocol-Version`, đàm phán `2025-06-18`, `2025-03-26`, `2024-11-05`.
  - **Remote Legacy SSE:** `GET /mcp/sse` + `POST /mcp/messages?sessionId=...` (tương thích ngược và cầu nối `ozpanel_mcp_bridge.py --verify`).
  - **Existing SSL & `nip.io` Universal Support:** `publicBaseURL(c, r)` ưu tiên `https://<reqHost>` thực tế khi qua TLS hoặc proxy tin cậy (`X-Forwarded-Proto: https`) miễn `API_ENDPOINT_MODE != CUSTOM`, bảo toàn cổng tùy biến (`:2083`). `api_detect_ssl` dò theo thứ tự `server_ssl_domain.conf` → Let's Encrypt `nip.io`/`sslip.io` → `/etc/ozon/ssl_ip/cert.{crt,key}` → `/etc/ssl/certs/ozon_ip.crt` → GUI `config.json` → live probe. `api_sync_reverse_proxy` đồng bộ đa vhost Nginx & Apache `*ssl*.conf` (tự rollback nếu lỗi cú pháp), còn standalone `ozon-gui` (`PY_GUI_SERVER`) proxy trực tiếp các route MCP/API về `ozon-api` nội bộ với SSE không buffer và timeout `185s`.
  - **Discovery & 1-Line Connect:** `/.well-known/mcp.json` (Server Card), `/.well-known/oauth-protected-resource`, `/api/mcp/info`, `/api/mcp/connect.sh` (`/mcp/connect.sh`). `connect.sh`, `register_mcp_v1000.sh`, và `ozpanel_mcp_bridge.py` đều tự động nối `/mcp` cho origin trần (ví dụ `https://1.2.3.4:2083/mcp` hoặc `https://1.2.3.4.nip.io:2083/mcp`), hỗ trợ `--all` và `--insecure`.
- **Web AI Assistants (OpenAPI 3.1 / REST):** ChatGPT Custom GPT Actions, Claude Web, Gemini Function Calling.
  - **`/api/openapi.ai.json`:** Hồ sơ OpenAPI 3.1 tinh gọn đúng **30 operations** (khớp trần 30 operations của ChatGPT Custom GPT Actions, bao gồm `paas/deploy`, `docker/compose`, `database/query_execute`, App Deploy, `.env`, Reverse Proxy, DB Schema/Query, Redis `ping`), tích hợp sẵn `/api/v1/ai_tools/catalog` và `/api/v1/ai_tools/invoke`.
  - **`/api/openapi.json`:** OpenAPI 3.1 đầy đủ (hỗ trợ `?profile=ai` và `?resources=domains,ssl,...`).
- **1-Command CLI & PaaS Orchestrator:** `oz --deploy` / `POST /api/v1/paas/{deploy,code_edit,db_migrate}` và `oz --mcp-connect`.

```mermaid
flowchart TD
    subgraph Clients["AI Clients & Assistants"]
        IDE["Antigravity / Claude Code / VS Code / Cursor / Windsurf / Codex / Gemini CLI"]
        DESK["Claude Desktop / Stdio-only Agents"]
        WEB["ChatGPT / Claude Web / Gemini (OpenAPI 3.1)"]
    end

    subgraph Edge["Existing SSL Edge (Nginx / Apache / Standalone ozon-gui :2083)"]
        RP["Multi-Vhost TLS (nip.io / Domain) + Discovery + Non-buffered SSE (/mcp)"]
    end

    subgraph Gateway["ozon-api Go Gateway (:8899)"]
        AUTH["Auth + RBAC + Strict Atomic IAM Pre-Flight + Per-Token Rate Limit"]
        ORCH["Go Orchestrators: paas/{deploy,code_edit,db_migrate} & panel/{batch,dag} (Template Interpolation)"]
        MCP["Dual-Transport MCP 2025-06-18 Server (23 Remote Tools + 13 Prompts + Auto-Catalog)"]
        OAI["OpenAPI 3.1 Engine (Full & 30-op AI Profile)"]
        CAT["Hot-Reload routes.json Catalog (909+ ops / 124 resources)"]
        AUD["AI Audit Logger (ai_audit.jsonl, secret redacted)"]
    end

    subgraph Core["OZPanel Core & Services"]
        AGENT["/usr/local/sbin/ozon-agent"]
        BRIDGE["ozpanel_mcp_bridge.py (stdio <-> HTTP/SSE + --verify + bare-origin /mcp)"]
        STDIO["Local stdio MCP (21 tools: Go runtime/client & Python)"]
        ADDON["Future Features & Addon SDK 5.0.0"]
    end

    IDE -->|"Streamable HTTP /mcp + Bearer"| RP
    DESK -->|"stdio"| BRIDGE -->|"HTTP/SSE + Bearer"| RP
    WEB -->|"HTTPS REST + OpenAPI 3.1"| RP
    RP --> AUTH
    AUTH --> ORCH
    AUTH --> MCP
    AUTH --> OAI
    ORCH --> AGENT
    MCP --> ORCH
    MCP --> CAT
    OAI --> CAT
    MCP --> AUD
    OAI --> AUD
    STDIO --> AGENT
    STDIO --> AUD
    AGENT --> ADDON
    ADDON -.->|"Đăng ký vào routes.json"| CAT
```

---

## 2. Cơ chế Mở rộng Tự động (Open Extensibility Architecture)

Mọi tính năng mới của OZPanel hoặc plugin **Addon SDK 5.0.0** chỉ cần đăng ký route trong `routes.json` (`/etc/ozon/api_gateway/routes.json`). `ozon-api` tự động **hot-reload** `routes.json` theo `mtime`/kích thước mà **không cần sửa code MCP hay restart gateway**:

1. **Chế độ `curated` (mặc định — tiết kiệm context window):**
   - 21 Semantic Tools cốt lõi (đều có `title` + `annotations` chuẩn MCP `2025-06-18` và `structuredContent`): `oz_oneclick_deploy`, `oz_multi_task` (`plan`, `batch`, `dag` hỗ trợ `{{steps.<id>.data.<field>}}`, `code_edit`, `db_migrate`), `oz_domain_manage`, `oz_dns_manage`, `oz_ssl_manage`, `oz_file_manage`, `oz_waf_manage`, `oz_firewall_manage` (UFW + Cloudflare Anti-DDoS), `oz_backup_manage`, `oz_system_monitor` (telemetry + webserver + mail deliverability), `oz_logs_inspect`, `oz_service_control`, `oz_cron_manage`, `oz_database_manage` (`table_preview`, `migrate`, stdin `psql` `query_execute`, schema, connection_info, SSO), `oz_app_deploy` (Node/Go/Python deploy, `git_import`, `git_redeploy`, `env_get`/`env_set`, proxy), `oz_redis_manage` (`redis_ping`, `SCAN` `redis_keys`, `redis_get`/`set`/`del`), `oz_docker_manage` (**35 actions** + hardened Python `docker:run`), `oz_user_manage` (IAM presets, phạm vi Hàm `1..46`/Domain/Dir/App/DB, `issue_token`), `oz_security_posture`, `oz_config_surgeon`, `oz_panel_workflow` (`groups`, `group_detail`, `group_status`, `execute`, `batch`, `dag`, `chatops`, `shift_report`).
   - 2 Open Extensibility Tools:
     - `oz_discover_capabilities`: tìm kiếm động mọi capability được phép theo RBAC scope của token (ẩn `ai:{chat,multitask,heal,auto_policy,shift_report_send}` với user bị giới hạn IAM).
     - `oz_invoke_capability`: thực thi capability vừa tìm thấy, vẫn qua đầy đủ RBAC, IAM resource scope, rate limit, destructive guard và AI Audit Log.
2. **Chế độ `expanded` (`?mode=expanded` hoặc header `X-MCP-Tool-Mode: expanded`):**
   - Tự động chiếu từng route hợp lệ trong `routes.json` thành tool dạng `oz_cap_<resource>__<action>` (bỏ qua nhóm nội bộ `cli` và `feature_*`).
3. **MCP Resources, Resource Templates, Prompts & Capabilities (2025-06-18):**
   - Resources: `ozpanel://whoami` (danh tính + `iam_sandbox` + `permitted_tools`), `ozpanel://domains`, `ozpanel://services`, `ozpanel://catalog`, `ozpanel://health` (kèm `public_url` và `iam_sandbox`), `ozpanel://stack` (lọc theo quyền IAM), `ozpanel://features` (46 nhóm CLI, lọc theo `allowed_features`), `ozpanel://audit/ai`.
   - Resource Templates: `ozpanel://features/{group_id}` (enforce `allowed_features`), `ozpanel://apps/{app_id}`, `ozpanel://database/{engine}/{name}/schema`, `ozpanel://docker/{container}/logs`, `ozpanel://files/{path}`.
   - **13 Prompts:** `multi_task_orchestrator`, `edit_code_migrate_db_and_restart`, `deploy_docker_stack_with_proxy_ssl`, `backup_and_maintenance`, `server_health_security_audit`, `oneclick_fullstack_deploy`, `deploy_website_with_ssl`, `diagnose_site_error`, `harden_server_security`, `deploy_fullstack_app`, `connect_db_and_redis`, `edit_and_redeploy_app`, `create_scoped_user`.
   - Extra methods: `logging/setLevel`, `completion/complete` (hỗ trợ `group_id`, `engine`/`db_engine`, `mode`, `kind`, `action`, `tool`).
   - **Atomic Upfront IAM Pre-Flight:** `preflightPaaSTargets` và `preflightSteps` chạy **trước** `CONFIRM_REQUIRED` và `dry_run`, thu thập toàn bộ `violations[]`, trả `403 USER_SCOPE_DENIED` với `executed_steps: 0` nếu bất kỳ domain, đường dẫn, `doc_root`, Docker bind-mount `volumes`, DB, app, tính năng (`1..46`), hay tham chiếu SQL chéo DB (`CREATE/ALTER/DROP DATABASE`, `\c`, `USE`, `other_db.table`) bị cấm. Chặn luôn `ai:{chat,multitask,heal,auto_policy,shift_report_send}` cho user bị giới hạn IAM hoặc không có `allow_destructive`.

---

## 3. Bảo mật, Phân quyền & AI Audit Logs (Phase 2)

```mermaid
sequenceDiagram
    participant AI as AI Agent / ChatGPT
    participant GW as ozon-api Gateway
    participant AG as ozon-agent
    participant LOG as ai_audit.jsonl

    AI->>GW: POST /mcp (tools/call, Authorization: Bearer ozt_...)
    GW->>GW: SHA-256 verify token + reject mcp.deny + check expiry
    GW->>GW: Enforce IP & per-token Rate Limit (+ AI mutation limit)
    GW->>GW: Verify RBAC scope (alias normalization + prefix wildcards)
    alt Thiếu quyền hoặc vượt giới hạn
        GW->>LOG: Append denied event (allowed=false, redacted)
        GW-->>AI: 403 / 429 Error
    else Thao tác phá hủy chưa xác nhận
        GW->>LOG: Append guard block
        GW-->>AI: Yêu cầu confirm=true hoặc từ chối (allow_destructive=false)
    else Hợp lệ
        GW->>AG: Dispatch JSON payload (timeout + non-interactive)
        AG-->>GW: Result JSON
        GW->>LOG: Append success event (latency ms, redacted)
        GW-->>AI: JSON-RPC 2.0 Result / SSE Frame
    end
```

### 3.1. Định dạng `tokens.list` (11 trường, tương thích ngược)
```text
id|sha256:<hex>|name|ACTIVE|role|scopes|expires_at|created_at|owner|rate_limit|meta
```
- **Hỗ trợ tương thích ngược:** token cũ 8/9 trường vẫn hoạt động bình thường.
- **Trường 10 (`rate_limit`):** giới hạn request/phút riêng cho từng token (`0` = dùng mặc định Gateway).
- **Trường 11 (`meta`):** cặp `k=v` phân tách dấu `;` gồm `allow_destructive=true|false`, `tool_mode=curated|expanded`, `client_hint=<name>`.
- **6 AI RBAC Presets sẵn có trên GUI `[27] -> [31]`:**
  - `ai_fullstack_paas` *(mặc định)*: `domains.*`, `dns.*`, `cloudflare.*`, `ssl.*`, `files.*`, `hosting.*`, `hosting.scale`, `database.*`, `cache.*`, `docker.*`, `webserver.*`, `logs.read`, `monitor.*`, `cron.*`, `panel.read`, `audit.read`, `mcp.use`.
  - `ai_readonly`: chỉ đọc toàn hệ thống (gồm `hosting.read`, `cache.read`, `docker.read`) + `mcp.use`, `allow_destructive=false`.
  - `ai_web_dev`: đọc domain/ssl/logs + `files.*`, `hosting.*`, `database.read`, `database.write`, `cache.read`, `cache.write`, `cron.*`, `mcp.use`, `allow_destructive=false`.
  - `ai_domain_ssl`: quản lý `domains.*`, `dns.*`, `ssl.*`, `waf.*`, `logs.read`, `mcp.use`.
  - `ai_devops`: quản lý đầy đủ tác vụ vận hành (gồm `hosting.*`, `hosting.scale`, `cache.*`, `docker.*`) + `audit.read`, `mcp.use`.
  - `ai_full_admin`: toàn quyền `*`.
- **Canonical Scope Mapping (`GO_API_MAIN`):** `app|apps|hosting|node_apps|go_apps|python_apps` → `hosting`, `redis|cache` → `cache`, `db|database` → `database`, `proxy` → `webserver`.
- **An toàn khóa & trình duyệt:** Token thô chỉ hiển thị **1 lần** trong bộ nhớ trang khi tạo/xoay vòng (`api.token_create`, `api.token_rotate`); `GO_API_MAIN` và giao diện `[31]` tuyệt đối không lưu token vào `localStorage`.

### 3.2. Structured AI Audit Logs (`ai_audit.jsonl`)
Ghi theo định dạng JSON Lines (`0600`, tự động xoay vòng qua `log_maintenance()`), tự động che giấu (`[redacted]`) mọi khóa `password`, `api_key`, `access_token`, `authorization`, `secret`:
```json
{
  "ts": "2026-12-24T02:00:00Z",
  "request_id": "mcp_1766541600000",
  "transport": "mcp-http",
  "client": "antigravity",
  "actor": "tok_a1b2c3d4e5f6",
  "role": "operator",
  "tool": "oz_ssl_manage",
  "resource": "ssl",
  "action": "issue",
  "args_summary": "{\"domain\":\"shop.vn\"}",
  "destructive": false,
  "allowed": true,
  "status": 200,
  "duration_ms": 1824,
  "error": ""
}
```
Có thể xem trực tiếp trên GUI `[27] -> [31]` (mục **3. Nhật ký Thao tác AI**) hoặc qua REST `/api/v1/ai_audit/{list,stats}`.

### 3.3. Chốt chặn an toàn Tệp tin, SQL, `.env` & Redis
- **Tệp tin & nén:** giới hạn trong `/var/www/`, `/srv/`, `/opt/`, `/home/`; sao lưu `.ozbak` trước `write`/`edit`; `chmod` khớp `^[0-7]{3,4}$`; `extract` kiểm tra **Zip-Slip 2 lượt** (giới hạn 100 MB/entry).
- **`.env` & DB Connection Info:** `env_get` che giá trị `PASS|SECRET|TOKEN|KEY|AUTH|URI|URL|DSN|PWD`; `database:connection_info` che mật khẩu thành `<PASSWORD>`.
- **Guarded SQL (`database:query_execute`):** bắt buộc `confirm=true`, chặn system DB (`mysql`, `information_schema`, `performance_schema`, `sys`, `postgres`, `template0`, `template1`), giới hạn 32 KB / 20s timeout (`psql --single-transaction -v ON_ERROR_STOP=1` hoặc `mysql --batch`), bỏ comment & chặn `DROP DATABASE|SCHEMA`, `CREATE|ALTER|DROP USER`, `GRANT`, `REVOKE`, `INTO OUTFILE|DUMPFILE`, `LOAD_FILE`, `LOAD DATA`, `COPY ... PROGRAM`, `pg_read_file|ls_dir|execute_server_program`, `SET GLOBAL`, `SHUTDOWN`, `FLUSH PRIVILEGES`, `SLEEP|BENCHMARK|PG_SLEEP`.
- **Redis (`cache:redis_*`):** đọc `requirepass` từ `/etc/redis/redis.conf` và truyền riêng qua env `REDISCLI_AUTH`; `redis_keys` dùng `SCAN` không khóa server (max 20 vòng lặp); `redis_get` giới hạn `<= 32 KB`; `redis_del` tối đa 50 key và bắt buộc `confirm=true`.

Hướng dẫn thực chiến triển khai App + DB + Redis + Docker: xem [`PAAS_DEPLOY_PLAYBOOK.md`](PAAS_DEPLOY_PLAYBOOK.md).
