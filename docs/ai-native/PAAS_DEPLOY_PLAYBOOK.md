# Playbook Triển khai PaaS (Vercel + Supabase Style) trên OZPanel v11.0.0

Hướng dẫn thực chiến giúp AI Agent (**Antigravity**, **Claude Code**, **VS Code**, **Gemini CLI**, **ChatGPT**) kết nối trực tiếp tới VPS chạy **OZPanel v11.0.0** để **deploy ứng dụng, quản lý `.env`, redeploy từ Git, kết nối PostgreSQL/MySQL, thao tác Redis KV, chỉnh sửa code và khởi động lại** theo trải nghiệm tương tự Vercel + Supabase.

---

## 1. Chuẩn bị Token AI `ai_fullstack_paas`

1. Mở Web GUI OZPanel **`[27]` → AI-Native API Gateway & MCP Hub `[31]`**.
2. Chọn **RBAC Preset:** `ai_fullstack_paas` (mặc định).
   - Quyền đi kèm: `domains.*`, `dns.*`, `cloudflare.*`, `ssl.*`, `files.*`, `hosting.*`, `hosting.scale`, `database.*`, `cache.*`, `docker.*`, `webserver.*`, `logs.read`, `monitor.*`, `cron.*`, `panel.read`, `audit.read`, `mcp.use`.
3. Đặt **Rate Limit** (`60–120 req/phút`), **Expiration** (`30` hoặc `90` ngày) và **MCP Tool Mode** = `curated` (**23 remote / 21 local tools gọn**, gồm `oz_oneclick_deploy`, `oz_multi_task`, `oz_docker_manage`, `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`, `oz_user_manage`).
4. Bật **Allow Destructive** chỉ khi bạn muốn AI thực hiện các thao tác có `confirm=true` (deploy/ghi `.env`, migration SQL, `redis_set`/`redis_del`, restart/rollback).
5. Sao chép **Bearer Token** (`ozt_...`, chỉ hiện 1 lần) và cấu hình client theo [`USER_SETUP_GUIDE.md`](USER_SETUP_GUIDE.md) (hỗ trợ cả URL có sẵn SSL như `https://1.2.3.4.nip.io` hoặc `https://1.2.3.4.nip.io:8443`, tự nối `/mcp`; chạy 1 dòng `curl -fsSL https://1.2.3.4.nip.io/api/mcp/connect.sh | bash -s -- --url https://1.2.3.4.nip.io --token ... --all --verify`).

> **Tip MCP 2025-06-18 (Multi-Task & IAM Sandbox):** Ngay khi kết nối, AI nên đọc **`ozpanel://whoami`** (xem danh tính, `iam_sandbox` gồm domain/path/app/DB/feature được phép và danh sách tool khả dụng), **`ozpanel://domains`**, **`ozpanel://services`**, **`ozpanel://health`** (kèm `public_url` và `iam_sandbox`), **`ozpanel://stack`**, **`ozpanel://features`**, cùng **13 prompts** (gồm `multi_task_orchestrator`, `edit_code_migrate_db_and_restart`, `deploy_docker_stack_with_proxy_ssl`, `backup_and_maintenance`, `server_health_security_audit`, `oneclick_fullstack_deploy`).

> **Bảo vệ nguyên tử cho User con (IAM Sub-User):** Trước khi chạy bước 1 của bất kỳ tác vụ đa bước nào (`oz_oneclick_deploy`, `oz_multi_task`, `oz_panel_workflow`, `POST /api/v1/paas/*`, `POST /api/v1/panel/{batch,dag}`), Gateway kiểm tra toàn bộ domain, thư mục (`path`, `doc_root`, Docker bind-mount `volumes`), database, app, tính năng (`1..46`) và câu lệnh SQL tham chiếu chéo DB. Nếu bất kỳ đích nào ngoài quyền, hệ thống từ chối nguyên tử `403 USER_SCOPE_DENIED` với `executed_steps: 0` và mảng `violations[]` (không có side effect).

---

## 1B. Triển khai & Chỉnh sửa 1 Lệnh (`oz_oneclick_deploy` / `/api/v1/paas/*` / `oz --deploy`)

