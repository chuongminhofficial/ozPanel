# Security Policy — OZPanel

## Cryptographic Release Integrity & Anti-Reverse-Engineering (OZV10-QuantumGuard)
- Every official OZPanel release artifact (`oz_installer_vi`, `oz_installer_vi-arm64`, `install.sh`) is covered by `release.manifest.json` (`sequence: 1796054923014`) and signed with a 64-byte **Ed25519** publisher signature (`release.manifest.sig`).
- The installer verifies HTTPS transport, Ed25519 signature, monotonic anti-rollback `sequence`, file size, and SHA-256 digests before atomic installation under exclusive `flock`.
- Runtime payloads and Addon SDK 5.0.0 `.ozaddon` packages are protected by **OZV10-QuantumGuard** & **OZV8-Fortress+** domain-separated `HMAC-SHA256` key derivation, hardware-derived S-Boxes, 12-hour (`43200s`) hardware + kernel `boot_id` bound cloud leases, `<1.5ms` zero-FD `memfd` wiping, and Ed25519 package signatures.
- Original core/backend source code, database dumps, and private keys are **strictly excluded** from this public repository.

## Reporting a Vulnerability
If you discover a security vulnerability in OZPanel, please report it privately to **Chương Minh® Studio**:
- Email: `chuongmerchant@gmail.com`
- Please include steps to reproduce, affected version (`oz --version`), and potential impact.
- We acknowledge security reports promptly and coordinate patched releases with signed manifests.
