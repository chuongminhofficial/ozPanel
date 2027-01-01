# Đặc tả Toàn tập MCP `2025-06-18` — OZPanel v11.0.0

> **Chuẩn giao thức:** `MCP 2025-06-18` (đàm phán tương thích ngược `2025-03-26`, `2024-11-05`)  
> **Cổng dịch vụ:** Streamable HTTP (`/mcp`, `/api/mcp`), Legacy SSE (`/mcp/sse` + `/mcp/messages`), Local `stdio` (`aiagent --mcp` / `oz --mcp`), OpenAPI 3.1 AI (`/api/openapi.ai.json` — đúng 30 operations)  
> **Bản quyền:** © **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com)

---

## 1. Discovery Endpoints & Hỗ trợ SSL Có Sẵn Chuẩn Cổng `:2083` (`https://1.2.3.4:2083/mcp`)

| Endpoint | Phương thức | Vai trò |
| :--- | :--- | :--- |
| `/.well-known/mcp.json` | `GET` | MCP Server Card (giao thức, capabilities, URL động) |
| `/.well-known/oauth-protected-resource` | `GET` | Metadata tài nguyên bảo vệ |
| `/api/mcp/info` | `GET` | Chi tiết endpoint, cấu hình mẫu cho từng client |
| `/api/mcp/connect.sh` | `GET` | Script kết nối 1 dòng hỗ trợ `--all --verify` (thêm `--insecure` nếu self-signed) |
| `/api/openapi.ai.json` | `GET` | OpenAPI 3.1 đúng **30 operations** cho ChatGPT Custom GPT Actions & Gemini |
| `/api/openapi.json` | `GET` | OpenAPI 3.1 đầy đủ (hỗ trợ `?profile=ai`, `?resources=...`) |

- **Origin trần tự nối `/mcp`:** `connect.sh`, `register_mcp_v1000.sh`, `ozpanel_mcp_bridge.py`, `ozsdk.py mcp-config/mcp-probe`, `MCPClient` (Python) và `OzMCPClient` (Node.js) đều tự động chuyển `https://1.2.3.4:2083` → `https://1.2.3.4:2083/mcp` (trên OZPanel cổng `443` dành cho website khách hàng, Web GUI & MCP Gateway lắng nghe TLS trên cổng **`:2083`**, ví dụ `https://1.2.3.4:2083/mcp` hoặc `https://1.2.3.4.nip.io:2083/mcp`).
- **Tool Mode:** mặc định `curated` (tiết kiệm context window); thêm `?mode=expanded` hoặc header `X-MCP-Tool-Mode: expanded` để tự chiếu mọi route hợp lệ trong `/etc/ozon/api_gateway/routes.json` thành tool `oz_cap_<resource>__<action>`.

### Kết nối tự động 1 dòng
```bash
curl -fsSL "https://1.2.3.4:2083/api/mcp/connect.sh" | bash -s -- \
  --url "https://1.2.3.4:2083/mcp" \
  --token "YOUR_OZPANEL_BEARER_TOKEN" \
  --all --verify
```

### Sinh cấu hình từng client bằng SDK 6.0.0
```bash
# client: antigravity | claude-code | vscode | cursor | windsurf | codex | gemini | claude-desktop | chatgpt | connect-sh
python3 sdk/ozsdk.py mcp-config --url https://1.2.3.4:2083/mcp --client antigravity --tool-mode curated
python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4:2083/mcp --token "$OZPANEL_API_TOKEN"
```

---

## 2. Danh sách Đầy đủ 23 Remote MCP Tools (`curated`)

