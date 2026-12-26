# Đặc tả Toàn tập MCP `2025-06-18` — OZPanel v10.0.0

> **Chuẩn giao thức:** `MCP 2025-06-18` (đàm phán tương thích ngược `2025-03-26`, `2024-11-05`)  
> **Cổng dịch vụ:** Streamable HTTP (`/mcp`, `/api/mcp`), Legacy SSE (`/mcp/sse` + `/mcp/messages`), Local `stdio` (`aiagent --mcp` / `oz --mcp`), OpenAPI 3.1 AI (`/api/openapi.ai.json` — đúng 30 operations)  
> **Bản quyền:** © **Chương Minh** (`Chương Minh Studio`) — [https://chuongminh.com](https://chuongminh.com)

---

## 1. Discovery Endpoints & Hỗ trợ SSL Có Sẵn (`nip.io` / Domain / `:8443`)

| Endpoint | Phương thức | Vai trò |
| :--- | :--- | :--- |
| `/.well-known/mcp.json` | `GET` | MCP Server Card (giao thức, capabilities, URL động) |
| `/.well-known/oauth-protected-resource` | `GET` | Metadata tài nguyên bảo vệ |
| `/api/mcp/info` | `GET` | Chi tiết endpoint, cấu hình mẫu cho từng client |
| `/api/mcp/connect.sh` | `GET` | Script kết nối 1 dòng hỗ trợ `--all --verify` (thêm `--insecure` nếu self-signed) |
| `/api/openapi.ai.json` | `GET` | OpenAPI 3.1 đúng **30 operations** cho ChatGPT Custom GPT Actions & Gemini |
| `/api/openapi.json` | `GET` | OpenAPI 3.1 đầy đủ (hỗ trợ `?profile=ai`, `?resources=...`) |

- **Origin trần tự nối `/mcp`:** `connect.sh`, `register_mcp_v1000.sh`, `ozpanel_mcp_bridge.py`, `ozsdk.py mcp-config/mcp-probe`, `MCPClient` (Python) và `OzMCPClient` (Node.js) đều tự động chuyển `https://1.2.3.4.nip.io` → `https://1.2.3.4.nip.io/mcp` (bảo toàn cổng tùy biến như `:8443`).
- **Tool Mode:** mặc định `curated` (tiết kiệm context window); thêm `?mode=expanded` hoặc header `X-MCP-Tool-Mode: expanded` để tự chiếu mọi route hợp lệ trong `/etc/ozon/api_gateway/routes.json` thành tool `oz_cap_<resource>__<action>`.

### Kết nối tự động 1 dòng
```bash
curl -fsSL "https://1.2.3.4.nip.io/api/mcp/connect.sh" | bash -s -- \
  --url "https://1.2.3.4.nip.io" \
  --token "YOUR_OZPANEL_BEARER_TOKEN" \
  --all --verify
```

### Sinh cấu hình từng client bằng SDK 6.0.0
```bash
# client: antigravity | claude-code | vscode | cursor | windsurf | codex | gemini | claude-desktop | chatgpt | connect-sh
python3 sdk/ozsdk.py mcp-config --url https://1.2.3.4.nip.io --client antigravity --tool-mode curated
python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4.nip.io --token "$OZPANEL_API_TOKEN"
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
