# Contributing to OZPanel

Thank you for your interest in contributing to **OZPanel** ([https://chgm.in/oz](https://chgm.in/oz))!

Because OZPanel's core runtime is distributed as closed-source **Freeware** with Ed25519-signed binaries, community contributions to this public repository focus on:

- **Developer SDK 6.0.0** (`sdk/`) — helpers, examples, templates, tests, and addon integrations
- **AI & MCP Client Configurations** (`docs/ai-native/configs/`) — ready-to-paste templates for emerging IDEs and assistants
- **Documentation & Localization** (`README.md`, `docs/`, `landing/`) — guides, translations, troubleshooting recipes
- **Bug Reports & Feature Proposals** — structured reports via [GitHub Issue Forms](.github/ISSUE_TEMPLATE/config.yml)

---

## Development & Pull Request Guidelines

1. **Fork & Branch**: Create a focused branch off `main` (e.g., `docs/cursor-mcp-guide` or `sdk/add-health-helper`).
2. **Never Touch Signed Release Files**: Do not edit `install.sh`, `installer/install.sh`, `oz_installer_vi`, `oz_installer_vi-arm64`, `release.manifest.json`, `release.manifest.sig`, `version.txt`, `release.json`, or any `*.sha256` file. These artifacts are cryptographically signed with Ed25519 by the release pipeline.
3. **Zero Secrets Policy**: Never include `.env` files, Bearer tokens (`ozt_...`), License keys (`OZP-...`), private signing keys (`*.key`, private `*.pem`), or server IP/credential logs.
4. **Run SDK Tests** (if modifying `sdk/`):
   ```bash
   python3 -B sdk/tests/test_sdk_v6.py
   ```
5. **Keep Docs & Links Clean**: Verify all relative links resolve cleanly and keep examples copy-paste safe.

## Reporting Bugs or Security Issues

- **Bugs & Enhancements**: Open an issue using our structured [YAML Issue Forms](https://github.com/chuongminhofficial/ozPanel/issues/new/choose).
- **Security Vulnerabilities**: Never file public issues — follow [`SECURITY.md`](SECURITY.md) for responsible disclosure.

## Code of Conduct

By participating, you agree to abide by our [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

---

© Chương Minh (Chương Minh Studio) — [https://chgm.in/oz](https://chgm.in/oz) · [https://chuongminh.com](https://chuongminh.com)
