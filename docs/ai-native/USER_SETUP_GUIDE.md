# Hướng dẫn Kết nối OZPanel v11.0.0 với AI Agents & Web AI Assistants

Hướng dẫn copy-paste nhanh giúp bạn kết nối tài khoản **OZPanel v11.0.0** với **Antigravity**, **Claude Code**, **VS Code**, **ChatGPT**, **Claude Desktop / Web** và **Gemini**.

---

## Bước 1: Tạo Token AI trên Giao diện OZPanel `[27] → [31]`

1. Mở giao diện quản trị Web GUI (`[27]`) và vào mục **AI-Native API Gateway & MCP Hub `[31]`**.
2. Ở mục **1. Tạo Token AI / API**:
   - **Token Name:** đặt tên dễ nhớ (ví dụ `antigravity-laptop`, `claude-prod`, `chatgpt-ops`).
   - **RBAC Preset:**
     - `ai_fullstack_paas` *(mặc định — Vercel+Supabase)*: toàn quyền app deploy (`hosting.*`, `hosting.scale`), `database.*`, `cache.*`, `docker.*`, `webserver.*`, `domains.*`, `dns.*`, `cloudflare.*`, `ssl.*`, `files.*`, `logs.read`, `monitor.*`, `cron.*`, `audit.read`, `mcp.use`.
     - `ai_readonly`: chỉ xem trạng thái, log, app, DB, Redis, Docker (an toàn nhất để bắt đầu).
     - `ai_web_dev`: đọc domain/SSL/logs + `hosting.*`, `files.*`, `database.*`, `cache.*`, `cron.*`.
     - `ai_domain_ssl`: thêm/xóa domain, trỏ DNS, cấp/gia hạn SSL, bật/tắt WAF.
     - `ai_devops`: đầy đủ vận hành web, app PaaS, Docker, Redis, file, WAF, log, service, cron, database, AI posture.
     - `ai_full_admin`: toàn quyền `*`.
   - **Rate Limit (req/phút):** gợi ý `60`–`120`.
   - **Expiration:** khuyến nghị đặt `30` hoặc `90` ngày.
   - **Allow Destructive:** bỏ chọn nếu không muốn AI thực hiện thao tác xóa/ghi đè/migration nguy hiểm.
    - **MCP Tool Mode:** để `curated` (**23 remote / 21 local tools gọn**, tiết kiệm token) hoặc `expanded` (mở rộng tự động mọi API).
    - **Gắn với IAM User (`user_id`, tùy chọn):** giới hạn token theo tài khoản IAM đã cấu hình tại **`[27] → [34]`** (preset `app_developer`, `web_editor`, `devops`, `db_operator`, `viewer`, `full_admin` cùng phạm vi Hàm `1..46`, Domain, Thư mục, Dự án/App, Database và `allow_destructive`). Mọi tác vụ đa bước (deploy/code edit/migration/batch/DAG) đều kiểm tra nguyên tử trước bước 1 — nếu bất kỳ tài nguyên nào vượt quyền sẽ trả `403 USER_SCOPE_DENIED` với `executed_steps: 0`.
3. Nhấn **+ Tạo AI / API Token** và **sao chép Bearer Token ngay lập tức** (token chỉ hiển thị 1 lần, bắt đầu bằng `ozt_...`).
4. Nhấn nút **🔌 Test MCP Live** trên thanh công cụ `[31]` để kiểm thử trực tiếp `/.well-known/mcp.json`, JSON-RPC `initialize` (`2025-06-18`), `tools/list` và `resources/templates/list`.

---

## Bước 2: Hỗ trợ Sẵn SSL Hiện có Chuẩn Cổng `:2083` (`https://1.2.3.4:2083/mcp`, `nip.io` & Domain Riêng)

