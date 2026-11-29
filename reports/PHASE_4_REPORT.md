# MAZZ OS — Rapport de Fin de Phase 4 / Jalon M3 SPROUT (`v0.2.0-sprout`)

- **Jalon :** M3 SPROUT (`v0.2.0-sprout`) — Catalogue 18 méta-paquets, 4 Labs Distrobox rootless, CLI `mazz`, `mazz-hw-adapt.service`, retouches Kvantum & preuve complète CI
- **Date :** 2026-11-29
- **Branche :** `phase-4-tools` → fusionnée dans `main` (tag `v0.2.0-sprout`)
- **CI Run de référence (5/5 jobs 100 % verts) :** `46281482414` ([GitHub Actions](https://github.com/mazzadev92/mazz-os/actions/runs/46281482414))
- **ISO livrée :** `releases/mazz-os-v0.2.0-sprout-amd64.iso`
  - **Taille exacte :** `2 063 597 568` octets (**`2 063,60 Mo`** / `1 968,00 Mio`, plafond SPROUT : `3 400 000 000` octets — marge de `1,33 Go`)
  - **SHA256 vérifié :** `c9c6128491c5cf2d727f96298a8eefc45e84cb5735b2ee5a26c91a4f0e9d34ab`
  - **Fallbacks build :** `NONE`

---

## 1. Fait

### 1.1 Applications quotidiennes préinstallées (`mazz-everyday-apps.list.chroot`)
- Ajout de `vlc`, `ffmpeg`, `gstreamer1.0-{libav,plugins-good,plugins-bad,plugins-ugly}`, `skanlite`, `fonts-noto`, `bubblewrap`, `firejail` (tous vérifiés dans `debian:trixie`).
- Curation menu mise à jour automatiquement : **19 / 19** entrées visibles avec **19 / 19 (100 %)** d'icônes directes `mazz-obsidian` (`mazz-media.svg` pour Lecteur multimédia, `scanner.svg` pour Numérisation) et **125** entrées techniques/doublons masquées.

### 1.2 Les 18 méta-paquets officiels & dépôt APT local embarqué (`/var/cache/mazz-meta-repo`)
- Créé `packages/meta/build-meta-debs.py` générant de façon déterministe les **18 méta-paquets `.deb`** (11 ingénierie + 7 usage quotidien/GPU) + `mazz-core-cli_0.2.0_all.deb` indexés dans un dépôt APT local (`Packages`, `Packages.gz`, `Release`) configuré via `/etc/apt/sources.list.d/mazz-local-meta.sources` en Live **et** préservé après installation par `calamares-sources-final`.
- Aucun outil hors périmètre V2 inclus (zéro TESSERA, zéro IA locale, zéro `mazz-ai-tessera`, zéro MAZZ Forge/Code/RE/HUD).

### 1.3 Les 4 Labs Distrobox / Podman rootless (`labs/`)
- `labs/robotics/lab.yml` & `README.md` (`ubuntu:24.04` — ROS 2 Jazzy + `colcon`, jamais installé directement sur Debian 13).
- `labs/physics/lab.yml` & `README.md` (`debian:trixie` — OpenFOAM, FEniCSx, Gmsh, ParaView, Octave + guides compilation ElmerFEM/Geant4/CalculiX).
- `labs/bio-chem/lab.yml` & `README.md` (`debian:trixie` — RDKit, Biopython, OpenBabel, PyMOL, Avogadro 2, GROMACS + `uv`).
- `labs/cyber/lab.yml` & `README.md` (`debian:trixie`, réseau coupé par défaut `--network=none` — usage strictement défensif et pédagogique : `binwalk`, `yara`, `gdb`, `lldb`, `strace`, `ltrace`, `tshark`, zéro payload offensif).
- Aucune image conteneur embarquée dans l'ISO : téléchargement uniquement à la demande (`mazz lab create <id>`).

### 1.4 Paquet natif `mazz-core-cli` (`packages/mazz-core-cli/`)
- `/usr/local/bin/mazz` (`v0.2.0`) : sous-commandes `doctor`, `list`, `install`, `remove` (avec snapshot Btrfs Snapper automatique avant opération), `lab list|create|enter|reset`, `snapshot list|create|restore`, `sandbox run` (Bubblewrap `--unshare-net` + `$HOME` vide isolé + montages `--ro`/`--rw`), `profile status|set`.
- `/usr/local/sbin/mazz-hw-adapt` + `/etc/systemd/system/mazz-hw-adapt.service` : détection matérielle réelle (`/proc/meminfo`, `/sys/bus/pci/devices`, `/sys/block/*/queue/rotational`, `systemd-detect-virt`), génération `/run/mazz-hw-profile.json`, adaptation profil `vm` vs `workstation` (flou KWin désactivé en VM), recommandation non intrusive si GPU NVIDIA détecté.
- Suite de tests unitaires & preuve réelle sandbox : `packages/mazz-core-cli/tests/test_mazz_cli.py`.

### 1.5 Finition Kvantum & QA (clôture des 2 micro-défauts M2 SEED)
- Correction `MazzObsidian.kvconfig` (`[Checkbox]` + `interior=true` + suppression des fallbacks 9-slice bleus de Kvantum `default.svg`) et `MazzObsidian.svg` (`checkbox-*` & `radio-*` pour tous les états).
- Correction `scripts/qa-qt6-gallery.py` (`raise_()` + `activateWindow()` + retry focus X11 → `qt6_fr`, `qt6_en`, `qt6_pseudo` 100 % `PASS`).
- Documentation complète : `docs/INSTALL_ANYTHING.md` (6 méthodes d'installation + limites honnêtes Windows + explication Snap), mise à jour `docs/PACKAGE_DECISIONS.md`, `docs/DESIGN_COVERAGE.md`, `docs/DECISIONS_LOG.md`, `README.md`.

---

## 2. Testé (avec sorties réelles — CI Run `46281482414`)

### 2.1 Validation CI globale (5/5 jobs `PASS`)
- `Repository Lint, Privacy & Branding Gate` : **PASS** (`14 s`, `172` fichiers, `166` LF, `0` secret, `scan-branding.py` 0 violation, 13/13 WCAG PASS).
- `Build Hybrid ISO & QA Image (sprout)` : **PASS** (`16 m 11 s`), ISO `2 063 597 568` o (≤ `3 400 000 000` o), El Torito BIOS+UEFI PASS, `VERSION_ID="0.2"`, `ID_LIKE=debian`, `VERSION_CODENAME=trixie`, `BRANDING_SCAN.md` = **PASS** (`19/19` `Exec=` valides, `19/19 = 100 %` icônes MAZZ directes, `desktop-base` absent, `calamares-settings-debian` absent).
- `M3 SPROUT Tools Resolution, Real Install & Sandbox Proof` : **PASS** (`7 m 24 s`, rapport complet dans `reports/tools-resolution.md`) :
  - Multiarch `i386` : `PASS` (`dpkg --print-foreign-architectures` → `i386`)
  - Flathub : `PASS` (`flatpak remote-ls flathub` retourne bien le catalogue distant)
  - **18 / 18 méta-paquets** : **PASS** à `apt-get install --simulate` (détail ci-dessous)
  - **Installation réelle** de `mazz-dev`, `mazz-math-data`, `mazz-research-docs` + **16 / 16 sondes `--version` PASS** (`gcc 14.2.0`, `clang 19.1.7`, `rustc 1.85.1`, `go 1.24.4`, `node v20.19.2`, `python3 3.13.5`, `cmake 3.31.6`, `ninja 1.12.1`, `gdb 16.3`, `maxima 5.47.0`, `R 4.5.0`, `gnuplot 6.0.2`, `pandoc 3.1.11.1`, `pdflatex TeX Live 2025`).
  - **10 / 10 tests unitaires PASS (0 skip)** dans `test_mazz_cli.py`, y compris la **preuve réelle Bubblewrap (`test_real_bwrap_sandbox_blocks_network_and_real_home`)** confirmant que dans `mazz sandbox run` : le fichier canari du vrai `$HOME` est invisible, le fichier `--ro` est non inscriptible, et toute connexion réseau externe échoue (`--unshare-net`).
- `QEMU Boot Smoke Test (sprout, BIOS + UEFI)` : **PASS** (`10 m 36 s`).
- `Automated Visual & System QA (sprout)` : **PASS** (`10 m 10 s`, rapport complet dans `reports/QA_REPORT.md`) :
  - RAM repos bureau complet : **`1 040 Mo`** (≤ `1 050 Mo` budget Avenant 2)
  - `systemctl --failed` : **`0`** (`mazz-hw-adapt.service` exécuté sans erreur)
  - Erreurs QML MAZZ : **`0`**
  - Violations OCR : **`0`**
  - Navigation clavier `Tab` sur Qt6 FR, EN et Pseudo (+30 %) : **3 / 3 PASS**
  - Mode mouvement réduit (`mazz-reduced-motion`) : **PASS**
  - Inspection visuelle `11-qt6-gallery-fr.png` & `11-qt6-gallery-pseudo.png` : **0 pixel bleu fallback**, cases à cocher & boutons radio visibles, onglet `OBSERVER` Champagne net, zéro troncature en pseudo-l10n.

### 2.2 Tableau récapitulatif Outils → Méthode → Statut → Preuve

| Catégorie / Outil | Méthode | Statut | Preuve |
| --- | --- | --- | --- |
| `mazz-core` | APT (dépôt local `/var/cache/mazz-meta-repo`) | **PASS** | `apt --simulate` : 47 paquets (`reports/tools-resolution.md`) |
| `mazz-dev` | APT | **INSTALLÉ & PROUVÉ** | 490 paquets ; `gcc 14.2`, `clang 19.1`, `rustc 1.85`, `go 1.24`, `node 20.19`, `python3 3.13`, `cmake 3.31`, `gdb 16.3` |
| `mazz-cad-mech` | APT | **PASS** | `apt --simulate` : 535 paquets (`freecad`, `blender`, `openscad`, `librecad`, `gmsh`, `meshlab`, `prusa-slicer`) |
| `mazz-elec-embedded` | APT | **PASS** | `apt --simulate` : 266 paquets (`kicad`, `ngspice`, `pulseview`, `sigrok`, `openocd`, `verilator`, `yosys`, `gtkwave`) |
| `mazz-robotics` + `labs/robotics` | APT + Lab Distrobox (`ubuntu:24.04`) | **PASS** | `apt --simulate` : 37 paquets + schéma `lab.yml` testé (`unittest`) |
| `mazz-physics-sim` + `labs/physics` | APT + Lab Distrobox (`debian:trixie`) | **PASS** | `apt --simulate` : 656 paquets (`openfoam`, `fenicsx`, `gmsh`, `paraview`, `octave`) + schéma `lab.yml` testé |
| `mazz-math-data` | APT | **INSTALLÉ & PROUVÉ** | 949 paquets ; `maxima 5.47.0`, `R 4.5.0`, `gnuplot 6.0.2`, `jupyterlab`, `sympy` |
| `mazz-bio-chem` + `labs/bio-chem` | APT + Lab Distrobox (`debian:trixie`) | **PASS** | `apt --simulate` : 201 paquets (`avogadro`, `pymol`, `gromacs`, `rdkit`, `biopython`, `openbabel`) + schéma `lab.yml` |
| `mazz-auto-aero` | APT | **PASS** | `apt --simulate` : 544 paquets (`can-utils`, `gnuradio`, `gqrx-sdr`, `rtl-sdr`, `hackrf`) |
| `mazz-cyber-re` + `labs/cyber` | APT + Lab isolé + `mazz sandbox run` | **PASS & PROUVÉ** | `apt --simulate` : 244 paquets + preuve réelle `bwrap` (`--unshare-net` + `$HOME` isolé) |
| `mazz-research-docs` | APT | **INSTALLÉ & PROUVÉ** | 461 paquets ; `pandoc 3.1.11.1`, `pdflatex` (TeX Live 2025) |
| `mazz-apps-office` | APT | **PASS** | `apt --simulate` : 586 paquets (LibreOffice FR + Qt6, Thunderbird FR, PDFArranger, Okular) |
| `mazz-apps-media` | APT | **PASS** | `apt --simulate` : 800 paquets (GIMP 3, Inkscape, Krita, Audacity, Kdenlive, OBS, HandBrake, VLC, FFmpeg) |
| `mazz-apps-gaming` | APT (`i386` + `contrib`) | **PASS** | `apt --simulate` : 422 paquets (`steam-installer`, `wine`, `wine32:i386`, `lutris`, `gamemode`, `mangohud`) |
| `mazz-apps-internet` | APT | **PASS** | `apt --simulate` : 188 paquets (Firefox ESR FR, Chromium, qBittorrent, FileZilla, Syncthing) |
| `mazz-apps-virtualization` | APT | **PASS** | `apt --simulate` : 233 paquets (QEMU/KVM, OVMF, libvirt, Virt-Manager, Podman, Distrobox) |
| `mazz-apps-system` | APT | **PASS** | `apt --simulate` : 194 paquets (GParted, Btrfs Assistant, Timeshift, smartmontools, lm-sensors, inxi, nvme-cli) |
| `mazz-gpu-nvidia` | APT (`non-free`, optionnel) | **PASS** | `apt --simulate` : 6 paquets (`nvidia-detect` + `Recommends: nvidia-driver`, jamais installé par défaut) |
| Absents de Debian Trixie (ROS 2, ElmerFEM, Geant4, Ghidra, Cutter, Typst, Zotero, Julia, DuckDB…) | Labs / Flatpak / `uv` / officiel | **DOCUMENTÉ** | Routage complet dans `docs/PACKAGE_DECISIONS.md` et `docs/INSTALL_ANYTHING.md` |

---

## 3. Non testé (à valider côté utilisateur sur VirtualBox 7.2 / matériel réel)

- Installation complète sur disque virtuel vierge via Calamares (partitionnement Btrfs `@ @home @log @cache`, `zstd:1`, chiffrement LUKS2 optionnel, `grub-btrfs` au redémarrage en EFI **et** en BIOS).
- Exécution réelle en ligne de `mazz lab create robotics` (téléchargement image `ubuntu:24.04` + installation ROS 2 Jazzy + export RViz2).
- Fluidité réelle de l'animation 3D Plymouth 72 frames, son de démarrage/notifications, imprimante USB/Bluetooth, clé USB exFAT/NTFS et ressenti visuel global sous VirtualBox 7.2 (`docs/VIRTUALBOX_CHECKLIST.md` & `docs/HUMAN_REVIEW_CHECKLIST.md`).
- Installation sur matériel nu de référence (Intel Core i5-6500 / 16 Go DDR4 / Intel HD 530) et comportement Wayland natif.

---

## 4. Supposé

- Les dépôts Debian 13 (`deb.debian.org`, `security.debian.org`), Flathub (`dl.flathub.org`) et Docker Hub (`ubuntu:24.04`, `debian:trixie`) sont joignables lors d'une installation ultérieure de packs ou de création de Labs.

---

## 5. Risques & défauts connus (inventaire honnête)

- **Case cochée Kvantum (`Option activée`) :** rendue nettement et sans bleu résiduel dans `11-qt6-gallery-fr.png`, mais le glyphe interne de coche utilise le dessin standard Qt gris clair plutôt que la coche pleine Champagne `#C9A57A` (cosmétique mineur, contraste parfaitement lisible).
- **26 entrées bénignes `journalctl -p err` en VM QEMU :** proviennent uniquement d'absence matérielle en VM (`pipewire-pulse` sans carte son, `adduser` groupes `powerdev`/`debian-tor` en live, modules PAM optionnels `pam_fprintd`/`pam_sss`). Zéro erreur noyau, zéro erreur `mazz-*`, `systemctl --failed = 0`.
- **Résolutions QEMU `-vga std` :** seule `1920×1080` est exposée par le contrôleur vidéo virtuel QEMU par défaut (`1920×1200`, `1366×768`, `1280×720` à valider dans VirtualBox 7.2 avec VMSVGA + Guest Additions).
- **RAM repos en session Live QA (`1 040 Mo`) :** sous le plafond Avenant 2 (`1 050 Mo`), mais serré de 10 Mo en session Live (sera plus bas sur système installé sans `squashfs`/overlay Live).

---

## 6. Commandes de test utilisateur (VirtualBox 7.2)

```powershell
# 1. Vérifier le SHA256 de l'ISO M3 SPROUT
(Get-FileHash "D:\MAZZ OS\releases\mazz-os-v0.2.0-sprout-amd64.iso" -Algorithm SHA256).Hash.ToLower()
# Attendu : c9c6128491c5cf2d727f96298a8eefc45e84cb5735b2ee5a26c91a4f0e9d34ab

# 2. Préparer / lancer la VM VirtualBox 7.2 (EFI, 4096 Mo, 2 vCPU, VMSVGA 128 Mo, 3D OFF)
.\scripts\vm-test.ps1 -IsoPath "D:\MAZZ OS\releases\mazz-os-v0.2.0-sprout-amd64.iso"
```

Dans la VM démarrée :
```bash
mazz doctor
mazz list
mazz profile status
mazz sandbox run --ro /etc/os-release -- cat /work/os-release
```

---

## 7. Prochaine étape

Les 3 jalons du Prompt Autonome V2 + Avenants 1 à 4 (**M1 CORE**, **M2 SEED**, **M3 SPROUT**) sont livrés, vérifiés et tagués. Après ton test humain dans VirtualBox 7.2 (`docs/VIRTUALBOX_CHECKLIST.md` & `docs/HUMAN_REVIEW_CHECKLIST.md`), nous pourrons ouvrir les jalons V0.3+ (`MAZZ Forge`, `TESSERA`, `MAZZ Code`, `MazzRE`).
