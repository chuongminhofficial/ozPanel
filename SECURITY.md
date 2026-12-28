# Security Policy — OZPanel

## Cryptographic Release Integrity & Hardening (`OZV10-QuantumGuard`)
- Every official OZPanel release artifact (`oz_installer_vi`, `oz_installer_vi-arm64`, `install.sh`) is covered by `release.manifest.json` (`version: "11.0.0"`, `sequence: 1798280752461`) and signed with a 64-byte **Ed25519** publisher signature (`release.manifest.sig`).
- The installer enforces **HTTPS (TLS 1.2+)** transport with SSRF/origin validation on dynamic CDN and fallback URLs, verifies the Ed25519 signature against the pinned `release.pub.pem`, enforces strictly monotonic anti-rollback `sequence`, validates exact byte sizes and **SHA-256** digests, and performs atomic installation under exclusive `flock`.
- Edition/runtime state sync (`GET/POST /api/public/runtime-state`) supports **Ed25519-signed `edition_proof`**, `ETag`/`304` validation, and POST-only license lookup payloads (never placing license keys in query strings).
- **Atomic IAM & MCP Security**: Subaccount operations execute pre-flight RBAC/scope checks across functions, domains, directories, databases, and projects (`403 USER_SCOPE_DENIED`, `executed_steps: 0`), with secret-masked `ai_audit.jsonl` logging.
- **Addon SDK 6.0.0** packages (`.ozaddon`) enforce reproducible archive hashing, static secret scanning, `confirm: boolean` enforcement on destructive MCP tools, and Ed25519 signature verification (`sdk/dist/addon_9010.ozaddon`).
- Runtime payloads are protected by **OZV10-QuantumGuard** domain-separated `HMAC-SHA256` key derivation, hardware-derived S-Boxes, 12-hour (`43200s`) hardware + kernel `boot_id` bound cloud leases, and `<1.5ms` zero-FD `memfd` wiping.
- Original core/backend source code, database dumps, `.env` files, and private keys are **strictly excluded** from this public repository.

## Reporting a Vulnerability
If you discover a security vulnerability in OZPanel, please report it privately to **Chương Minh (Chương Minh Studio)** — [https://chgm.in/oz](https://chgm.in/oz) · [https://chuongminh.com](https://chuongminh.com):
- Email: `chuongmerchant@gmail.com`
- Please include steps to reproduce, affected version (`oz --version`), and potential impact.
- We acknowledge security reports promptly and coordinate patched releases with freshly signed Ed25519 manifests.
