#!/usr/bin/env bash
# ==============================================================================
# OZPanel v11.0.0 — AI-Native MCP Auto-Registration Script (Open-Source MIT)
# Supports BOTH:
#   1) Local stdio mode (default, zero flags): `aiagent --mcp` (17 tools + dynamic catalog)
#   2) Remote Streamable HTTP / SSE / OAuth 2.1 mode: `--remote https://1.2.3.4:2083/mcp --token ozt_...`
#      Installs `ozpanel-mcp-bridge` and configures Antigravity, Claude Code, VS Code,
#      Cursor, Windsurf, OpenAI Codex, and Google Gemini CLI.
# ==============================================================================
set -euo pipefail

OZ_BIN="${OZ_TARGET_BIN:-/usr/bin/oz}"
AIAGENT_BIN="/usr/local/bin/aiagent"
AIAGENT_USR_BIN="/usr/bin/aiagent"
REMOTE_URL=""
REMOTE_TOKEN="${OZPANEL_API_TOKEN:-}"
CLIENT_FILTER="all"
TOOL_MODE="curated"
DO_VERIFY=0
INSECURE_TLS=0
WORKSPACE_DIRS=(
    "/var/www/ozhub/html"
    "/var/www/ozpanel/html"
    "/etc/ozon/ai_assistant"
    "/root"
)

while [[ $# -gt 0 ]]; do
    case "$1" in
        --remote) REMOTE_URL="${2:-}"; shift 2 ;;
        --token) REMOTE_TOKEN="${2:-}"; shift 2 ;;
        --client) CLIENT_FILTER="${2:-all}"; shift 2 ;;
        --all) CLIENT_FILTER="all"; shift ;;
        --tool-mode) TOOL_MODE="${2:-curated}"; shift 2 ;;
        --verify) DO_VERIFY=1; shift ;;
        --insecure) INSECURE_TLS=1; shift ;;
        -h|--help)
            cat <<'EOF_HELP'
Usage: register_mcp_v1000.sh [options]
  (no flags)                  Register local stdio MCP server (aiagent --mcp, 21 tools)
  --remote <url>              Register remote Streamable HTTP MCP URL (e.g. https://1.2.3.4:2083/mcp or https://1.2.3.4.nip.io:2083/mcp)
  --token <bearer_token>      Bearer token (or set OZPANEL_API_TOKEN env var)
  --client <name>             all | claude | antigravity | vscode | cursor | windsurf | codex | gemini
  --all                       Alias for --client all
  --tool-mode <mode>          curated (default, 23 remote tools) | expanded (auto-expose all catalog ops)
  --verify                    Perform live MCP 2025-06-18 initialize + tools/list probe after registration
  --insecure                  Skip TLS certificate verification during --verify (self-signed HTTPS only)
EOF_HELP
            exit 0
            ;;
        *) echo "[WARN] Ignoring unknown option: $1" >&2; shift ;;
    esac
done

SRC_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# Remote registration mode (works even on a developer workstation without /usr/bin/oz)
if [[ -n "$REMOTE_URL" ]]; then
    if [[ -z "$REMOTE_TOKEN" ]]; then
        echo "[ERROR] --token <bearer_token> or OZPANEL_API_TOKEN is required in --remote mode." >&2
        exit 2
    fi
    if [[ "$TOOL_MODE" != "curated" && "$TOOL_MODE" != "expanded" ]]; then
        TOOL_MODE="curated"
    fi
    TARGET_BRIDGE="/usr/local/bin/ozpanel-mcp-bridge"
    if [[ ! -w "/usr/local/bin" ]]; then
        mkdir -p "$HOME/.local/bin"
        TARGET_BRIDGE="$HOME/.local/bin/ozpanel-mcp-bridge"
    fi
    if [[ -f "$SRC_DIR/ozpanel_mcp_bridge.py" ]]; then
        cp -f "$SRC_DIR/ozpanel_mcp_bridge.py" "$TARGET_BRIDGE"
        chmod 755 "$TARGET_BRIDGE"
    fi
    MCP_TARGET_URL="$(python3 - "$REMOTE_URL" <<'PY_NORM_URL'