| Tool Name | Read-Only | Scopes (Any) | Actions chính |
| :--- | :---: | :--- | :--- |
| `oz_domain_manage` | Không | `domains.*` | `list`, `get`, `create`, `delete`, `suspend`, `resume`, `vhost_get`, `vhost_save`, `cf_push`, `permissions_fix` |
| `oz_dns_manage` | Không | `dns.*`, `domains.*` | `status`, `zones`, `records`, `add`, `update`, `delete`, `cf_ssl_mode`, `cf_purge` |
| `oz_ssl_manage` | Không | `ssl.*` | `status`, `certificates`, `preflight`, `issue`, `zerossl`, `renew`, `remove`, `force_https`, `autorenew`, `inspect_cert` |
| `oz_file_manage` | Không | `files.*`, `fileops.*` | `list`, `read`, `write`, `edit`, `mkdir`, `delete`, `move`, `copy`, `chmod`, `chown`, `zip`, `extract`, `search` |
| `oz_waf_manage` | Không | `waf.*` | `status`, `domains`, `enable`, `disable`, `mode`, `l7_shield`, `whitelist_list`, `whitelist_add`, `whitelist_remove`, `logs`, `threats` |
| `oz_logs_inspect` | **Có** | `logs.read`, `monitor.read` | `status`, `sources`, `tail`, `search`, `service_journal` |
| `oz_service_control` | Không | `monitor.*`, `webserver.*` | `services`, `service_action`, `service_enable`, `service_disable`, `webserver_status`, `webserver_config_test`, `webserver_reload`, `webserver_restart` |
| `oz_cron_manage` | Không | `cron.*` | `list`, `create`, `update`, `delete`, `run` |
| `oz_database_manage` | Không | `database.*` | `status`, `list`, `create`, `delete`, `backup`, `restore`, `users`, `password`, `tables_list`, `table_preview`, `schema`, `query_readonly`, `query_execute`, `migrate`, `connection_info`, `sso_fast`, `optimize` |
| `oz_oneclick_deploy` | Không | `hosting.write`, `docker.write`, `domains.write` | Chế độ `auto`, `app`, `docker_run`, `docker_compose`, `docker_git`, `docker_store`, `static` (hỗ trợ `dry_run: true`) |
| `oz_app_deploy` | Không | `hosting.*`, `webserver.*`, `fileops.write` | `list`, `get`, `runtimes`, `websites`, `detect`, `ports`, `health`, `logs`, `metrics`, `diagnostics`, `env_get`, `env_set`, `sync_env`, `git_import`, `git_redeploy`, `create`, `quick_deploy`, `deploy`, `start`, `stop`, `restart`, `rollback`, `scale`, `map_domain`, `unmap_domain`, `update`, `delete`, `proxy_list`, `proxy_apply`, `proxy_remove`, `proxy_https` |
| `oz_redis_manage` | Không | `cache.*` | `status`, `stats`, `config`, `redis_ping`, `redis_keys`, `redis_get`, `redis_set`, `redis_del`, `configure`, `autotune`, `install`, `restart`, `flush`, `remove` |
| `oz_docker_manage` | Không | `docker.*` | **35 actions:** `status`, `engine`, `containers`, `start`, `stop`, `restart`, `logs`, `inspect`, `exec`, `run`, `remove`, `images`, `image_pull`, `image_remove`, `volumes`, `volume_create`, `volume_remove`, `volume_backup`, `volume_restore`, `prune`, `store_catalog`, `store_deploy`, `stats`, `stacks`, `compose`, `compose_validate`, `git_deploy`, `migrate_export`, `migrate_import`, `migrate_push`, `backups`, `networks`, `network_op`, `container_limits`, `security_audit` |
| `oz_security_posture` | **Có** | `ai.read`, `security.read`, `audit.read` | Kiểm toán SSH, Firewall, WAF, SSL, Docker, Immutable & Mail |
| `oz_config_surgeon` | Không | `ai.read`, `ai.write` | `inspect`, `repair` (sao lưu `.ozbak` + kiểm cú pháp + auto-rollback) |
| `oz_panel_workflow` | Không | `panel.*`, `ai.*` | `groups`, `group_detail`, `group_status`, `execute`, `batch`, `dag`, `chatops`, `shift_report` |
| `oz_discover_capabilities` | **Có** | Theo scope token | Khám phá động mọi API & Addon trong `routes.json` |
| `oz_user_manage` | Không | `users.*`, `api_token.manage` | `list`, `get`, `presets`, `create`, `update`, `set_scope`, `assign_roles`, `effective_policy`, `effective_permissions`, `enable`, `disable`, `delete`, `issue_token` |
| `oz_invoke_capability` | Không | Theo scope token | Gọi capability vừa khám phá, qua đầy đủ RBAC, IAM & Audit |
| `oz_multi_task` | Không | Kiểm tra nguyên tử | `plan`, `batch`, `dag` (hỗ trợ `{{steps.<id>.data.<field>}}`), `code_edit`, `db_migrate` |
| `oz_firewall_manage` | Không | `firewall.*`, `ddos.*` | `status`, `rules`, `allow`, `deny`, `delete`, `check`, `ddos_status`, `ddos_devmode`, `ddos_purge`, `ddos_proxy_toggle`, `ddos_sync_real_ip`, `ddos_scan` |
| `oz_backup_manage` | Không | `backup.*` | `status`, `list`, `create`, `run`, `verify`, `restore`, `delete`, `schedule`, `cloud_sync`, `import` |
| `oz_system_monitor` | Không | `monitor.*`, `webserver.*`, `mail.read` | `system`, `disk`, `network`, `processes`, `drop_caches`, `webserver_info`, `webserver_sites`, `webserver_ports`, `mail_deliverability` |

