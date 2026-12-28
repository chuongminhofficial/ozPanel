#!/usr/bin/env bash
# ==============================================================================
# OZPanel 11.0.0 (OZV11-QuantumGuard) — Signed Native Bootstrap & Atomic Updater
# ==============================================================================
# - Acquires /etc/ozon/native/release.lock BEFORE any state read or mutation.
# - Preserves /etc/ozon/native/revoked.lock, /etc/ozon/native/runtime.lease, and
#   pinned public keys (*.pub.pem) during --native-check or when update fails.
# - Stages trust pins in $STAGE, verifies manifest Ed25519 signature, enforces
#   monotonic anti-rollback (manifest.sequence >= accepted release.sequence),
#   and verifies artifact size + SHA-256 + --native-check BEFORE touching disk.
# - Commits binary, trust pins, and release.sequence atomically under the same
#   flock with automatic rollback if installation is interrupted or fails.
# ==============================================================================
set -Eeuo pipefail
umask 077

if [ "${EUID:-$(id -u)}" -ne 0 ]; then
    echo "[ERROR] Cần quyền root (sudo)." >&2
    exit 1
fi

export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

BASE_URL="${OZ_RELEASE_BASE_URL:-https://raw.githubusercontent.com/chuongminhofficial/ozPanel/main}"
FALLBACK_BASE_URLS="${OZ_RELEASE_FALLBACK_URLS:-https://usercontent.chgm.in/ozpanel}"
OZ_CDN_CONFIG_URL="${OZ_CDN_CONFIG_URL:-https://api.l.lc/oz/api/public/cdn-config}"
CONFIG_DIR="${OZ_CONFIG_DIR:-/etc/ozon}"
NATIVE_DIR="${OZ_NATIVE_DIR:-/etc/ozon/native}"
CORE_API_DIR="${OZ_CORE_API_DIR:-/etc/ozon/core-api}"
TARGET_BIN="${OZ_TARGET_BIN:-/usr/bin/oz}"
OZ_SDK_DIR="${OZ_SDK_DIR:-/usr/local/lib/ozpanel/sdk}"
OZ_DOCS_DIR="${OZ_DOCS_DIR:-/usr/local/share/ozpanel/docs}"
INSTALL_SDK="${OZ_INSTALL_SDK:-0}"
INSTALL_MCP_BRIDGE="${OZ_INSTALL_MCP_BRIDGE:-0}"
INSTALL_DOCS="${OZ_INSTALL_DOCS:-0}"
INSTALL_BUNDLE_MODE=0
FORWARD_ARGS=()
for _arg in "$@"; do
    case "$_arg" in
        --full|--all|--with-all)
            INSTALL_SDK=1
            INSTALL_MCP_BRIDGE=1
            INSTALL_DOCS=1
            INSTALL_BUNDLE_MODE=1
            ;;
        --with-sdk)
            INSTALL_SDK=1
            INSTALL_BUNDLE_MODE=1
            ;;
        --with-mcp-bridge|--with-mcp)
            INSTALL_MCP_BRIDGE=1
            INSTALL_BUNDLE_MODE=1
            ;;
        --with-docs)
            INSTALL_DOCS=1
            INSTALL_BUNDLE_MODE=1
            ;;
        *)
            FORWARD_ARGS+=("$_arg")
            ;;
    esac
done
set -- "${FORWARD_ARGS[@]}"

oz_validate_release_url() {
    case "$1" in
        https://*) return 0 ;;
        http://127.0.0.1:*|http://localhost:*|file://*)
            [ "${OZ_ALLOW_LOCAL_TEST_URL:-0}" = "1" ] && return 0
            return 1
            ;;
        *) return 1 ;;
    esac
}

if ! oz_validate_release_url "${BASE_URL}"; then
    echo "[ERROR] URL phát hành phải dùng HTTPS." >&2
    exit 1
fi

for d in "$(dirname "$NATIVE_DIR")" "$NATIVE_DIR" "$CORE_API_DIR"; do
    if [ -L "$d" ]; then
        echo "[ERROR] Đường dẫn cấu hình là symlink không an toàn: $d" >&2
        exit 1
    fi