import sys, urllib.parse
u = sys.argv[1].strip()
p = urllib.parse.urlsplit(u)
if p.scheme in ("http", "https") and p.netloc and p.path in ("", "/"):
    u = urllib.parse.urlunsplit((p.scheme, p.netloc, "/mcp", p.query, p.fragment))
print(u)
PY_NORM_URL
)"
    if [[ "$TOOL_MODE" == "expanded" && "$MCP_TARGET_URL" != *"mode="* ]]; then
        if [[ "$MCP_TARGET_URL" == *"?"* ]]; then
            MCP_TARGET_URL="${MCP_TARGET_URL}&mode=expanded"
        else
            MCP_TARGET_URL="${MCP_TARGET_URL}?mode=expanded"
        fi
    fi
    echo "[OZPanel v10.0.0] Registering remote AI-Native MCP endpoint ($MCP_TARGET_URL) for client=$CLIENT_FILTER..."
    python3 - "$MCP_TARGET_URL" "$REMOTE_TOKEN" "$CLIENT_FILTER" "$TOOL_MODE" "$TARGET_BRIDGE" <<'PY_REMOTE_REG'
import json, os, sys
from pathlib import Path

url, token, client_f, tool_mode, bridge = sys.argv[1:6]
home = Path(os.path.expanduser("~"))
want = lambda name: client_f in ("all", name)

def merge_json(path: Path, updater):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if path.is_file():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(loaded, dict):
                data = loaded
        except Exception:
            data = {}
    updater(data)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass

if want("claude"):
    p = home / ".claude.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "type": "http", "url": url,
        "headers": {"Authorization": f"Bearer {token}", "X-AI-Client": "claude-code", "X-MCP-Tool-Mode": tool_mode},
    }))
    print(f"  [OK] Claude Code -> {p}")

if want("antigravity"):
    p = home / ".gemini" / "antigravity" / "mcp_config.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "serverUrl": url,
        "headers": {"Authorization": f"Bearer {token}", "X-AI-Client": "antigravity", "X-MCP-Tool-Mode": tool_mode},
    }))
    print(f"  [OK] Antigravity -> {p}")

if want("vscode"):
    p = Path.cwd() / ".vscode" / "mcp.json"
    merge_json(p, lambda d: (
        d.setdefault("inputs", [{"type": "promptString", "id": "ozpanel_token", "description": "OZPanel Bearer Token", "password": True}]),
        d.setdefault("servers", {}).__setitem__("ozpanel", {
            "type": "http", "url": url,
            "headers": {"Authorization": "Bearer ${input:ozpanel_token}", "X-AI-Client": "vscode", "X-MCP-Tool-Mode": tool_mode},
        }),
    ))
    print(f"  [OK] VS Code -> {p} (uses secret prompt input; token not hardcoded)")

if want("cursor"):
    p = home / ".cursor" / "mcp.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "url": url,
        "headers": {"Authorization": f"Bearer {token}", "X-AI-Client": "cursor", "X-MCP-Tool-Mode": tool_mode},
    }))
    print(f"  [OK] Cursor -> {p}")

if want("windsurf"):
    p = home / ".codeium" / "windsurf" / "mcp_config.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "serverUrl": url,
        "headers": {"Authorization": f"Bearer {token}", "X-AI-Client": "windsurf", "X-MCP-Tool-Mode": tool_mode},
    }))
    print(f"  [OK] Windsurf -> {p}")

if want("codex"):
    p = home / ".codex" / "mcp.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "command": "python3", "args": [bridge, "--url", url, "--tool-mode", tool_mode],
        "env": {"OZPANEL_API_TOKEN": token, "OZPANEL_AI_CLIENT": "codex"},
    }))
    print(f"  [OK] Codex CLI (via bridge) -> {p}")

if want("gemini"):
    p = home / ".gemini" / "settings.json"
    merge_json(p, lambda d: d.setdefault("mcpServers", {}).__setitem__("ozpanel", {
        "httpUrl": url,
        "headers": {"Authorization": f"Bearer {token}", "X-AI-Client": "gemini-cli", "X-MCP-Tool-Mode": tool_mode},
    }))
    print(f"  [OK] Gemini CLI -> {p}")
