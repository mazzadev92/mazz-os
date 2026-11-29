# MAZZ OS — Registre des Décisions Paquets (`debian:trixie`)

> **Règle non négociable n°1 (`AGENTS.md`) :** aucun nom de paquet APT n'est inventé ni supposé. Chaque paquet inscrit dans `iso-config/` ou `packages/meta/` est vérifié par `apt-cache policy <pkg>` dans `debian:trixie` (`main contrib non-free non-free-firmware`) et consigné ici.

---

## 1. Légende des statuts

- `VERIFIE_APT` : nom exact et version candidat confirmés dans `debian:trixie`.
- `REMPLACE_FLATPAK` : absent ou préférable via Flathub.
- `REMPLACE_LAB` : isolé dans un Lab Distrobox/Podman ou `uv`/`pixi` (conflits ABI/dépendances, ex. ROS 2).
- `BUILD_SOURCE` : source épinglée par commit SHA + SHA256 ou paquet `.deb` maison (`packages/`).
- `ABANDONNE` : indisponible/non maintenu, raison documentée.

---

## 2. Arbitrages système structurants (M1 CORE)

| Besoin | Décision / Candidat | Méthode | Statut | Justification & preuve |
| --- | --- | --- | --- | --- |
| Compression RAM (ZRAM) | `systemd-zram-generator` (`1.2.1-2`) | APT (`trixie/main`) | `VERIFIE_APT` | Intégration systemd native + `zstd` (50 % RAM), préféré à `zram-tools`. |
| Guest Additions VirtualBox (`virtualbox-guest-*` absents de `trixie`, `trixie-fasttrack` 404) | `VBoxGuestAdditions_7.2.8.iso` (extraction binaires user-space `VBoxClient` + modules mainline Linux 6.12 `vboxguest`/`vboxsf`/`vmwgfx` + `xserver-xorg-video-vmware`) | `BUILD_SOURCE` (Option A) | `VERIFIE` | SHA256 officiel Oracle vérifié : `169acb9361ade42d32500f51b48ad366fdfdb094b5e3fb422d640c1416a6b216`. Repli automatique vers Option B (`xserver-xorg-video-vmware` + `spice-vdagent` + `qemu-guest-agent`). |
| Snapshots bootables GRUB (`grub-btrfs` absent de `trixie`) | `Antynea/grub-btrfs` tag `v4.14` commit `2fcfbe967637166b88dadd49c834807243a941bf` | `BUILD_SOURCE` (Option A) | `VERIFIE` | Tarball SHA256 `903d56425762daae598acb132d4f0f23ded87ab024da9e09cef9bbe305993f5b` ; scripts POSIX purs dépendant uniquement de `btrfs-progs`, `gawk`, `inotify-tools` (tous en `trixie/main`). |
| Exclusion Baloo / Akonadi / KMail | Pinning `-1` sur `akonadi-*`, `kmail`, `kdepim-*`, `kde-full`, `kde-standard` **uniquement pendant le build ISO** (retiré post-installation). `baloo6` (dépendance dure de `dolphin`) laissé installé mais démon désactivé (`baloofilerc`, `kde-baloo.service` masqué, autostart `Hidden=true`). | Config système | `VERIFIE` | `apt-cache depends dolphin` impose `baloo6` ; le retrait du pin post-install garantit la liberté APT sur système installé (Avenant 1). |
| ROS 2 + Gazebo + MoveIt2 | Lab Ubuntu 24.04 (`mazz-lab-robotics`) | `REMPLACE_LAB` | `VERROUILLE` | ROS 2 Jazzy cible officiellement Ubuntu 24.04 LTS, pas Debian Trixie. |
| OpenFOAM + Geant4 | Lab dédié (`mazz-lab-physics`) | `REMPLACE_LAB` | `VERROUILLE` | Chaînes scientifiques C++/CMake/MPI isolées de la base Debian. |
| Bio-Chimie Python (`RDKit`, `Biopython`) | Environnement `uv`/`pixi` (`mazz-lab-bio-chem`) | `REMPLACE_LAB` | `VERROUILLE` | Évite tout conflit de bibliothèques Python avec les paquets système. |
| Sandbox analyse binaire | Conteneur réseau coupé + Bubblewrap/Firejail (`mazz-lab-cyber`) | `REMPLACE_LAB` | `VERROUILLE` | Isolation stricte `$HOME` et réseau pour l'analyse défensive/pédagogique. |

---

## 3. Journal de vérification `apt-cache policy` — Phase 1 (M1 CORE, 2026-11-28)

Audit exécuté dans `debian:trixie` (`deb.debian.org/debian trixie`, `trixie-updates`, `security.debian.org trixie-security`, `main contrib non-free-firmware`).