### Qua MCP Tool `oz_oneclick_deploy`
1. Xem trước kế hoạch & kiểm tra RBAC/IAM mà không tạo thay đổi:
   ```json
   {
     "tool": "oz_oneclick_deploy",
     "arguments": {
       "domain": "app.example.com",
       "repo_url": "https://github.com/your-org/app.git",
       "db_engine": "postgresql",
       "db_name": "app_db",
       "use_redis": true,
       "issue_ssl": true,
       "dry_run": true
     }
   }
   ```
2. Sau khi kiểm duyệt, gọi lại với `"confirm": true` (bỏ `"dry_run"`). Hệ thống tự chạy: tạo domain (idempotent), import Git hoặc ghi inline `files`, tạo DB + chạy `init_sql`, kiểm tra Redis, `app_quick_deploy`, ghi `.env` (`DATABASE_URL`/`REDIS_URL` tự nối động, không ghi `<PASSWORD>` giả), proxy Nginx, và cấp SSL (warning không làm fail stack nếu DNS chưa trỏ).

### Qua REST API 1-Call
- **`POST /api/v1/paas/deploy`**: 1-call full-stack deploy (`app`, `docker_run`, `docker_compose`, `docker_git`, `docker_store`, `static`).
- **`POST /api/v1/paas/code_edit`**: Sửa nhiều file (`edits[]` với `old_text`/`new_text` hoặc `content`) rồi tự restart `app_id` / `container` / `compose_dir`.
- **`POST /api/v1/paas/db_migrate`**: Tạo DB tùy chọn, backup trước (`backup_before: true`), chạy migration nhiều câu lệnh (`sql`), rồi verify `schema`.

### Qua CLI 1 Lệnh (`oz --deploy`)
```bash
oz --deploy --remote https://panel.example.com --token "ozt_..." \
  --domain app.example.com --repo https://github.com/org/app.git \
  --db postgresql:app_db --redis --ssl --dry-run
```
*(Thay `--dry-run` bằng `--yes` để triển khai thật. Hỗ trợ cả `--docker-image`, `--ports`, `--store-app`, `--init-sql @schema.sql`, `--env KEY=VAL`, `--backend 127.0.0.1:3000`.)*

---

## 2. Luồng Deploy Ứng dụng (Vercel-Style) với `oz_app_deploy`

Công cụ **`oz_app_deploy`** có mặt trên cả **remote MCP (`/mcp`, `/mcp/sse`)** lẫn **local `stdio` MCP (Go & Python)**.

### 2.1. Import Git → Detect → Quick Deploy → SSL
1. Kiểm tra runtime sẵn có:
   ```json
   { "tool": "oz_app_deploy", "arguments": { "action": "runtimes" } }
   ```
2. Thêm domain (nếu chưa có) qua `oz_domain_manage(action="create", domain="app.example.com", confirm=true)`.
3. Import source từ Git (qua `ozonfs.git_import`):
   ```json
   {
     "tool": "oz_app_deploy",
     "arguments": {
       "action": "git_import",
       "domain": "app.example.com",
       "repo_url": "https://github.com/your-org/your-app.git",
       "branch": "main",
       "confirm": true
     }
   }
   ```
4. Tự phát hiện entrypoint & port (`kind`: `node` | `go` | `python`):
   ```json
   {
     "tool": "oz_app_deploy",
     "arguments": { "action": "detect", "kind": "node", "domain": "app.example.com" }
   }
   ```
5. Deploy nhanh (tạo user cô lập, systemd service, Nginx reverse proxy):
   ```json
   {
     "tool": "oz_app_deploy",
     "arguments": {
       "action": "quick_deploy",
       "kind": "node",
       "domain": "app.example.com",
       "provision_user": true,
       "exposure": "domain",
       "confirm": true
     }
   }
   ```
6. Cấp chứng chỉ SSL Let's Encrypt qua `oz_ssl_manage(action="issue", domain="app.example.com", confirm=true)` và kiểm tra `oz_app_deploy(action="health", id="<app_id>")`.

### 2.2. Quản lý `.env` an toàn (`env_get` / `env_set`)
- **Đọc biến môi trường (tự che secret):**
  ```json
  { "tool": "oz_app_deploy", "arguments": { "action": "env_get", "id": "node-app" } }
  ```
  Các khóa khớp `PASS|SECRET|TOKEN|KEY|AUTH|URI|URL|DSN|PWD` tự động bị che giá trị; đồng thời liệt kê `project_env_files`.
