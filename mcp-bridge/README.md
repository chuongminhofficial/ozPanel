# OZPanel MCP Bridge & Auto-Register (Open-Source — MIT)

Zero-dependency **Python 3.8+ stdio ↔ Streamable HTTP / Legacy SSE / OAuth 2.1** bridge for connecting any AI IDE or CLI agent (**Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, Antigravity, OpenAI Codex, Google Gemini CLI**) to a remote **OZPanel v11.0.0** server.

## Quick Install (Standalone or All-in-One)

```bash
# Cài riêng MCP Bridge + Auto-Register cùng OZPanel v11.0.0:
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash -s -- --with-mcp-bridge

# Hoặc cài trọn bộ All-in-One (OZPanel v11 + SDK 6.1 + MCP Bridge + Docs):
curl -fsSL https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main/install.sh | sudo bash -s -- --full
```

## Direct Usage

```bash
# Kiểm tra kết nối tới OZPanel Remote MCP Endpoint (luôn kèm cổng quản trị HTTPS :2083)
python3 ozpanel_mcp_bridge.py \
  --url https://1.2.3.4:2083/mcp \
  --token "$OZPANEL_API_TOKEN" \
  --verify

# Tự động đăng ký cho toàn bộ AI clients (Claude, Cursor, VS Code, Windsurf, Codex, Gemini)
bash register_mcp.sh \
  --remote https://1.2.3.4:2083/mcp \
  --token "$OZPANEL_API_TOKEN" \
  --all --verify
```

## License

Released under the [MIT License](LICENSE) — © Chương Minh (Chương Minh Studio).
