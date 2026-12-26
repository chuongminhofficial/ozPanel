# =============================================================================
# OZPanel Developer SDK 6.0.0 — Lifecycle, Templates, Sandbox Dev-Run & Runtime Install
# Copyright (c) Chương Minh (Chương Minh Studio) — https://chuongminh.com
# Watermark: OZPANEL-COPYRIGHT-CHUONG-MINH-HTTPS-CHUONGMINH-COM
# =============================================================================
"""Manages addon scaffolding, dev-run sandbox, Ed25519 trust, atomic install/upgrade/rollback/remove, and runtime installation."""

import contextlib
import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None

from . import EDITION, OZONFS_VERSION, PANEL, SHIELD_ENGINE, VERSION
from .catalog import PLATFORM_MATRIX, VALID_CATEGORIES
from .crypto import atomic_write, no_symlinks, verify_ed25519_public_pem
from .manifest import addon_id, canonical, check_manifest, safe_name, slug
from .packaging import check_trust, load_json, project_files, unpack_archive

SDK_ROOT = Path(__file__).resolve().parent.parent


def os_release() -> dict:
    data = {}
    p = Path("/etc/os-release")
    if not p.is_file():
        return data
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            data[k] = v.strip("\"'")
    return data


def runtime_path() -> Path:
    return Path("/usr/local/lib/ozpanel/el/sdk" if EDITION == "el" else "/usr/local/lib/ozpanel/sdk")


def marker(aid_val) -> str:
    return f"# OZ SDK {'EL' if EDITION == 'el' else 'APT'} managed launcher {addon_id(aid_val)}"


def confirm_required(flag: bool) -> None:
    if not flag:
        raise ValueError("Mutation requires --confirm; hooks execute with your current privileges")


