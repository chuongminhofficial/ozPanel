# Support — OZPanel

Official resources and support channels for **OZPanel** ([https://ozpanel.top](https://ozpanel.top)).

## Self-Service Resources

| Resource | Link |
| :--- | :--- |
| **Official Website** | [https://ozpanel.top](https://ozpanel.top) |
| **Interactive Documentation Portal** | [`docs/index.html`](docs/index.html) |
| **Full Platform Guide (Vietnamese)** | [`docs/DOCUMENTATION_VI.md`](docs/DOCUMENTATION_VI.md) |
| **MCP `2025-06-18` Complete Reference** | [`docs/MCP_COMPLETE_REFERENCE_VI.md`](docs/MCP_COMPLETE_REFERENCE_VI.md) |
| **PaaS Deployment Playbook** | [`docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md`](docs/ai-native/PAAS_DEPLOY_PLAYBOOK.md) |
| **Developer SDK 6.0.0** | [`sdk/README_EN.md`](sdk/README_EN.md) · [`sdk/README_VI.md`](sdk/README_VI.md) |
| **Release Downloads & Checksums** | [GitHub Releases (`v11.0.0`)](https://github.com/chuongminhofficial/ozPanel/releases/latest) |

## Quick Diagnostics Before Opening an Issue

Run these commands on your VPS and attach redacted output (remove any IPs, domains, `.env` values, or tokens):

```bash
oz --version
oz --health-json
```

For MCP connectivity checks:

```bash
python3 sdk/ozsdk.py mcp-probe --url https://panel.example.com/mcp --token "ozt_YOUR_TOKEN"
```

## Community Issues & Feature Requests

- **Bug Report**: [Open a Bug Report](https://github.com/chuongminhofficial/ozPanel/issues/new?template=bug_report.yml)
- **Feature Request**: [Request a Feature](https://github.com/chuongminhofficial/ozPanel/issues/new?template=feature_request.yml)

## Security Vulnerabilities

Please **never** report security vulnerabilities in public issues. Follow [`SECURITY.md`](SECURITY.md) for responsible private disclosure.

## Commercial Licensing & Enterprise Support

For **Enterprise (`ELITE`)** licensing, dedicated SLA support, custom integrations, or strategic partnerships:

- **Product Portal**: [https://ozpanel.top](https://ozpanel.top)
- **Studio**: [Chương Minh Studio — https://chuongminh.com](https://chuongminh.com)
- **Contact**: `chuongmerchant@gmail.com`