done
mkdir -p -m 700 "$NATIVE_DIR" "$CORE_API_DIR"
chmod 700 "$NATIVE_DIR" "$CORE_API_DIR"

# 1. Acquire exclusive update lock BEFORE touching any state file
exec 9>"$NATIVE_DIR/release.lock"
if ! flock -w 60 9; then
    echo "[ERROR] Một tiến trình cài đặt hoặc cập nhật OZPanel khác đang chạy." >&2
    exit 1
fi
export OZ_NATIVE_RELEASE_LOCK_FD=9

ARCH="$(uname -m)"
case "$ARCH" in
    x86_64|amd64)
        ASSET="oz_installer_vi"
        MKEY="x86_64"
        ;;
    aarch64|arm64)
        ASSET="oz_installer_vi-arm64"
        MKEY="aarch64"
        ;;
    *)
        echo "[ERROR] Kiến trúc CPU chưa được hỗ trợ: $ARCH" >&2
        exit 1
        ;;
esac

for tool in curl openssl python3 sha256sum; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        if command -v apt-get >/dev/null 2>&1; then
            apt-get update -y >/dev/null 2>&1 && apt-get install -y curl openssl python3 coreutils ca-certificates >/dev/null 2>&1
        elif command -v dnf >/dev/null 2>&1; then
            dnf install -y curl openssl python3 coreutils ca-certificates >/dev/null 2>&1
        elif command -v yum >/dev/null 2>&1; then
            if grep -rq 'mirrorlist\.centos\.org' /etc/yum.repos.d/ 2>/dev/null; then
                sed -i 's/mirrorlist=/#mirrorlist=/g; s|#baseurl=http://mirror.centos.org|baseurl=http://vault.centos.org|g; s|#baseurl=https://mirror.centos.org|baseurl=https://vault.centos.org|g' /etc/yum.repos.d/CentOS-*.repo 2>/dev/null || true
            fi
            yum install -y curl openssl python3 coreutils ca-certificates >/dev/null 2>&1
        elif command -v zypper >/dev/null 2>&1; then
            zypper --non-interactive install curl openssl python3 coreutils ca-certificates >/dev/null 2>&1
        elif command -v pacman >/dev/null 2>&1; then
            pacman -Sy --noconfirm curl openssl python coreutils ca-certificates >/dev/null 2>&1
        elif command -v apk >/dev/null 2>&1; then
            apk add --no-cache curl openssl python3 coreutils ca-certificates bash >/dev/null 2>&1
        fi
        break
    fi
done

STAGE="$(mktemp -d "$NATIVE_DIR/.stage-XXXXXX")"
BACKUP_DIR="$STAGE/backup"
mkdir -p -m 700 "$BACKUP_DIR"

ROLLBACK_NEEDED=0
restore_on_failure() {
    local rc=$?
    if [ "$ROLLBACK_NEEDED" -eq 1 ]; then
        echo "[WARN] Cài đặt bị gián đoạn hoặc thất bại (mã $rc); đang khôi phục trạng thái trước đó..." >&2
        if [ -f "$BACKUP_DIR/oz.bin" ]; then
            cp -pf "$BACKUP_DIR/oz.bin" "$STAGE/.oz.restore" && chmod 755 "$STAGE/.oz.restore" && mv -f "$STAGE/.oz.restore" "$TARGET_BIN" 2>/dev/null || true
        fi
        for pin in server.pub.pem release.pub.pem; do
            if [ -f "$BACKUP_DIR/$pin" ]; then
                cp -pf "$BACKUP_DIR/$pin" "$NATIVE_DIR/.$pin.restore" && chmod 600 "$NATIVE_DIR/.$pin.restore" && mv -f "$NATIVE_DIR/.$pin.restore" "$NATIVE_DIR/$pin" 2>/dev/null || true
            elif [ -f "$BACKUP_DIR/missing_$pin" ]; then
                rm -f "$NATIVE_DIR/$pin" 2>/dev/null || true
            fi
        done
        if [ -f "$BACKUP_DIR/core_public.pem" ]; then
            cp -pf "$BACKUP_DIR/core_public.pem" "$CORE_API_DIR/.public.pem.restore" && chmod 644 "$CORE_API_DIR/.public.pem.restore" && mv -f "$CORE_API_DIR/.public.pem.restore" "$CORE_API_DIR/public.pem" 2>/dev/null || true
        elif [ -f "$BACKUP_DIR/missing_core_public.pem" ]; then
            rm -f "$CORE_API_DIR/public.pem" 2>/dev/null || true
        fi
        if [ -f "$BACKUP_DIR/release.sequence" ]; then
            cp -pf "$BACKUP_DIR/release.sequence" "$NATIVE_DIR/.release.sequence.restore" && chmod 600 "$NATIVE_DIR/.release.sequence.restore" && mv -f "$NATIVE_DIR/.release.sequence.restore" "$NATIVE_DIR/release.sequence" 2>/dev/null || true
        elif [ -f "$BACKUP_DIR/missing_release.sequence" ]; then
            rm -f "$NATIVE_DIR/release.sequence" 2>/dev/null || true
        fi
    fi
    rm -rf "$STAGE" 2>/dev/null || true
    return "$rc"
}
trap 'restore_on_failure' EXIT

