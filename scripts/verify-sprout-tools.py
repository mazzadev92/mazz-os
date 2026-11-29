#!/usr/bin/env python3
"""M3 SPROUT CI Verification Suite — generates reports/tools-resolution.md.

Runs inside a clean debian:trixie container configured identically to an installed MAZZ OS:
1. Verifies multiarch i386 enabled (`dpkg --print-foreign-architectures`).
2. Verifies Flathub remote listing (`flatpak remote-ls flathub`).
3. Runs `apt-get install --simulate` on ALL 18 `mazz-*` meta-packages (blocking gate).
4. Performs REAL installation of `mazz-dev`, `mazz-math-data`, and `mazz-research-docs`
   and captures real `--version` outputs from the installed binaries.
5. Runs `packages/mazz-core-cli/tests/test_mazz_cli.py` INCLUDING the real Bubblewrap
   sandbox test proving network is unreachable and real `$HOME` canary is invisible.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

META_PACKS = [
    # 11 Engineering
    "mazz-core",
    "mazz-dev",
    "mazz-cad-mech",
    "mazz-elec-embedded",
    "mazz-robotics",
    "mazz-physics-sim",
    "mazz-math-data",
    "mazz-bio-chem",
    "mazz-auto-aero",
    "mazz-cyber-re",
    "mazz-research-docs",
    # 7 General-Purpose & GPU
    "mazz-apps-office",
    "mazz-apps-media",
    "mazz-apps-gaming",
    "mazz-apps-internet",
    "mazz-apps-virtualization",
    "mazz-apps-system",
    "mazz-gpu-nvidia",
]

REAL_INSTALL_PACKS = ["mazz-dev", "mazz-math-data", "mazz-research-docs"]

VERSION_PROBES: list[tuple[str, list[str]]] = [
    ("gcc", ["gcc", "--version"]),
    ("g++", ["g++", "--version"]),
    ("clang", ["clang", "--version"]),
    ("rustc", ["rustc", "--version"]),
    ("cargo", ["cargo", "--version"]),
    ("go", ["go", "version"]),
    ("node", ["node", "--version"]),
    ("python3", ["python3", "--version"]),
    ("cmake", ["cmake", "--version"]),
    ("ninja", ["ninja", "--version"]),
    ("gdb", ["gdb", "--version"]),
    ("maxima", ["maxima", "--version"]),
    ("R", ["R", "--version"]),
    ("gnuplot", ["gnuplot", "--version"]),
    ("pandoc", ["pandoc", "--version"]),
    ("pdflatex", ["pdflatex", "--version"]),
]


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify all 18 M3 SPROUT meta-packages, Flathub, i386, and CLI sandbox")
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    lines: list[str] = [
        "# MAZZ OS M3 SPROUT — Rapport de Résolution & Preuve d'Installation des Outils",
        "",
        f"- **Date (UTC) :** `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}`",
        "- **Environnement :** Conteneur `debian:trixie` vierge configuré à l'identique du système installé (`main contrib non-free non-free-firmware`, `trixie-backports` priorité `100`, multiarch `i386`, dépôt local `/var/cache/mazz-meta-repo`).",
        "",
        "---",
        "",
        "## 1. Contrôles transverses (Multiarch `i386`, Flathub, `mazz-core-cli`)",
        "",
    ]

    # 1a. Multiarch i386
    arch_out = run(["dpkg", "--print-foreign-architectures"]).stdout.strip()
    if "i386" not in arch_out.split():
        print("FAIL: i386 absent de dpkg --print-foreign-architectures", file=sys.stderr)
        return 1
    lines.append(f"- **Multiarch `i386` :** `PASS` (`dpkg --print-foreign-architectures` -> `{arch_out}`)")

    # 1b. Flathub remote-ls
    fp = run(["flatpak", "remote-ls", "flathub", "--app", "--columns=application,name"], check=False)
    fp_lines = [l for l in fp.stdout.splitlines() if l.strip()][:10]
    if fp.returncode != 0 or len(fp_lines) < 5:
        print(f"FAIL: flatpak remote-ls flathub a echoue (rc={fp.returncode}): {fp.stderr}", file=sys.stderr)
        return 1
    lines.append(f"- **Flathub (`flatpak remote-ls flathub`) :** `PASS` ({len(fp_lines)} entrées d'échantillon vérifiées)")

    lines.extend([
        "",
        "### Échantillon `flatpak remote-ls flathub` (10 premières lignes)",
        "```text",
        *fp_lines,
        "```",
        "",
        "---",
        "",
        "## 2. Résolution APT de TOUS les 18 méta-paquets (`apt-get install --simulate`)",
        "",
        "| Méta-paquet | Statut | Nouveaux paquets | Résumé APT |",
        "| --- | --- | ---: | --- |",
    ])

    failures: list[str] = []
    for pack in META_PACKS:
        proc = run(
            ["apt-get", "install", "--simulate", "--no-install-recommends", pack],
            check=False,
        )
        out = proc.stdout + "\n" + proc.stderr
        if proc.returncode != 0:
            failures.append(f"{pack}: rc={proc.returncode}\n{out.strip()}")
            lines.append(f"| `{pack}` | **FAIL** | — | Erreur de résolution APT |")
            continue
        m_cnt = re.search(r"(\d+)\s+newly installed", out)
        cnt = m_cnt.group(1) if m_cnt else "?"
        summary_line = next(
            (l.strip() for l in out.splitlines() if "newly installed" in l),
            "OK",
        )
        lines.append(f"| `{pack}` | **PASS** | `{cnt}` | `{summary_line}` |")
        print(f"SIMULATE PASS: {pack} ({cnt} packages)")

    if failures:
        print("\n=== ECHECS RESOLUTION META-PAQUETS ===", file=sys.stderr)
        for f in failures:
            print(f, file=sys.stderr)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 1

    # 3. Real installation of 3 representative packs + --version proof
    lines.extend([
        "",
        "---",
        "",
        f"## 3. Installation RÉELLE dans le conteneur ({', '.join(f'`{p}`' for p in REAL_INSTALL_PACKS)})",
        "",
    ])
    print(f"Installing real packs: {REAL_INSTALL_PACKS} ...")
    inst = subprocess.run(
        ["apt-get", "install", "-y", "--no-install-recommends", *REAL_INSTALL_PACKS],
        env={"DEBIAN_FRONTEND": "noninteractive", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )
    if inst.returncode != 0:
        print("FAIL real install:", inst.stderr[-2000:], file=sys.stderr)
        return 1

    lines.extend([
        "| Binaire | Commande | Version réelle mesurée |",
        "| --- | --- | --- |",
    ])
    for label, cmd in VERSION_PROBES:
        p = run(cmd, check=False)
        first_line = next((l.strip() for l in (p.stdout + "\n" + p.stderr).splitlines() if l.strip()), "MISSING")
        if p.returncode != 0:
            print(f"FAIL version probe {label}: rc={p.returncode} {first_line}", file=sys.stderr)
            return 1
        safe = first_line.replace("|", "\\|")
        lines.append(f"| `{label}` | `{' '.join(cmd)}` | `{safe}` |")
        print(f"VERSION OK: {label} -> {first_line}")

    # 4. Unit tests + REAL Bubblewrap sandbox proof (no-net + no-$HOME)
    lines.extend([
        "",
        "---",
        "",
        "## 4. Tests unitaires `mazz` CLI, `mazz-hw-adapt`, 4 Labs & Preuve réelle `mazz sandbox run`",
        "",
    ])
    test_file = args.repo / "packages/mazz-core-cli/tests/test_mazz_cli.py"
    ut = run([sys.executable, "-m", "unittest", str(test_file), "-v"], check=False)
    ut_out = (ut.stdout + "\n" + ut.stderr).strip()
    print(ut_out)
    if ut.returncode != 0 or "skipped" in ut_out.lower():
        print("FAIL: unit tests failed or skipped the real bwrap sandbox test!", file=sys.stderr)
        return 1

    lines.extend([
        "**Statut :** `PASS` (tous les tests exécutés sans aucun `skip`, y compris la preuve réelle `bwrap` : réseau bloqué + `$HOME` invisible + montage `--ro` non inscriptible).",
        "",
        "```text",
        ut_out,
        "```",
        "",
    ])

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK — Rapport genere : {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
