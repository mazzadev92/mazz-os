#!/usr/bin/env python3
"""MAZZ OS repository linter (zero third-party dependencies).

Checks enforced:
1. Required repository structure (per CAHIER_DES_CHARGES.md section 10.1 & Phase 0).
2. No tracked file > 5 MiB unless explicitly listed in docs/DECLARED_LARGE_ASSETS.txt.
3. Strict LF line endings (no CRLF) on all Linux/CI scripts, configs, YAML, Makefile, live-build files.
4. Zero secrets or private GPG/SSH keys (both filename patterns and content signatures).
5. Syntax validation for Python (*.py), JSON (*.json), shell scripts (*.sh via bash -n), YAML (if PyYAML installed).
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MiB

REQUIRED_FILES = [
    "CAHIER_DES_CHARGES.md",
    "AGENTS.md",
    "README.md",
    "LICENSES.md",
    "NOTICE",
    ".gitignore",
    ".gitattributes",
    "Makefile",
    "docs/ARCHITECTURE.md",
    "docs/PACKAGE_DECISIONS.md",
    "docs/VIRTUALBOX_CHECKLIST.md",
    "scripts/lint.py",
    "scripts/iso-local.sh",
    "scripts/build-assets.sh",
    "scripts/vm-test.sh",
    "scripts/vm-test.ps1",
]

REQUIRED_DIRS = [
    ".github/workflows",
    "iso-config/auto",
    "iso-config/config/package-lists",
    "iso-config/config/includes.chroot",
    "iso-config/config/hooks/normal",
    "iso-config/config/bootloaders",
    "packages/mazz-artwork",
    "packages/mazz-desktop-config",
    "packages/mazz-core-cli",
    "packages/mazz-forge",
    "packages/mazz-tessera",
    "packages/meta",
    "labs",
    "assets-pipeline",
    "scripts",
    "docs",
    "reports",
]

BINARY_EXTENSIONS = {
    ".png", ".webp", ".jpg", ".jpeg", ".ico", ".woff2", ".ttf", ".otf",
    ".ogg", ".mp4", ".glb", ".deb", ".iso", ".img", ".vdi", ".gz", ".xz", ".zst", ".zip",
}

LF_EXTENSIONS = {
    ".sh", ".bash", ".zsh", ".py", ".mjs", ".js", ".ts", ".json", ".yml", ".yaml",
    ".toml", ".ini", ".conf", ".cfg", ".list", ".service", ".timer", ".desktop",
    ".qml", ".css", ".svg", ".md", ".mk", ".chroot", ".binary", ".hook",
}

LF_EXACT_NAMES = {
    "Makefile", "Dockerfile", "Containerfile", "control", "rules", "changelog",
    "postinst", "prerm", "postrm", ".gitignore", ".gitattributes", "NOTICE",
}

LF_DIR_PREFIXES = (
    "iso-config/",
    "packages/",
    "labs/",
    "scripts/",
    "assets-pipeline/",
    ".github/",
)

FORBIDDEN_SECRET_NAMES = {
    ".env", "secring.gpg", "trustdb.gpg", "id_rsa", "id_ed25519",
}

FORBIDDEN_SECRET_PREFIXES = (
    ".env.", "id_rsa.", "id_ed25519.",
)

FORBIDDEN_SECRET_SUFFIXES = (
    ".key", ".pem", ".p12", ".pfx", ".gpg", ".pgp", ".sec",
)

# Constructed dynamically so lint.py does not false-positive on its own source.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "Private key block (PEM/OpenSSH/PGP)",
        re.compile(
            "-----" + "BEGIN " + r"(?:RSA |DSA |EC |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY" + "(?: BLOCK)?-----"
        ),
    ),
    (
        "GitHub personal access token",
        re.compile(r"\b(?:gh" + r"p_|gh" + r"o_|gh" + r"u_|gh" + r"s_|github_" + r"pat_)[A-Za-z0-9_]{20,}\b"),
    ),
    (
        "AWS access key ID",
        re.compile(r"\bAK" + r"IA[0-9A-Z]{16}\b"),
    ),
    (
        "OpenAI/Anthropic style secret key",
        re.compile(r"\bsk" + r"-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}\b"),
    ),
    (
        "Slack token",
        re.compile(r"\bxo" + r"x[baprs]-[A-Za-z0-9-]{10,}\b"),
    ),
    (
        "Windows user profile path leak",
        re.compile(r"(?:[A-Za-z]:[\\/]|/mnt/[a-z]/)Us" + r"ers[\\/][A-Za-z0-9._-]+", re.IGNORECASE),
    ),
    (
        "Hardware MAC address leak",
        re.compile(r"(?<![0-9A-Fa-f:])(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}(?![0-9A-Fa-f:])"),
    ),
]


def load_declared_large_assets() -> set[str]:
    allowlist_file = ROOT / "docs" / "DECLARED_LARGE_ASSETS.txt"
    if not allowlist_file.exists():
        return set()
    entries: set[str] = set()
    for raw in allowlist_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            entries.add(line.replace("\\", "/"))
    return entries


def list_repo_files() -> tuple[list[str], str]:
    git_dir = ROOT / ".git"
    if git_dir.exists() and shutil.which("git"):
        res = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
            capture_output=True,
            check=False,
        )
        if res.returncode == 0:
            files = [p.decode("utf-8", errors="replace") for p in res.stdout.split(b"\x00") if p]
            if files:
                return sorted(set(files)), "git ls-files (cached+untracked)"

    ignored_roots = {".git", "releases", "build", "out", "dist", "node_modules", "__pycache__"}
    files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ignored_roots]
        for fname in filenames:
            full = Path(dirpath) / fname
            files.append(full.relative_to(ROOT).as_posix())
    return sorted(files), "filesystem walk"


def requires_lf(rel_path: str) -> bool:
    p = Path(rel_path)
    ext = p.suffix.lower()
    if ext == ".ps1" or ext in BINARY_EXTENSIONS:
        return False
    if p.name in LF_EXACT_NAMES or ext in LF_EXTENSIONS:
        return True
    if any(rel_path.startswith(prefix) for prefix in LF_DIR_PREFIXES):
        return True
    return False


def main() -> int:
    errors: list[str] = []
    notes: list[str] = []

    # 1. Required structure
    for rel_file in REQUIRED_FILES:
        if not (ROOT / rel_file).is_file():
            errors.append(f"[STRUCTURE] Fichier requis manquant : {rel_file}")
    for rel_dir in REQUIRED_DIRS:
        if not (ROOT / rel_dir).is_dir():
            errors.append(f"[STRUCTURE] Dossier requis manquant : {rel_dir}")

    files, source_mode = list_repo_files()
    declared_large = load_declared_large_assets()

    lf_checked = 0
    secret_checked = 0
    py_checked = 0
    sh_checked = 0
    json_checked = 0
    yaml_checked = 0

    bash_bin = shutil.which("bash")
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None

    for rel in files:
        full = ROOT / rel
        if not full.is_file():
            continue

        # 2. Size check (<= 5 MiB unless declared)
        size = full.stat().st_size
        if size > MAX_FILE_BYTES and rel not in declared_large:
            size_mb = size / (1024 * 1024)
            errors.append(f"[TAILLE] Fichier > 5 Mo non declare : {rel} ({size_mb:.2f} Mo)")

        # 4a. Secret / GPG filename check
        p = Path(rel)
        name_lower = p.name.lower()
        parts_lower = {part.lower() for part in p.parts}
        if (
            name_lower in FORBIDDEN_SECRET_NAMES
            or any(name_lower.startswith(pref) for pref in FORBIDDEN_SECRET_PREFIXES)
            or any(name_lower.endswith(suf) for suf in FORBIDDEN_SECRET_SUFFIXES)
            or "private-keys-v1.d" in parts_lower
        ):
            errors.append(f"[SECRET] Fichier secret/cle interdit versionne : {rel}")

        ext = p.suffix.lower()
        raw = full.read_bytes()

        # 3. LF check
        if requires_lf(rel):
            lf_checked += 1
            if b"\r\n" in raw:
                errors.append(f"[EOL] Fin de ligne CRLF detectee (LF requis) : {rel}")

        # Skip binary files for text scanning / syntax parsing
        if ext in BINARY_EXTENSIONS or b"\x00" in raw:
            continue

        text = raw.decode("utf-8", errors="replace")

        # 4b. Secret content scan
        secret_checked += 1
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"[SECRET] Motif sensible detecte ({label}) dans : {rel}")

        # 5. Syntax checks
        if ext == ".py":
            py_checked += 1
            try:
                ast.parse(text, filename=rel)
            except SyntaxError as exc:
                errors.append(f"[PYTHON] Erreur de syntaxe dans {rel}:{exc.lineno}: {exc.msg}")
        elif ext in {".sh", ".bash"} or rel.endswith(".hook.chroot") or rel == "iso-config/auto/config":
            if bash_bin:
                sh_checked += 1
                res = subprocess.run(
                    [bash_bin, "-n", rel],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if res.returncode != 0:
                    errors.append(f"[SHELL] bash -n a echoue sur {rel} : {res.stderr.strip()}")
            else:
                notes.append(f"bash introuvable dans PATH : verification bash -n ignoree pour {rel}")
        elif ext == ".json":
            json_checked += 1
            try:
                json.loads(text)
            except json.JSONDecodeError as exc:
                errors.append(f"[JSON] JSON invalide dans {rel}: {exc}")
        elif ext in {".yml", ".yaml"} or (
            ext == ".conf" and rel.startswith("iso-config/config/includes.chroot/etc/calamares/")
        ):
            if yaml is not None:
                yaml_checked += 1
                try:
                    yaml.safe_load(text)
                except Exception as exc:
                    errors.append(f"[YAML] YAML invalide dans {rel}: {exc}")
            else:
                notes.append(f"PyYAML absent : verification syntaxique YAML ignoree pour {rel}")

    print("=== MAZZ OS — make lint ===")
    print(f"Source des fichiers   : {source_mode} ({len(files)} fichiers)")
    print(f"Structure verifiee    : {len(REQUIRED_FILES)} fichiers + {len(REQUIRED_DIRS)} dossiers")
    print(f"Fins de ligne LF      : {lf_checked} fichiers controles")
    print(f"Scan secrets / cles   : {secret_checked} fichiers texte + noms controles")
    print(f"Syntaxe               : {py_checked} .py | {sh_checked} .sh | {json_checked} .json | {yaml_checked} .yml/.yaml")

    for note in sorted(set(notes)):
        print(f"[NOTE] {note}")

    if errors:
        print(f"\nECHEC LINT ({len(errors)} erreur(s)) :")
        for err in errors:
            print(f"  - {err}")
        return 1

    # 6. Branding & WCAG repo gate (Avenant 4)
    scan_script = ROOT / "scripts" / "scan-branding.py"
    if scan_script.is_file():
        sres = subprocess.run(
            [sys.executable, str(scan_script), "--repo", str(ROOT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if sres.stdout.strip():
            print(sres.stdout.strip())
        if sres.returncode != 0:
            print(sres.stderr.strip(), file=sys.stderr)
            return 1

    print("\nOK — Tous les controles lint sont verts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
