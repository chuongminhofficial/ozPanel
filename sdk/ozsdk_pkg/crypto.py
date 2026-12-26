# =============================================================================
# OZPanel Developer SDK 6.0.0 — Ed25519 Signing & Offline License Helpers
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Cryptographic Ed25519 helpers via OpenSSL 3+ with Python cryptography fallback."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .manifest import canonical


def no_symlinks(path) -> Path:
    p = Path(path).absolute()
    for parent in (p, *p.parents):
        if parent.is_symlink():
            raise ValueError("Symlink in managed path: " + str(parent))
    return p


def atomic_write(path, data, mode: int = 0o600) -> None:
    p = Path(path)
    no_symlinks(p)
    p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp_name = tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            os.fchmod(f.fileno(), mode)
            f.write(data if isinstance(data, bytes) else str(data).encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, p)
    finally:
        Path(tmp_name).unlink(missing_ok=True)


def openssl(args) -> bytes:
    r = subprocess.run(["openssl"] + list(args), capture_output=True)
    if r.returncode != 0:
        raise ValueError("OpenSSL failed: " + r.stderr.decode(errors="replace")[-600:])
    return r.stdout


def crypto_backend() -> str:
    if shutil.which("openssl"):
        res = subprocess.run(["openssl", "version"], capture_output=True, text=True)
        m = re.search(r"OpenSSL (\d+)\.", res.stdout)
        if res.returncode == 0 and m and int(m.group(1)) >= 3:
            return "openssl"
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: F401
        return "cryptography"
    except ImportError as exc:
        raise ValueError(
            "Ed25519 requires OpenSSL 3+ or python3-cryptography"
        ) from exc


def sign(data: bytes, key_path) -> bytes:
    if crypto_backend() == "cryptography":
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives.serialization import load_pem_private_key

        loaded = load_pem_private_key(Path(key_path).read_bytes(), password=None)
        if not isinstance(loaded, Ed25519PrivateKey):
            raise ValueError("Ed25519 private key required")
        return loaded.sign(data)
    with tempfile.TemporaryDirectory() as d:
        msg = Path(d) / "message"
        msg.write_bytes(data)
        return openssl(["pkeyutl", "-sign", "-rawin", "-inkey", str(key_path), "-in", str(msg)])


def verify_signature(data: bytes, sig: bytes, pub_key_path) -> None:
    if len(sig) != 64:
        raise ValueError("Ed25519 signature must be 64 bytes")
    if crypto_backend() == "cryptography":
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        from cryptography.hazmat.primitives.serialization import load_pem_public_key

        loaded = load_pem_public_key(Path(pub_key_path).read_bytes())
        if not isinstance(loaded, Ed25519PublicKey):
            raise ValueError("Ed25519 public key required")
        try:
            loaded.verify(sig, data)
        except InvalidSignature as exc:
            raise ValueError("Invalid Ed25519 signature") from exc
        return
    with tempfile.TemporaryDirectory() as d:
        msg = Path(d) / "message"
        sig_p = Path(d) / "sig"
        msg.write_bytes(data)
        sig_p.write_bytes(sig)
        openssl(["pkeyutl", "-verify", "-pubin", "-rawin", "-inkey", str(pub_key_path), "-in", str(msg), "-sigfile", str(sig_p)])


def verify_ed25519_public_pem(pub_path) -> bytes:
    p = Path(pub_path)
    if not p.is_file() or p.is_symlink():
        raise ValueError("Invalid public key path")
    raw = p.read_bytes()
    detail = openssl(["pkey", "-pubin", "-in", str(p), "-text", "-noout"])
    if b"ED25519" not in detail:
        raise ValueError("Ed25519 public key required")
    return raw


def generate_keypair(priv_path, pub_path) -> tuple:
    priv_p = Path(priv_path)
    pub_p = Path(pub_path)
    if priv_p.exists() or pub_p.exists():
        raise ValueError("Key output file already exists")
    priv_bytes = openssl(["genpkey", "-algorithm", "ED25519"])
    atomic_write(priv_p, priv_bytes, 0o600)
    pub_bytes = openssl(["pkey", "-pubout", "-in", str(priv_p)])
    atomic_write(pub_p, pub_bytes, 0o644)
    return priv_p, pub_p


def verify_offline_license(document, signature, public, product: str, now=None) -> dict:
    doc = json.loads(Path(document).read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or type(doc.get("schema")) is not int or doc.get("schema") != 1 or doc.get("product") != product:
        raise ValueError("License product/schema mismatch")
    expiry = doc.get("expires_at")
    now_ts = time.time() if now is None else now
    if isinstance(expiry, bool) or not isinstance(expiry, int) or expiry <= now_ts:
        raise ValueError("License expired or invalid expires_at")
    sig = Path(signature).read_bytes()
    if len(sig) != 64:
        raise ValueError("Expected raw Ed25519 signature (64 bytes)")
    verify_signature(canonical(doc), sig, public)
    return doc


def sign_offline_license(private, product: str, expires_at: int, out_path) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", product):
        raise ValueError("Invalid product identifier")
    if expires_at <= time.time():
        raise ValueError("License expiry must be in the future (Unix seconds UTC)")
    out = Path(out_path)
    if out.exists() or Path(str(out) + ".sig").exists():
        raise ValueError("License output already exists")
    doc = {"schema": 1, "product": product, "expires_at": int(expires_at)}
    sig = sign(canonical(doc), private)
    if len(sig) != 64:
        raise ValueError("Ed25519 key required")
    atomic_write(out, canonical(doc) + b"\n", 0o600)
    atomic_write(str(out) + ".sig", sig, 0o600)
    return out
