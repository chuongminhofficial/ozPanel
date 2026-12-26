# =============================================================================
# OZPanel Developer SDK 6.0.0 — Synchronized Catalog (v10.0.0 · MCP 2025-06-18)
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Authoritative registries synced with OZPanel v10.0.0 core, API Gateway [31], and MCP 2025-06-18."""

from . import (
    EDITIONS,
    MCP_DEFAULT_PROTOCOL,
    MCP_PROTOCOL_VERSIONS,
    OZONFS_VERSION,
    PANEL,
    RELEASE_PRODUCT,
    SHIELD_ENGINE,
    SHIELD_STACK,
    VERSION,
)

VALID_CATEGORIES = frozenset((
    "web",
    "database",
    "mail",
    "security",
    "backup",
    "monitoring",
    "automation",
    "ai",
    "mcp",
    "paas",
    "network",
    "system",
    "general",
))

PLATFORM_ROWS = (
    ("ubuntu", "18.04", "apt", True),
    ("ubuntu", "20.04", "apt", False),
    ("ubuntu", "22.04", "apt", False),
    ("ubuntu", "24.04", "apt", False),
    ("ubuntu", "24.10", "apt", False),
    ("ubuntu", "25.04", "apt", False),
    ("ubuntu", "25.10", "apt", False),
    ("ubuntu", "26.04", "apt", False),
    ("debian", "10", "apt", True),
    ("debian", "11", "apt", True),
    ("debian", "12", "apt", False),
    ("debian", "13", "apt", False),
    ("debian", "14", "apt", False),
    ("centos", "7", "dnf", True),
    ("centos", "8", "dnf", True),
    ("centos", "9", "dnf", False),
    ("centos", "10", "dnf", False),
    ("centos-stream", "8", "dnf", True),
    ("centos-stream", "9", "dnf", False),
    ("centos-stream", "10", "dnf", False),
    ("almalinux", "8", "dnf", False),
    ("almalinux", "9", "dnf", False),
    ("almalinux", "10", "dnf", False),
    ("rocky", "8", "dnf", False),
    ("rocky", "9", "dnf", False),
    ("rocky", "10", "dnf", False),
    ("rhel", "7", "dnf", True),
    ("rhel", "8", "dnf", False),
    ("rhel", "9", "dnf", False),
    ("rhel", "10", "dnf", False),
    ("ol", "7", "dnf", True),
    ("ol", "8", "dnf", False),
    ("ol", "9", "dnf", False),
    ("ol", "10", "dnf", False),
    ("cloudlinux", "7", "dnf", True),
    ("cloudlinux", "8", "dnf", False),
    ("cloudlinux", "9", "dnf", False),
)

PLATFORM_MATRIX = {
    f"{distro}:{ver}": {"id": distro, "version": ver, "family": fam, "legacy": legacy}
    for distro, ver, fam, legacy in PLATFORM_ROWS
}

VALID_PLATFORM_DISTROS = frozenset(row[0] for row in PLATFORM_ROWS)

# Synced with oz-backend/panel.sh mcpSemanticTools() (23 remote MCP tools)
REMOTE_MCP_TOOLS = (
    {"name": "oz_domain_manage", "title": "Domain & Virtual Host Manager", "category": "web", "read_only": False, "destructive": True, "permissions": ["domains.read", "domains.write", "domains.delete", "domain.read", "domain.write", "domain.delete"], "actions": ["list", "get", "create", "delete", "suspend", "resume", "vhost_get", "vhost_save", "cf_push", "permissions_fix"]},
    {"name": "oz_dns_manage", "title": "DNS Manager (BIND9 / Cloudflare)", "category": "web", "read_only": False, "destructive": True, "permissions": ["dns.read", "dns.write", "domains.read", "domains.write", "domain.read", "domain.write"], "actions": ["status", "zones", "records", "add", "update", "delete", "cf_ssl_mode", "cf_purge"]},
    {"name": "oz_ssl_manage", "title": "SSL / TLS Certificate Manager", "category": "security", "read_only": False, "destructive": True, "permissions": ["ssl.read", "ssl.write", "ssl.delete"], "actions": ["status", "certificates", "preflight", "issue", "zerossl", "renew", "remove", "force_https", "autorenew", "inspect_cert"]},
    {"name": "oz_file_manage", "title": "File & Source Code Manager", "category": "web", "read_only": False, "destructive": True, "permissions": ["files.read", "files.write", "files.delete", "file.read", "file.write", "file.delete", "fileops.read", "fileops.write"], "actions": ["list", "read", "write", "edit", "mkdir", "delete", "move", "copy", "chmod", "chown", "zip", "extract", "search"]},
    {"name": "oz_waf_manage", "title": "WAF & L7 Shield Manager", "category": "security", "read_only": False, "destructive": True, "permissions": ["waf.read", "waf.write"], "actions": ["status", "domains", "enable", "disable", "mode", "l7_shield", "whitelist_list", "whitelist_add", "whitelist_remove", "logs", "threats"]},
    {"name": "oz_logs_inspect", "title": "Logs & Journal Inspector", "category": "monitoring", "read_only": True, "destructive": False, "permissions": ["logs.read", "monitor.read"], "actions": ["status", "sources", "tail", "search", "service_journal"]},
    {"name": "oz_service_control", "title": "Systemd Service & Webserver Control", "category": "system", "read_only": False, "destructive": True, "permissions": ["monitor.read", "monitor.write", "webserver.read", "webserver.write"], "actions": ["services", "service_action", "service_enable", "service_disable", "webserver_status", "webserver_config_test", "webserver_reload", "webserver_restart"]},
    {"name": "oz_cron_manage", "title": "Cron Job Scheduler", "category": "automation", "read_only": False, "destructive": True, "permissions": ["cron.read", "cron.write", "cron.delete", "cron.execute"], "actions": ["list", "create", "update", "delete", "run"]},
    {"name": "oz_database_manage", "title": "Database Manager (PostgreSQL / MySQL)", "category": "database", "read_only": False, "destructive": True, "permissions": ["database.read", "database.write", "database.delete"], "actions": ["status", "list", "create", "delete", "backup", "restore", "users", "password", "tables_list", "table_preview", "schema", "query_readonly", "query_execute", "migrate", "connection_info", "sso_fast", "optimize"]},
    {"name": "oz_oneclick_deploy", "title": "1-Click Full-Stack PaaS Deploy", "category": "paas", "read_only": False, "destructive": True, "permissions": ["hosting.write", "docker.write", "domains.write"], "actions": ["auto", "app", "docker_run", "docker_compose", "docker_git", "docker_store", "static"]},
    {"name": "oz_app_deploy", "title": "App PaaS Deploy & Proxy", "category": "paas", "read_only": False, "destructive": True, "permissions": ["hosting.read", "hosting.write", "hosting.scale", "webserver.read", "webserver.write", "fileops.write"], "actions": ["list", "get", "runtimes", "websites", "detect", "ports", "health", "logs", "metrics", "diagnostics", "env_get", "env_set", "sync_env", "git_import", "git_redeploy", "create", "quick_deploy", "deploy", "start", "stop", "restart", "rollback", "scale", "map_domain", "unmap_domain", "update", "delete", "proxy_list", "proxy_apply", "proxy_remove", "proxy_https"]},
    {"name": "oz_redis_manage", "title": "Redis & Cache Manager", "category": "database", "read_only": False, "destructive": True, "permissions": ["cache.read", "cache.write"], "actions": ["status", "stats", "config", "redis_ping", "redis_keys", "redis_get", "redis_set", "redis_del", "configure", "autotune", "install", "restart", "flush", "remove"]},
    {"name": "oz_docker_manage", "title": "Docker & Compose PaaS (35 Actions)", "category": "paas", "read_only": False, "destructive": True, "permissions": ["docker.read", "docker.write", "docker.delete"], "actions": ["status", "engine", "containers", "start", "stop", "restart", "logs", "inspect", "exec", "run", "remove", "images", "image_pull", "image_remove", "volumes", "volume_create", "volume_remove", "volume_backup", "volume_restore", "prune", "store_catalog", "store_deploy", "stats", "stacks", "compose", "compose_validate", "git_deploy", "migrate_export", "migrate_import", "migrate_push", "backups", "networks", "network_op", "container_limits", "security_audit"]},
    {"name": "oz_security_posture", "title": "DevSecOps Security Posture Audit", "category": "security", "read_only": True, "destructive": False, "permissions": ["ai.read", "security.read", "audit.read"], "actions": []},
    {"name": "oz_config_surgeon", "title": "Config Surgeon (Atomic Patch + Rollback)", "category": "ai", "read_only": False, "destructive": True, "permissions": ["ai.read", "ai.write"], "actions": ["inspect", "repair"]},
    {"name": "oz_panel_workflow", "title": "46-Feature CLI & DAG Workflow Engine", "category": "automation", "read_only": False, "destructive": True, "permissions": ["panel.read", "panel.write", "ai.read", "ai.write"], "actions": ["groups", "group_detail", "group_status", "execute", "batch", "dag", "chatops", "shift_report"]},
    {"name": "oz_discover_capabilities", "title": "Discover All OZPanel Capabilities", "category": "mcp", "read_only": True, "destructive": False, "permissions": [], "actions": []},
    {"name": "oz_user_manage", "title": "IAM User & Scope Manager", "category": "security", "read_only": False, "destructive": True, "permissions": ["user.read", "user.create", "user.update", "user.delete", "users.read", "users.write", "api_token.manage"], "actions": ["list", "get", "presets", "create", "update", "set_scope", "assign_roles", "effective_policy", "effective_permissions", "enable", "disable", "delete", "issue_token"]},
    {"name": "oz_invoke_capability", "title": "Dynamic Capability Invoker", "category": "mcp", "read_only": False, "destructive": True, "permissions": [], "actions": []},
    {"name": "oz_multi_task", "title": "IAM-Safe Multi-Task Orchestrator", "category": "automation", "read_only": False, "destructive": True, "permissions": [], "actions": ["plan", "batch", "dag", "code_edit", "db_migrate"]},
    {"name": "oz_firewall_manage", "title": "Firewall & Cloudflare Anti-DDoS Manager", "category": "security", "read_only": False, "destructive": True, "permissions": ["firewall.read", "firewall.write", "ddos.read", "ddos.write"], "actions": ["status", "rules", "allow", "deny", "delete", "check", "ddos_status", "ddos_devmode", "ddos_purge", "ddos_proxy_toggle", "ddos_sync_real_ip", "ddos_scan"]},
    {"name": "oz_backup_manage", "title": "Backup, Restore & Cloud Sync Manager", "category": "backup", "read_only": False, "destructive": True, "permissions": ["backup.read", "backup.write"], "actions": ["status", "list", "create", "run", "verify", "restore", "delete", "schedule", "cloud_sync", "import"]},
    {"name": "oz_system_monitor", "title": "System Telemetry, Webserver & Mail Monitor", "category": "monitoring", "read_only": False, "destructive": True, "permissions": ["monitor.read", "monitor.write", "webserver.read", "mail.read"], "actions": ["system", "disk", "network", "processes", "drop_caches", "webserver_info", "webserver_sites", "webserver_ports", "mail_deliverability"]},
)

# Synced with oz-backend/runtime/client/main.go mcpToolDefinitions() (21 local stdio tools)
LOCAL_STDIO_MCP_TOOLS = (
    "panel_list_actions",
    "panel_check_status",
    "panel_execute",
    "panel_file_op",
    "panel_chatops",
    "panel_shift_report",
    "panel_api_discover",
    "panel_config_surgeon",
    "panel_security_posture",
    "oz_discover_capabilities",
    "oz_invoke_capability",
    "oz_oneclick_deploy",
    "oz_app_deploy",
    "oz_database_manage",
    "oz_redis_manage",
    "oz_docker_manage",
    "oz_user_manage",
    "oz_multi_task",
    "oz_firewall_manage",
    "oz_backup_manage",
    "oz_system_monitor",
)

MCP_RESOURCES = (
    {"uri": "ozpanel://whoami", "name": "Caller Identity, Effective IAM Sandbox & Permitted Tools", "mimeType": "application/json"},
    {"uri": "ozpanel://domains", "name": "Active Domains & Virtual Hosts", "mimeType": "application/json"},
    {"uri": "ozpanel://services", "name": "Core Services Health", "mimeType": "application/json"},
    {"uri": "ozpanel://catalog", "name": "Hot-Reloaded API Route Catalog", "mimeType": "application/json"},
    {"uri": "ozpanel://health", "name": "System Health, Public URL & IAM Sandbox", "mimeType": "application/json"},
    {"uri": "ozpanel://stack", "name": "PaaS Apps, DBs, Redis & Docker Stack", "mimeType": "application/json"},
    {"uri": "ozpanel://features", "name": "46 CLI Functional Groups (Scoped)", "mimeType": "application/json"},
    {"uri": "ozpanel://audit/ai", "name": "Redacted AI Audit Trail", "mimeType": "application/json"},
)

MCP_RESOURCE_TEMPLATES = (
    {"uriTemplate": "ozpanel://features/{group_id}", "name": "CLI Feature Group Detail (1..46)", "mimeType": "application/json"},
    {"uriTemplate": "ozpanel://apps/{app_id}", "name": "Deployed PaaS App Metadata & Health", "mimeType": "application/json"},
    {"uriTemplate": "ozpanel://database/{engine}/{name}/schema", "name": "Database Tables, Columns & Indexes", "mimeType": "application/json"},
    {"uriTemplate": "ozpanel://docker/{container}/logs", "name": "Container Recent Logs", "mimeType": "text/plain"},
    {"uriTemplate": "ozpanel://files/{path}", "name": "Scoped File Inspection", "mimeType": "text/plain"},
)

MCP_PROMPTS = (
    {"name": "multi_task_orchestrator", "description": "Inspect ozpanel://whoami, preview batch/DAG plan, then execute atomically."},
    {"name": "edit_code_migrate_db_and_restart", "description": "Multi-file code edit, DB backup + migration, and app/container restart."},
    {"name": "deploy_docker_stack_with_proxy_ssl", "description": "Deploy Docker/Compose stack, configure reverse proxy, and issue SSL."},
    {"name": "backup_and_maintenance", "description": "Atomic backup snapshot, health inspection, and safe maintenance window."},
    {"name": "server_health_security_audit", "description": "CPU/RAM/Disk telemetry, WAF/SSH/SSL posture, and remediation checklist."},
    {"name": "oneclick_fullstack_deploy", "description": "1-call preview (dry_run) and live deployment of domain + Git + DB + Redis + SSL."},
    {"name": "deploy_website_with_ssl", "description": "Add domain, sync DNS, and issue Let's Encrypt SSL."},
    {"name": "diagnose_site_error", "description": "Inspect webserver logs, PHP-FPM/app status, and DNS/SSL health."},
    {"name": "harden_server_security", "description": "Audit SSH, firewall, Fail2Ban, WAF, and immutable folder protections."},
    {"name": "deploy_fullstack_app", "description": "Vercel+Supabase flow: Git import, DB/Redis provision, .env wiring, quick_deploy & SSL."},
    {"name": "connect_db_and_redis", "description": "Provision PostgreSQL/MySQL + Redis KV and safely inject masked .env snippet."},
    {"name": "edit_and_redeploy_app", "description": "Patch source files or pull Git updates, rebuild, and verify health."},
    {"name": "create_scoped_user", "description": "Create least-privilege IAM sub-user with allowed features, domains, paths, apps & DBs."},
)

# Exact 30 operations synced with oz-backend/panel.sh aiCuratedOpenAPIOps
OPENAPI_AI_PROFILE_OPS = (
    "domains/list",
    "domains/create",
    "domains/delete",
    "dns/record_add",
    "ssl/status",
    "ssl/issue",
    "files/list",
    "files/read",
    "files/write",
    "hosting/list",
    "hosting/quick_deploy",
    "hosting/restart",
    "hosting/logs",
    "hosting/env_get",
    "hosting/env_set",
    "paas/deploy",
    "proxy/apply",
    "docker/containers",
    "docker/compose",
    "database/list",
    "database/create",
    "database/schema",
    "database/query_readonly",
    "database/query_execute",
    "cache/redis_ping",
    "waf/status",
    "monitor/service_action",
    "users/create",
    "ai_tools/catalog",
    "ai_tools/invoke",
)

IAM_USER_PRESETS = {
    "app_developer": "Deploy/restart/env/logs for scoped apps, domains, paths & databases (no destructive defaults).",
    "web_editor": "Manage scoped web directories, domains, and SSL certificates without server administration.",
    "devops": "Operational access across webserver, Docker, apps, logs, monitoring, cron, firewall & backups.",
    "db_operator": "Scoped PostgreSQL/MySQL schema inspection, backup/restore, and guarded query workflows.",
    "viewer": "Read-only telemetry, logs, domains, apps, databases, and Docker inspection.",
    "full_admin": "Unrestricted administrative access across all 46 features and resources.",
}

AI_TOKEN_PRESETS = {
    "ai_fullstack_paas": {
        "default": True,
        "scopes": ["domains.*", "dns.*", "cloudflare.*", "ssl.*", "files.*", "hosting.*", "hosting.scale", "database.*", "cache.*", "docker.*", "webserver.*", "logs.read", "monitor.*", "cron.*", "panel.read", "audit.read", "mcp.use"],
    },
    "ai_readonly": {
        "default": False,
        "scopes": ["domains.read", "dns.read", "ssl.read", "files.read", "hosting.read", "database.read", "cache.read", "docker.read", "webserver.read", "logs.read", "monitor.read", "panel.read", "audit.read", "mcp.use"],
    },
    "ai_web_dev": {
        "default": False,
        "scopes": ["domains.read", "ssl.read", "logs.read", "files.*", "hosting.*", "database.read", "database.write", "cache.read", "cache.write", "cron.*", "mcp.use"],
    },
    "ai_domain_ssl": {
        "default": False,
        "scopes": ["domains.*", "dns.*", "ssl.*", "waf.*", "logs.read", "mcp.use"],
    },
    "ai_devops": {
        "default": False,
        "scopes": ["domains.*", "dns.*", "cloudflare.*", "ssl.*", "files.*", "hosting.*", "hosting.scale", "database.*", "cache.*", "docker.*", "webserver.*", "firewall.*", "waf.*", "backup.*", "logs.read", "monitor.*", "cron.*", "panel.*", "ai.read", "audit.read", "mcp.use"],
    },
    "ai_full_admin": {
        "default": False,
        "scopes": ["*"],
    },
}

FEATURE_GROUPS = (
    (1, "website", "webserver_manager", "Máy chủ web", False),
    (2, "website", "domain_manager", "Tên miền", False),
    (3, "website", "ssl_manager", "Chứng chỉ SSL", False),
    (4, "website", "database_manager", "Cơ sở dữ liệu", False),
    (5, "website", "file_manager", "Trình quản lý tệp", False),
    (6, "website", "ftp_manager", "Tài khoản FTP", False),
    (7, "website", "php_manager", "Môi trường PHP", False),
    (8, "system", "ssh_manager", "Truy cập SSH", False),
    (9, "website", "mail_manager", "Máy chủ thư", False),
    (10, "system", "docker_manager", "Vùng chứa Docker", False),
    (11, "system", "logs_manager", "Nhật ký hệ thống", False),
    (12, "system", "cronjob_manager", "Lịch tác vụ", False),
    (13, "system", "firewall_manager", "Tường lửa", False),
    (14, "website", "nodejs_manager", "Ứng dụng Node.js", False),
    (15, "system", "addon_manager", "Kho tiện ích", False),
    (16, "system", "swap_manager", "Bộ nhớ hoán đổi", False),
    (17, "system", "clamav_manager", "Quét mã độc", False),
    (18, "system", "system_overview", "Giám sát máy chủ", False),
    (19, "website", "cache_manager", "Bộ nhớ đệm", False),
    (20, "system", "analytics_manager", "Phân tích truy cập", False),
    (21, "system", "system_file_manager", "Tệp hệ thống", False),
    (22, "website", "proxy_manager", "Định tuyến ứng dụng", False),
    (23, "website", "go_project_manager", "Ứng dụng Go", False),
    (24, "website", "python_project_manager", "Ứng dụng Python", False),
    (25, "website", "website_config_manager", "Cấu hình website", False),
    (26, "system", "migration_manager", "Chuyển dữ liệu", False),
    (27, "settings", "oz_gui_manager", "Giao diện quản trị", False),
    (28, "website", "redirect_manager", "Chuyển hướng URL", False),
    (29, "system", "dns_manager", "Máy chủ DNS", False),
    (30, "system", "notification_manager", "Cấu hình thông báo", False),
    (31, "enterprise", "api_manager", "Quản lý API", True),
    (32, "enterprise", "ai_manager", "Trợ lý AI", True),
    (33, "enterprise", "load_balancer_manager", "Cân bằng tải", True),
    (34, "enterprise", "user_manager", "Danh tính và quyền", True),
    (35, "enterprise", "secure_folder_manager", "Thư mục bảo mật", True),
    (36, "enterprise", "waf_manager", "Tường lửa website", True),
    (37, "enterprise", "backup_manager", "Sao lưu và phục hồi", True),
    (38, "enterprise", "cloudflare_antiddos", "Bảo vệ Cloudflare", True),
    (39, "enterprise", "fleet_manager", "Quản lý nhiều máy chủ", True),
    (40, "enterprise", "automation_manager", "Tự động hóa n8n", True),
    (41, "settings", "help_manager", "Trung tâm hướng dẫn", False),
    (42, "settings", "language_manager", "Ngôn ngữ", False),
    (43, "settings", "uninstall_ozon", "Gỡ cài đặt", False),
    (44, "settings", "check_update", "Cập nhật hệ thống", False),
    (45, "settings", "license_manager", "Giấy phép sử dụng", False),
    (46, "settings", "about_ozon", "Thông tin hệ thống", False),
)

RESERVED_MCP_NAMES = frozenset(
    {t["name"] for t in REMOTE_MCP_TOOLS} | set(LOCAL_STDIO_MCP_TOOLS)
)

API_CATALOG = {
    "version": PANEL,
    "ozonfs_version": OZONFS_VERSION,
    "sdk_version": VERSION,
    "shield_engine": SHIELD_ENGINE,
    "shield_stack": list(SHIELD_STACK),
    "core_client_protocol": 3,
    "release_product": RELEASE_PRODUCT,
    "editions": list(EDITIONS),
    "mcp_protocol_versions": list(MCP_PROTOCOL_VERSIONS),
    "mcp_default_protocol": MCP_DEFAULT_PROTOCOL,
    "feature_count": 46,
    "total_resources": 125,
    "total_operations": 967,
    "openapi_ai_profile_ops": list(OPENAPI_AI_PROFILE_OPS),
    "key_resources": {
        "paas": ["deploy", "code_edit", "db_migrate"],
        "ai_tools": ["catalog", "invoke"],
        "ai_audit": ["list", "stats"],
        "hosting": ["list", "get", "runtimes", "detect", "quick_deploy", "deploy", "start", "stop", "restart", "rollback", "scale", "health", "logs", "metrics", "env_get", "env_set", "git_import", "git_redeploy"],
        "domains": ["list", "get", "create", "delete", "suspend", "resume", "vhost_get", "vhost_save", "cf_push", "permissions_fix", "workspaces_list", "workspace_create", "workspace_adopt", "workspace_remove", "site_mod_get", "site_mod_save"],
        "dns": ["status", "zones", "records", "record_add", "record_update", "record_delete", "validate", "export", "import"],
        "ssl": ["status", "certificates", "preflight", "issue", "zerossl", "renew", "remove", "force_https", "autorenew", "inspect_cert"],
        "files": ["list", "read", "write", "edit", "mkdir", "delete", "move", "copy", "chmod", "chown", "zip", "extract", "search"],
        "database": ["status", "list", "create", "delete", "backup", "restore", "users", "password", "tables_list", "table_preview", "schema", "query_readonly", "query_execute", "migrate", "connection_info", "sso_fast", "optimize"],
        "cache": ["status", "stats", "config", "redis_ping", "redis_keys", "redis_get", "redis_set", "redis_del", "configure", "autotune", "install", "restart", "flush", "remove"],
        "docker": ["status", "engine", "containers", "start", "stop", "restart", "logs", "inspect", "exec", "run", "remove", "images", "image_pull", "image_remove", "volumes", "volume_create", "volume_remove", "volume_backup", "volume_restore", "prune", "store_catalog", "store_deploy", "stats", "stacks", "compose", "compose_validate", "git_deploy", "migrate_export", "migrate_import", "migrate_push", "backups", "networks", "network_op", "container_limits", "security_audit"],
        "mail": ["status", "domains", "mailboxes", "dkim_dns", "audit", "bimi_get", "bimi_set", "bimi_disable", "cf_dns_push", "deliverability"],
        "waf": ["status", "domains", "enable", "disable", "mode", "l7_shield", "whitelist_list", "whitelist_add", "whitelist_remove", "logs", "threats"],
        "firewall": ["status", "rules", "allow", "deny", "delete", "check"],
        "ddos": ["status", "scan", "purge", "devmode", "sync", "under_attack_on", "under_attack_off", "proxy_toggle", "purge_urls", "sync_real_ip"],
        "backup": ["status", "list", "create", "run", "verify", "restore", "delete", "schedule", "cloud_sync", "import"],
        "users": ["list", "get", "presets", "create", "update", "set_scope", "assign_roles", "effective_policy", "effective_permissions", "enable", "disable", "delete", "issue_token"],
        "ai": ["status", "config", "scan", "watchdog", "logs", "chatops", "skills", "confirm", "sso_generate", "shift_report", "shift_report_send", "multitask", "auto_policy", "config_inspect", "config_repair", "cache_stats", "security_posture"],
        "panel": ["groups", "group_detail", "group_status", "execute", "batch", "dag", "features", "feature"],
    },
}


def get_mcp_catalog(transport="all"):
    t = str(transport or "all").lower()
    out = {
        "sdk_version": VERSION,
        "panel_version": PANEL,
        "protocol_versions": list(MCP_PROTOCOL_VERSIONS),
        "default_protocol": MCP_DEFAULT_PROTOCOL,
        "discovery": {
            "server_card": "/.well-known/mcp.json",
            "oauth_metadata": "/.well-known/oauth-protected-resource",
            "info": "/api/mcp/info",
            "connect_script": "/api/mcp/connect.sh",
            "openapi_ai": "/api/openapi.ai.json",
            "openapi_full": "/api/openapi.json",
        },
        "transports": {
            "streamable_http": {"endpoint": "/mcp", "aliases": ["/api/mcp"], "tool_count": len(REMOTE_MCP_TOOLS)},
            "legacy_sse": {"endpoint": "/mcp/sse", "messages": "/mcp/messages", "tool_count": len(REMOTE_MCP_TOOLS)},
            "stdio": {"command": "aiagent --mcp", "aliases": ["oz --mcp"], "tool_count": len(LOCAL_STDIO_MCP_TOOLS)},
        },
        "resources": list(MCP_RESOURCES),
        "resource_templates": list(MCP_RESOURCE_TEMPLATES),
        "prompts": list(MCP_PROMPTS),
        "openapi_ai_ops": list(OPENAPI_AI_PROFILE_OPS),
        "ai_token_presets": AI_TOKEN_PRESETS,
        "iam_user_presets": IAM_USER_PRESETS,
    }
    if t in ("all", "remote", "http", "sse"):
        out["remote_tools"] = list(REMOTE_MCP_TOOLS)
    if t in ("all", "local", "stdio"):
        out["local_stdio_tools"] = list(LOCAL_STDIO_MCP_TOOLS)
    return out