OZPanel tự động hỗ trợ máy chủ **đã có sẵn SSL** mà không cần cấu hình thêm:
- **Dạng `https://1.2.3.4:2083/mcp` / `https://1.2.3.4.nip.io:2083/mcp` / `https://panel.example.com:2083/mcp` (cổng HTTPS quản trị `:2083` mặc định):** `api_detect_ssl` tự nhận diện chứng chỉ từ `/etc/ozon/server_ssl_domain.conf`, `/etc/letsencrypt/live/*` (`nip.io`, `sslip.io`), `/etc/ozon/ssl_ip/cert.{crt,key}`, và `/etc/ozon/gui/config.json`; `api_sync_reverse_proxy` đồng bộ đa vhost cho toàn bộ đường dẫn MCP/API với `proxy_buffering off;` (không buffer SSE), kèm rollback tự động nếu `nginx -t` / `apache2ctl -t` lỗi.
- **Dạng `https://1.2.3.4.nip.io:2083` (standalone `ozon-gui` TLS không qua Nginx):** `ozon-gui` proxy trực tiếp toàn bộ route MCP/API (`/.well-known/*`, `/mcp*`, `/api/*`, `/openapi*.json`) về `ozon-api` nội bộ với streaming SSE không buffer và giữ nguyên cổng `:2083`.
- **Origin trần (không gõ `/mcp`):** `ozpanel_mcp_bridge.py`, `register_mcp_v1000.sh`, và `connect.sh` đều tự động nối `/mcp` khi người dùng chỉ truyền `https://1.2.3.4.nip.io` hoặc `https://1.2.3.4.nip.io:2083`.
- **Mẫu Nginx thủ công:** xem [`configs/nginx-mcp-gateway.conf`](configs/nginx-mcp-gateway.conf) (proxy `/.well-known/mcp.json`, `/.well-known/oauth-protected-resource`, `/api/mcp/connect.sh`, `/mcp/connect.sh`, `/api/v1/`, và `proxy_buffering off;` + timeout `3600s` cho `/mcp` và `/api/mcp`).

---

## Bước 3: Kết nối Nhanh 1 Dòng hoặc Copy-Paste Cấu hình

> Thay `https://1.2.3.4:2083` bằng IP/domain SSL kèm cổng `:2083` của máy chủ OZPanel (ví dụ `https://1.2.3.4:2083/mcp` hoặc `https://1.2.3.4.nip.io:2083`) và `YOUR_OZPANEL_BEARER_TOKEN` bằng token `ozt_...` vừa tạo.

### 3.0. Kết nối Tự động 1 Dòng (`connect.sh`) & Discovery Endpoints
```bash
curl -fsSL "https://1.2.3.4:2083/api/mcp/connect.sh" | bash -s -- \
  --url "https://1.2.3.4:2083/mcp" \
  --token "YOUR_OZPANEL_BEARER_TOKEN" \
  --all --verify
```
*(Nếu dùng chứng chỉ tự ký khi test nội bộ, thêm `--insecure`; mặc định luôn xác thực TLS đầy đủ và kiểm tra `ozpanel://whoami` để hiển thị phạm vi IAM của token.)*
- **MCP Server Card (Discovery):** `https://1.2.3.4:2083/.well-known/mcp.json`
- **OAuth Protected Resource Metadata:** `https://1.2.3.4:2083/.well-known/oauth-protected-resource`
- **MCP Info:** `https://1.2.3.4:2083/api/mcp/info`

### 3.1. Antigravity
Sao chép [`configs/antigravity.mcp.json`](configs/antigravity.mcp.json) vào `~/.gemini/antigravity/mcp_config.json`:
```json
{
  "mcpServers": {
    "ozpanel": {
      "serverUrl": "https://1.2.3.4:2083/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_OZPANEL_BEARER_TOKEN",
        "X-AI-Client": "antigravity"
      }
    }
  }
}
```

### 3.2. Claude Code (CLI hoặc `.mcp.json`)
- **Qua CLI (1 lệnh):**
  ```bash
  claude mcp add --transport http ozpanel "https://1.2.3.4:2083/mcp" \
    --header "Authorization: Bearer YOUR_OZPANEL_BEARER_TOKEN"
  ```
- **Qua file dự án `.mcp.json`:** dùng [`configs/claude-code.mcp.json`](configs/claude-code.mcp.json) hoặc bấm **⬇ Tải .mcp.json** trong mục `[31]`.

### 3.3. VS Code (GitHub Copilot / MCP)
Sao chép [`configs/vscode.mcp.json`](configs/vscode.mcp.json) vào `.vscode/mcp.json` trong workspace. File mẫu dùng `${input:ozpanel_token}` nên token sẽ được hỏi bảo mật thay vì lưu cứng trong Git.