- **Cập nhật theo kiểu merge + xóa khóa cũ + restart luôn:**
  ```json
  {
    "tool": "oz_app_deploy",
    "arguments": {
      "action": "env_set",
      "id": "node-app",
      "merge": true,
      "variables": { "NODE_ENV": "production", "PORT": "3000" },
      "unset": ["OLD_TEMP_FLAG"],
      "restart": true,
      "confirm": true
    }
  }
  ```
  *(Hỗ trợ đầy đủ tương thích ngược khi bỏ qua `merge`, `unset`, `restart`.)*

### 2.3. Chỉnh sửa, Git Redeploy, Xem Logs, Restart, Scale & Rollback
- **Pull code mới & redeploy fast-forward:**
  ```json
  {
    "tool": "oz_app_deploy",
    "arguments": { "action": "git_redeploy", "id": "node-app", "branch": "main", "confirm": true }
  }
  ```
  *(Kiểm tra repository `.git` hợp lệ, chạy `git fetch --prune origin` + `git pull --ff-only`, build/prepare lại service và kiểm tra health.)*
- **Sửa file trực tiếp:** dùng `oz_file_manage(action="read"|"edit"|"write", path="/var/www/app.example.com/...", confirm=true)` (tự tạo backup `.ozbak`).
- **Xem log realtime & sức khỏe:** `oz_app_deploy(action="logs", id="node-app", lines=100)` và `action="metrics"|"health"`.
- **Restart / Rollback / Scale:** `action="restart"|"rollback"|"scale"` (tối đa `1..8` instances).
- **Nginx Reverse Proxy tùy chỉnh:** `action="proxy_list"|"proxy_apply"|"proxy_remove"|"proxy_https"` với `domain` và `backend="127.0.0.1:3000"`.

---

## 3. Luồng Database (Supabase-Style) với `oz_database_manage`

Hỗ trợ cả **PostgreSQL** và **MySQL / MariaDB**.

### 3.1. Tạo DB, Lấy `DATABASE_URL` mẫu & SSO AdminNeo
1. Kiểm tra dịch vụ DB: `oz_database_manage(action="status")`.
2. Tạo database mới:
   ```json
   {
     "tool": "oz_database_manage",
     "arguments": { "action": "create", "engine": "postgresql", "name": "shop_db", "user": "shop_user", "password": "<MAT_KHAU_MANH>", "confirm": true }
   }
   ```
3. Lấy thông tin kết nối (mật khẩu luôn bị che `<PASSWORD>`):
   ```json
   {
     "tool": "oz_database_manage",
     "arguments": { "action": "connection_info", "engine": "postgresql", "name": "shop_db" }
   }
   ```
   Trả về `database_url_template` (ví dụ `postgresql://shop_user:<PASSWORD>@127.0.0.1:5432/shop_db`) và `env_snippet`.
4. Mở nhanh giao diện SQL trực quan (AdminNeo SSO): `oz_database_manage(action="sso_fast")`.

### 3.2. Xem Trước Dữ liệu (`table_preview`), Schema & SQL Migration (`migrate` / `query_execute`)
- **Xem schema bảng & index:**
  ```json
  {
    "tool": "oz_database_manage",
    "arguments": { "action": "schema", "engine": "postgresql", "name": "shop_db", "table": "users" }
  }
  ```
- **Xem trước dòng dữ liệu (read-only, phân trang tối đa 200 dòng):**
  ```json
  {
    "tool": "oz_database_manage",
    "arguments": { "action": "table_preview", "engine": "postgresql", "name": "shop_db", "table": "users", "limit": 50, "offset": 0 }
  }
  ```
- **Truy vấn đọc an toàn:** `action="query_readonly"` (`SELECT` / `SHOW` / `EXPLAIN`).
- **Chạy DDL/DML migration nhiều câu lệnh (`query_execute` dùng stdin `psql` hoặc `migrate` có `dry_run` + `backup_first`):**
  ```json
  {
    "tool": "oz_database_manage",
    "arguments": {
      "action": "migrate",
      "engine": "postgresql",
      "name": "shop_db",
      "sql": "CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, email TEXT UNIQUE NOT NULL);",
      "backup_first": true,
      "dry_run": false,
      "confirm": true
    }
  }
  ```