---

## 3. Danh sách Đầy đủ 21 Local `stdio` MCP Tools (`aiagent --mcp` / `oz --mcp`)

`panel_list_actions`, `panel_check_status`, `panel_execute`, `panel_file_op`, `panel_chatops`, `panel_shift_report`, `panel_api_discover`, `panel_config_surgeon`, `panel_security_posture`, `oz_discover_capabilities`, `oz_invoke_capability`, `oz_oneclick_deploy`, `oz_app_deploy`, `oz_database_manage`, `oz_redis_manage`, `oz_docker_manage`, `oz_user_manage`, `oz_multi_task`, `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`.

---

## 4. Resources (8), Resource Templates (5) & Prompts (13)

- **Static Resources (8):** `ozpanel://whoami`, `ozpanel://domains`, `ozpanel://services`, `ozpanel://catalog`, `ozpanel://health`, `ozpanel://stack`, `ozpanel://features`, `ozpanel://audit/ai`.
- **Resource Templates (5):** `ozpanel://features/{group_id}`, `ozpanel://apps/{app_id}`, `ozpanel://database/{engine}/{name}/schema`, `ozpanel://docker/{container}/logs`, `ozpanel://files/{path}`.
- **Prompts (13):** `multi_task_orchestrator`, `edit_code_migrate_db_and_restart`, `deploy_docker_stack_with_proxy_ssl`, `backup_and_maintenance`, `server_health_security_audit`, `oneclick_fullstack_deploy`, `deploy_website_with_ssl`, `diagnose_site_error`, `harden_server_security`, `deploy_fullstack_app`, `connect_db_and_redis`, `edit_and_redeploy_app`, `create_scoped_user`.

---

## 5. Hồ sơ OpenAPI 3.1 AI (`30 operations` — `/api/openapi.ai.json`)

`domains/{list,create,delete}` · `dns/record_add` · `ssl/{status,issue}` · `files/{list,read,write}` · `hosting/{list,quick_deploy,restart,logs,env_get,env_set}` · `paas/deploy` · `proxy/apply` · `docker/{containers,compose}` · `database/{list,create,schema,query_readonly,query_execute}` · `cache/redis_ping` · `waf/status` · `monitor/service_action` · `users/create` · `ai_tools/{catalog,invoke}`.

---

## 6. Bảo mật RBAC, Atomic IAM Pre-Flight & `ai_audit.jsonl`

- **Quy tắc đầu tiên cho AI Agent:** luôn đọc `ozpanel://whoami` để nắm rõ `iam_sandbox` (`allowed_features`, `allowed_domains`, `allowed_paths`, `allowed_apps`, `allowed_databases`, `allow_destructive`).
- **6 AI Token Presets (`[27] → [31]`):** `ai_fullstack_paas` *(mặc định)*, `ai_readonly`, `ai_web_dev`, `ai_domain_ssl`, `ai_devops`, `ai_full_admin`.
- **6 IAM User Presets (`[27] → [34]`):** `app_developer`, `web_editor`, `devops`, `db_operator`, `viewer`, `full_admin`.
- **Kiểm tra nguyên tử trước bước 1:** các workflow đa bước kiểm tra toàn bộ domain, `path`, `doc_root`, Docker bind-mount `volumes`, DB, app, feature ID `1..46` và câu lệnh SQL tham chiếu chéo DB trước khi thực thi. Nếu có bất kỳ vi phạm nào sẽ trả `403 USER_SCOPE_DENIED` với `executed_steps: 0`.
- **Bảo vệ dữ liệu nhạy cảm:** `env_get` che giá trị bí mật; `database:connection_info` che mật khẩu thành `<PASSWORD>`; `database:query_execute` chặn DB hệ thống & DDL nguy hiểm; `cache:redis_*` dùng `REDISCLI_AUTH`; `ai_audit.jsonl` (`0600`) tự động ẩn secret.

---

## 7. Phơi bày Addon Bên thứ ba lên MCP