PY_REMOTE_REG
    if [[ "$DO_VERIFY" -eq 1 ]]; then
        echo "[OZPanel v10.0.0] Verifying live MCP 2025-06-18 connection..."
        VERIFY_ARGS=(--url "$MCP_TARGET_URL" --tool-mode "$TOOL_MODE" --verify)
        if [[ "$INSECURE_TLS" -eq 1 ]]; then
            VERIFY_ARGS+=(--insecure)
        fi
        OZPANEL_API_TOKEN="$REMOTE_TOKEN" python3 "$TARGET_BRIDGE" "${VERIFY_ARGS[@]}"
    fi
    echo "[OZPanel v10.0.0] Remote AI-Native MCP registration complete."
    exit 0
fi

echo "[OZPanel v10.0.0] Configuring aiagent CLI entrypoint and AI-Native MCP server (21 local stdio / 23 remote tools + dynamic catalog)..."

# 1. Ensure /usr/local/bin/aiagent and /usr/bin/aiagent point to the panel binary
mkdir -p /usr/local/bin /etc/ozon/ai_assistant
if [[ -x "$OZ_BIN" ]]; then
    ln -sf "$OZ_BIN" "$AIAGENT_BIN"
    ln -sf "$OZ_BIN" "$AIAGENT_USR_BIN"
elif [[ -f "/var/www/ozhub/html/panel.sh" ]]; then
    cat << 'EOF_WRAP' > "$AIAGENT_BIN"
#!/usr/bin/env bash
if [[ -x /usr/bin/oz ]]; then
    exec /usr/bin/oz "$@"
fi
exec /bin/bash /var/www/ozhub/html/panel.sh "$@"
EOF_WRAP
    chmod 755 "$AIAGENT_BIN"
    ln -sf "$AIAGENT_BIN" "$AIAGENT_USR_BIN"
fi

# 2. Sync CLAUDE.md and AGENTS.md across panel workspace directories
SRC_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
for ctx_file in CLAUDE.md AGENTS.md; do
    src_path=""
    if [[ -f "$SRC_DIR/$ctx_file" ]]; then
        src_path="$SRC_DIR/$ctx_file"
    elif [[ -f "/var/www/ozhub/html/$ctx_file" ]]; then
        src_path="/var/www/ozhub/html/$ctx_file"
    fi
    if [[ -n "$src_path" ]]; then
        for dst_dir in "${WORKSPACE_DIRS[@]}"; do
            if [[ -d "$dst_dir" ]]; then
                cp -f "$src_path" "$dst_dir/$ctx_file" 2>/dev/null || true
                chmod 644 "$dst_dir/$ctx_file" 2>/dev/null || true
            fi
        done
    fi
done

# 3. Auto-register MCP server with Claude Code CLI (`claude`)
if command -v claude >/dev/null 2>&1; then
    claude mcp remove ozpanel --scope user >/dev/null 2>&1 || true
    claude mcp add --scope user ozpanel "$AIAGENT_BIN" -- --mcp >/dev/null 2>&1 || \
        claude mcp add ozpanel "$AIAGENT_BIN" -- --mcp >/dev/null 2>&1 || true
    echo "  [OK] Registered 'ozpanel' 17-tool OAuth 2.1 + Multi-Task v2 MCP stdio server with Claude Code CLI."
fi

python3 - "$AIAGENT_BIN" <<'PY_CLAUDE_MCP'
import json, os, sys
from pathlib import Path

aiagent_bin = sys.argv[1]
home_dir = Path(os.path.expanduser("~"))
for cfg_path in (home_dir / ".claude.json", Path("/root/.claude.json"), Path("/root/.claude/settings.json")):
    try:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        data = {}
        if cfg_path.is_file():
            try:
                data = json.loads(cfg_path.read_text(encoding="utf-8", errors="ignore"))
                if not isinstance(data, dict):
                    data = {}
            except Exception:
                data = {}
        mcp_servers = data.setdefault("mcpServers", {})
        mcp_servers["ozpanel"] = {
            "type": "stdio",
            "command": aiagent_bin,
            "args": ["--mcp"],
            "env": {
                "OZ_NONINTERACTIVE": "1",
                "OZ_MCP_MODE": "1"
            }
        }
        cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.chmod(cfg_path, 0o600)
    except Exception:
        pass
