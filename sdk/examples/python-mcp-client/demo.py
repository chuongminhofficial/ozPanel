#!/usr/bin/env python3
# =============================================================================
# OZPanel Developer SDK 6.0.0 — Python MCP 2025-06-18 Client Example
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# =============================================================================
"""Example: connect to a remote OZPanel MCP 2025-06-18 endpoint and run a dry-run PaaS deploy."""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from ozaddon import MCPClient  # noqa: E402


def main() -> None:
    url = os.environ.get("OZPANEL_MCP_URL", "https://1.2.3.4:2083/mcp")
    token = os.environ.get("OZPANEL_API_TOKEN", "")
    if not token:
        print("Set OZPANEL_MCP_URL and OZPANEL_API_TOKEN environment variables first.")
        sys.exit(2)

    client = MCPClient(url=url, token=token, client_name="ozsdk-python-demo")
    init_info = client.initialize()
    print("Protocol:", init_info.get("protocolVersion"), "| Session:", bool(client.session_id))

    who = client.whoami()
    print("Caller:", json.dumps(who.get("iam_sandbox", {}), indent=2, ensure_ascii=False))

    tools = client.list_tools()
    print(f"Permitted tools ({len(tools)}):", [t["name"] for t in tools[:10]])

    caps = client.discover_capabilities(query="backup", limit=5)
    print("Discovered capabilities:", json.dumps(caps, indent=2, ensure_ascii=False)[:600])

    preview = client.call_tool(
        "oz_oneclick_deploy",
        {
            "domain": "demo.example.com",
            "repo_url": "https://github.com/example/node-app.git",
            "db_engine": "postgresql",
            "db_name": "demo_db",
            "use_redis": True,
            "issue_ssl": True,
            "dry_run": True,
        },
    )
    print("Dry-run deploy plan:", json.dumps(preview, indent=2, ensure_ascii=False)[:800])


if __name__ == "__main__":
    main()