# 2. Stage candidate trust pins in $STAGE ONLY (never overwrite /etc/ozon before signature verification)
python3 - "$STAGE" <<'PY_STAGE_PINS'
import os, sys
from pathlib import Path

stage = Path(sys.argv[1])
pins = {
    stage / 'server.pub.pem': '''-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAf1dc9k+hWiw11sS2c5w8jr/I38s2+G1gbHGea/+M7c0=
-----END PUBLIC KEY-----
''',
    stage / 'release.pub.pem': '''-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAWGTxWyjPwzELenbpESxdnFG8prvoYKgCsBNXdj1M+xI=
-----END PUBLIC KEY-----
''',
}
for path, content in pins.items():
    path.write_text(content, encoding='utf-8')
    os.chmod(path, 0o600)
PY_STAGE_PINS

# Select verification public key: prefer existing pinned local release.pub.pem if present and valid;
# fall back to staged release.pub.pem only on fresh installation.
VERIFY_PUB="$STAGE/release.pub.pem"
if [ -f "$NATIVE_DIR/release.pub.pem" ] && [ ! -L "$NATIVE_DIR/release.pub.pem" ] && [ -s "$NATIVE_DIR/release.pub.pem" ]; then
    VERIFY_PUB="$NATIVE_DIR/release.pub.pem"
fi

# 3. Optional best-effort CDN config lookup from backend (never blocks offline installs)
CDN_RESOLVED_JSON="$STAGE/cdn_resolved.json"
if [ -z "${OZ_RELEASE_BASE_URL:-}" ] && oz_validate_release_url "${OZ_CDN_CONFIG_URL}"; then
    if [ "${OZ_ALLOW_LOCAL_TEST_URL:-0}" = "1" ]; then
        curl -fsSL --connect-timeout 1 --max-time 2 "$OZ_CDN_CONFIG_URL" -o "$CDN_RESOLVED_JSON" 2>/dev/null || rm -f "$CDN_RESOLVED_JSON"
    else
        curl -fsSL --proto '=https' --tlsv1.2 --connect-timeout 1 --max-time 2 "$OZ_CDN_CONFIG_URL" -o "$CDN_RESOLVED_JSON" 2>/dev/null || rm -f "$CDN_RESOLVED_JSON"
    fi
fi

oz_secure_fetch() {
    local url="$1" dst="$2" max_t="${3:-60}"
    if [ "${OZ_ALLOW_LOCAL_TEST_URL:-0}" = "1" ]; then
        curl -fsSL --connect-timeout 10 --max-time "$max_t" "$url" -o "$dst"
    else
        curl -fsSL --proto '=https' --tlsv1.2 --connect-timeout 10 --max-time "$max_t" "$url" -o "$dst"
    fi
}

