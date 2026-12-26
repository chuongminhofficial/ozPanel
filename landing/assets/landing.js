/* ============================================================================
 * OZPanel v10.0.0 — Landing Page Interactivity (Zero Dependencies, Safe DOM)
 * Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
 * Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
 * ============================================================================ */
(() => {
  "use strict";

  const THEME_KEY = "oz_theme";

  const MODULES = [
    [1, "website", "Máy chủ web", false],
    [2, "website", "Tên miền & Workspace", false],
    [3, "website", "Chứng chỉ SSL", false],
    [4, "website", "Cơ sở dữ liệu", false],
    [5, "website", "OzonFS File Manager", false],
    [6, "website", "Tài khoản FTP", false],
    [7, "website", "Môi trường PHP", false],
    [8, "system", "Truy cập SSH", false],
    [9, "website", "Máy chủ thư", false],
    [10, "system", "Vùng chứa Docker", false],
    [11, "system", "Nhật ký hệ thống", false],
    [12, "system", "Lịch tác vụ Cron", false],
    [13, "system", "Tường lửa UFW", false],
    [14, "website", "Ứng dụng Node.js", false],
    [15, "system", "Kho tiện ích Addon", false],
    [16, "system", "Bộ nhớ hoán đổi Swap", false],
    [17, "system", "Quét mã độc ClamAV", false],
    [18, "system", "Giám sát máy chủ", false],
    [19, "website", "Redis & Cache", false],
    [20, "system", "Phân tích truy cập", false],
    [21, "system", "Tệp hệ thống", false],
    [22, "website", "Reverse Proxy", false],
    [23, "website", "Ứng dụng Go", false],
    [24, "website", "Ứng dụng Python", false],
    [25, "website", "Cấu hình website", false],
    [26, "system", "Chuyển dữ liệu", false],
    [27, "settings", "Giao diện Web GUI", false],
    [28, "website", "Chuyển hướng URL", false],
    [29, "system", "Máy chủ DNS", false],
    [30, "system", "Thông báo đa kênh", false],
    [31, "enterprise", "API Gateway & MCP", true],
    [32, "enterprise", "Trợ lý AI DevOps", true],
    [33, "enterprise", "Cân bằng tải", true],
    [34, "enterprise", "Danh tính & Quyền IAM", true],
    [35, "enterprise", "Thư mục bảo mật +i", true],
    [36, "enterprise", "Tường lửa WAF", true],
    [37, "enterprise", "Sao lưu & Phục hồi", true],
    [38, "enterprise", "Cloudflare Anti-DDoS", true],
    [39, "enterprise", "Multi-Server Fleet", true],
    [40, "enterprise", "Tự động hóa n8n", true],
    [41, "settings", "Trung tâm hướng dẫn", false],
    [42, "settings", "Ngôn ngữ hệ thống", false],
    [43, "settings", "Gỡ cài đặt an toàn", false],
    [44, "settings", "Cập nhật hệ thống", false],
    [45, "settings", "Giấy phép sử dụng", false],
    [46, "settings", "Thông tin hệ thống", false],
  ];

  const MCP_SNIPPETS = {
    "connect-sh": `curl -fsSL "https://1.2.3.4.nip.io/api/mcp/connect.sh" | \\
  bash -s -- \\
  --url "https://1.2.3.4.nip.io" \\
  --token "YOUR_OZPANEL_BEARER_TOKEN" \\
  --all --verify`,
    "antigravity": `{
  "mcpServers": {
    "ozpanel": {
      "serverUrl": "https://1.2.3.4.nip.io/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_OZPANEL_BEARER_TOKEN",
        "X-AI-Client": "antigravity"
      }
    }
  }
}`,
    "claude-code": `claude mcp add --transport http ozpanel \\
  "https://1.2.3.4.nip.io/mcp" \\
  --header "Authorization: Bearer YOUR_OZPANEL_BEARER_TOKEN"`,
    "vscode": `{
  "inputs": [
    { "type": "promptString", "id": "ozpanel_token", "password": true }
  ],
  "servers": {
    "ozpanel": {
      "type": "http",
      "url": "https://1.2.3.4.nip.io/mcp",
      "headers": {
        "Authorization": "Bearer \${input:ozpanel_token}"
      }
    }
  }
}`,
    "chatgpt": `# ChatGPT Custom GPT Actions (OpenAPI 3.1 — 30 ops)
Import from URL:
  https://1.2.3.4.nip.io/api/openapi.ai.json

Authentication:
  API Key → Auth Type: Bearer
  Value: YOUR_OZPANEL_BEARER_TOKEN`,
  };

  // Theme preference (UI theme only — never stores secrets or tokens)
  const applyTheme = (mode) => {
    const isDark = mode === "dark";
    document.documentElement.classList.toggle("dark", isDark);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", isDark ? "#0D1117" : "#F7F6F2");
  };

  try {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "dark" || saved === "light") {
      applyTheme(saved);
    }
  } catch (_) {
    // Ignore storage errors in restricted contexts
  }

  const themeToggle = document.getElementById("themeToggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const next = document.documentElement.classList.contains("dark") ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(THEME_KEY, next);
      } catch (_) {}
    });
  }

  // Mobile nav drawer
  const mobileMenuBtn = document.getElementById("mobileMenuBtn");
  const mobileNav = document.getElementById("mobileNav");
  if (mobileMenuBtn && mobileNav) {
    mobileMenuBtn.addEventListener("click", () => {
      const expanded = mobileMenuBtn.getAttribute("aria-expanded") === "true";
      mobileMenuBtn.setAttribute("aria-expanded", String(!expanded));
      mobileNav.hidden = expanded;
    });
    mobileNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        mobileMenuBtn.setAttribute("aria-expanded", "false");
        mobileNav.hidden = true;
      });
    });
  }

  // Copy helper
  const copyText = async (text, btn) => {
    const original = btn.textContent;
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
      btn.textContent = original;
      btn.classList.remove("is-copied");
    }, 1800);
  };

  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.getAttribute("data-copy-target"));
      if (target) copyText(target.textContent.trim(), btn);
    });
  });

  // Hero Interactive Showcase
  let activeShowcase = "paas";
  const codeMcp = document.getElementById("codeMcp");
  if (codeMcp) codeMcp.textContent = MCP_SNIPPETS["connect-sh"];

  const showcaseTabs = document.querySelectorAll("[data-showcase]");
  const panes = {
    paas: document.getElementById("panelPaas"),
    mcp: document.getElementById("panelMcp"),
    cli: document.getElementById("panelCli"),
  };

  showcaseTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      activeShowcase = tab.getAttribute("data-showcase");
      showcaseTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });
      Object.entries(panes).forEach(([key, pane]) => {
        if (!pane) return;
        const active = key === activeShowcase;
        pane.hidden = !active;
        pane.classList.toggle("is-active", active);
      });
    });
  });

  const subtabs = document.querySelectorAll("[data-client]");
  subtabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      const client = btn.getAttribute("data-client");
      subtabs.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-selected", String(active));
      });
      if (codeMcp && MCP_SNIPPETS[client]) {
        codeMcp.textContent = MCP_SNIPPETS[client];
      }
    });
  });

  const showcaseCopyBtn = document.getElementById("showcaseCopyBtn");
  if (showcaseCopyBtn) {
    showcaseCopyBtn.addEventListener("click", () => {
      const activePane = panes[activeShowcase];
      const codeEl = activePane ? activePane.querySelector("code") : null;
      if (codeEl) copyText(codeEl.textContent.trim(), showcaseCopyBtn);
    });
  }

  // 46 Modules Directory Filter + Search (Safe DOM creation)
  const modulesGrid = document.getElementById("modulesGrid");
  const moduleSearch = document.getElementById("moduleSearch");
  const filterBtns = document.querySelectorAll("[data-group]");
  let activeGroup = "all";

  const renderModules = () => {
    if (!modulesGrid) return;
    const query = (moduleSearch ? moduleSearch.value : "").trim().toLowerCase();
    const list = MODULES.filter(([id, group, title]) => {
      if (activeGroup !== "all" && group !== activeGroup) return false;
      if (!query) return true;
      return String(id).padStart(2, "0").includes(query) || title.toLowerCase().includes(query) || group.includes(query);
    });

    modulesGrid.textContent = "";
    if (list.length === 0) {
      const empty = document.createElement("div");
      empty.className = "mod-empty";
      empty.textContent = "Không tìm thấy mô-đun phù hợp với từ khóa.";
      modulesGrid.appendChild(empty);
      return;
    }

    const frag = document.createDocumentFragment();
    list.forEach(([id, , title, isAdvanced]) => {
      const card = document.createElement("div");
      card.className = "mod-item";

      const num = document.createElement("span");
      num.className = "mod-id";
      num.textContent = String(id).padStart(2, "0");

      const name = document.createElement("span");
      name.className = "mod-title";
      name.textContent = title;

      card.appendChild(num);
      card.appendChild(name);

      if (isAdvanced) {
        const badge = document.createElement("span");
        badge.className = "mod-badge";
        badge.textContent = "Sponsored / ELITE";
        card.appendChild(badge);
      }

      frag.appendChild(card);
    });
    modulesGrid.appendChild(frag);
  };

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeGroup = btn.getAttribute("data-group");
      filterBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      renderModules();
    });
  });

  if (moduleSearch) {
    moduleSearch.addEventListener("input", renderModules);
  }

  renderModules();
})();