PY_CLAUDE_MCP

# 4. Auto-register MCP server with OpenAI Codex CLI (`codex`)
if command -v codex >/dev/null 2>&1; then
    codex mcp remove ozpanel >/dev/null 2>&1 || true
    codex mcp add ozpanel -- "$AIAGENT_BIN" --mcp >/dev/null 2>&1 || true
    echo "  [OK] Registered 'ozpanel' 17-tool OAuth 2.1 + Multi-Task v2 MCP stdio server with OpenAI Codex CLI."
fi

python3 - "$AIAGENT_BIN" <<'PY_CODEX_MCP'
import json, os, re, sys
from pathlib import Path

aiagent_bin = sys.argv[1]
for codex_dir in (Path(os.path.expanduser("~")) / ".codex", Path("/root/.codex"), Path("/etc/ozon/ai_assistant/codex")):
    try:
        codex_dir.mkdir(parents=True, exist_ok=True)
        mcp_json = codex_dir / "mcp.json"
        jdata = {}
        if mcp_json.is_file():
            try:
                jdata = json.loads(mcp_json.read_text(encoding="utf-8", errors="ignore"))
                if not isinstance(jdata, dict):
                    jdata = {}
            except Exception:
                jdata = {}
        jdata.setdefault("mcpServers", {})["ozpanel"] = {
            "command": aiagent_bin,
            "args": ["--mcp"],
            "env": {"OZ_NONINTERACTIVE": "1", "OZ_MCP_MODE": "1"}
        }
        mcp_json.write_text(json.dumps(jdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.chmod(mcp_json, 0o600)

        toml_path = codex_dir / "config.toml"
        cur_toml = toml_path.read_text(encoding="utf-8", errors="ignore") if toml_path.is_file() else ""
        cur_toml = re.sub(r"(?ms)^\[mcp_servers\.ozpanel\].*?(?=^\[|\Z)", "", cur_toml).strip()
        block = (
            f'[mcp_servers.ozpanel]\n'
            f'command = "{aiagent_bin}"\n'
            f'args = ["--mcp"]\n'
            f'env = {{ OZ_NONINTERACTIVE = "1", OZ_MCP_MODE = "1" }}\n'
        )
        new_toml = (cur_toml + "\n\n" + block).lstrip() if cur_toml else block
        toml_path.write_text(new_toml, encoding="utf-8")
        os.chmod(toml_path, 0o600)
    except Exception:
        pass
PY_CODEX_MCP

# 5. Auto-register MCP server with Google Gemini CLI (`gemini`)
if command -v gemini >/dev/null 2>&1; then
    gemini mcp remove ozpanel >/dev/null 2>&1 || true
    gemini mcp add ozpanel "$AIAGENT_BIN" --mcp >/dev/null 2>&1 || true
    echo "  [OK] Registered 'ozpanel' 17-tool OAuth 2.1 + Multi-Task v2 MCP stdio server with Gemini CLI."
fi

python3 - "$AIAGENT_BIN" <<'PY_GEMINI_MCP'
import json, os, sys
from pathlib import Path

aiagent_bin = sys.argv[1]
home_dir = Path(os.path.expanduser("~"))
for cfg_path in (home_dir / ".gemini" / "settings.json", Path("/root/.gemini/settings.json")):
    try:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        data = {}
        if cfg_path.is_file():
            try:
                data = json.loads(cfg_path.read_text(encoding="utf-8", errors="ignore"))
                if not isinstance(data, dict):
                    data = {}
            except Exception:
                data = {}
        mcp_servers = data.setdefault("mcpServers", {})
        mcp_servers["ozpanel"] = {
            "command": aiagent_bin,
            "args": ["--mcp"],
            "env": {
                "OZ_NONINTERACTIVE": "1",
                "OZ_MCP_MODE": "1"
            }
        }
        cfg_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.chmod(cfg_path, 0o600)
    except Exception:
        pass
PY_GEMINI_MCP

echo "[OZPanel v10.0.0] Multi-Provider AI CLI ('aiagent') & 15-Tool MCP Server registration complete."