oz_release_candidates() {
    local artifact="$1"
    python3 - "$artifact" "$BASE_URL" "$FALLBACK_BASE_URLS" "$CDN_RESOLVED_JSON" "${OZ_ALLOW_LOCAL_TEST_URL:-0}" <<'PY_CDN_CANDS'
import json, re, sys
from pathlib import Path

artifact, base_url, fb_raw, cfg_path, allow_local = sys.argv[1:6]
allow_local = (allow_local == '1')
out, seen = [], set()

def ok(u):
    u = (u or '').strip()
    if not u:
        return False
    if u.startswith('https://'):
        return True
    if allow_local and (u.startswith('http://127.0.0.1:') or u.startswith('http://localhost:') or u.startswith('file://')):
        return True
    return False

def add(u):
    u = (u or '').strip()
    if ok(u) and u not in seen:
        seen.add(u)
        out.append(u)

p = Path(cfg_path)
cfg_primary = ''
cfg_fallbacks = []
if p.is_file() and not p.is_symlink() and p.stat().st_size <= 65536:
    try:
        doc = json.loads(p.read_text(encoding='utf-8'))
        if isinstance(doc, dict):
            rf = doc.get('resolved_files')
            if isinstance(rf, dict) and isinstance(rf.get(artifact), list):
                for u in rf[artifact]:
                    if isinstance(u, str):
                        add(u)
            cfg = doc.get('config') if isinstance(doc.get('config'), dict) else {}
            if isinstance(cfg.get('primary_base_url'), str):
                cfg_primary = cfg['primary_base_url'].rstrip('/')
            if isinstance(cfg.get('fallback_base_urls'), list):
                cfg_fallbacks = [str(x).rstrip('/') for x in cfg['fallback_base_urls'] if isinstance(x, str)]
    except Exception:
        pass

if cfg_primary:
    add(f"{cfg_primary}/{artifact}")
add(f"{base_url.rstrip('/')}/{artifact}")
for fb in cfg_fallbacks:
    add(f"{fb}/{artifact}")
for fb in re.split(r'[,\s]+', fb_raw or ''):
    fb = fb.strip().rstrip('/')
    if fb:
        add(f"{fb}/{artifact}")

for u in out:
    print(u)
PY_CDN_CANDS
}

oz_fetch_release_file() {
    local artifact="$1" dst="$2" max_t="${3:-60}" url="" idx=0
    while IFS= read -r url; do
        [ -n "$url" ] || continue
        idx=$((idx + 1))
        rm -f "$dst"
        if oz_secure_fetch "$url" "$dst" "$max_t" 2>/dev/null && [ -s "$dst" ]; then
            if [ "$idx" -gt 1 ]; then
                echo "[INFO] Đã tải ${artifact} qua nguồn fallback #${idx}: ${url}" >&2
            fi
            return 0
        fi
    done < <(oz_release_candidates "$artifact")
    echo "[ERROR] Không thể tải ${artifact} từ tất cả nguồn CDN/fallback." >&2
    return 1
}

oz_fetch_release_file "release.manifest.json" "$STAGE/release.manifest.json" 60
oz_fetch_release_file "release.manifest.sig" "$STAGE/release.manifest.sig.b64" 60

if [ "$(wc -c < "$STAGE/release.manifest.sig.b64" | tr -d '[:space:]')" = "64" ]; then
    cp -f "$STAGE/release.manifest.sig.b64" "$STAGE/release.manifest.sig"
else
    openssl base64 -d -A -in "$STAGE/release.manifest.sig.b64" -out "$STAGE/release.manifest.sig" 2>/dev/null || \
        openssl base64 -d -in "$STAGE/release.manifest.sig.b64" -out "$STAGE/release.manifest.sig" || \
        cp -f "$STAGE/release.manifest.sig.b64" "$STAGE/release.manifest.sig"
fi

if ! openssl pkeyutl -verify -pubin -inkey "$VERIFY_PUB" -rawin \
    -in "$STAGE/release.manifest.json" -sigfile "$STAGE/release.manifest.sig" >/dev/null 2>&1; then
    echo "[ERROR] Chữ ký Ed25519 của release.manifest.json không hợp lệ! Giữ nguyên toàn bộ trạng thái hiện tại." >&2
    exit 1
fi