- **Chốt chặn bảo mật cứng của `query_execute` & `migrate`:**
  - Bắt buộc `confirm=true`.
  - Chặn database hệ thống: `mysql`, `information_schema`, `performance_schema`, `sys`, `postgres`, `template0`, `template1`.
  - Timeout tự động (`psql --single-transaction -v ON_ERROR_STOP=1` truyền SQL qua `stdin`, hoặc `mysql --batch --local-infile=0`).
  - Tự động loại bỏ comment rồi chặn cứng meta-command, NUL byte, `/*!`, `DROP DATABASE|SCHEMA`, `CREATE|ALTER|DROP USER|ROLE`, `GRANT`, `REVOKE`, `INTO OUTFILE|DUMPFILE`, `LOAD_FILE`, `LOAD DATA`, `COPY ... PROGRAM`, `pg_read_file|pg_ls_dir|pg_execute_server_program`, `SET GLOBAL`, `SHUTDOWN`, `FLUSH PRIVILEGES`, `SLEEP|BENCHMARK|PG_SLEEP`.

### 3.3. Backup / Restore / Optimize
- `oz_database_manage(action="backup", engine="postgresql", name="shop_db", confirm=true)`
- `oz_database_manage(action="restore", engine="postgresql", name="shop_db", file="...", confirm=true)`
- `oz_database_manage(action="optimize", engine="mysql", name="shop_db", confirm=true)`

---

## 4. Luồng Redis KV (Upstash/Supabase-Style) với `oz_redis_manage`

Mật khẩu `requirepass` đọc từ `/etc/redis/redis.conf` và truyền **chỉ qua biến môi trường `REDISCLI_AUTH`** (không bao giờ lộ trên dòng lệnh `ps` hay audit log).

- **Ping kiểm tra kết nối (DB 0..15):**
  ```json
  { "tool": "oz_redis_manage", "arguments": { "action": "redis_ping", "db": 0 } }
  ```
- **Quét key an toàn (non-blocking `SCAN`, tối đa 20 vòng lặp):**
  ```json
  { "tool": "oz_redis_manage", "arguments": { "action": "redis_keys", "db": 0, "pattern": "session:*", "limit": 50 } }
  ```
- **Đọc giá trị, kiểu & TTL (giới hạn `<= 32 KB`):**
  ```json
  { "tool": "oz_redis_manage", "arguments": { "action": "redis_get", "db": 0, "key": "session:abc" } }
  ```
- **Ghi key kèm TTL (giây, bắt buộc `confirm=true`):**
  ```json
  {
    "tool": "oz_redis_manage",
    "arguments": { "action": "redis_set", "db": 0, "key": "feature:ai", "value": "on", "ttl": 3600, "confirm": true }
  }
  ```
- **Xóa key (tối đa 50 key/lần, bắt buộc `confirm=true`):**
  ```json
  {
    "tool": "oz_redis_manage",
    "arguments": { "action": "redis_del", "db": 0, "keys": ["session:old1", "session:old2"], "confirm": true }
  }
  ```
- Ngoài ra còn có `status`, `stats`, `config`, `autotune`, `restart`, `install`, `flush` (`confirm=true`).
- Mẫu kết nối cho app: `REDIS_URL=redis://127.0.0.1:6379/0` (hoặc `redis://:<PASSWORD>@127.0.0.1:6379/0` nếu Redis bật `requirepass`).

---

## 5. Docker & Compose PaaS (35 Actions) với `oz_docker_manage`

*(Có mặt đầy đủ trên cả **remote MCP `/mcp`** lẫn **local `stdio` MCP (Go & Python)**.)*

- **Chạy container trực tiếp (`run` — Python `subprocess` hardened):** hỗ trợ `name`, `image`, `ports`, `env`, `volumes` (chặn mount `/etc/ozon`, `/etc/shadow`, `/var/run/docker.sock`, `/var/www/ozhub`, `/var/www/ozpanel`, `/proc`, `/sys`, `/dev`), `network`, `restart_policy`, `cpus`, `memory`, `command`.
- Liệt kê container/stack/volume/network: `action="containers"|"stacks"|"volumes"|"networks"|"stats"`.
- Kiểm tra file Compose & triển khai: `action="compose_validate"` → `action="compose"` (`confirm=true`).
- Deploy từ Git bằng Docker: `action="git_deploy"` (`git_url`, `branch`, `confirm=true`).
- App Store 1-click: `action="store_catalog"` → `action="store_deploy"` (`app`, `port`, `confirm=true`).
- Volume backup/restore & di chuyển stack: `volume_create`, `volume_remove`, `volume_backup`, `volume_restore`, `migrate_export`, `migrate_import`, `migrate_push`, `backups`.
- Giám sát & bảo mật: `action="logs"|"inspect"|"exec"|"restart"|"container_limits"|"security_audit"|"prune"`.

