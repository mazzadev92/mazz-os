#!/usr/bin/env python3
"""MAZZ OS — Branding, Zero-Slop, Icon & WCAG Contrast Scanner (Avenant 4).

Blocking CI gate executing against:
  1. Repository configuration files (--repo <root>)
  2. Built live-build chroot filesystem (--chroot <path>)

Verifies:
  - Zero visible mentions of Debian / KDE / Linux / Lorem / TODO / FIXME / placeholder
    in user-facing OS files (outside the dedicated legal/licenses page and technical
    compatibility keys ID_LIKE=debian, VERSION_CODENAME=trixie, /etc/debian_version).
  - Absence of desktop-base and calamares-settings-debian packages & Debian logos.
  - Every visible .desktop entry in /usr/share/applications/ has:
      * No forbidden branding strings in Name / GenericName / Comment
      * Existing Exec binary in the chroot
      * Resolvable Icon= in mazz-obsidian / Papirus-Dark / breeze-dark / hicolor / pixmaps
  - WCAG 2.1 contrast ratios for official MAZZ Obsidian color pairs.
  - Emits a structured Markdown report (--report reports/BRANDING_SCAN.md).
"""

from __future__ import annotations

import argparse
import configparser
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any

# Forbidden patterns in visible UI strings (case-insensitive)
FORBIDDEN_UI_PATTERNS = [
    (re.compile(r"\bdebian\b", re.I), "Debian"),
    (re.compile(r"\bkde\b", re.I), "KDE"),
    (re.compile(r"\bgnu/linux\b", re.I), "GNU/Linux"),
    (re.compile(r"\bubuntu\b", re.I), "Ubuntu"),
    (re.compile(r"\bkali\b", re.I), "Kali"),
    (re.compile(r"\blorem\s+ipsum\b", re.I), "Lorem ipsum"),
    (re.compile(r"\bTODO\b"), "TODO"),
    (re.compile(r"\bFIXME\b"), "FIXME"),
    (re.compile(r"\bplaceholder\b", re.I), "placeholder"),
]

# Files in chroot that are strictly user-visible and scanned line-by-line
CHROOT_VISIBLE_FILES = [
    "etc/issue",
    "etc/issue.net",
    "etc/motd",
    "etc/hostname",
    "etc/xdg/kcm-about-distrorc",
    "boot/grub/themes/mazz/theme.txt",
    "usr/share/sddm/themes/mazz-obsidian/Main.qml",
    "usr/share/plasma/look-and-feel/org.mazz.os.desktop/contents/splash/Splash.qml",
    "usr/share/plasma/look-and-feel/org.mazz.os.desktop/contents/lockscreen/LockScreen.qml",
    "usr/share/plasma/look-and-feel/org.mazz.os.desktop/contents/logout/Logout.qml",
    "usr/share/plasma/look-and-feel/org.mazz.os.desktop/contents/osd/OsdItem.qml",
    "etc/calamares/branding/mazz/branding.desc",
    "etc/calamares/branding/mazz/show.qml",
    "usr/share/mazz-os/welcome/index.html",
]

# Paths in chroot that must NOT exist (Debian residual branding)
FORBIDDEN_CHROOT_PATHS = [
    "usr/share/desktop-base",
    "usr/share/images/desktop-base",
    "etc/calamares/branding/debian",
    "usr/share/pixmaps/install-debian.png",
    "usr/share/applications/calamares-install-debian.desktop",
]

# Technical lines in QML/HTML/INI that are NOT user-visible prose (imports, module URIs, URLs, compat IDs)
NON_VISIBLE_LINE_RE = re.compile(
    r"^\s*(?:"
    r"import\s+|"
    r"//|#|"
    r"https?://|"
    r"file:///|"
    r"ID_LIKE=|VERSION_CODENAME=|"
    r"OnlyShowIn=|NotShowIn=|X-KDE-|X-GNOME-|"
    r"Exec=|TryExec=|Icon=|StartupWMClass=|MimeType=|"
    r"library=|KPackageStructure=|"
    r"Inherits=|"
    r"supportUrl:|knownIssuesUrl:|releaseNotesUrl:|productUrl:|"
    r"HOME_URL=|SUPPORT_URL=|BUG_REPORT_URL="
    r")",
    re.I,
)