# 4. Validate manifest schema AND enforce monotonic anti-rollback against /etc/ozon/native/release.sequence
read -r EXPECTED_SHA EXPECTED_SIZE NEW_SEQ < <(python3 - "$STAGE/release.manifest.json" "$MKEY" "$ASSET" "$NATIVE_DIR/release.sequence" "${OZ_ALLOW_SAME_SEQUENCE:-1}" <<'PY_VERIFY_MANIFEST'
import json, re, sys
from pathlib import Path

manifest_path = Path(sys.argv[1])
arch_key = sys.argv[2]
expected_asset = sys.argv[3]
seq_path = Path(sys.argv[4])
allow_same = sys.argv[5] == '1'

r = json.loads(manifest_path.read_text(encoding='utf-8'))
if r.get('product') not in ('ozpanel', 'ozpanel.native.release/1'):
    raise SystemExit('[ERROR] Manifest product không khớp ozpanel.')

new_seq = r.get('sequence')
if type(new_seq) is not int or new_seq < 1:
    raise SystemExit('[ERROR] Manifest sequence không hợp lệ.')

current_seq = 0
if seq_path.exists():
    if seq_path.is_symlink():
        raise SystemExit('[ERROR] release.sequence là symlink không an toàn.')
    raw_seq = seq_path.read_text(encoding='utf-8').strip()
    if not raw_seq.isdigit() or int(raw_seq) < 1:
        raise SystemExit('[ERROR] release.sequence cục bộ bị hỏng; từ chối ghi đè tự động.')
    current_seq = int(raw_seq)

if current_seq > 0:
    if new_seq < current_seq:
        raise SystemExit(f'[ERROR] Anti-rollback: manifest sequence ({new_seq}) thấp hơn release.sequence hiện tại ({current_seq}).')
    if not allow_same and new_seq == current_seq:
        raise SystemExit(f'[ERROR] Manifest sequence ({new_seq}) không mới hơn bản hiện tại ({current_seq}).')

sha = ''
size = 0
if isinstance(r.get('artifacts'), list):
    entry = next((x for x in r['artifacts'] if isinstance(x, dict) and x.get('file') == expected_asset), {})
    sha = entry.get('sha256', '')
    size = entry.get('size', 0)
else:
    entry = (r.get('arch') or {}).get(arch_key) or {}
    if entry.get('asset') != expected_asset:
        raise SystemExit('[ERROR] Tên asset trong manifest không khớp kiến trúc hiện tại.')
    sha = entry.get('sha256', '')
    size = entry.get('size', 0)
if not re.fullmatch(r'[0-9a-f]{64}', sha) or type(size) is not int or size < 4096:
    raise SystemExit('[ERROR] Thông tin sha256/size trong manifest không hợp lệ.')

print(sha, size, new_seq)
PY_VERIFY_MANIFEST
)

# 5. Download binary artifact and verify byte size + SHA-256 + --native-check BEFORE any state change
oz_fetch_release_file "$ASSET" "$STAGE/$ASSET" 600

ACTUAL_SIZE="$(wc -c < "$STAGE/$ASSET" | tr -d '[:space:]')"
if [ "$ACTUAL_SIZE" != "$EXPECTED_SIZE" ]; then
    echo "[ERROR] Kích thước artifact không khớp manifest (nhận $ACTUAL_SIZE, cần $EXPECTED_SIZE)." >&2
    exit 1
fi
printf '%s  %s\n' "$EXPECTED_SHA" "$STAGE/$ASSET" | sha256sum -c - >/dev/null
chmod 700 "$STAGE/$ASSET"

# Run self-check on staged binary before touching system state
"$STAGE/$ASSET" --native-check

# 6. If invoked in read-only check/inspection mode, do NOT mutate release.sequence, pins, lease, or /usr/bin/oz
case "${1:-}" in
    --native-check|--version|-v|--release-metadata|--help|-h|--native-help)
        if [ "${1:-}" != "--native-check" ]; then
            "$STAGE/$ASSET" "$@"
        fi
        exit 0
        ;;
esac

# 7. Backup current state for atomic rollback if installation fails or is interrupted
if [ -f "$TARGET_BIN" ] && [ ! -L "$TARGET_BIN" ]; then
    cp -pf "$TARGET_BIN" "$BACKUP_DIR/oz.bin"
fi
for pin in server.pub.pem release.pub.pem; do
    if [ -f "$NATIVE_DIR/$pin" ]; then
        cp -pf "$NATIVE_DIR/$pin" "$BACKUP_DIR/$pin"
    else
        touch "$BACKUP_DIR/missing_$pin"
    fi