@contextlib.contextmanager
def state_lock(root: Path, aid=None, shared: bool = False):
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if root.is_symlink():
        raise ValueError("Refuse symlink state root")
    name = f".sdk-{EDITION}-addon-{addon_id(aid)}.lock" if aid is not None else f".sdk-{EDITION}.lock"
    fd = os.open(root / name, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a") as fh:
        if fcntl:
            fcntl.flock(fh, fcntl.LOCK_SH if shared else fcntl.LOCK_EX)
        yield


def platform_check(m: dict, root=None) -> None:
    arch_map = {"amd64": "x86_64", "arm64": "aarch64"}
    norm_arches = {arch_map.get(x, x) for x in m["architectures"]}
    cur_arch = arch_map.get(platform.machine(), platform.machine())
    if "any" not in norm_arches and cur_arch not in norm_arches:
        raise ValueError(f"CPU architecture mismatch: addon={sorted(norm_arches)}, host={cur_arch}")
    osr = os_release()
    distro = osr.get("ID", "")
    ver = osr.get("VERSION_ID", "")
    major = ver.split(".")[0]
    if EDITION == "universal":
        allowed = f"{distro}:{ver}" in PLATFORM_MATRIX or f"{distro}:{major}" in PLATFORM_MATRIX
    elif EDITION == "el":
        allowed = distro in ("rocky", "almalinux") and major in ("8", "9", "10")
    else:
        allowed = (distro == "ubuntu" and ver in ("18.04", "20.04", "22.04", "24.04", "24.10", "25.04", "25.10", "26.04")) or (
            distro == "debian" and major in ("10", "11", "12", "13", "14")
        )
    if not allowed:
        raise ValueError("Unsupported OS for SDK edition " + EDITION)
    declared = m.get("platforms", [])
    if declared and f"{distro}:{ver}" not in declared and f"{distro}:{major}" not in declared:
        raise ValueError("Addon does not declare support for this OS release")
    actual = PANEL
    if root is not None and (Path(root) / "version.json").is_file():
        doc = load_json(Path(root) / "version.json")
        actual = doc.get("version") if isinstance(doc, dict) else None
        if not isinstance(actual, str) or not re.fullmatch(r"\d+\.\d+\.\d+", actual):
            raise ValueError("Invalid installed panel version registry")
    if tuple(map(int, m["min_panel_version"].split("."))) > tuple(map(int, actual.split("."))):
        raise ValueError(f"Installed panel version {actual} is older than required {m['min_panel_version']}")


def registry(root: Path) -> dict:
    p = no_symlinks(root / f"sdk-{EDITION}-registry.json")
    val = load_json(p, {})
    if not isinstance(val, dict) or any(not isinstance(k, str) or not k.isdigit() or not isinstance(v, dict) for k, v in val.items()):
        raise ValueError("Invalid SDK registry")
    return val


def save_registry(root: Path, reg: dict) -> None:
    atomic_write(root / f"sdk-{EDITION}-registry.json", canonical(reg), 0o600)


def release_integrity(root: Path, aid_val, version: str):
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid registered release version")
    rel = no_symlinks(root / "sdk-releases" / addon_id(aid_val) / version)
    m = check_manifest(load_json(rel / "manifest.json"), packed=True)
    if addon_id(m["id"]) != addon_id(aid_val) or m["version"] != version:
        raise ValueError("Registered release identity mismatch")
    for name, digest in m["files"].items():
        fp = no_symlinks(rel / safe_name(name))
        if not fp.is_file() or hashlib.sha256(fp.read_bytes()).hexdigest() != digest:
            raise ValueError("Installed file modified: " + name)
    return rel, m


def current_release(root: Path, aid_val):
    reg = registry(root)
    row = reg.get(addon_id(aid_val))
    if not isinstance(row, dict):
        raise ValueError("Addon not installed: " + str(aid_val))
    rel, m = release_integrity(root, aid_val, row.get("version"))
    if row.get("publisher") != m["publisher"]:
        raise ValueError("Registered publisher mismatch")
    return reg, row, rel, m


def env_for(root: Path, release: Path, m: dict, extra=None) -> dict:
    env = dict(os.environ)
    env.update(
        OZ_SDK_CLI=str(SDK_ROOT / "ozsdk.py"),
        OZ_SDK_VERSION=VERSION,
        OZ_PANEL_BASELINE=PANEL,
        OZ_OZONFS_VERSION=OZONFS_VERSION,
        OZ_SHIELD_ENGINE=SHIELD_ENGINE,
        OZON_ROOT_DIR=str(root),
        OZON_ADDON_DIR=str(root / "addons"),
        OZ_SDK_RELEASE=str(release),
        OZ_ADDON_ID=str(m["id"]),
        OZ_ADDON_DATA=str(root / "addon-data" / str(m["id"])),
        OZ_ADDON_VERSION=m["version"],
        OZON_LICENSE_FILE=str(root / "addons" / f"license_{m['id']}.key"),
    )
    if extra:
        env.update(extra)
    return env


def invoke_hook(root: Path, release: Path, m: dict, hook: str, extra_env=None) -> int:
    entry = m["entrypoint"] if hook == "run" else m.get("hooks", {}).get(hook)
    if not entry:
        return 0
    ep = release / safe_name(entry)
    if ep.suffix == ".sh":
        cmd = ["bash", str(ep)]
    elif ep.suffix == ".py":
        cmd = ["python3", str(ep)]
    elif ep.suffix in (".mjs", ".js"):
        cmd = ["node", str(ep)]
    else:
        cmd = [str(ep)]
    return subprocess.run(cmd, cwd=release, env=env_for(root, release, m, extra=extra_env), timeout=None if hook == "run" else 300).returncode


def legacy_launcher(root: Path, aid_val, version: str) -> None:
    aid = addon_id(aid_val)
    path = no_symlinks(root / "addons" / f"addon_{aid}.sh")
    if path.exists() and marker(aid) not in path.read_text(encoding="utf-8", errors="ignore"):
        raise ValueError("Legacy addon ID already used")
    rt_cli = runtime_path() / "ozsdk.py"
    if not rt_cli.is_file():
        raise ValueError("Run ozsdk.py runtime-install --confirm before --legacy")
    body = f"#!/usr/bin/env bash\n{marker(aid)}\nexec /usr/bin/python3 {shlex.quote(str(rt_cli))} --root {shlex.quote(str(root))} run {aid}\n"
    atomic_write(path, body, 0o700)
    atomic_write(root / "addons" / f"addon_{aid}.version", version + "\n", 0o600)


def commit_row(root: Path, aid: str, row) -> None:
    with state_lock(root):
        reg = registry(root)
        if row is None:
            reg.pop(aid, None)
        else:
            reg[aid] = row
        save_registry(root, reg)


def install_archive(archive_path, root: Path, confirm: bool = False, allow_unsigned: bool = False, legacy: bool = False) -> str:
    m, data = unpack_archive(archive_path)
    confirm_required(confirm)
    platform_check(m, root)
    aid = addon_id(m["id"])
    with state_lock(root, aid):
        check_trust(m, data, root, unsigned=allow_unsigned)
        reg = registry(root)
        old = reg.get(aid)
        if old and old["publisher"] != m["publisher"]:
            raise ValueError("Publisher mismatch with installed addon")
        dest = no_symlinks(root / "sdk-releases" / aid / m["version"])
        launcher = no_symlinks(root / "addons" / f"addon_{aid}.sh")
        if (old and old.get("version") == m["version"]) or dest.exists():
            raise ValueError("Version already installed; bump manifest version")
        use_legacy = legacy or (launcher.is_file() and marker(aid) in launcher.read_text(encoding="utf-8", errors="ignore"))
        if use_legacy:
            if not (runtime_path() / "ozsdk.py").is_file():
                raise ValueError("Run ozsdk.py runtime-install --confirm before --legacy")
            if launcher.exists() and marker(aid) not in launcher.read_text(encoding="utf-8", errors="ignore"):
                raise ValueError("Legacy addon ID already used")
        dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        stage = Path(tempfile.mkdtemp(dir=dest.parent, prefix=".staging-"))
        try:
            executables = {m["entrypoint"]} | set(m.get("hooks", {}).values())
            for name, content in data.items():
                mode = 0o700 if (name in executables or name.endswith(".sh")) else 0o600
                atomic_write(stage / name, content, mode)
            no_symlinks(root / "addon-data" / aid).mkdir(parents=True, exist_ok=True, mode=0o700)
            if invoke_hook(root, stage, m, "upgrade" if old else "install") != 0:
                raise ValueError("Install/upgrade hook failed; prior release retained")
            if invoke_hook(root, stage, m, "health") != 0:
                raise ValueError("Health hook failed; prior release retained")
            for name, content in data.items():
                cand = no_symlinks(stage / name)
                if not cand.is_file() or cand.read_bytes() != content:
                    raise ValueError("Hook modified immutable release payload: " + name)
            os.replace(stage, dest)
            row = {"version": m["version"], "publisher": m["publisher"], "previous": old["version"] if old else None, "installed_at": int(time.time())}
            try:
                if use_legacy:
                    legacy_launcher(root, aid, m["version"])
                commit_row(root, aid, row)
            except Exception:
                shutil.rmtree(dest, ignore_errors=True)
                if old and use_legacy:
                    legacy_launcher(root, aid, old["version"])
                elif use_legacy:
                    launcher.unlink(missing_ok=True)
                    (root / "addons" / f"addon_{aid}.version").unlink(missing_ok=True)
                raise
        finally:
            if stage.exists():
                shutil.rmtree(stage, ignore_errors=True)
    return aid


def run_lifecycle(command: str, aid_val, root: Path, confirm: bool = False, purge_data: bool = False) -> int:
    aid = addon_id(aid_val)
    if command in ("rollback", "remove"):
        confirm_required(confirm)
    with state_lock(root, aid, shared=command in ("run", "health")):
        _, row, rel, m = current_release(root, aid)
        platform_check(m, root)
        if command in ("run", "health"):
            return invoke_hook(root, rel, m, command)
        if command == "rollback":
            if not row.get("previous"):
                raise ValueError("No previous release available")
            prev, pm = release_integrity(root, aid, row["previous"])
            platform_check(pm, root)
            if pm["publisher"] != m["publisher"]:
                raise ValueError("Previous publisher mismatch")
            if invoke_hook(root, prev, pm, "rollback") or invoke_hook(root, prev, pm, "health"):
                raise ValueError("Rollback/health hook failed")
            row["version"], row["previous"] = row["previous"], row["version"]
            launcher = root / "addons" / f"addon_{aid}.sh"
            if launcher.is_file() and marker(aid) in launcher.read_text(encoding="utf-8", errors="ignore"):
                legacy_launcher(root, aid, row["version"])
            commit_row(root, aid, row)
            return 0
        if command == "remove":
            if invoke_hook(root, rel, m, "uninstall") != 0:
                raise ValueError("Uninstall hook failed; registry retained")
            release_root = no_symlinks(root / "sdk-releases" / aid)
            retired = release_root.with_name(f".retired-{aid}-{time.time_ns()}")
            os.replace(release_root, retired)
            try:
                commit_row(root, aid, None)
            except Exception:
                os.replace(retired, release_root)
                raise
            launcher = no_symlinks(root / "addons" / f"addon_{aid}.sh")
            if launcher.is_file() and marker(aid) in launcher.read_text(encoding="utf-8", errors="ignore"):
                launcher.unlink(missing_ok=True)
                (root / "addons" / f"addon_{aid}.version").unlink(missing_ok=True)
            shutil.rmtree(retired)
            if purge_data:
                data_dir = no_symlinks(root / "addon-data" / aid)
                if data_dir.exists():
                    shutil.rmtree(data_dir)
            return 0
    raise ValueError("Unknown lifecycle command: " + command)


def dev_run(project_dir, gui: bool = False, action_key: str = "1", hook: str = "run") -> int:
    """Run an addon project directly inside an isolated temporary sandbox (no root required)."""
    root = Path(project_dir).resolve()
    m, _ = project_files(root)
    with tempfile.TemporaryDirectory(prefix="ozsdk-devrun-") as tmp:
        sb = Path(tmp) / "ozon"
        (sb / "addon-data" / str(m["id"])).mkdir(parents=True, mode=0o700)
        extra = {"OZ_ACTION_KEY": str(action_key)}
        if gui:
            extra["OZ_GUI_FORM"] = "1"
        return invoke_hook(sb, root, m, hook, extra_env=extra)


def trust_publisher(root: Path, publisher_name: str, pub_key_path, confirm: bool = False) -> str:
    confirm_required(confirm)
    pub = slug(publisher_name)
    key_bytes = verify_ed25519_public_pem(pub_key_path)
    dest = no_symlinks(root / "sdk-trust" / pub / "public.pem")
    with state_lock(root):
        if dest.exists() and dest.read_bytes() != key_bytes:
            raise ValueError("Trust key already exists for publisher; rotate manually")
        atomic_write(dest, key_bytes, 0o644)
    return hashlib.sha256(key_bytes).hexdigest()


def runtime_install(root: Path, confirm: bool = False) -> Path:
    """Install ozsdk.py, ozsdk_pkg/*.py, and lib/ozaddon.* into /usr/local/lib/ozpanel/sdk/."""
    confirm_required(confirm)
    if os.geteuid() != 0:
        raise ValueError("runtime-install requires root")
    platform_check({"architectures": ["any"], "min_panel_version": PANEL}, root)
    dest = no_symlinks(runtime_path())
    (dest / "ozsdk_pkg").mkdir(parents=True, exist_ok=True, mode=0o755)
    (dest / "lib").mkdir(parents=True, exist_ok=True, mode=0o755)
    with state_lock(root):
        sources = [SDK_ROOT / "ozsdk.py"]
        sources += sorted((SDK_ROOT / "ozsdk_pkg").glob("*.py"))
        sources += sorted(p for p in (SDK_ROOT / "lib").iterdir() if p.is_file() and p.name.startswith("ozaddon."))
        for src in sources:
            rel = src.relative_to(SDK_ROOT)
            target = dest / rel
            raw = src.read_bytes()
            if target.exists() and target.read_bytes() != raw:
                atomic_write(str(target) + ".before-sdk-update", target.read_bytes(), 0o600)
            atomic_write(target, raw, 0o755 if src.name == "ozsdk.py" else 0o644)
    return dest / "ozsdk.py"


def init_project(target_dir, aid_val, publisher_name: str, name: str = "OZ Native Addon", category: str = "security", template: str = "standard") -> Path:
    root = Path(target_dir)
    if root.exists() and any(root.iterdir()):
        raise ValueError("Project directory must be empty")
    if category not in VALID_CATEGORIES:
        raise ValueError("Invalid category: " + category)
    if template not in ("standard", "mcp", "paas", "python", "node"):
        raise ValueError("Invalid template. Choose: standard, mcp, paas, python, node")

    pub = slug(publisher_name)
    aid = int(addon_id(aid_val))
    short_slug = re.sub(r"[^a-z0-9_]", "_", pub.replace("-", "_"))[:20]

    manifest = {
        "schema": 1,
        "id": aid,
        "publisher": pub,
        "name": name,
        "version": "1.0.0",
        "min_panel_version": PANEL,
        "category": "mcp" if template == "mcp" else ("paas" if template == "paas" else category),
        "editions": ["freeware", "freemium", "enterprise"],
        "iam_scopes": {"required_features": [15], "allow_destructive": False, "scopes": ["system.read"]},
        "entrypoint": "bin/main.sh",
        "architectures": ["any"],
        "permissions": ["system.read"],
        "hooks": {h: f"hooks/{h}.sh" for h in ("install", "upgrade", "health", "rollback", "uninstall")},
        "locales": {"vi": "locales/vi.json", "en": "locales/en.json"},
        "gui_workbench": {
            "actions": [
                {"key": "1", "label": "Kiểm tra trạng thái hệ thống & OZV10-QuantumGuard"},
                {"key": "2", "label": "Lưu cấu hình an toàn (chmod 600)"},
            ]
        },
    }

    if template == "mcp":
        manifest["permissions"] = ["system.read", "ai.read", "mcp.use"]
        manifest["iam_scopes"] = {"required_features": [15, 31], "allow_destructive": False, "scopes": ["system.read", "mcp.use"]}
        manifest["api_routes"] = {
            f"addon_{short_slug}": {
                "status": {"method": "GET", "permission": "system.read", "confirm": False, "desc": f"Status endpoint for {name}"}
            }
        }
        manifest["mcp_tools"] = [
            {
                "name": f"oz_addon_{short_slug}_status",
                "title": f"{name} Status",
                "description": f"Return live health and OS metadata from {name}.",
                "action_key": "1",
                "resource": f"addon_{short_slug}",
                "action": "status",
                "permission": "system.read",
                "read_only": True,
                "destructive": False,
                "idempotent": True,
                "input_schema": {"type": "object", "properties": {}},
            }
        ]
    elif template == "paas":
        manifest["permissions"] = ["system.read", "hosting.read", "database.read", "cache.read"]
        manifest["iam_scopes"] = {"required_features": [4, 14, 15, 19], "allow_destructive": False, "scopes": ["hosting.read", "database.read", "cache.read"]}
        manifest["gui_workbench"]["actions"].append({"key": "3", "label": "Kiểm tra trạng thái PaaS / Redis / DB"})

    atomic_write(root / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", 0o644)
    atomic_write(root / "locales/vi.json", json.dumps({"title": f"{name} (OZPanel v10.0.0 · SDK 6.0.0)", "status": "Sẵn sàng", "os": "Kiểm tra hệ điều hành", "back": "Quay lại OZPanel"}, indent=2, ensure_ascii=False) + "\n", 0o644)
    atomic_write(root / "locales/en.json", json.dumps({"title": f"{name} (OZPanel v10.0.0 · SDK 6.0.0)", "status": "Ready", "os": "Inspect OS metadata", "back": "Return to OZPanel"}, indent=2) + "\n", 0o644)

    if template == "python":
        manifest["entrypoint"] = "bin/main.py"
        atomic_write(root / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", 0o644)
        atomic_write(
            root / "bin/main.py",
            "#!/usr/bin/env python3\nimport json, os, sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(os.environ['OZ_SDK_RELEASE']) / 'lib'))\nimport ozaddon\nctx = ozaddon.Context()\nprint(json.dumps({'ok': True, 'addon': ctx.id, 'sdk': ozaddon.SDK_VERSION, 'gui': ctx.is_gui_form()}, ensure_ascii=False))\n",
            0o700,
        )
    elif template == "node":
        manifest["entrypoint"] = "bin/main.mjs"
        atomic_write(root / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", 0o644)
        atomic_write(
            root / "bin/main.mjs",
            "#!/usr/bin/env node\nconsole.log(JSON.stringify({ ok: true, addon: process.env.OZ_ADDON_ID, sdk: '6.0.0', gui: process.env.OZ_GUI_FORM === '1' }));\n",
            0o700,
        )
    else:
        main_sh = (
            "#!/usr/bin/env bash\nset -Eeuo pipefail\n"
            'source "${OZ_SDK_RELEASE:?}/lib/ozaddon.sh"\n'
            '_act="${OZ_ACTION_KEY:-1}"\n'
            'case "$_act" in\n'
            '  1) oz_os ;;\n'
            '  2) printf \'"ok"\' | oz_set status && oz_get status ;;\n'
            '  3) oz_health_json ;;\n'
            '  *) printf "Unknown action key: %s\\n" "$_act" >&2; exit 1 ;;\n'
            'esac\n'
        )
        atomic_write(root / "bin/main.sh", main_sh, 0o700)

    for hk in manifest["hooks"].values():
        atomic_write(root / hk, "#!/usr/bin/env bash\nset -Eeuo pipefail\nexit 0\n", 0o700)

    lib_dest = root / "lib"
    lib_dest.mkdir(parents=True, exist_ok=True)
    for src in (SDK_ROOT / "lib").iterdir():
        if src.is_file() and src.name.startswith("ozaddon."):
            shutil.copy2(src, lib_dest / src.name)
    return root