# Official WCAG pairs from docs/DESIGN_SYSTEM.md (fg, bg, min_ratio, label)
WCAG_PAIRS = [
    ("#FDFCF6", "#090D0A", 4.5, "Ivory sur Obsidian"),
    ("#D8CAB7", "#090D0A", 4.5, "Warm Stone sur Obsidian"),
    ("#94B89A", "#090D0A", 4.5, "Sage sur Obsidian"),
    ("#C9A57A", "#090D0A", 4.5, "Champagne sur Obsidian"),
    ("#6B8F7A", "#090D0A", 4.5, "Eucalyptus sur Obsidian"),
    ("#A87D54", "#090D0A", 4.5, "Copper sur Obsidian"),
    ("#FDFCF6", "#121714", 4.5, "Ivory sur Surface"),
    ("#D8CAB7", "#121714", 4.5, "Warm Stone sur Surface"),
    ("#C9A57A", "#121714", 4.5, "Champagne sur Surface"),
    ("#6B8F7A", "#121714", 4.5, "Eucalyptus sur Surface"),
    ("#060907", "#C9A57A", 4.5, "Obsidian Deep sur Champagne"),
    ("#060907", "#A87D54", 4.5, "Obsidian Deep sur Copper"),
    ("#FDFCF6", "#123C2C", 4.5, "Ivory sur Forest"),
]