### 3.4. Cursor, Windsurf & OpenAI Codex CLI
- **Cursor:** sao chép [`configs/cursor.mcp.json`](configs/cursor.mcp.json) vào `~/.cursor/mcp.json`.
- **Windsurf:** sao chép [`configs/windsurf.mcp.json`](configs/windsurf.mcp.json) vào `~/.codeium/windsurf/mcp_config.json`.
- **OpenAI Codex CLI:**
  ```bash
  export OZPANEL_API_TOKEN="YOUR_OZPANEL_BEARER_TOKEN"
  codex mcp add ozpanel --url "https://1.2.3.4:2083/mcp" --bearer-token-env-var OZPANEL_API_TOKEN
  ```

### 3.5. ChatGPT (Custom GPT Actions — OpenAPI 3.1)
1. Vào **ChatGPT → Explore GPTs → Create → Configure → Actions → Create new action**.
2. Chọn **Import from URL** và dán:
   ```text
   https://1.2.3.4:2083/api/openapi.ai.json
   ```
   *(Hồ sơ tinh gọn đúng 30 operations — gồm `paas/deploy`, `docker/compose`, `database/query_execute`, App Deploy, `.env`, Proxy, DB Schema/Query, Redis `ping`, và 2 endpoint động — khớp trần 30 operations của ChatGPT.)*
3. Phần **Authentication:** chọn **API Key → Auth Type: Bearer** và dán token `ozt_...`.
4. Dán hướng dẫn an toàn từ [`configs/chatgpt-custom-gpt-instructions.md`](configs/chatgpt-custom-gpt-instructions.md) vào ô **Instructions** của Custom GPT.

### 3.6. Claude Desktop / Claude Web (Streamable HTTP / Bridge)
1. **Claude Web:** `Claude.ai → Settings → Connectors → Add custom connector` với URL `https://1.2.3.4:2083/mcp` và Bearer Token `ozt_...`.
2. **Claude Desktop:** cấu hình qua [`configs/claude-desktop.mcp.json`](configs/claude-desktop.mcp.json) trỏ tới `https://1.2.3.4:2083/mcp` (hoặc cài bridge `ozpanel-mcp-bridge` từ menu `[32]` trong OZPanel):
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`
   *(Kiểm tra live endpoint bằng `python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4:2083/mcp --token ozt_...`.)*

### 3.7. Gemini CLI
Dán [`configs/gemini-cli.settings.json`](configs/gemini-cli.settings.json) vào `~/.gemini/settings.json`.

### 3.8. Cài nhanh tự động bằng CLI & 1-Lệnh Deploy
- **Trên chính VPS (chế độ local `stdio`):**
  ```bash
  oz --mcp-connect
  # hoặc kiểm tra trực tiếp stdio server:
  aiagent --mcp
  ```
- **Từ máy cá nhân (tạo cấu hình cho từng AI client + kiểm tra kết nối live):**
  ```bash
  python3 sdk/ozsdk.py mcp-config --url https://1.2.3.4:2083/mcp --client claude-code
  python3 sdk/ozsdk.py mcp-probe --url https://1.2.3.4:2083/mcp --token "ozt_YOUR_TOKEN"
  ```
- **Triển khai full-stack 1 lệnh (`oz --deploy`):**
  ```bash
  oz --deploy --remote https://1.2.3.4:2083 --token "ozt_YOUR_TOKEN" \
    --domain app.example.com --repo https://github.com/org/app.git \
    --db postgresql:app_db --redis --ssl --dry-run
  ```
  *(Bỏ `--dry-run` và thêm `--yes` để triển khai thật.)*

---

## Bước 4: Ví dụ Prompt Thực tế

- **Deploy 1 Lệnh (Full-Stack PaaS):** *"Dùng `oz_oneclick_deploy` với `dry_run=true` để xem kế hoạch triển khai `api.example.com` từ repo Git kèm DB PostgreSQL `api_db`, Redis và SSL; sau khi tôi duyệt hãy chạy lại với `confirm=true`."* — xem chi tiết tại **[`PAAS_DEPLOY_PLAYBOOK.md`](PAAS_DEPLOY_PLAYBOOK.md)**.
- **Tên miền, DNS & SSL:** *"Thêm domain `shop.example.com`, trỏ bản ghi A về IP máy chủ rồi cài Let's Encrypt SSL cho mình."*
- **Mã nguồn & Tệp tin:** *"Đọc `/var/www/shop.example.com/html/index.php`, sửa tiêu đề thành 'Shop v2', chmod `644`, rồi nén toàn bộ thư mục thành `/var/www/backups/shop.zip`."*
- **Docker (35 actions) & Database Editor:** *"Kiểm tra container `oz_docker_manage(action='containers')`, xem 20 dòng đầu bảng `orders` bằng `table_preview`, và lập kế hoạch migration thêm cột `status` với `dry_run=true`."*
- **46 Nhóm CLI & Workflow DAG:** *"Đọc `ozpanel://features/36` để xem các hàm WAF và chạy workflow đa bước qua `oz_panel_workflow(action='dag', ...)`."*
- **Đa tác vụ & Tài nguyên thực tế (`oz_multi_task`, `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`):** *"Đọc `ozpanel://whoami` để xem sandbox IAM, rồi dùng `oz_multi_task(action='plan'/'dag', ...)` phối hợp sửa code + backup/migrate DB + restart app (hoặc kiểm tra `oz_firewall_manage`, `oz_backup_manage`, `oz_system_monitor`)."*
- **Tính năng mở rộng / Addon mới:** *"Dùng `oz_discover_capabilities` tìm xem có API nào mới cho `backup` hoặc addon `custom_addon` không rồi chạy thử."*

