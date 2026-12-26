/* ============================================================================
 * OZPanel v10.0.0 — Interactive Docs Portal Logic (Safe DOM, Zero Dependencies)
 * Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
 * Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
 * ============================================================================ */
(() => {
  "use strict";

  const THEME_KEY = "oz_theme";

  const REMOTE_TOOLS = [
    ["oz_domain_manage", "Domain & Virtual Host", "domains.*", false, "list, get, create, delete, suspend, resume, vhost_get, vhost_save, cf_push, permissions_fix"],
    ["oz_dns_manage", "DNS (BIND9 / Cloudflare)", "dns.*", false, "status, zones, records, add, update, delete, cf_ssl_mode, cf_purge"],
    ["oz_ssl_manage", "SSL / TLS Certificates", "ssl.*", false, "status, certificates, preflight, issue, zerossl, renew, remove, force_https, autorenew, inspect_cert"],
    ["oz_file_manage", "File & Source Manager", "files.*", false, "list, read, write, edit, mkdir, delete, move, copy, chmod, chown, zip, extract, search"],
    ["oz_waf_manage", "WAF & L7 Shield", "waf.*", false, "status, domains, enable, disable, mode, l7_shield, whitelist_list/add/remove, logs, threats"],
    ["oz_logs_inspect", "Logs & Journal Inspector", "logs.read", true, "status, sources, tail, search, service_journal"],
    ["oz_service_control", "Systemd & Webserver", "monitor.*, webserver.*", false, "services, service_action, enable/disable, webserver_status/config_test/reload/restart"],
    ["oz_cron_manage", "Cron Job Scheduler", "cron.*", false, "list, create, update, delete, run"],
    ["oz_database_manage", "PostgreSQL / MySQL", "database.*", false, "status, list, create, delete, backup, restore, users, password, tables_list, table_preview, schema, query_readonly, query_execute, migrate, connection_info, sso_fast, optimize"],
    ["oz_oneclick_deploy", "1-Click Full-Stack PaaS", "hosting.write, docker.write, domains.write", false, "auto, app, docker_run, docker_compose, docker_git, docker_store, static (dry_run supported)"],
    ["oz_app_deploy", "App PaaS & Proxy", "hosting.*, webserver.*", false, "list, get, runtimes, detect, health, logs, metrics, env_get/set, git_import/redeploy, quick_deploy, restart, rollback, scale, proxy_list/apply/remove/https"],
    ["oz_redis_manage", "Redis & Cache KV", "cache.*", false, "status, stats, config, redis_ping, redis_keys, redis_get, redis_set, redis_del, configure, autotune, install, restart, flush, remove"],
    ["oz_docker_manage", "Docker & Compose (35 ops)", "docker.*", false, "status, engine, containers, start/stop/restart/logs/inspect/exec/run/remove, images, volumes, prune, store_catalog/deploy, stats, stacks, compose/validate, git_deploy, migrate_export/import/push, networks, container_limits, security_audit"],
    ["oz_security_posture", "DevSecOps Posture Audit", "ai.read, security.read", true, "Audit SSH, Firewall, WAF, SSL, Docker, Immutable & Mail"],
    ["oz_config_surgeon", "Config Surgeon (.ozbak)", "ai.read, ai.write", false, "inspect, repair (atomic patch + syntax check + rollback)"],
    ["oz_panel_workflow", "46 CLI Groups & DAG", "panel.*, ai.*", false, "groups, group_detail, group_status, execute, batch, dag, chatops, shift_report"],
    ["oz_discover_capabilities", "Dynamic Discovery", "(theo scope token)", true, "Tìm kiếm động mọi API/Addon mới trong routes.json"],
    ["oz_user_manage", "IAM User & Scope", "users.*, api_token.manage", false, "list, get, presets, create, update, set_scope, assign_roles, effective_policy, enable/disable, delete, issue_token"],
    ["oz_invoke_capability", "Dynamic Invoker", "(theo scope token)", false, "Thực thi capability qua RBAC, IAM & AI Audit"],
    ["oz_multi_task", "IAM-Safe Multi-Task", "(atomic pre-flight)", false, "plan, batch, dag ({{steps.<id>.data.<field>}}), code_edit, db_migrate"],
    ["oz_firewall_manage", "UFW & Cloudflare DDoS", "firewall.*, ddos.*", false, "status, rules, allow, deny, delete, check, ddos_status/devmode/purge/proxy_toggle/sync_real_ip/scan"],
    ["oz_backup_manage", "Backup & Cloud Sync", "backup.*", false, "status, list, create, run, verify, restore, delete, schedule, cloud_sync, import"],
    ["oz_system_monitor", "Telemetry & Mail Check", "monitor.*, mail.read", false, "system, disk, network, processes, drop_caches, webserver_info/sites/ports, mail_deliverability"],
  ];

  const LOCAL_TOOLS = [
    ["panel_list_actions", "Liệt kê 46 nhóm hoặc sub-action chi tiết"],
    ["panel_check_status", "Kiểm tra trạng thái dịch vụ thực tế của nhóm 1..46"],
    ["panel_execute", "Thực thi action không tương tác kèm --yes"],
    ["panel_file_op", "Đọc/ghi/sửa (.ozbak)/liệt kê/xóa tệp an toàn"],
    ["panel_chatops", "Điều phối ngôn ngữ tự nhiên đa bước trên 46 nhóm"],
    ["panel_shift_report", "Tạo & gửi báo cáo ca trực DevOps"],
    ["panel_api_discover", "Khám phá API Gateway & kiểm tra DNS/SSL"],
    ["panel_config_surgeon", "Kiểm tra/vá nguyên tử cấu hình daemon kèm rollback"],
    ["panel_security_posture", "Kiểm toán bảo mật 24/7"],
    ["oz_discover_capabilities", "Tìm kiếm API/Addon động từ routes.json"],
    ["oz_invoke_capability", "Gọi API/Addon động qua kiểm tra RBAC & Audit"],
    ["oz_oneclick_deploy", "Triển khai full-stack 1 lệnh (dry_run / live)"],
    ["oz_app_deploy", "Quản lý Node/Go/Python PaaS & Reverse Proxy"],
    ["oz_database_manage", "PostgreSQL/MySQL schema, table_preview, migrate, query"],
    ["oz_redis_manage", "Redis SCAN/GET/SET/DEL/ping/autotune"],
    ["oz_docker_manage", "Docker & Compose PaaS đầy đủ 35 actions"],
    ["oz_user_manage", "Quản lý IAM user & giới hạn phạm vi tài nguyên"],
    ["oz_multi_task", "Điều phối plan/batch/dag/code_edit/db_migrate"],
    ["oz_firewall_manage", "Tường lửa UFW/Fail2Ban & Cloudflare Anti-DDoS"],
    ["oz_backup_manage", "Sao lưu, phục hồi & đồng bộ Rclone/S3"],
    ["oz_system_monitor", "Giám sát CPU/RAM/Disk/Network/Webserver/Mail"],
  ];

  const RESOURCES = [
    ["Static", "ozpanel://whoami", "Danh tính caller, iam_sandbox & permitted_tools"],
    ["Static", "ozpanel://domains", "Danh sách tên miền & VirtualHost đang hoạt động"],
    ["Static", "ozpanel://services", "Trạng thái các dịch vụ lõi"],
    ["Static", "ozpanel://catalog", "Danh mục API hot-reload từ routes.json"],
    ["Static", "ozpanel://health", "Sức khỏe VPS, public_url & iam_sandbox"],
    ["Static", "ozpanel://stack", "Tổng hợp Apps, Databases, Redis & Docker (lọc theo IAM)"],
    ["Static", "ozpanel://features", "46 nhóm tính năng CLI (lọc theo allowed_features)"],
    ["Static", "ozpanel://audit/ai", "Nhật ký AI Audit Trail (đã ẩn bí mật)"],
    ["Template", "ozpanel://features/{group_id}", "Chi tiết sub-action của một nhóm (1..46)"],
    ["Template", "ozpanel://apps/{app_id}", "Metadata & health của ứng dụng PaaS"],
    ["Template", "ozpanel://database/{engine}/{name}/schema", "Bảng, cột & index của database"],
    ["Template", "ozpanel://docker/{container}/logs", "Log gần nhất của container Docker"],
    ["Template", "ozpanel://files/{path}", "Đọc tệp tin trong phạm vi được phép"],
  ];

  const PROMPTS = [
    ["multi_task_orchestrator", "Đọc ozpanel://whoami, lập kế hoạch batch/DAG rồi thực thi nguyên tử"],
    ["edit_code_migrate_db_and_restart", "Sửa nhiều file code, backup + migration DB và restart app/container"],
    ["deploy_docker_stack_with_proxy_ssl", "Triển khai Docker/Compose, cấu hình proxy & cấp SSL"],
    ["backup_and_maintenance", "Snapshot sao lưu nguyên tử, kiểm tra health và bảo trì"],
    ["server_health_security_audit", "Kiểm tra CPU/RAM/Disk, WAF/SSH/SSL và đề xuất khắc phục"],
    ["oneclick_fullstack_deploy", "Xem trước (dry_run) và triển khai full-stack 1 lệnh"],
    ["deploy_website_with_ssl", "Thêm domain, đồng bộ DNS và cấp Let's Encrypt SSL"],
    ["diagnose_site_error", "Phân tích log webserver, trạng thái app/PHP-FPM & DNS/SSL"],
    ["harden_server_security", "Siết bảo mật SSH, firewall, Fail2Ban, WAF & thư mục immutable"],
    ["deploy_fullstack_app", "Import Git, tạo DB/Redis, nối .env, quick_deploy & cấp SSL"],
    ["connect_db_and_redis", "Cấp PostgreSQL/MySQL + Redis và xuất snippet .env đã che mật khẩu"],
    ["edit_and_redeploy_app", "Chỉnh sửa mã nguồn hoặc pull Git mới, rebuild & xác minh health"],
    ["create_scoped_user", "Tạo tài khoản IAM con theo quyền tối thiểu"],
  ];

  const OPENAPI_OPS = [
    "domains/list", "domains/create", "domains/delete", "dns/record_add",
    "ssl/status", "ssl/issue", "files/list", "files/read", "files/write",
    "hosting/list", "hosting/quick_deploy", "hosting/restart", "hosting/logs",
    "hosting/env_get", "hosting/env_set", "paas/deploy", "proxy/apply",
    "docker/containers", "docker/compose", "database/list", "database/create",
    "database/schema", "database/query_readonly", "database/query_execute",
    "cache/redis_ping", "waf/status", "monitor/service_action",
    "users/create", "ai_tools/catalog", "ai_tools/invoke",
  ];

  const CLIENTS = [
    ["connect-sh", "1-Line connect.sh"],
    ["antigravity", "Antigravity"],
    ["claude-code", "Claude Code"],
    ["vscode", "VS Code"],
    ["cursor", "Cursor"],
    ["windsurf", "Windsurf"],
    ["codex", "Codex CLI"],
    ["gemini", "Gemini CLI"],
    ["claude-desktop", "Claude Desktop"],
    ["chatgpt", "ChatGPT"],
  ];

  // Theme preference (UI only)
  const applyTheme = (mode) => {
    const isDark = mode === "dark";
    document.documentElement.classList.toggle("dark", isDark);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", isDark ? "#0D1117" : "#F7F6F2");
  };
  try {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "dark" || saved === "light") applyTheme(saved);
  } catch (_) {}

  const themeToggle = document.getElementById("themeToggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const next = document.documentElement.classList.contains("dark") ? "light" : "dark";
      applyTheme(next);
      try { localStorage.setItem(THEME_KEY, next); } catch (_) {}
    });
  }

  // Mobile TOC drawer
  const tocToggle = document.getElementById("tocToggle");
  const sidebar = document.getElementById("sidebar");
  if (tocToggle && sidebar) {
    tocToggle.addEventListener("click", () => {
      const open = sidebar.classList.toggle("is-open");
      tocToggle.setAttribute("aria-expanded", String(open));
    });
    sidebar.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => {
        sidebar.classList.remove("is-open");
        tocToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Copy buttons
  const copyText = async (text, btn) => {
    const prev = btn.textContent;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      btn.textContent = "Đã chép";
      btn.classList.add("is-copied");
    } catch (_) {
      btn.textContent = "Lỗi chép";
    }
    window.setTimeout(() => {
      btn.textContent = prev;
      btn.classList.remove("is-copied");
    }, 1800);
  };

  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.getAttribute("data-copy-target"));
      if (target) copyText(target.textContent.trim(), btn);
    });
  });

  // Track filtering & global search
  const trackBtns = document.querySelectorAll("[data-track].track-btn");
  const sections = document.querySelectorAll(".doc-section");
  const docSearch = document.getElementById("docSearch");
  const searchNotice = document.getElementById("searchNotice");
  let activeTrack = "all";

  const applyDocFilter = () => {
    const q = (docSearch ? docSearch.value : "").trim().toLowerCase();
    let visible = 0;
    sections.forEach((sec) => {
      const trackMatch = activeTrack === "all" || sec.getAttribute("data-track") === activeTrack;
      const textMatch = !q || sec.textContent.toLowerCase().includes(q);
      const show = trackMatch && textMatch;
      sec.hidden = !show;
      if (show) visible += 1;
    });
    if (searchNotice) {
      if (q || activeTrack !== "all") {
        searchNotice.hidden = false;
        searchNotice.textContent = `Đang hiển thị ${visible} / ${sections.length} mục tài liệu.`;
      } else {
        searchNotice.hidden = true;
      }
    }
  };

  trackBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeTrack = btn.getAttribute("data-track");
      trackBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      applyDocFilter();
    });
  });
  if (docSearch) docSearch.addEventListener("input", applyDocFilter);

  // Scroll-spy for TOC
  const tocLinks = document.querySelectorAll('.toc-link[href^="#"]');
  if ("IntersectionObserver" in window) {
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const id = "#" + entry.target.id;
          tocLinks.forEach((ln) => ln.classList.toggle("is-active", ln.getAttribute("href") === id));
        });
      },
      { rootMargin: "-140px 0px -65% 0px" }
    );
    sections.forEach((sec) => obs.observe(sec));
  }

  // Interactive MCP Client Config Builder
  const builderUrl = document.getElementById("builderUrl");
  const builderMode = document.getElementById("builderMode");
  const clientTabsEl = document.getElementById("clientTabs");
  const builderTarget = document.getElementById("builderTarget");
  const builderOutput = document.getElementById("builderOutput");
  let activeClient = "connect-sh";

  const normalizeOriginAndMcp = (raw, mode) => {
    let cleaned = String(raw || "").trim() || "https://1.2.3.4.nip.io";
    if (!/^https?:\/\//i.test(cleaned)) cleaned = "https://" + cleaned;
    try {
      const u = new URL(cleaned);
      const origin = u.origin;
      if (!u.pathname || u.pathname === "/") u.pathname = "/mcp";
      if (mode === "expanded" && !u.searchParams.has("mode")) u.searchParams.set("mode", "expanded");
      return { origin, mcpUrl: u.toString() };
    } catch (_) {
      return { origin: "https://1.2.3.4.nip.io", mcpUrl: mode === "expanded" ? "https://1.2.3.4.nip.io/mcp?mode=expanded" : "https://1.2.3.4.nip.io/mcp" };
    }
  };

  const renderBuilder = () => {
    if (!builderOutput) return;
    const mode = builderMode ? builderMode.value : "curated";
    const { origin, mcpUrl } = normalizeOriginAndMcp(builderUrl ? builderUrl.value : "", mode);
    const tok = "YOUR_OZPANEL_BEARER_TOKEN";
    let label = "";
    let code = "";

    switch (activeClient) {
      case "connect-sh":
        label = "Cài đặt tự động 1 dòng (bash)";
        code = `curl -fsSL "${origin}/api/mcp/connect.sh" | bash -s -- \\\n  --url "${origin}" \\\n  --token "${tok}" \\\n  --tool-mode ${mode} --all --verify`;
        break;
      case "antigravity":
        label = "~/.gemini/antigravity/mcp_config.json";
        code = JSON.stringify({ mcpServers: { ozpanel: { serverUrl: mcpUrl, headers: { Authorization: `Bearer ${tok}`, "X-AI-Client": "antigravity", "X-MCP-Tool-Mode": mode } } } }, null, 2);
        break;
      case "claude-code":
        label = "CLI hoặc .mcp.json";
        code = `claude mcp add --transport http ozpanel "${mcpUrl}" \\\n  --header "Authorization: Bearer ${tok}"`;
        break;
      case "vscode":
        label = ".vscode/mcp.json (hỏi token an toàn)";
        code = JSON.stringify({ inputs: [{ type: "promptString", id: "ozpanel_token", description: "OZPanel Bearer Token", password: true }], servers: { ozpanel: { type: "http", url: mcpUrl, headers: { Authorization: "Bearer ${input:ozpanel_token}", "X-AI-Client": "vscode", "X-MCP-Tool-Mode": mode } } } }, null, 2);
        break;
      case "cursor":
        label = "~/.cursor/mcp.json";
        code = JSON.stringify({ mcpServers: { ozpanel: { url: mcpUrl, headers: { Authorization: `Bearer ${tok}`, "X-AI-Client": "cursor", "X-MCP-Tool-Mode": mode } } } }, null, 2);
        break;
      case "windsurf":
        label = "~/.codeium/windsurf/mcp_config.json";
        code = JSON.stringify({ mcpServers: { ozpanel: { serverUrl: mcpUrl, headers: { Authorization: `Bearer ${tok}`, "X-AI-Client": "windsurf", "X-MCP-Tool-Mode": mode } } } }, null, 2);
        break;
      case "codex":
        label = "OpenAI Codex CLI";
        code = `export OZPANEL_API_TOKEN="${tok}"\ncodex mcp add ozpanel --url "${mcpUrl}" --bearer-token-env-var OZPANEL_API_TOKEN`;
        break;
      case "gemini":
        label = "~/.gemini/settings.json";
        code = JSON.stringify({ mcpServers: { ozpanel: { httpUrl: mcpUrl, headers: { Authorization: `Bearer ${tok}`, "X-AI-Client": "gemini-cli", "X-MCP-Tool-Mode": mode } } } }, null, 2);
        break;
      case "claude-desktop":
        label = "claude_desktop_config.json (cầu nối ozpanel-mcp-bridge)";
        code = JSON.stringify({ mcpServers: { ozpanel: { command: "ozpanel-mcp-bridge", args: ["--url", mcpUrl, "--token-env", "OZPANEL_API_TOKEN", "--tool-mode", mode], env: { OZPANEL_API_TOKEN: tok } } } }, null, 2);
        break;
      case "chatgpt":
        label = "ChatGPT Custom GPT Actions (OpenAPI 3.1 — 30 ops)";
        code = `Import from URL:\n  ${origin}/api/openapi.ai.json\n\nAuthentication:\n  API Key → Auth Type: Bearer\n  Token: ${tok}`;
        break;
      default:
        break;
    }

    if (builderTarget) builderTarget.textContent = label;
    builderOutput.textContent = code;
  };

  if (clientTabsEl) {
    CLIENTS.forEach(([key, title], idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pill-btn" + (idx === 0 ? " is-active" : "");
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-selected", String(idx === 0));
      btn.textContent = title;
      btn.addEventListener("click", () => {
        activeClient = key;
        clientTabsEl.querySelectorAll("button").forEach((b) => {
          const active = b === btn;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-selected", String(active));
        });
        renderBuilder();
      });
      clientTabsEl.appendChild(btn);
    });
  }
  if (builderUrl) builderUrl.addEventListener("input", renderBuilder);
  if (builderMode) builderMode.addEventListener("change", renderBuilder);
  renderBuilder();

  // Interactive MCP Explorer Table (Safe DOM)
  const mcpTableWrap = document.getElementById("mcpTableWrap");
  const mcpFilter = document.getElementById("mcpFilter");
  const mcpTabs = document.querySelectorAll("[data-mcp-tab]");
  let activeMcpTab = "remote";

  const makeEl = (tag, text, cls) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined && text !== null) el.textContent = text;
    return el;
  };

  const renderMcpTable = () => {
    if (!mcpTableWrap) return;
    const q = (mcpFilter ? mcpFilter.value : "").trim().toLowerCase();
    mcpTableWrap.textContent = "";

    const tbl = document.createElement("table");
    const thead = document.createElement("thead");
    const hr = document.createElement("tr");
    const tbody = document.createElement("tbody");

    const setCols = (cols) => {
      cols.forEach((c) => hr.appendChild(makeEl("th", c)));
      thead.appendChild(hr);
    };

    if (activeMcpTab === "remote") {
      setCols(["Tool", "Chức năng", "Chế độ", "Permissions", "Actions"]);
      REMOTE_TOOLS.filter((r) => !q || r.join(" ").toLowerCase().includes(q)).forEach(([name, title, perms, ro, actions]) => {
        const tr = document.createElement("tr");
        const tdName = document.createElement("td");
        tdName.appendChild(makeEl("code", name));
        const tdMode = document.createElement("td");
        tdMode.appendChild(makeEl("span", ro ? "Read-only" : "Mutating", ro ? "badge badge-ro" : "badge badge-mut"));
        const tdPerm = document.createElement("td");
        tdPerm.appendChild(makeEl("code", perms));
        tr.append(tdName, makeEl("td", title), tdMode, tdPerm, makeEl("td", actions));
        tbody.appendChild(tr);
      });
    } else if (activeMcpTab === "local") {
      setCols(["Local stdio Tool", "Mô tả"]);
      LOCAL_TOOLS.filter((r) => !q || r.join(" ").toLowerCase().includes(q)).forEach(([name, desc]) => {
        const tr = document.createElement("tr");
        const tdName = document.createElement("td");
        tdName.appendChild(makeEl("code", name));
        tr.append(tdName, makeEl("td", desc));
        tbody.appendChild(tr);
      });
    } else if (activeMcpTab === "resources") {
      setCols(["Loại", "URI / Template", "Nội dung"]);
      RESOURCES.filter((r) => !q || r.join(" ").toLowerCase().includes(q)).forEach(([kind, uri, desc]) => {
        const tr = document.createElement("tr");
        const tdUri = document.createElement("td");
        tdUri.appendChild(makeEl("code", uri));
        tr.append(makeEl("td", kind), tdUri, makeEl("td", desc));
        tbody.appendChild(tr);
      });
    } else if (activeMcpTab === "prompts") {
      setCols(["Prompt", "Kịch bản tự động"]);
      PROMPTS.filter((r) => !q || r.join(" ").toLowerCase().includes(q)).forEach(([name, desc]) => {
        const tr = document.createElement("tr");
        const tdName = document.createElement("td");
        tdName.appendChild(makeEl("code", name));
        tr.append(tdName, makeEl("td", desc));
        tbody.appendChild(tr);
      });
    } else if (activeMcpTab === "openapi") {
      setCols(["#", "Operation (GET/POST /api/v1/...)", "Ghi chú"]);
      OPENAPI_OPS.map((op, i) => [String(i + 1).padStart(2, "0"), op, op.startsWith("ai_tools/") ? "Mở rộng động mọi capability" : "Khớp trần 30 ops ChatGPT Actions"])
        .filter((r) => !q || r.join(" ").toLowerCase().includes(q))
        .forEach(([num, op, note]) => {
          const tr = document.createElement("tr");
          const tdOp = document.createElement("td");
          tdOp.appendChild(makeEl("code", op));
          tr.append(makeEl("td", num), tdOp, makeEl("td", note));
          tbody.appendChild(tr);
        });
    }

    if (tbody.children.length === 0) {
      const tr = document.createElement("tr");
      const td = makeEl("td", "Không có mục phù hợp với bộ lọc.");
      td.colSpan = hr.children.length;
      tr.appendChild(td);
      tbody.appendChild(tr);
    }

    tbl.append(thead, tbody);
    mcpTableWrap.appendChild(tbl);
  };

  mcpTabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeMcpTab = btn.getAttribute("data-mcp-tab");
      mcpTabs.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-selected", String(active));
      });
      renderMcpTable();
    });
  });
  if (mcpFilter) mcpFilter.addEventListener("input", renderMcpTable);
  renderMcpTable();
})();