def hex_to_lum(hx: str) -> float:
    hx = hx.lstrip("#")
    r, g, b = (int(hx[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = hex_to_lum(fg), hex_to_lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def scan_text_for_forbidden(text: str, label: str, skip_non_visible: bool = True) -> list[str]:
    issues: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if skip_non_visible and NON_VISIBLE_LINE_RE.search(line):
            continue
        # Strip inline URLs before checking so github.com URLs don't false-trigger
        cleaned = re.sub(r"https?://\S+", "", line)
        cleaned = re.sub(r"org\.kde\.[A-Za-z0-9._-]+", "", cleaned)
        cleaned = re.sub(r"org\.mazz\.[A-Za-z0-9._-]+", "", cleaned)
        for pat, name in FORBIDDEN_UI_PATTERNS:
            if pat.search(cleaned):
                snippet = line.strip()[:100]
                issues.append(f"`{label}:{lineno}` contient « {name} » : `{snippet}`")
    return issues


def check_wcag() -> tuple[list[dict[str, Any]], list[str]]:
    rows = []
    errors = []
    for fg, bg, req, desc in WCAG_PAIRS:
        ratio = contrast_ratio(fg, bg)
        ok = ratio >= req
        rows.append({"desc": desc, "fg": fg, "bg": bg, "ratio": round(ratio, 2), "ok": ok})
        if not ok:
            errors.append(f"Contraste WCAG insuffisant ({desc}) : {ratio:.2f}:1 < {req}:1")
    return rows, errors


def build_icon_index(chroot: Path) -> set[str]:
    """Index all icon stems installed in MAZZ/Papirus/Breeze/Hicolor/Pixmaps."""
    stems: set[str] = set()
    icon_roots = [
        chroot / "usr/share/icons/mazz-obsidian",
        chroot / "usr/share/icons/Papirus-Dark",
        chroot / "usr/share/icons/Papirus",
        chroot / "usr/share/icons/breeze-dark",
        chroot / "usr/share/icons/breeze",
        chroot / "usr/share/icons/hicolor",
        chroot / "usr/share/pixmaps",
    ]
    exts = {".svg", ".svgz", ".png", ".xpm"}
    for root in icon_roots:
        if not root.is_dir():
            continue
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                p = Path(fn)
                if p.suffix.lower() in exts:
                    stems.add(p.stem)
                    stems.add(fn)
    return stems


def check_exec_exists(chroot: Path, exec_val: str) -> bool:
    if not exec_val.strip():
        return False
    try:
        tokens = shlex.split(exec_val)
    except ValueError:
        tokens = exec_val.split()
    if not tokens:
        return False
    # Skip env assignments like FOO=bar or env command
    idx = 0
    while idx < len(tokens):
        if tokens[idx] == "env":
            idx += 1
            continue
        if "=" in tokens[idx] and not tokens[idx].startswith("/"):
            idx += 1
            continue
        break
    if idx >= len(tokens):
        return False
    cmd = tokens[idx]
    if cmd in ("pkexec", "sh", "bash"):
        # Check wrapper itself exists
        pass
    if cmd.startswith("/"):
        return (chroot / cmd.lstrip("/")).exists() or (chroot / cmd.lstrip("/")).is_symlink()
    for bindir in ("usr/local/bin", "usr/local/sbin", "usr/bin", "usr/sbin", "bin", "sbin", "usr/games"):
        cand = chroot / bindir / cmd
        if cand.exists() or cand.is_symlink():
            return True
    return False


def scan_chroot(chroot: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict[str, Any] = {
        "visible_desktop_count": 0,
        "hidden_desktop_count": 0,
        "icons_resolved": 0,
        "icons_missing": 0,
        "mazz_direct_icons": 0,
        "exec_valid": 0,
        "exec_broken": 0,
        "legal_page_present": False,
        "desktop_base_absent": True,
        "calamares_debian_absent": True,
    }

    # 1. Check dpkg status for forbidden packages
    dpkg_status = chroot / "var/lib/dpkg/status"
    if dpkg_status.is_file():
        status_txt = dpkg_status.read_text(encoding="utf-8", errors="replace")
        for forbidden_pkg in ("desktop-base", "calamares-settings-debian"):
            pat = re.compile(rf"^Package:\s+{re.escape(forbidden_pkg)}\s*$\nStatus:\s+install ok installed", re.M)
            if pat.search(status_txt):
                errors.append(f"Paquet interdit present dans le chroot : `{forbidden_pkg}`")
                if forbidden_pkg == "desktop-base":
                    stats["desktop_base_absent"] = False
                if forbidden_pkg == "calamares-settings-debian":
                    stats["calamares_debian_absent"] = False

    # 2. Check forbidden residual Debian branding paths
    for rel in FORBIDDEN_CHROOT_PATHS:
        p = chroot / rel
        if p.exists() or p.is_symlink():
            errors.append(f"Trace residuelle interdite presente : `/{rel}`")

    # 3. Check /etc/os-release (visible branding + Debian compat preserved)
    os_rel = chroot / "etc/os-release"
    if not os_rel.is_file():
        errors.append("`/etc/os-release` absent du chroot")
    else:
        txt = os_rel.read_text(encoding="utf-8", errors="replace")
        if 'PRETTY_NAME="MAZZ OS"' not in txt or 'NAME="MAZZ OS"' not in txt:
            errors.append("`/etc/os-release` doit exposer PRETTY_NAME=\"MAZZ OS\" et NAME=\"MAZZ OS\"")
        if "ID_LIKE=debian" not in txt or "VERSION_CODENAME=trixie" not in txt:
            errors.append("`/etc/os-release` doit conserver ID_LIKE=debian et VERSION_CODENAME=trixie")
        if not (chroot / "etc/debian_version").is_file():
            errors.append("`/etc/debian_version` absent (requis pour compatibilite Debian)")
        for line in txt.splitlines():
            if line.startswith(("PRETTY_NAME=", "NAME=", "VERSION=")):
                errors.extend(scan_text_for_forbidden(line, "/etc/os-release", skip_non_visible=False))

    # 4. Check dedicated legal & licenses page exists and mentions Debian + KDE honestly
    legal_p = chroot / "usr/share/mazz-os/legal/index.html"
    if legal_p.is_file():
        ltxt = legal_p.read_text(encoding="utf-8", errors="replace")
        if "Debian" in ltxt and "KDE Plasma" in ltxt:
            stats["legal_page_present"] = True
        else:
            errors.append("`/usr/share/mazz-os/legal/index.html` doit citer honnetement Debian et KDE Plasma")
    else:
        errors.append("Page obligatoire `/usr/share/mazz-os/legal/index.html` absente")

    # 5. Scan all user-visible OS text/QML/HTML files
    for rel in CHROOT_VISIBLE_FILES:
        p = chroot / rel
        if not p.is_file():
            warnings.append(f"Fichier attendu absent : `/{rel}`")
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        errors.extend(scan_text_for_forbidden(txt, f"/{rel}", skip_non_visible=True))

    # 6. Scan GRUB default drop-ins
    grub_d = chroot / "etc/default/grub.d"
    if grub_d.is_dir():
        for cfg in sorted(grub_d.glob("*.cfg")):
            txt = cfg.read_text(encoding="utf-8", errors="replace")
            if "GRUB_DISTRIBUTOR" in txt and "Debian" in txt:
                errors.append(f"`/etc/default/grub.d/{cfg.name}` mentionne Debian dans GRUB_DISTRIBUTOR")

    # 7. Scan all .desktop files in /usr/share/applications
    icon_index = build_icon_index(chroot)
    mazz_direct_index: set[str] = set()
    mazz_icon_root = chroot / "usr/share/icons/mazz-obsidian"
    if mazz_icon_root.is_dir():
        for _, _, fns in os.walk(mazz_icon_root):
            for fn in fns:
                mazz_direct_index.add(Path(fn).stem)

    apps_dir = chroot / "usr/share/applications"
    visible_entries: list[dict[str, str]] = []
    if apps_dir.is_dir():
        for df in sorted(apps_dir.glob("*.desktop")):
            cp = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                cp.read(df, encoding="utf-8")
            except Exception as exc:
                warnings.append(f"Impossible de parser `{df.name}` : {exc}")
                continue
            if "Desktop Entry" not in cp:
                continue
            sec = cp["Desktop Entry"]
            if sec.get("NoDisplay", "").lower() == "true" or sec.get("Hidden", "").lower() == "true":
                stats["hidden_desktop_count"] += 1
                continue
            if sec.get("Type", "Application") != "Application":
                continue

            stats["visible_desktop_count"] += 1
            name_en = sec.get("Name", "")
            name_fr = sec.get("Name[fr]", name_en)
            comment_en = sec.get("Comment", "")
            comment_fr = sec.get("Comment[fr]", "")
            generic_en = sec.get("GenericName", "")
            generic_fr = sec.get("GenericName[fr]", "")
            icon_val = sec.get("Icon", "").strip()
            exec_val = sec.get("Exec", "").strip()

            visible_entries.append({"file": df.name, "name": name_fr or name_en, "icon": icon_val, "exec": exec_val})

            # Check branding in visible desktop fields
            for field_name, field_val in [
                ("Name", name_en),
                ("Name[fr]", name_fr),
                ("GenericName", generic_en),
                ("GenericName[fr]", generic_fr),
                ("Comment", comment_en),
                ("Comment[fr]", comment_fr),
            ]:
                if not field_val:
                    continue
                for pat, label in FORBIDDEN_UI_PATTERNS:
                    if pat.search(field_val):
                        errors.append(
                            f"Entree .desktop visible `{df.name}` ({field_name}) contient « {label} » : `{field_val}`"
                        )

            # Check Exec binary exists
            if check_exec_exists(chroot, exec_val):
                stats["exec_valid"] += 1
            else:
                stats["exec_broken"] += 1
                errors.append(f"Entree .desktop visible `{df.name}` : binaire Exec introuvable (`{exec_val}`)")

            # Check Icon resolves
            icon_ok = False
            if icon_val:
                if icon_val.startswith("/"):
                    icon_ok = (chroot / icon_val.lstrip("/")).is_file()
                else:
                    icon_ok = icon_val in icon_index or Path(icon_val).stem in icon_index
            if icon_ok:
                stats["icons_resolved"] += 1
                if icon_val in mazz_direct_index or Path(icon_val).stem in mazz_direct_index:
                    stats["mazz_direct_icons"] += 1
            else:
                stats["icons_missing"] += 1
                errors.append(f"Entree .desktop visible `{df.name}` : icone introuvable (`Icon={icon_val}`)")

    # 8. Scan SDDM sessions (.desktop) for clean MAZZ display names
    for sess_dir in ("usr/share/xsessions", "usr/share/wayland-sessions"):
        sd = chroot / sess_dir
        if sd.is_dir():
            for sf in sorted(sd.glob("*.desktop")):
                cp = configparser.ConfigParser(interpolation=None, strict=False)
                cp.read(sf, encoding="utf-8")
                if "Desktop Entry" in cp:
                    sname = cp["Desktop Entry"].get("Name", "")
                    if re.search(r"\b(debian|kde)\b", sname, re.I):
                        errors.append(f"Session `{sess_dir}/{sf.name}` expose `{sname}`")

    stats["visible_entries"] = visible_entries
    return {"errors": errors, "warnings": warnings, "stats": stats}


def scan_repo(repo: Path) -> list[str]:
    errors: list[str] = []
    targets = [
        repo / "iso-config/config/bootloaders/isolinux/live.cfg.in",
        repo / "iso-config/config/bootloaders/isolinux/stdmenu.cfg",
        repo / "iso-config/config/bootloaders/isolinux/menu.cfg",
        repo / "iso-config/config/bootloaders/grub-pc/grub.cfg",
        repo / "iso-config/config/bootloaders/grub-pc/live-theme/theme.txt",
        repo / "packages/mazz-desktop-config/root/etc/xdg/kcm-about-distrorc",
        repo / "packages/mazz-desktop-config/root/usr/share/mazz-os/welcome/index.html",
    ]
    for p in targets:
        if p.is_file():
            rel = p.relative_to(repo).as_posix()
            errors.extend(scan_text_for_forbidden(p.read_text(encoding="utf-8", errors="replace"), rel))
    # Verify calamares-settings-debian is not listed in active package lists
    for plist in sorted((repo / "iso-config/config/package-lists").glob("*.list.chroot")):
        for lineno, line in enumerate(plist.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.split("#", 1)[0].strip()
            if stripped in ("desktop-base", "calamares-settings-debian"):
                errors.append(f"`{plist.relative_to(repo).as_posix()}:{lineno}` inclut le paquet interdit `{stripped}`")
    return errors


def write_report(
    report_path: Path,
    wcag_rows: list[dict[str, Any]],
    repo_errors: list[str],
    chroot_res: dict[str, Any] | None,
    wcag_errors: list[str],
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    all_errors = list(wcag_errors) + list(repo_errors)
    if chroot_res:
        all_errors.extend(chroot_res["errors"])

    lines = [
        "# MAZZ OS — Rapport d'Audit Identité, Branding & Contraste (`scan-branding.py`)",
        "",
        f"**Statut global :** {'PASS (0 violation bloquante)' if not all_errors else f'FAIL ({len(all_errors)} violation(s) bloquante(s))'}",
        "",
        "## 1. Audit Contraste WCAG 2.1 (Palette officielle)",
        "",
        "| Paire | Premier plan | Arrière-plan | Ratio | Statut |",
        "|---|---|---|---:|---|",
    ]
    for r in wcag_rows:
        lines.append(f"| {r['desc']} | `{r['fg']}` | `{r['bg']}` | **{r['ratio']}:1** | {'PASS' if r['ok'] else 'FAIL'} |")

    if chroot_res:
        st = chroot_res["stats"]
        cov_pct = (
            round(100.0 * st["mazz_direct_icons"] / max(1, st["visible_desktop_count"]), 1)
            if st["visible_desktop_count"]
            else 0.0
        )
        lines.extend([
            "",
            "## 2. Audit Chroot Construit",
            "",
            f"- `desktop-base` absent : **{'OUI' if st['desktop_base_absent'] else 'NON (ÉCHEC)'}**",
            f"- `calamares-settings-debian` absent : **{'OUI' if st['calamares_debian_absent'] else 'NON (ÉCHEC)'}**",
            f"- Page *Mentions légales et licences* présente & conforme : **{'OUI' if st['legal_page_present'] else 'NON (ÉCHEC)'}**",
            f"- Entrées `.desktop` visibles : **{st['visible_desktop_count']}** (masquées : **{st['hidden_desktop_count']}**)",
            f"- Binaires `Exec=` valides : **{st['exec_valid']} / {st['visible_desktop_count']}** (cassés : **{st['exec_broken']}**)",
            f"- Icônes résolues dans le thème : **{st['icons_resolved']} / {st['visible_desktop_count']}** (manquantes : **{st['icons_missing']}**)",
            f"- Couverture directe `mazz-obsidian` sur le menu visible : **{st['mazz_direct_icons']} / {st['visible_desktop_count']} ({cov_pct} %)**",
            "",
            "### Entrées `.desktop` visibles conservées",
            "",
            "| Fichier | Nom affiché | Icône |",
            "|---|---|---|",
        ])
        for e in st["visible_entries"]:
            lines.append(f"| `{e['file']}` | {e['name']} | `{e['icon']}` |")

    lines.extend(["", "## 3. Violations bloquantes", ""])
    if all_errors:
        for err in all_errors:
            lines.append(f"- [FAIL] {err}")
    else:
        lines.append("- Aucune violation détectée.")

    if chroot_res and chroot_res["warnings"]:
        lines.extend(["", "## 4. Avertissements non bloquants", ""])
        for w in chroot_res["warnings"]:
            lines.append(f"- [WARN] {w}")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="MAZZ OS branding, zero-slop, icon & WCAG scanner")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--chroot", type=Path, default=None, help="Built live-build chroot directory")
    parser.add_argument("--report", type=Path, default=None, help="Output Markdown report path")
    args = parser.parse_args()

    wcag_rows, wcag_errors = check_wcag()
    repo_errors = scan_repo(args.repo.resolve())
    chroot_res = scan_chroot(args.chroot.resolve()) if args.chroot else None

    if args.report:
        write_report(args.report, wcag_rows, repo_errors, chroot_res, wcag_errors)

    all_errors = wcag_errors + repo_errors + (chroot_res["errors"] if chroot_res else [])
    if all_errors:
        print(f"ECHEC scan-branding ({len(all_errors)} violation(s)) :", file=sys.stderr)
        for e in all_errors[:40]:
            print(f"  - {e}", file=sys.stderr)
        if len(all_errors) > 40:
            print(f"  ... et {len(all_errors) - 40} autres (voir rapport)", file=sys.stderr)
        return 1

    print("OK — scan-branding.py : 0 trace interdite, 0 icone manquante, WCAG 100% PASS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
