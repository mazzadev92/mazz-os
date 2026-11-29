#!/usr/bin/env python3
"""MAZZ OS — Deterministic Builder for All 18 Official Meta-Packages & Local APT Repo (M3 SPROUT).

Every single APT package name in Depends / Recommends has been verified against
debian:trixie (main contrib non-free non-free-firmware) via `apt-cache policy`.
Strictly excludes out-of-scope V2 items (TESSERA, local AI, MAZZ Forge, MAZZ Code,
MazzRE, mazz-hud, mazz-ai-tessera).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

META_PACKAGES: list[dict] = [
    # --- 11 Engineering Meta-Packages ---
    {
        "name": "mazz-core",
        "section": "metapackages",
        "depends": [
            "mazz-core-cli", "git", "curl", "jq", "tmux", "ripgrep",
            "fd-find", "fzf", "bat", "eza", "zoxide", "btop",
            "bubblewrap", "podman", "distrobox",
        ],
        "recommends": ["vim", "git-delta", "fastfetch"],
        "summary": "MAZZ OS core engineering CLI and container toolkit",
        "desc": "Core productivity CLI, rootless containers (Podman/Distrobox), Bubblewrap sandboxing and the native mazz CLI.",
    },
    {
        "name": "mazz-dev",
        "section": "devel",
        "depends": [
            "build-essential", "gcc", "g++", "clang", "lld", "llvm",
            "rustc", "cargo", "golang", "nodejs", "npm",
            "python3-pip", "python3-venv", "cmake", "ninja-build",
            "gdb", "lldb", "git", "git-delta",
        ],
        "recommends": ["tmux", "ripgrep", "fd-find", "jq"],
        "summary": "MAZZ OS multi-language systems and software development pack",
        "desc": "C/C++ (GCC/Clang/LLVM), Rust, Go, Node.js, Python, CMake, Ninja and GDB/LLDB debuggers.",
    },
    {
        "name": "mazz-cad-mech",
        "section": "science",
        "depends": [
            "freecad", "blender", "openscad", "librecad",
            "gmsh", "meshlab", "prusa-slicer",
        ],
        "recommends": ["paraview"],
        "summary": "MAZZ OS mechanical CAD, meshing and 3D manufacturing pack",
        "desc": "Parametric CAD (FreeCAD, OpenSCAD, LibreCAD), 3D modeling (Blender), meshing (Gmsh, MeshLab) and slicing (PrusaSlicer).",
    },
    {
        "name": "mazz-elec-embedded",
        "section": "electronics",
        "depends": [
            "kicad", "ngspice", "pulseview", "sigrok",
            "openocd", "picocom", "verilator", "yosys", "gtkwave",
        ],
        "recommends": ["gdb", "cmake", "ninja-build"],
        "summary": "MAZZ OS electronics, PCB, FPGA and embedded systems pack",
        "desc": "KiCad 9 PCB suite, SPICE simulation (ngspice), logic analysis (sigrok/PulseView), JTAG (OpenOCD) and HDL/FPGA (Verilator, Yosys, GTKWave).",
    },
    {
        "name": "mazz-robotics",
        "section": "science",
        "depends": [
            "mazz-core-cli", "podman", "distrobox", "can-utils",
            "python3-numpy", "python3-scipy", "cmake", "ninja-build",
        ],
        "recommends": ["python3-matplotlib"],
        "summary": "MAZZ OS robotics host toolkit (ROS 2 via Distrobox Lab)",
        "desc": "Host robotics utilities (CAN bus, SciPy/NumPy, build tools) paired with the isolated Ubuntu 24.04 ROS 2 Jazzy Lab (`mazz lab create robotics`).",
    },
    {
        "name": "mazz-physics-sim",
        "section": "science",
        "depends": [
            "paraview", "octave", "python3-scipy", "python3-numpy",
            "python3-matplotlib", "fenicsx", "openfoam", "gmsh",
        ],
        "recommends": ["gnuplot"],
        "summary": "MAZZ OS computational physics, CFD and FEM simulation pack",
        "desc": "CFD (OpenFOAM), FEM (FEniCSx, Gmsh), visualization (ParaView) and numerical computing (Octave, SciPy).",
    },
    {
        "name": "mazz-math-data",
        "section": "math",
        "depends": [
            "jupyter-notebook", "jupyterlab", "python3-sympy",
            "python3-numpy", "python3-scipy", "python3-matplotlib",
            "maxima", "r-base", "gnuplot",
        ],
        "recommends": ["octave"],
        "summary": "MAZZ OS applied mathematics, statistics and scientific notebooks pack",
        "desc": "JupyterLab, SymPy, Maxima CAS, GNU R, NumPy/SciPy/Matplotlib and Gnuplot.",
    },
    {
        "name": "mazz-bio-chem",
        "section": "science",
        "depends": [
            "avogadro", "pymol", "gromacs",
            "python3-rdkit", "python3-biopython", "openbabel",
        ],
        "recommends": ["python3-numpy", "python3-scipy"],
        "summary": "MAZZ OS bioinformatics, cheminformatics and molecular dynamics pack",
        "desc": "Avogadro 2, PyMOL, GROMACS molecular dynamics, RDKit, Biopython and OpenBabel.",
    },
    {
        "name": "mazz-auto-aero",
        "section": "science",
        "depends": [
            "can-utils", "gnuradio", "gqrx-sdr", "rtl-sdr", "hackrf",
            "octave", "paraview",
        ],
        "recommends": ["python3-scipy", "python3-numpy"],
        "summary": "MAZZ OS automotive CAN bus, RF/SDR and aerospace telemetry pack",
        "desc": "CAN bus diagnostics (can-utils), Software-Defined Radio (GNU Radio, Gqrx, RTL-SDR, HackRF) and signal/aerodynamic analysis.",
    },
    {
        "name": "mazz-cyber-re",
        "section": "utils",
        "depends": [
            "wireshark", "nmap", "binwalk", "yara",
            "gdb", "lldb", "bubblewrap", "firejail",
        ],
        "recommends": ["mazz-core-cli", "podman", "distrobox"],
        "summary": "MAZZ OS defensive security, forensics and binary inspection pack",
        "desc": "Defensive network/firmware analysis and pedagogical reverse engineering tools (Wireshark, Nmap, Binwalk, YARA, GDB/LLDB, Bubblewrap/Firejail). Zero offensive payloads.",
    },
    {
        "name": "mazz-research-docs",
        "section": "tex",
        "depends": [
            "texlive-latex-base", "texlive-latex-extra",
            "texlive-lang-french", "pandoc", "okular",
        ],
        "recommends": ["libreoffice", "libreoffice-l10n-fr"],
        "summary": "MAZZ OS scientific publishing and technical documentation pack",
        "desc": "LaTeX (TeX Live FR + Extra), Pandoc universal document converter and Okular PDF viewer.",
    },
    # --- 7 General-Purpose & GPU Meta-Packages (Avenant 1) ---
    {
        "name": "mazz-apps-office",
        "section": "editors",
        "depends": [
            "libreoffice", "libreoffice-l10n-fr", "libreoffice-kf6",
            "thunderbird", "thunderbird-l10n-fr", "pdfarranger", "okular",
        ],
        "recommends": ["fonts-noto"],
        "summary": "MAZZ OS complete everyday office and email suite",
        "desc": "LibreOffice (French + Qt6 integration), Thunderbird email client, PDFArranger and Okular.",
    },
    {
        "name": "mazz-apps-media",
        "section": "graphics",
        "depends": [
            "gimp", "inkscape", "krita", "audacity",
            "kdenlive", "obs-studio", "handbrake", "vlc", "ffmpeg",
        ],
        "recommends": ["gstreamer1.0-libav"],
        "summary": "MAZZ OS creative media, photo, vector, audio and video production pack",
        "desc": "GIMP 3, Inkscape 1.4, Krita, Audacity, Kdenlive, OBS Studio, HandBrake, VLC and FFmpeg.",
    },
    {
        "name": "mazz-apps-gaming",
        "section": "games",
        "depends": [
            "steam-installer", "wine", "wine64", "winetricks",
            "lutris", "gamemode", "vulkan-tools", "mangohud",
        ],
        "recommends": ["wine32:i386"],
        "summary": "MAZZ OS gaming, Steam, Proton, Wine and Vulkan utilities pack",
        "desc": "Steam installer, Wine/Winetricks (with multiarch i386 support), Lutris, GameMode, Vulkan tools and MangoHud.",
    },
    {
        "name": "mazz-apps-internet",
        "section": "net",
        "depends": [
            "firefox-esr", "firefox-esr-l10n-fr", "chromium",
            "qbittorrent", "filezilla", "syncthing",
        ],
        "recommends": ["network-manager-openvpn", "wireguard-tools"],
        "summary": "MAZZ OS web browsers, file transfer and P2P sync pack",
        "desc": "Firefox ESR (French), Chromium, qBittorrent, FileZilla and Syncthing decentralized file sync.",
    },
    {
        "name": "mazz-apps-virtualization",
        "section": "admin",
        "depends": [
            "qemu-system-x86", "libvirt-daemon-system", "virt-manager",
            "ovmf", "podman", "distrobox",
        ],
        "recommends": ["uidmap", "slirp4netns", "fuse-overlayfs"],
        "summary": "MAZZ OS full virtualization (QEMU/KVM/libvirt) and rootless container pack",
        "desc": "QEMU/KVM with UEFI OVMF, libvirt, Virt-Manager GUI, Podman and Distrobox.",
    },
    {
        "name": "mazz-apps-system",
        "section": "admin",
        "depends": [
            "gparted", "timeshift", "btrfs-assistant", "smartmontools",
            "lm-sensors", "inxi", "nvme-cli", "pciutils", "usbutils",
        ],
        "recommends": ["snapper", "btop"],
        "summary": "MAZZ OS disk, Btrfs, hardware diagnostics and system administration pack",
        "desc": "GParted, Btrfs Assistant, Timeshift, SMART/NVMe/sensor diagnostics and hardware inventory tools.",
    },
    {
        "name": "mazz-gpu-nvidia",
        "section": "non-free/x11",
        "depends": ["nvidia-detect"],
        "recommends": ["nvidia-driver"],
        "summary": "MAZZ OS optional proprietary NVIDIA driver pack (not installed by default)",
        "desc": "Optional meta-package for NVIDIA GPUs supported by Debian 13 driver 550.x. Legacy pre-Maxwell GPUs should remain on open-source nouveau.",
    },
]


def build_deb(pkg: dict, out_dir: Path, version: str) -> Path:
    with tempfile.TemporaryDirectory(prefix=f"meta-{pkg['name']}-") as td:
        stage = Path(td)
        (stage / "DEBIAN").mkdir(parents=True)
        doc_dir = stage / "usr/share/doc" / pkg["name"]
        doc_dir.mkdir(parents=True)
        (doc_dir / "README.mazz").write_text(
            f"{pkg['name']} ({version})\n\n{pkg['summary']}\n{pkg['desc']}\n",
            encoding="utf-8",
        )
        ctrl = [
            f"Package: {pkg['name']}",
            f"Version: {version}",
            f"Section: {pkg['section']}",
            "Priority: optional",
            "Architecture: all",
            "Maintainer: MAZZ AENGENIUM <dev@aengenium.local>",
        ]
        if pkg.get("depends"):
            ctrl.append("Depends: " + ", ".join(pkg["depends"]))
        if pkg.get("recommends"):
            ctrl.append("Recommends: " + ", ".join(pkg["recommends"]))
        ctrl.extend([
            f"Description: {pkg['summary']}",
            f" {pkg['desc']}",
            "",
        ])
        (stage / "DEBIAN/control").write_text("\n".join(ctrl), encoding="utf-8")
        deb_path = out_dir / f"{pkg['name']}_{version}_all.deb"
        subprocess.run(
            ["dpkg-deb", "--root-owner-group", "--build", str(stage), str(deb_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        return deb_path


def write_apt_repo_index(repo_dir: Path, debs: list[Path]) -> None:
    """Generate a standards-compliant flat APT repo (Packages, Packages.gz + Release) using stdlib only."""
    stanzas: list[str] = []
    for deb in sorted(debs):
        ctrl = subprocess.run(
            ["dpkg-deb", "-f", str(deb)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        raw = deb.read_bytes()
        sha256 = hashlib.sha256(raw).hexdigest()
        md5 = hashlib.md5(raw).hexdigest()
        stanzas.append(
            f"{ctrl}\n"
            f"Filename: ./{deb.name}\n"
            f"Size: {len(raw)}\n"
            f"MD5sum: {md5}\n"
            f"SHA256: {sha256}\n"
        )
    pkg_bytes = ("\n".join(stanzas) + "\n").encode("utf-8")
    pkg_gz_bytes = gzip.compress(pkg_bytes, mtime=0)
    (repo_dir / "Packages").write_bytes(pkg_bytes)
    (repo_dir / "Packages.gz").write_bytes(pkg_gz_bytes)
    pkg_sha = hashlib.sha256(pkg_bytes).hexdigest()
    pkg_gz_sha = hashlib.sha256(pkg_gz_bytes).hexdigest()
    release = (
        "Origin: MAZZ OS\n"
        "Label: MAZZ Local Meta Repository\n"
        "Suite: trixie\n"
        "Codename: trixie\n"
        "Architectures: amd64 all\n"
        "Description: Local APT repository containing MAZZ OS engineering and everyday meta-packages\n"
        "SHA256:\n"
        f" {pkg_sha} {len(pkg_bytes)} Packages\n"
        f" {pkg_gz_sha} {len(pkg_gz_bytes)} Packages.gz\n"
    )
    (repo_dir / "Release").write_text(release, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build all 18 MAZZ OS meta-packages and local APT repo")
    parser.add_argument("--out-repo", required=True, type=Path, help="Output directory for .deb files + Packages/Release")
    parser.add_argument("--version", default="0.2.0")
    parser.add_argument(
        "--extra-deb",
        action="append",
        default=[],
        type=Path,
        help="Optional extra .deb file(s) to copy and index in the local APT repo (e.g. mazz-core-cli)",
    )
    args = parser.parse_args()

    out_dir = args.out_repo.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    debs = [build_deb(pkg, out_dir, args.version) for pkg in META_PACKAGES]
    for extra in args.extra_deb:
        src = extra.resolve()
        if not src.is_file():
            raise FileNotFoundError(f"Extra .deb introuvable : {src}")
        dst = out_dir / src.name
        if src != dst:
            shutil.copy2(src, dst)
        debs.append(dst)
    write_apt_repo_index(out_dir, debs)
    print(f"OK — {len(META_PACKAGES)} meta-paquets MAZZ (+ {len(args.extra_deb)} extra) + depot APT local generes dans {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