---

## 6. Toàn bộ 46 Tính năng CLI & Workflow DAG (`oz_panel_workflow`)

- Xem danh mục nhóm `1..46`: `oz_panel_workflow(action="groups")` hoặc đọc resource `ozpanel://features`.
- Xem chi tiết sub-action của một nhóm: `oz_panel_workflow(action="group_detail", group_id=10)` hoặc đọc `ozpanel://features/10`.
- Thực thi đa bước tuần tự (`batch`) hoặc đồ thị phụ thuộc (`dag`):
  ```json
  {
    "tool": "oz_panel_workflow",
    "arguments": {
      "action": "dag",
      "nodes": [
        { "id": "d1", "resource": "domains", "action": "create", "params": { "domain": "app.example.com" } },
        { "id": "s1", "resource": "ssl", "action": "issue", "params": { "domain": "app.example.com" }, "depends_on": ["d1"] }
      ],
      "confirm": true
    }
  }
  ```
  *(Go orchestrator kiểm tra đệ quy, chu trình DAG, RBAC scope, `allow_destructive` và IAM resource scope trên **mọi step/node** trước khi chạy bước đầu tiên.)*

---

## 7. Ví dụ Prompt Thực tế Copy-Paste

1. **Deploy 1 Lệnh (Vercel + Supabase):**
   > *"Dùng `oz_oneclick_deploy` xem trước (`dry_run=true`) triển khai `api.example.com` từ `https://github.com/org/api.git`, tạo DB PostgreSQL `api_db`, bật Redis và cấp SSL. Khi tôi xác nhận thì chạy với `confirm=true`."*
2. **Sửa lỗi & redeploy nhanh:**
   > *"Gọi `POST /api/v1/paas/code_edit` (hoặc `oz_file_manage` + `oz_app_deploy`) để cập nhật `config.js` và tự restart app `node-api`."*
3. **Kiểm tra DB & Redis:**
   > *"Xem trước 30 dòng bảng `orders` trong PostgreSQL `api_db` bằng `table_preview`, chạy migration (`backup_first=true`, hỏi xác nhận trước), sau đó quét Redis `cache:orders:*`."*
4. **Đa tác vụ & Quản trị Máy chủ Thực tế (`oz_multi_task`, `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`):**
   > *"Đọc `ozpanel://whoami` để xem phạm vi IAM, chạy `oz_multi_task(action='dag', nodes=[...])` hỗ trợ truyền biến `{{steps.s1.data.app_id}}`, sau đó kiểm tra tường lửa (`oz_firewall_manage(action='status')`), sao lưu (`oz_backup_manage(action='list')`) và tài nguyên (`oz_system_monitor(action='system')`). Nếu bất kỳ bước nào vượt quyền IAM con, hệ thống trả `403 USER_SCOPE_DENIED` với `executed_steps: 0`."*
5. **ChatGPT Custom GPT Actions (OpenAPI 3.1 — 30 operations):**
   > 30 endpoint tĩnh bao gồm `paas/deploy`, `docker/compose`, `database/query_execute`, `hosting/{list,quick_deploy,restart,logs,env_get,env_set}`, `proxy/apply`, `docker/containers`, `database/{list,create,schema,query_readonly}`, `cache/redis_ping` cùng `ai_tools/{catalog,invoke}` để chạm tới mọi action nâng cao khác.

---

## 8. Checklist Bảo mật Khi Dùng AI Như PaaS

- Luôn kiểm tra `ai_audit.jsonl` (tab **3. Nhật ký Thao tác AI** trong `[27] -> [31]`) sau các đợt migration hoặc deploy.
- Không dán mật khẩu thật vào git repo; chỉ đưa qua `.env` của app hoặc `env_set` có xác nhận.
- Khi cấp token cho đồng đội/agent phụ chỉ cần xem trạng thái & debug, chọn preset `ai_readonly` (tự bao gồm `hosting.read`, `database.read`, `cache.read`, `docker.read`) và tắt **Allow Destructive**.
- Xem thêm kiến trúc bảo mật & RBAC tại [`ARCHITECTURE.md`](ARCHITECTURE.md).