Sử dụng **`ozsdk.py mcp-export`** để xuất cấu hình hot-reload cho `/etc/ozon/api_gateway/routes.json` — chi tiết xem [`SDK_6_DEVELOPER_GUIDE_VI.md`](SDK_6_DEVELOPER_GUIDE_VI.md).

---

## Nâng cấp OAuth 2.1 Toàn Diện & Multi-Task v2 (Protocol `2025-11-25`)

### 1. Bộ giao thức OAuth 2.1 & Universal Authentication

OZPanel MCP Gateway (`ozon-api`) hỗ trợ đầy đủ chuẩn MCP Authorization (`2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05`) giúp kết nối trực tiếp không cần cấu hình thủ công với **mọi MCP client**:

| Chuẩn / RFC | Endpoint | Chức năng |
|---|---|---|
| **RFC 9728** | `GET /.well-known/oauth-protected-resource` & `/mcp` | Khai báo `authorization_servers`, `scopes_supported`, `bearer_methods_supported`; phản hồi `401` luôn đính kèm header `WWW-Authenticate: Bearer resource_metadata="..."` |
| **RFC 8414 / OIDC** | `GET /.well-known/oauth-authorization-server` & `/.well-known/openid-configuration` | Metadata Authorization Server cho tự động phát hiện (auto-discovery) |
| **RFC 7591** | `POST /oauth/register` | Dynamic Client Registration (DCR) tự động cấp `client_id` (`ozc_...`) cho Claude.ai, ChatGPT MCP, Cursor, VS Code |
| **OAuth 2.1 PKCE** | `GET/POST /oauth/authorize` | Cấp `authorization_code` bắt buộc PKCE `S256` (giao diện Consent HTML hoặc chế độ JSON API) |
| **OAuth 2.1 Token** | `POST /oauth/token` | Hỗ trợ 4 grant types: `authorization_code`, `refresh_token` (xoay vòng tự động - rotation), `client_credentials`, `urn:ietf:params:oauth:grant-type:device_code` |
| **RFC 8628** | `POST /oauth/device_authorization` & `GET/POST /oauth/device` | Device Authorization Flow cho CLI / thiết bị headless (Gemini CLI, SSH terminal) |
| **RFC 7009** | `POST /oauth/revoke` | Thu hồi ngay lập tức access token (`ozoa_...`) hoặc refresh token (`ozor_...`) |
| **RFC 7662** | `POST /oauth/introspect` | Kiểm tra trạng thái hoạt động, scope, actor và thời hạn token |

**Các phương thức xác thực được chấp nhận trên `/mcp` và `/mcp/sse`:**
1. **OAuth 2.1 Access Token**: `Authorization: Bearer ozoa_...`
2. **Static API Bearer Token**: `Authorization: Bearer <token>`
3. **Header API Key**: `X-API-Key: <token>`
4. **HTTP Basic Auth**: `Authorization: Basic base64(user:token)` (hữu ích cho n8n, Zapier, Make)
5. **Query Token (chỉ trên `GET /mcp/sse`)**: `?access_token=<token>` hoặc `?api_key=<token>`
6. **Stdio Bridge (`ozpanel_mcp_bridge.py`)**: Hỗ trợ `--token`, `--token-env OZPANEL_API_TOKEN`, `--basic-auth`, và `--oauth-client-id` + `--oauth-client-secret` (tự động lấy & refresh OAuth token khi gặp `401`).

### 2. Ma trận tương thích MCP Client

- **Native OAuth 2.1 (Auto-Discovery)**: Claude.ai Web, ChatGPT MCP Connectors, Cursor, VS Code Copilot, Windsurf, MCP Inspector (`https://<domain>/mcp`)
- **Streamable HTTP + Bearer / X-API-Key**: Claude Code, Gemini CLI, OpenAI Codex CLI, Zed, Cline / Roo Code
- **HTTP Basic / OAuth `client_credentials`**: n8n, Dify, Make, Zapier, CI/CD pipelines
- **Stdio Bridge (`ozpanel-mcp-bridge`)**: Claude Desktop (đã sửa lỗi `--token-env`), các client chỉ hỗ trợ stdio cục bộ

### 3. Multi-Task v2 (`oz_multi_task`) — Điều phối Đa Tác Vụ Phức Tạp

Tool `oz_multi_task` hỗ trợ điều phối workflow nhiều bước với kiểm tra RBAC/scope nguyên tử (pre-flight) trước khi chạy:

- **Parallel DAG Waves**: Đặt `"parallel": true` và `"max_concurrency": 1..8` để chạy song song các node độc lập theo từng đợt (wave) dựa trên `depends_on`, kèm truyền dữ liệu giữa các bước qua `{{steps.<id>.data.<path>}}`.
- **Điều kiện thực thi (`when`)**: Mỗi node hỗ trợ `"when": "on_success" | "on_failure" | "always"`.
- **Tự động thử lại (`retries`)**: Cấu hình `"retries": 0..5` và `"retry_delay_ms"` cho các bước dễ lỗi mạng (như cấp SSL, tải Docker image).
- **Tự động Rollback (`rollback_steps`)**: Khai báo danh sách bước hoàn tác (được kiểm tra quyền pre-flight giống DAG chính); tự động chạy ngược nếu một bước chính thất bại.
- **Async Background Workflows (`async: true`)**: Chạy workflow dài lên đến 15 phút không bị timeout HTTP; theo dõi bằng `action: "status"`, `action: "list"`, dừng bằng `action: "cancel"`, hoặc đọc resource `ozpanel://workflows`.
- **8 DevOps & Full-Stack Playbooks tích hợp (`action: "playbook"`)**:
  1. `full_site_audit` (read-only): Kiểm tra song song toàn diện domain, SSL, WAF, firewall, system health & services.
  2. `incident_triage` (read-only): Điều tra song song sự cố hệ thống, tải CPU/RAM, tiến trình, dịch vụ, mối đe dọa WAF & log sources.
  3. `backup_and_verify`: Tạo bản sao lưu, kiểm tra tính toàn vẹn & dung lượng ổ đĩa.
  4. `zero_downtime_release`: Sao lưu DB tùy chọn -> Git redeploy -> DB migrate tùy chọn -> Healthcheck & tự động rollback nếu lỗi.
  5. `ssl_and_security_harden`: SSL preflight -> Cấp chứng chỉ SSL -> Bắt buộc HTTPS -> Bật WAF cho domain.
  6. `connect_cloudflare_and_ssl`: Tự đấu nối Cloudflare API Token (`cloudflare:token_set`) -> Kiểm tra kết nối -> Đẩy bản ghi DNS lên Cloudflare (`domains:cf_push`) -> SSL preflight & cấp chứng chỉ.
  7. `provision_fullstack_data`: Khởi chạy/kiểm tra dịch vụ DB (`postgresql` / `mysql` / `mongod`) & Redis -> Tạo database + user -> Xuất chuỗi kết nối `connection_info` -> Ping/cấu hình Redis.
  8. `deploy_and_restart_runtime`: Triển khai hoặc khởi động lại ứng dụng Go / Node.js / Python (`git_redeploy` / `restart`) -> Chạy DB migration tùy chọn -> Kiểm tra Redis -> Healthcheck & tự động rollback nếu lỗi.

### 4. Tool hỗ trợ Client không đọc trực tiếp Resource URI & Sửa lỗi Broker JSON
- **`oz_whoami` (Read-Only Tool):** Trả trực tiếp thông tin định danh token, vai trò, scope và IAM sandbox (tương đương `ozpanel://whoami`) cho các MCP client chỉ hỗ trợ gọi Tool (như Gemini Web).
- **`oz_read_resource` (Read-Only Tool):** Đọc mọi MCP Resource URI (`ozpanel://whoami`, `ozpanel://workflows`, `ozpanel://oauth/clients`, `ozpanel://health`, `ozpanel://domains`, `ozpanel://services`, `ozpanel://stack`, `ozpanel://features`, `ozpanel://audit/ai`) qua tool call.
- **Giao diện OAuth 2.1 Consent (`/oauth/authorize`):** Thiết kế tối giản chuẩn Apple-style, tự thích ứng Light/Dark mode và màn hình điện thoại, tích hợp nút ẩn/hiện token và hướng dẫn chi tiết cách lấy API Token qua Web GUI `[31]` hoặc SSH `oz`.
- **Sửa lỗi Broker JSON (22 endpoint):** Chuyển toàn bộ các endpoint `monitor:services`, `monitor:processes`, `monitor:disk`, `monitor:network`, `docker:*`, `logs:sources`, `cron:list`, `waf:domains`, `addons:*`, `php:extensions`, `ssh:keys`, `mail:queue`, `node:list`, `malware:quarantine`, `analytics:domains`, `securefolder:list`, `loadbalancer:*` sang `jq -c` + `IFS= read -r J`, khắc phục triệt để lỗi `jq --argjson` khi JSON nhiều dòng.