done
if [ -f "$CORE_API_DIR/public.pem" ]; then
    cp -pf "$CORE_API_DIR/public.pem" "$BACKUP_DIR/core_public.pem"
else
    touch "$BACKUP_DIR/missing_core_public.pem"
fi
if [ -f "$NATIVE_DIR/release.sequence" ]; then
    cp -pf "$NATIVE_DIR/release.sequence" "$BACKUP_DIR/release.sequence"
else
    touch "$BACKUP_DIR/missing_release.sequence"
fi

ROLLBACK_NEEDED=1

# 8. Commit trust pins atomically under the held lock so --native-install-only has verified pins
python3 - "$STAGE" "$NATIVE_DIR" "$CORE_API_DIR" <<'PY_COMMIT_PINS'
import os, shutil, sys
from pathlib import Path

stage, native_dir, core_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
for name in ('server.pub.pem', 'release.pub.pem'):
    tmp = native_dir / ('.' + name + '.tmp')
    shutil.copyfile(stage / name, tmp)
    os.chmod(tmp, 0o600)
    os.replace(tmp, native_dir / name)

core_tmp = core_dir / '.public.pem.tmp'
shutil.copyfile(stage / 'server.pub.pem', core_tmp)
os.chmod(core_tmp, 0o600)
os.replace(core_tmp, core_dir / 'public.pem')
lic_file = core_dir.parent / 'license.key'
if lic_file.is_file() and not lic_file.is_symlink():
    try:
        os.chmod(lic_file, 0o600)
    except OSError:
        pass
PY_COMMIT_PINS

# 9. Install the verified binary (preserving existing runtime.lease and revoked.lock)
"$STAGE/$ASSET" --native-install-only
for _oz_sync_bin in /usr/local/bin/oz /usr/bin/ozon /usr/local/bin/aiagent /usr/bin/aiagent; do
    if [ -L "$_oz_sync_bin" ] || [ -f "$_oz_sync_bin" ] || [ "$_oz_sync_bin" = "/usr/local/bin/oz" ]; then
        rm -f -- "$_oz_sync_bin.tmp.$$" 2>/dev/null || true
        if cp -pf "$TARGET_BIN" "$_oz_sync_bin.tmp.$$" 2>/dev/null && chmod 755 "$_oz_sync_bin.tmp.$$" 2>/dev/null; then
            [ -L "$_oz_sync_bin" ] && rm -f -- "$_oz_sync_bin" 2>/dev/null || true
            mv -f "$_oz_sync_bin.tmp.$$" "$_oz_sync_bin" 2>/dev/null || rm -f -- "$_oz_sync_bin.tmp.$$" 2>/dev/null
        fi
    fi
done
rm -f "$CONFIG_DIR/.auto_synced_version" "$CONFIG_DIR/.version-cache.json" "$CONFIG_DIR/.menu_telemetry_620" \
      "$CONFIG_DIR/.oz_runtime_state.json" "$CONFIG_DIR/.oz_runtime_state.env" "$CONFIG_DIR/.cdn_config_cache.json" "$CONFIG_DIR/.cdn_resolved.json" \
      "$CONFIG_DIR/license-v2/edition_state.json" "$CONFIG_DIR/license-v2/edition-state.json" "$CONFIG_DIR/license-v2/entitlement_cache.json" \
      "$CONFIG_DIR/core-api"/ncache-*.json "$CONFIG_DIR/core-api"/grant-*.json 2>/dev/null || true
if [ -d "$CONFIG_DIR" ] && [ ! -L "$CONFIG_DIR" ]; then
    printf '1\n' > "$CONFIG_DIR/.force_state_sync.tmp.$$" && chmod 600 "$CONFIG_DIR/.force_state_sync.tmp.$$" && mv -f "$CONFIG_DIR/.force_state_sync.tmp.$$" "$CONFIG_DIR/.force_state_sync" 2>/dev/null || rm -f "$CONFIG_DIR/.force_state_sync.tmp.$$" 2>/dev/null || true
fi