| Phase | Paquet demandé | Nom vérifié `debian:trixie` | Version candidat | Composant | Décision | Date |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | Noyau Linux 6.12 LTS | `linux-image-amd64` | `6.12.118-1` | `trixie-security/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Boot Live | `live-boot`, `live-config`, `live-config-systemd` | `1:20250815~deb13u1`, `11.0.5` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Outils build ISO | `live-build`, `debootstrap`, `squashfs-tools`, `xorriso` | `1:20250505+deb13u1`, `1.0.141`, `4.6.1`, `1.5.6` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | GRUB EFI & BIOS + dual-boot | `grub-efi-amd64`, `grub-efi-amd64-bin`, `grub-pc`, `grub-pc-bin`, `shim-signed`, `efibootmgr`, `os-prober` | `2.12-9+deb13u4`, `1.51~1+deb13u1`, `18-2`, `1.83` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Installeur Calamares | `calamares`, `calamares-settings-debian` | `3.3.14-1`, `13.0.13-1` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Stockage / FS / LUKS2 | `btrfs-progs`, `dosfstools`, `e2fsprogs`, `parted`, `gdisk`, `cryptsetup`, `cryptsetup-initramfs` | `6.14-1`, `4.2-1.2`, `1.47.2`, `3.6-5`, `1.0.10`, `2:2.7.5-2` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Snapshots Btrfs | `snapper`, `inotify-tools`, `gawk` | `0.10.6-1.2`, `4.23.9.0-2+b1`, `1:5.2.1-2+b1` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | `grub-btrfs` | *(absent de trixie)* | `ABSENT` | — | `BUILD_SOURCE` (`v4.14`, commit `2fcfbe96...`) | 2026-11-28 |
| M1 | Plasma 6.3 minimal | `plasma-desktop`, `plasma-workspace`, `sddm`, `sddm-theme-breeze`, `kwin-wayland`, `kwin-x11`, `konsole`, `dolphin`, `plasma-nm`, `plasma-pa`, `powerdevil`, `kscreen`, `systemsettings`, `polkit-kde-agent-1`, `xdg-desktop-portal-kde` | `4:6.3.6-*`, `0.21.0+git...`, `4:25.04.*` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | `plasma-workspace-wayland` / `-x11` | *(fusionnés dans `plasma-workspace` + `kwin-*`)* | `ABSENT` | — | Remplacé par `plasma-workspace` + `kwin-wayland` + `kwin-x11` | 2026-11-28 |
| M1 | Xorg & pilotes vidéo | `xorg`, `xserver-xorg-video-vmware`, `xserver-xorg-video-vesa`, `xserver-xorg-input-all`, `mesa-vulkan-drivers`, `intel-media-va-driver` | `1:7.7+24`, `1:13.4.0-1`, `25.0.7`, `25.2.3` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Audio & Réseau | `pipewire`, `pipewire-audio`, `pipewire-pulse`, `pipewire-alsa`, `wireplumber`, `network-manager`, `wpasupplicant`, `openssh-client`, `systemd-timesyncd` | `1.4.2-1`, `0.5.8-2`, `1.52.1-1`, `2:2.10-24` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Firmware & microcodes | `firmware-linux-free`, `firmware-misc-nonfree`, `firmware-iwlwifi`, `firmware-realtek`, `firmware-intel-graphics`, `firmware-intel-sound`, `intel-microcode`, `amd64-microcode` | `20241210-2`, `20250410-2`, `3.20260925.1` | `main` & `non-free-firmware` | `VERIFIE_APT` | 2026-11-28 |
| M1 | VirtualBox Guest Additions | `virtualbox-guest-utils`, `virtualbox-guest-x11` *(absents de trixie)* | `ABSENT` | — | `BUILD_SOURCE` (`VBoxGuestAdditions_7.2.8.iso` user-space + `vmwgfx`/`xserver-xorg-video-vmware`) | 2026-11-28 |
| M1 | Agents VM génériques | `qemu-guest-agent`, `spice-vdagent` | `1:10.0.13+ds`, `0.22.1-4.1` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | ZRAM & OOM | `systemd-zram-generator`, `earlyoom` | `1.2.1-2`, `1.8.2-1` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Pare-feu | `ufw`, `nftables` | `0.36.2-9`, `1.1.3-1` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Conteneurs rootless | `podman`, `distrobox`, `uidmap`, `slirp4netns`, `fuse-overlayfs` | `5.4.2`, `1.8.1.2-1`, `1:4.17.4`, `1.2.1`, `1.14` | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |
| M1 | Utilitaires système | `sudo`, `curl`, `ca-certificates`, `gnupg`, `git`, `nano`, `btop`, `locales`, `keyboard-configuration`, `console-setup`, `lsb-release` | tous vérifiés | `trixie/main` | `VERIFIE_APT` | 2026-11-28 |

---

## 4. Décisions M2 SEED (Identité sur mesure & Bureau complet, 2026-11-29)

| Phase | Besoin / Paquet | Décision `debian:trixie` | Statut | Justification |
| --- | --- | --- | --- | --- |
| M2 | Suppression traces Debian (`desktop-base`, `calamares-settings-debian`) | Retirés de l'ISO + pin `-1` temporaire en build uniquement (retiré post-install) ; remplacés par `mazz-artwork`, `mazz-desktop-config` et configuration Calamares MAZZ complète (`/etc/calamares/modules/*.conf`, `/usr/bin/mazz-install`) | `VERIFIE` | Zéro trace Debian/KDE sur les surfaces visibles (Avenant 4 §1), tout en préservant `ID_LIKE=debian`, `VERSION_CODENAME=trixie` et `/usr/share/mazz-os/legal/index.html`. |
| M2 | Remplacement `plasma-welcome` | Remplacé par `/usr/share/mazz-os/welcome/index.html` (`mazz-welcome.desktop`) + page légale dédiée | `VERIFIE` | Évite tout logo/texte KDE Welcome ; page sobre 100 % MAZZ OS hors-ligne. |
| M2 | Autologin Live SDDM (`user-setup`, `live-tools`) | Ajout explicite de `user-setup` (`1.107`) et `live-tools` (`1:20240525`) dans `mazz-core.list.chroot` | `VERIFIE_APT` | `--apt-recommends false` empêchait `live-config` de tirer `user-setup`, empêchant la création de l'utilisateur `mazz` en session Live. |
| M2 | Bureau quotidien SEED | `firefox-esr`, `firefox-esr-l10n-fr`, `kate`, `okular`, `gwenview`, `spectacle`, `ark`, `kcalc`, `plasma-systemmonitor`, `kinfocenter`, `plasma-discover`, `plasma-discover-backend-flatpak`, `flatpak`, `gdebi`, `libfuse2t64`, `qt6-style-kvantum`, `cups`, `bluez`, `bluedevil`, `print-manager` | `VERIFIE_APT` | Bureau quotidien complet sans bloat ; `cups` en activation socket et `bluetooth` conditionnel (`/sys/class/bluetooth`). |

---

## 5. Décisions M3 SPROUT (Catalogue 18 méta-paquets, CLI `mazz`, Labs & Outils absents de Trixie, 2026-11-29)

### 5.1 Paquets quotidiens préinstallés dans SPROUT (`mazz-everyday-apps.list.chroot`)
- `vlc`, `ffmpeg`, `gstreamer1.0-libav`, `gstreamer1.0-plugins-good`, `gstreamer1.0-plugins-bad`, `gstreamer1.0-plugins-ugly`, `skanlite`, `fonts-noto`, `bubblewrap`, `firejail` — tous `VERIFIE_APT` dans `debian:trixie`.

### 5.2 Les 18 méta-paquets officiels (`packages/meta/build-meta-debs.py` → `/var/cache/mazz-meta-repo`)
Tous les noms de paquets en `Depends`/`Recommends` des 18 méta-paquets (`mazz-core`, `mazz-dev`, `mazz-cad-mech`, `mazz-elec-embedded`, `mazz-robotics`, `mazz-physics-sim`, `mazz-math-data`, `mazz-bio-chem`, `mazz-auto-aero`, `mazz-cyber-re`, `mazz-research-docs`, `mazz-apps-office`, `mazz-apps-media`, `mazz-apps-gaming`, `mazz-apps-internet`, `mazz-apps-virtualization`, `mazz-apps-system`, `mazz-gpu-nvidia`) sont validés à chaque build CI par le job bloquant **`sprout-tools-proof`** (`apt-get install --simulate` sur les 18 packs → `reports/tools-resolution.md`) et par installation réelle de `mazz-dev`, `mazz-math-data` et `mazz-research-docs`.

### 5.3 Paquets absents de `debian:trixie` et routage documenté

| Outil souhaité | Statut `debian:trixie` | Remplacement officiel MAZZ OS |
| --- | --- | --- |
| ROS 2 (Jazzy), Gazebo Harmonic, MoveIt 2 | `ABSENT` (Ubuntu-only) | `REMPLACE_LAB` — `mazz lab create robotics` (`ubuntu:24.04` rootless) |
| `calculix-ccx`, `elmerfem`, `geant4` | `ABSENT` | `REMPLACE_LAB` — `mazz lab create physics` (compilation CMake / `pixi` isolée) |
| `platformio`, `arduino-cli` | `ABSENT` | Environnement Python `venv`/`uv` (`pip install platformio`) ou binaire officiel dans `$HOME/.local/bin` |
| `julia`, `sagemath`, `duckdb` | `ABSENT` | `juliaup` / `uv` / binaire officiel utilisateur ou Lab isolé |
| `ghidra`, `rizin`, `radare2`, `cutter`, `volatility3` | `ABSENT` | `REMPLACE_LAB` — `mazz lab create cyber` (Ghidra archive officielle, Cutter AppImage, Volatility 3 `venv`) |
| `typst`, `zotero`, `logseq` | `ABSENT` | `REMPLACE_FLATPAK` / binaire officiel (`org.zotero.Zotero`, `com.logseq.Logseq`, `cargo install typst-cli`) |
| `nvidia-driver` sur GPU pré-Maxwell (Kepler/Fermi) | `NON SUPPORTE` par `550.x` | Conserver le pilote libre `nouveau` (documenté dans `docs/INSTALL_ANYTHING.md` et `mazz-hw-adapt`) |

