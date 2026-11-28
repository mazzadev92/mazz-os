# MAZZ OS — Architecture Technique

Ce document résume l'architecture système de référence de **MAZZ OS**, en cohérence stricte avec [CAHIER_DES_CHARGES.md](../CAHIER_DES_CHARGES.md) et [AGENTS.md](../AGENTS.md).

---

## 1. Architecture en 3 couches

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ COUCHE 3 — ÉCOSYSTÈME NATIF MAZZ ÆNGENIUM                                │
│  MAZZ Code · MAZZ Reverse Engine (MazzRE) · TESSERA · MAZZ Forge         │
├──────────────────────────────────────────────────────────────────────────┤
│ COUCHE 2 — LABS ISOLÉS & REPRODUCTIBLES (Distrobox + Podman + uv/pixi)   │
│  mazz-lab-robotics (Ubuntu + ROS 2 + Gazebo + MoveIt2)                   │
│  mazz-lab-physics  (OpenFOAM + Geant4 + ElmerFEM)                        │
│  mazz-lab-bio-chem (RDKit + PyMOL + GROMACS via uv/pixi)                 │
│  mazz-lab-cyber    (Sandbox réseau coupé / Bubblewrap / Firejail)        │
├──────────────────────────────────────────────────────────────────────────┤
│ COUCHE 1 — SOCLE NATIF DEBIAN 13 « TRIXIE » + MÉTA-PAQUETS APT (mazz-*)  │
│  Linux 6.12 LTS · KDE Plasma 6.3 (Qt6 unifié) · Calamares                │
│  Btrfs (@ @home @log @cache, zstd:1) + Snapper + grub-btrfs · ZRAM       │
│  PipeWire · NetworkManager · UFW (nftables) · VirtualBox Guest Additions │
└──────────────────────────────────────────────────────────────────────────┘
```

### Justification des choix structurants
- **Debian 13 « Trixie » + `live-build` :** stabilité ABI industrielle, zéro bloat propriétaire, construction 100 % scriptée en CI (recette éprouvée de type Kali Linux), aucun fork de paquets Debian.
- **Labs Distrobox / Podman rootless :** évite tout conflit de dépendances C++/Python/Qt (notamment ROS 2 qui cible Ubuntu et non Debian) tout en exportant les applications GUI directement dans le menu KDE Plasma.
- **KDE Plasma 6.3 (Qt6) :** cohérence visuelle native avec les outils majeurs d'ingénierie basés sur Qt (FreeCAD, MazzRE, Wireshark, ParaView, Gazebo, KiCad) et faible empreinte RAM une fois Baloo/Akonadi exclus.
- **Btrfs + Snapper + `grub-btrfs` :** filet de sécurité systématique avant chaque mise à jour ou installation de discipline, avec retour arrière bootable depuis GRUB.

---

## 2. Profils matériels adaptatifs (`mazz-hw-adapt`)

Le service `mazz-hw-adapt.service` (implémenté en Phase 3) inspecte `systemd-detect-virt`, la RAM, le GPU PCI et le type de disque pour sélectionner automatiquement l'un des 3 profils :

| Profil | Déclenchement automatique | Réglages clés |
| --- | --- | --- |
| **`vm`** | Détection VirtualBox / KVM / hyperviseur ou RAM ≤ 6 Go | Blur KWin désactivé, fond statique, animations 120 ms, ZRAM actif, VMSVGA/X11 sûr sous VBS/NEM |
| **`workstation`** | Bare-metal CPU + iGPU (ex. i5-6500 / Intel HD 530 / 16 Go) | Wayland + Mesa `iris`/`anv` Vulkan + VA-API, ZRAM `zstd`, `ananicy-cpp`, `irqbalance`, `llama.cpp` AVX2/Vulkan |
| **`apex`** | GPU dédié NVIDIA (CUDA) ou AMD (ROCm) + ≥ 16 Go RAM | Effets complets 60 fps, accélération GPU dans les Labs Podman/Distrobox, grands modèles locaux |

---

## 3. Budget ressources (objectifs vérifiables)

| Métrique | Cible verrouillée | Méthode de mesure |
| --- | --- | --- |
| **Taille ISO Core (V0.1)** | ≤ **2,6 Go** | `ls -lh` + `sha256sum` dans le job CI `build-iso.yml` |
| **RAM au repos (VM 4 Go)** | ≤ **850 Mo** | `free -m` juste après ouverture de session Plasma |
| **Services en échec** | **0** | `systemctl --failed` strictement vide |
| **Temps de boot VirtualBox** | ≤ **25 s** | `systemd-analyze` (EFI, 2 vCPU, 4 Go RAM) |
| **Initramfs Plymouth** | **< 15 Mo** de frames | Taille du thème `/usr/share/plymouth/themes/mazz` |

---

## 4. Chaîne de fabrication (GitOps)

1. **Développement local (`D:\MAZZ OS`) :** édition des configs, thèmes, scripts, paquets `.deb` légers, vérification `make lint` et tests unitaires.
2. **Usine ISO Cloud (GitHub Actions) :** construction reproductible dans un conteneur `debian:trixie` avec cache APT, vérification taille ISO et publication d'artefact + fichier `SHA256SUMS`.
3. **Validation réelle (VirtualBox 7.2 sur hôte Windows 11) :** téléchargement de l'ISO dans `releases/` (ignoré par Git) et exécution complète de [VIRTUALBOX_CHECKLIST.md](VIRTUALBOX_CHECKLIST.md).