### 5. Tự động hóa Full-Stack (Cloudflare, PostgreSQL/MySQL/MongoDB, Redis, Go/Node.js/Python)

- **Tự đấu nối Cloudflare API Token (`oz_dns_manage`)**:
  - `provider: "cloudflare", action: "token_set", token: "<CF_API_TOKEN>", confirm: true` — Lưu token vào `/etc/ozon/cf.token`, xác thực trực tiếp với Cloudflare API.
  - `provider: "cloudflare", action: "cf_push", domain: "<domain>", confirm: true` — Tự động đẩy bản ghi DNS của domain lên Cloudflare.
- **Quản trị đa cơ sở dữ liệu PostgreSQL, MySQL/MariaDB & MongoDB (`oz_database_manage`)**:
  - Hỗ trợ `engine: "postgresql" | "mysql" | "mariadb" | "mongodb"` cho các tác vụ `status`, `list`, `create`, `delete`, `backup` (`pg_dump` / `mysqldump` / `mongodump --gzip`), `restore` (`psql` / `mysql` / `mongorestore --gzip`), và `connection_info` (tự sinh mẫu `DATABASE_URL` cho port `5432`, `3306`, `27017` và ẩn mật khẩu).
  - Bổ sung `action: "service_start"` và `action: "service_restart"` để tự khởi chạy/khởi động lại `postgresql`, `mysql`, `mongod` ngay trong tool database.
- **Khởi chạy & điều khiển Runtime (Go, Node.js, Python) & Redis**:
  - Dùng `oz_app_deploy` (hoặc `oz_oneclick_deploy` / playbook `deploy_and_restart_runtime`) để deploy, cấu hình `.env`, reverse proxy, start/restart/rollback ứng dụng Go, Node.js, Python.
  - Dùng `oz_redis_manage` (`status`, `stats`, `configure`, `autotune`, `redis_ping`, `redis_keys`, `redis_get`, `redis_set`, `redis_del`, `install`, `restart`, `flush`) để cấu hình và kết nối Redis.

### 6. Cơ chế Bảo vệ Bản quyền Enterprise / Elite Nghiêm Ngặt (`ELITE_EDITION_REQUIRED`)

Khi máy chủ chạy ở chế độ **`enterprise`** hoặc **`freemium`** (hoặc bật `API_ENFORCE_ELITE=true` trong `/etc/ozon/api_gateway/gateway.conf`) mà **chưa kích hoạt giấy phép Elite hợp lệ** (`/etc/ozon/license.key` + `/etc/ozon/license-v2/panel.receipt` + `oz --entitlement elite`):

- **Chặn tức thì (`HTTP 403`, mã `ELITE_EDITION_REQUIRED`)** mọi lệnh gọi MCP tool trực tiếp, REST API (`/api/v1/...`), hoặc bất kỳ bước nào trong Multi-Task Batch/DAG/Playbook chạm tới tài nguyên/hàm thuộc gói Elite:
  - **Tài nguyên Elite**: `ddos`, `loadbalancer`, `ha`, `cluster`, `securefolder`, `immutable`, `malware`, `clamav`, `antivirus`, `sso`, `ldap`, `saml`, `white_label`, `branding`, `reseller`.
  - **Hành động Elite**: `waf` (các thao tác thay đổi cấu hình `enable`, `disable`, `mode`, `whitelist_*`, `rules_update`, `block_ip`), `firewall:ddos_*`, `database:sso_fast`, `backup:cloud_sync|s3_sync|rclone_sync`, `mail:cf_dns_push|dkim_rotate|relay_enterprise`, `hosting/node/apps:scale|autoscale|cluster_deploy`, `docker:security_audit|migrate_push|swarm_*`, và `panel:execute` với nhóm tính năng Elite (`19, 21, 31, 35, 36, 37, 38, 39`).
- **Chặn nguyên tử trước bước 1 (`executed_steps: 0`)**: Trong `oz_multi_task`, nếu chỉ cần 1 node hoặc 1 bước rollback yêu cầu Elite mà server chưa có bản quyền, toàn bộ workflow bị từ chối ở giai đoạn pre-flight với `executed_steps: 0` (không gây tác dụng phụ).
- **Minh bạch trạng thái bản quyền**: `oz_whoami` và `ozpanel://whoami` trả thêm 3 trường `edition`, `elite_enforced`, và `elite_active` để AI Agent nhận biết ngay từ đầu phiên.
