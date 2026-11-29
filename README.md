# MAZZ OS

> **Engineering Tomorrow — Living Engineering**  
> Système d'exploitation open source multidisciplinaire (ingénierie R&D & usage quotidien complet), conçu par **MAZZ ÆNGENIUM** (*basé sur Debian 13 « Trixie »*).

---

## Les 3 éditions ISO (hybrides BIOS + UEFI, `amd64`)

| Jalon | Tag | Contenu | Plafond ISO |
| --- | --- | --- | --- |
| **M1 CORE** | `v0.1.0-core` | Socle minimal Debian 13 + noyau 6.12 LTS + Plasma 6.3 + Calamares Btrfs (`@ @home @log @cache`, `zstd:1`, LUKS2) + Snapper + `grub-btrfs` + ZRAM + UFW + VirtualBox Guest Additions 7.2.8 | ≤ 2,6 Go |
| **M2 SEED** | `v0.1.0-seed` | CORE + refonte visuelle 100 % MAZZ OS sur toutes les surfaces (GRUB 3D, Plymouth 3D 72 frames, SDDM, Plasma SVG, Aurorae, Kvantum, GTK3/4, icônes 100 %, curseurs, Calamares MAZZ) + zéro trace visible Debian/KDE + menu curé + suite QA automatisée | ≤ 3,0 Go |
| **M3 SPROUT** | `v0.2.0-sprout` | SEED + applications multimédia/quotidiennes + **18 méta-paquets `mazz-*`** (dépôt APT local embarqué) + **4 Labs Distrobox rootless** (`robotics`, `physics`, `bio-chem`, `cyber`) + CLI **`mazz`** + **`mazz-hw-adapt.service`** + sandbox Bubblewrap sans réseau ni `$HOME` | ≤ 3,4 Go |

---

## Prise en main rapide (`mazz` CLI)

```bash
mazz doctor                       # Diagnostic réel du système (RAM, Btrfs, ZRAM, i386, Flatpak, systemd)
mazz list                         # Lister les 18 méta-paquets officiels et les 4 Labs
mazz install dev math-data        # Installer des packs d'ingénierie (avec snapshot Btrfs automatique)
mazz install apps-office          # Installer la suite bureautique complète (LibreOffice FR + Thunderbird)
mazz lab create robotics          # Créer le Lab isolé Ubuntu 24.04 / ROS 2 Jazzy (téléchargé à la demande)
mazz snapshot list                # Lister les snapshots Btrfs Snapper bootables depuis GRUB
mazz sandbox run --ro ./f -- file /work/f   # Exécuter un outil sans réseau ni accès à $HOME
mazz profile status               # Voir le profil matériel détecté (vm | workstation)
```

---

## Documents de référence

- **[CAHIER_DES_CHARGES.md](CAHIER_DES_CHARGES.md)** — Document maître (vision, architecture, DA, feuille de route).
- **[AGENTS.md](AGENTS.md)** — Règles d'ingénierie verrouillées et garde-fous non négociables.
- **[docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)** & **[docs/DESIGN_COVERAGE.md](docs/DESIGN_COVERAGE.md)** — Design system complet et matrice de couverture visuelle.
- **[docs/INSTALL_ANYTHING.md](docs/INSTALL_ANYTHING.md)** — Guide des 6 méthodes d'installation (APT, Flatpak/Flathub, AppImage, `.deb`, Distrobox, Wine/Proton/VM et limites honnêtes).
- **[docs/PACKAGE_DECISIONS.md](docs/PACKAGE_DECISIONS.md)** — Registre vérifié (`apt-cache policy`) et routage des paquets absents de Trixie.
- **[docs/VIRTUALBOX_CHECKLIST.md](docs/VIRTUALBOX_CHECKLIST.md)** & **[docs/HUMAN_REVIEW_CHECKLIST.md](docs/HUMAN_REVIEW_CHECKLIST.md)** — Protocoles de validation VirtualBox 7.2 et revue humaine.
- **[LICENSES.md](LICENSES.md)** & **[NOTICE](NOTICE)** — Licences open source et attributions Debian / KDE.

---

## Commandes développeur (`Makefile`)

> **Build ISO :** la compilation complète des ISO s'exécute sur **GitHub Actions** (`.github/workflows/build-iso.yml`). La cible `make iso-local` est verrouillée par défaut pour préserver l'espace disque local.

```bash
make lint        # Vérifie arborescence, taille (< 5 Mo), fins de ligne LF, absence de secrets/clés, branding
make assets      # Exécute le pipeline d'assets (3D, SVG, Plasma, curseurs, icônes)
make vm-test     # Guide de test VirtualBox 7.2 pour les ISO dans releases/
```

---

## Avancement par jalons

- [x] **Phase 0 (`v0.0`)** — Fondations du dépôt, règles, documentation, `Makefile` & `lint`
- [x] **M1 CORE (`v0.1.0-core`)** — ISO hybride BIOS+UEFI minimale bootable, Calamares Btrfs + Snapper + `grub-btrfs`, CI complète
- [x] **M2 SEED (`v0.1.0-seed`)** — Identité 100 % MAZZ OS (GRUB/Plymouth 3D/SDDM/Plasma/Aurorae/Kvantum/GTK/Icônes/Curseurs/Calamares), `scan-branding.py` 0 violation, QA automatisée
- [x] **M3 SPROUT (`v0.2.0-sprout`)** — 18 méta-paquets `mazz-*`, 4 Labs Distrobox rootless, CLI `mazz`, `mazz-hw-adapt.service`, preuve d'installation CI (`reports/tools-resolution.md`)
- [ ] **Hors périmètre V0.2 (jalons ultérieurs V0.3+)** — `MAZZ Forge`, `TESSERA` (IA locale / HUD), `MAZZ Code`, `MazzRE`, Secure Boot V1.0