# 10. Commit new release.sequence atomically ONLY after --native-install-only succeeded
python3 - "$NATIVE_DIR/release.sequence" "$NEW_SEQ" <<'PY_COMMIT_SEQ'
import os, sys, tempfile
from pathlib import Path

seq_file = Path(sys.argv[1])
new_seq = int(sys.argv[2])
fd, tmp = tempfile.mkstemp(prefix='.seq-', dir=str(seq_file.parent))
try:
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(f'{new_seq}\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, seq_file)
finally:
    if os.path.exists(tmp):
        os.unlink(tmp)
PY_COMMIT_SEQ

# Transaction committed cleanly
ROLLBACK_NEEDED=0

if [ -d /etc/ozon/license-v2 ] || [ -d /etc/ozon/gui ]; then
    "$TARGET_BIN" --upgrade-ui >/dev/null 2>&1 || true
fi

# Optional all-in-one raw installer for SDK 6.1, Open-Source MCP Bridge & Offline Docs (v11.0.0)
oz_install_raw_extras() {
    local raw_base="${BASE_URL%/}"
    if [ "${INSTALL_SDK:-0}" = "1" ]; then
        echo "[INFO] Đang cài đặt OZPanel Developer SDK 6.1 (Open-Source MIT) từ GitHub Raw..." >&2
        mkdir -p -m 755 "$OZ_SDK_DIR/ozsdk_pkg" "$OZ_SDK_DIR/lib"
        local _sdk_files=(
            "sdk/ozsdk.py"
            "sdk/ozsdk_pkg/__init__.py"
            "sdk/ozsdk_pkg/audit.py"
            "sdk/ozsdk_pkg/catalog.py"
            "sdk/ozsdk_pkg/crypto.py"
            "sdk/ozsdk_pkg/inspect.py"
            "sdk/ozsdk_pkg/lifecycle.py"
            "sdk/ozsdk_pkg/manifest.py"
            "sdk/ozsdk_pkg/mcp_tools.py"
            "sdk/ozsdk_pkg/packaging.py"
            "sdk/lib/ozaddon.py"
            "sdk/lib/ozaddon.sh"
            "sdk/lib/ozaddon.mjs"
        )
        local _f _rel _dst _ok=0
        for _f in "${_sdk_files[@]}"; do
            _rel="${_f#sdk/}"
            _dst="$OZ_SDK_DIR/$_rel"
            if oz_secure_fetch "${raw_base}/${_f}" "${_dst}.tmp.$$" 30 2>/dev/null && [ -s "${_dst}.tmp.$$" ]; then
                chmod 644 "${_dst}.tmp.$$"
                mv -f "${_dst}.tmp.$$" "$_dst"
                _ok=$((_ok + 1))
            else
                rm -f "${_dst}.tmp.$$" 2>/dev/null || true
            fi
        done
        if [ -f "$OZ_SDK_DIR/ozsdk.py" ]; then
            chmod 755 "$OZ_SDK_DIR/ozsdk.py"
            ln -sfn "$OZ_SDK_DIR/ozsdk.py" /usr/local/bin/ozsdk
            echo "[OK] Đã cài đặt OZPanel Developer SDK (${_ok}/${#_sdk_files[@]} tệp) -> /usr/local/bin/ozsdk" >&2
        else
            echo "[WARN] Không thể tải ozsdk.py từ ${raw_base}/sdk/ozsdk.py" >&2
        fi
    fi

    if [ "${INSTALL_MCP_BRIDGE:-0}" = "1" ]; then
        echo "[INFO] Đang cài đặt OZPanel MCP Bridge & Auto-Register (Open-Source MIT) từ GitHub Raw..." >&2
        if oz_secure_fetch "${raw_base}/mcp-bridge/ozpanel_mcp_bridge.py" "/usr/local/bin/ozpanel-mcp-bridge.tmp.$$" 30 2>/dev/null && [ -s "/usr/local/bin/ozpanel-mcp-bridge.tmp.$$" ]; then
            chmod 755 "/usr/local/bin/ozpanel-mcp-bridge.tmp.$$"
            mv -f "/usr/local/bin/ozpanel-mcp-bridge.tmp.$$" /usr/local/bin/ozpanel-mcp-bridge
            echo "[OK] Đã cài đặt -> /usr/local/bin/ozpanel-mcp-bridge" >&2
        else
            rm -f "/usr/local/bin/ozpanel-mcp-bridge.tmp.$$" 2>/dev/null || true
            echo "[WARN] Không thể tải ozpanel_mcp_bridge.py từ ${raw_base}/mcp-bridge/" >&2
        fi
        if oz_secure_fetch "${raw_base}/mcp-bridge/register_mcp.sh" "/usr/local/bin/ozpanel-register-mcp.tmp.$$" 30 2>/dev/null && [ -s "/usr/local/bin/ozpanel-register-mcp.tmp.$$" ]; then
            chmod 755 "/usr/local/bin/ozpanel-register-mcp.tmp.$$"
            mv -f "/usr/local/bin/ozpanel-register-mcp.tmp.$$" /usr/local/bin/ozpanel-register-mcp
            echo "[OK] Đã cài đặt -> /usr/local/bin/ozpanel-register-mcp" >&2
        else
            rm -f "/usr/local/bin/ozpanel-register-mcp.tmp.$$" 2>/dev/null || true
        fi
    fi

    if [ "${INSTALL_DOCS:-0}" = "1" ]; then
        echo "[INFO] Đang tải bộ tài liệu OZPanel v11.0.0 offline từ GitHub Raw..." >&2
        mkdir -p -m 755 "$OZ_DOCS_DIR"
        local _doc_files=(
            "README.md"
            "CHANGELOG.md"
            "docs/DOCUMENTATION_VI.md"
            "docs/MCP_COMPLETE_REFERENCE_VI.md"
            "docs/SDK_6_DEVELOPER_GUIDE_VI.md"
            "docs/FEATURES.md"
        )
        local _df _bn _dok=0
        for _df in "${_doc_files[@]}"; do
            _bn="$(basename "$_df")"
            if oz_secure_fetch "${raw_base}/${_df}" "$OZ_DOCS_DIR/${_bn}.tmp.$$" 30 2>/dev/null && [ -s "$OZ_DOCS_DIR/${_bn}.tmp.$$" ]; then
                chmod 644 "$OZ_DOCS_DIR/${_bn}.tmp.$$"
                mv -f "$OZ_DOCS_DIR/${_bn}.tmp.$$" "$OZ_DOCS_DIR/${_bn}"
                _dok=$((_dok + 1))
            else
                rm -f "$OZ_DOCS_DIR/${_bn}.tmp.$$" 2>/dev/null || true
            fi
        done
        echo "[OK] Đã lưu tài liệu offline (${_dok}/${#_doc_files[@]} tệp) -> $OZ_DOCS_DIR" >&2
    fi
}

if [ "$INSTALL_BUNDLE_MODE" -eq 1 ] || [ "${INSTALL_SDK:-0}" = "1" ] || [ "${INSTALL_MCP_BRIDGE:-0}" = "1" ] || [ "${INSTALL_DOCS:-0}" = "1" ]; then
    oz_install_raw_extras
fi

if [ "${1:-}" = "--native-install-only" ] || { [ "$INSTALL_BUNDLE_MODE" -eq 1 ] && [ "$#" -eq 0 ]; }; then
    if [ "$INSTALL_BUNDLE_MODE" -eq 1 ] && [ "$#" -eq 0 ]; then
        echo "[DONE] OZPanel v11.0.0 đã cài đặt hoàn tất! Chạy 'oz' để mở bảng điều khiển, 'ozsdk --help' cho SDK, hoặc 'ozpanel-mcp-bridge --help' cho MCP." >&2
    fi
    unset OZ_NATIVE_RELEASE_LOCK_FD
    flock -u 9 2>/dev/null || true
    exec 9>&- 2>/dev/null || true
    exit 0
fi


# Release update lock before exec'ing interactive / command runtime
unset OZ_NATIVE_RELEASE_LOCK_FD
flock -u 9
exec 9>&-
rm -rf "$STAGE" 2>/dev/null || true
trap - EXIT

if [ "$#" -eq 0 ] && [ ! -t 0 ] && [ -r /dev/tty ]; then
    exec "$TARGET_BIN" </dev/tty
fi
exec "$TARGET_BIN" "$@"
