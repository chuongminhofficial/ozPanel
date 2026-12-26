#!/usr/bin/env bash
# ============================================================================
# OZPanel Release Asset Uploader (Zero-dependency CLI fallback)
# Verifies SHA-256 + Ed25519 locally, builds deterministic client bundle ZIP,
# and uploads all 17 assets directly to a GitHub Release via REST API.
#
# Usage:
#   GH_TOKEN="ghp_..." bash scripts/upload-release-assets.sh [tag]
#   (tag defaults to v<version.txt>)
# ============================================================================
set -euo pipefail

REPO="${OZ_GITHUB_REPO:-chuongminhofficial/ozPanel}"
TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
if [ -z "$TOKEN" ]; then
  echo "[ERR] Please export GH_TOKEN (with contents:write permission on ${REPO})." >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "$ROOT_DIR"

VER="$(tr -d '[:space:]' < version.txt)"
TAG="${1:-v${VER}}"

echo "[1/4] Verifying SHA-256 checksums and Ed25519 signature..."
cmp -s install.sh installer/install.sh
sha256sum -c install.sh.sha256
sha256sum -c oz_installer_vi.sha256
sha256sum -c oz_installer_vi-arm64.sha256
(cd installer && sha256sum -c install.sh.sha256)
(cd sdk/dist && sha256sum -c addon_9010.ozaddon.sha256)

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

python3 - "$VER" "$TMP_DIR/release.pub.pem" <<'PY'
import json, re, sys
from pathlib import Path

ver, pub_out = sys.argv[1], Path(sys.argv[2])
manifest = json.loads(Path("release.manifest.json").read_text(encoding="utf-8"))
assert manifest.get("version") == ver, f"Manifest version {manifest.get('version')} != {ver}"

install_src = Path("install.sh").read_text(encoding="utf-8")
m = re.search(
    r"release\.pub\.pem['\"]:\s*'''(-----BEGIN PUBLIC KEY-----.*?-----END PUBLIC KEY-----)",
    install_src,
    re.S,
)
assert m, "Could not locate pinned release.pub.pem in install.sh"
pub_out.write_text(m.group(1).strip() + "\n", encoding="utf-8")
assert Path("release.manifest.sig").stat().st_size == 64, "Invalid signature size"
PY

openssl pkeyutl -verify -pubin \
  -inkey "$TMP_DIR/release.pub.pem" \
  -rawin -in release.manifest.json \
  -sigfile release.manifest.sig
echo "[OK] Ed25519 signature verified for v${VER}"

echo "[2/4] Building deterministic client binary ZIP & SHA256SUMS.txt..."
python3 - "$VER" "$TMP_DIR" <<'PY'
import hashlib, sys, zipfile
from pathlib import Path

ver, tmp_dir = sys.argv[1], Path(sys.argv[2])
signed_files = [
    "install.sh",
    "install.sh.sha256",
    "installer/install.sh",
    "installer/install.sh.sha256",
    "oz_installer_vi",
    "oz_installer_vi.sha256",
    "oz_installer_vi.manifest.json",
    "oz_installer_vi-arm64",
    "oz_installer_vi-arm64.sha256",
    "release.manifest.json",
    "release.manifest.sig",
    "release.json",
    "version.txt",
]
bundle = tmp_dir / f"ozPanel-Client-Binaries-{ver}.zip"
with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for rel in signed_files:
        p = Path(rel)
        assert p.is_file(), f"Missing signed file: {rel}"
        zi = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = (p.stat().st_mode & 0xFFFF) << 16
        zf.writestr(zi, p.read_bytes())

digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
(tmp_dir / f"{bundle.name}.sha256").write_text(f"{digest}  {bundle.name}\n", encoding="utf-8")
print(f"[OK] Built {bundle.name} ({bundle.stat().st_size:,} bytes)")
PY

(
  sha256sum \
    install.sh \
    oz_installer_vi \
    oz_installer_vi-arm64 \
    oz_installer_vi.manifest.json \
    release.manifest.json \
    release.manifest.sig \
    release.json \
    version.txt
  (cd sdk/dist && sha256sum addon_9010.ozaddon publisher-demo-public.pem)
  (cd "$TMP_DIR" && sha256sum "ozPanel-Client-Binaries-${VER}.zip")
) > "$TMP_DIR/SHA256SUMS.txt"

echo "[3/4] Locating or creating GitHub Release ${TAG} on ${REPO}..."
RELEASE_ID="$(python3 - "$REPO" "$TAG" "$TOKEN" <<'PY'
import json, sys, urllib.error, urllib.request

repo, tag, token = sys.argv[1:]
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "ozpanel-release-uploader",
}

def req(method, url, data=None):
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(r) as resp:
        return json.loads(resp.read().decode("utf-8"))

try:
    rel = req("GET", f"https://api.github.com/repos/{repo}/releases/tags/{tag}")
except urllib.error.HTTPError as e:
    if e.code != 404:
        raise
    payload = json.dumps({"tag_name": tag, "name": f"OZPanel {tag}", "generate_release_notes": True}).encode()
    headers["Content-Type"] = "application/json"
    rel = req("POST", f"https://api.github.com/repos/{repo}/releases", data=payload)

print(rel["id"])
PY
)"
echo "[OK] Target Release ID: ${RELEASE_ID}"

echo "[4/4] Uploading 17 release assets (clobbering duplicates)..."
FILES=(
  "install.sh"
  "install.sh.sha256"
  "oz_installer_vi"
  "oz_installer_vi.sha256"
  "oz_installer_vi.manifest.json"
  "oz_installer_vi-arm64"
  "oz_installer_vi-arm64.sha256"
  "release.manifest.json"
  "release.manifest.sig"
  "release.json"
  "version.txt"
  "sdk/dist/addon_9010.ozaddon"
  "sdk/dist/addon_9010.ozaddon.sha256"
  "sdk/dist/publisher-demo-public.pem"
  "${TMP_DIR}/ozPanel-Client-Binaries-${VER}.zip"
  "${TMP_DIR}/ozPanel-Client-Binaries-${VER}.zip.sha256"
  "${TMP_DIR}/SHA256SUMS.txt"
)

EXISTING_JSON="$(curl -fsSL \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/${REPO}/releases/${RELEASE_ID}/assets?per_page=100")"

for f in "${FILES[@]}"; do
  name="$(basename "$f")"
  old_id="$(python3 -c 'import json,sys; name=sys.argv[1]; data=json.load(sys.stdin); print(next((str(a["id"]) for a in data if a.get("name")==name), ""))' "$name" <<< "$EXISTING_JSON")"
  if [ -n "$old_id" ]; then
    curl -fsSL -X DELETE \
      -H "Authorization: Bearer ${TOKEN}" \
      -H "Accept: application/vnd.github+json" \
      "https://api.github.com/repos/${REPO}/releases/assets/${old_id}" >/dev/null
  fi
  curl -fsSL -X POST \
    -H "Authorization: Bearer ${TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "Content-Type: application/octet-stream" \
    --data-binary "@${f}" \
    "https://uploads.github.com/repos/${REPO}/releases/${RELEASE_ID}/assets?name=${name}" >/dev/null
  echo "  [UP] ${name}"
done

echo "[DONE] Uploaded ${#FILES[@]} assets to https://github.com/${REPO}/releases/tag/${TAG}"