---

## Bước 5: Tự động Expose Tính năng Mới & Addon SDK 5.0.0

Khi bạn phát triển tính năng mới hoặc Addon SDK 5.0.0 và thêm entry vào `/etc/ozon/api_gateway/routes.json`:
- `ozon-api` tự động **hot-reload** catalog mới ngay lập tức (không cần sửa Go MCP).
- Chế độ `curated` lập tức thấy qua `oz_discover_capabilities` và gọi qua `oz_invoke_capability`.
- Chế độ `expanded` (`https://1.2.3.4:2083/mcp?mode=expanded`) tự động biến mọi endpoint mới thành MCP tool `oz_cap_<resource>__<action>`.

---

## Xử lý Sự cố & Checklist Bảo mật

| Hiện tượng | Nguyên nhân / Cách xử lý |
|---|---|
| `401 Unauthorized` | Kiểm tra header `Authorization: Bearer ozt_...` hoặc token đã hết hạn / bị thu hồi trong mục `[31]`. |
| `403 SCOPE_DENIED` | Token thiếu scope tương ứng (ví dụ gọi `oz_waf_manage` nhưng token chưa có `waf.*`). |
| `403 USER_SCOPE_DENIED` | Tài khoản IAM con bị giới hạn domain/thư mục/app/database/tính năng `1..46` (từ chối nguyên tử `executed_steps: 0`; xem `ozpanel://whoami` và mảng `violations[]`). |
| `403 DESTRUCTIVE_DENIED` | Token tắt `Allow Destructive` hoặc thiếu `confirm=true` cho thao tác xóa/ghi quan trọng. |
| `429 RATE_LIMITED` | Vượt quá giới hạn `rate_limit` req/phút của token hoặc `API_AI_MUTATION_RATE_LIMIT`. |
| SSE bị treo / ngắt giữa chừng | Kiểm tra `proxy_buffering off;` và `proxy_read_timeout 3600s;` trong Nginx. |

**Checklist an toàn:**
1. Luôn cấp token theo nguyên tắc quyền tối thiểu (least privilege) — tạo token riêng cho từng máy/AI.
2. Đặt thời hạn hết hạn (`30` hoặc `90` ngày) và nhấn **Rotate** định kỳ ngay trong mục `[31]`.
3. Kiểm tra định kỳ tab **3. Nhật ký Thao tác AI** (`ai_audit.jsonl`) để giám sát mọi lệnh AI đã gọi.
4. Không commit file `.mcp.json` / `antigravity.mcp.json` chứa token thật lên Git công khai.
