# MAZZ OS — Guide « Installer n'importe quel logiciel »

> **Principe fondamental (Avenant 1) :** MAZZ OS est un système d'exploitation **généraliste et libre**, autant taillé pour le quotidien (bureautique, multimédia, jeu, web) que pour l'ingénierie R&D. Vous n'êtes jamais enfermé dans un catalogue restreint.

MAZZ OS active par défaut l'accès complet aux **6 méthodes d'installation Linux modernes** ainsi qu'aux **18 méta-paquets officiels `mazz-*`** et aux **4 Labs Distrobox rootless**.

---

## Vue d'ensemble des 6 méthodes

| # | Méthode | Usage recommandé | Exemple rapide |
| --- | --- | --- | --- |
| 1 | **APT + `mazz`** (`main`, `contrib`, `non-free`, `non-free-firmware`, `trixie-backports`, `i386`) | Logiciels système, packs d'ingénierie, pilotes, Steam/Wine | `mazz install dev` ou `sudo apt install blender` |
| 2 | **Flatpak / Flathub** (intégré à **Logiciels / Discover**) | Applications bureau récentes et sandboxées (Discord, Spotify, Blender, OBS, VS Code…) | `flatpak install flathub org.blender.Blender` |
| 3 | **AppImage** (`libfuse2t64` préinstallé) | Applications portables autonomes (Cutter, KiCad nightly, Obsidian, Bambu Studio…) | `chmod +x App.AppImage && ./App.AppImage` |
| 4 | **Paquets `.deb` tiers** (`gdebi` + `apt`) | Logiciels distribués en `.deb` par leur éditeur (VS Code, Chrome, Zoom, Steam…) | Double-clic (Installeur de paquets) ou `sudo apt install ./paquet.deb` |
| 5 | **Distrobox / Podman rootless** | Logiciels conçus pour **Ubuntu**, **Fedora** ou **Arch Linux (AUR)** sans polluer le système | `mazz lab create robotics` ou `distrobox create ...` |
| 6 | **Wine / Proton / Steam / Machine virtuelle** | Jeux et utilitaires Windows (avec limites transparentes ci-dessous) | `mazz install apps-gaming` ou `mazz install apps-virtualization` |

---

## 1. APT & Méta-paquets `mazz-*` (dépôts complets + `backports` + `i386`)

Après installation par Calamares, MAZZ OS configure automatiquement :
- `trixie`, `trixie-updates`, `trixie-security` avec **tous les composants** (`main contrib non-free non-free-firmware`) ;
- `trixie-backports` (priorité `100` : jamais installé par accident, disponible à la demande via `-t trixie-backports`) ;
- L'architecture **multiarch `i386`** (indispensable pour Steam et Wine 32-bit) ;
- Le dépôt local `/var/cache/mazz-meta-repo` contenant les **18 méta-paquets MAZZ OS**.

```bash
# Lister les 18 méta-paquets et les 4 Labs
mazz list

# Installer un ou plusieurs packs (crée automatiquement un snapshot Btrfs avant installation !)
mazz install dev math-data
mazz install apps-office apps-media

# Installer n'importe quel paquet Debian directement
sudo apt update && sudo apt install <paquet>

# Installer une version plus récente depuis trixie-backports (ex. noyau, Mesa)
sudo apt install -t trixie-backports <paquet>

# Installer un paquet .deb téléchargé (résout automatiquement les dépendances)
sudo apt install ./mon-logiciel.deb
```

### Pilote propriétaire NVIDIA (optionnel)
MAZZ OS n'installe **jamais** de pilote propriétaire par défaut. Si vous disposez d'un GPU NVIDIA récent (architecture Maxwell ou supérieure, supportée par le pilote Debian 13 `550.x`) :

```bash
nvidia-detect
mazz install mazz-gpu-nvidia
sudo apt install nvidia-driver
```

> **Attention GPU NVIDIA anciens (Kepler / Fermi / Tesla, pré-Maxwell) :** le pilote `550.x` ne les prend plus en charge ; conservez le pilote libre `nouveau` intégré au noyau Linux 6.12.

---

## 2. Flatpak & Flathub (via « Logiciels » ou CLI)

Flathub est préconfiguré et directement intégré dans l'application **Logiciels** (Discover) du menu MAZZ OS. Les applications Flatpak héritent automatiquement du thème MAZZ Obsidian (via les overrides GTK/Qt préconfigurés).

```bash
# Rechercher et installer depuis Flathub
flatpak search spotify
flatpak install flathub com.spotify.Client
flatpak install flathub com.discordapp.Discord
flatpak install flathub org.zotero.Zotero

# Mettre à jour toutes les applications Flatpak
flatpak update
```

---

## 3. AppImage (exécutables portables)

`libfuse2t64` est préinstallé dans MAZZ OS : les AppImage fonctionnent immédiatement sans manipulation système.

```bash
chmod +x MonApplication.AppImage
./MonApplication.AppImage
```

Pour isoler une AppImage non fiable sans accès réseau ni accès à votre `$HOME` :

```bash
mazz sandbox run --ro ./MonApplication.AppImage -- /work/MonApplication.AppImage
```

---

## 4. Paquets `.deb` tiers (`gdebi` / `apt`)

Deux façons équivalentes et sûres (résolution complète des dépendances) :
- **Interface graphique :** double-cliquez sur le fichier `.deb` dans **Fichiers** (Dolphin) → **Installeur de paquets** (`gdebi`).
- **Terminal :** `sudo apt install ./fichier.deb` (préféré à `dpkg -i` car `apt` télécharge automatiquement les dépendances manquantes).

---

## 5. Distrobox / Podman rootless — Exécuter des logiciels Ubuntu, Fedora ou Arch/AUR

Si un logiciel n'existe que pour Ubuntu, Fedora ou l'AUR d'Arch Linux, créez un conteneur **rootless** (sans droits root) et exportez l'application dans votre menu MAZZ OS en une commande :

### Exemple A — Logiciel Ubuntu (ex. ROS 2 Jazzy ou PPA Ubuntu)
```bash
# Via le Lab officiel MAZZ :
mazz lab create robotics
mazz lab enter robotics

# Ou un conteneur Ubuntu libre :
distrobox create --name ubuntu-24 --image ubuntu:24.04
distrobox enter ubuntu-24
```

### Exemple B — Logiciel Fedora (ex. paquets récents COPR / RPM)
```bash
distrobox create --name fedora-work --image registry.fedoraproject.org/fedora:41
distrobox enter fedora-work
sudo dnf install <paquet>
distrobox-export --app <paquet>
```

### Exemple C — Logiciel Arch Linux / AUR (via `yay` ou `paru`)
```bash
distrobox create --name arch-aur --image archlinux:latest
distrobox enter arch-aur
sudo pacman -Syu --noconfirm base-devel git
# Puis compiler/installer n'importe quel paquet AUR et l'exporter :
distrobox-export --app <binaire>
```

---

## 6. Logiciels et jeux Windows (Steam/Proton, Wine, VM) — Limites honnêtes

MAZZ OS propose deux méta-paquets dédiés :
- **`mazz install apps-gaming`** : `steam-installer`, `wine`, `wine64`, `wine32:i386`, `winetricks`, `lutris`, `gamemode`, `vulkan-tools`, `mangohud`.
- **`mazz install apps-virtualization`** : `qemu-system-x86`, `libvirt-daemon-system`, `virt-manager`, `ovmf` (UEFI).

### Ce qui fonctionne très bien
- La grande majorité des jeux PC solo et coopératifs via **Steam Play / Proton** et **Lutris** (consultez [ProtonDB](https://www.protondb.com/)).
- De nombreux utilitaires Win32/Win64 légers via **Wine** / **Bottles** (Flatpak).
- Des machines virtuelles Windows complètes dans **Virt-Manager (QEMU/KVM)** pour les logiciels métiers exigeants.

### Limites réelles et honnêtes (à connaître avant d'essayer)
- **Anti-triches noyau (kernel-level anti-cheat) :** les jeux exigeant un pilote anti-triche noyau Windows exclusif (ex. Riot Vanguard / Valorant, certains titres EA/Faceit/BattleEye non activés pour Proton) **ne fonctionnent pas sous Linux**, même via Wine ou Proton.
- **Suites Windows propriétaires complexes :** **Adobe Creative Cloud** (Photoshop, Premiere, After Effects), **Microsoft Office desktop natif**, **SolidWorks** et **AutoCAD** ne sont pas officiellement supportés sous Wine. Alternatives natives disponibles dans MAZZ OS : GIMP/Krita/Inkscape/Kdenlive (`mazz-apps-media`), LibreOffice (`mazz-apps-office`), FreeCAD/OpenSCAD (`mazz-cad-mech`), ou une VM Windows dédiée.
- **DirectX 12 / Vulkan :** la traduction DXVK/VKD3D nécessite un GPU prenant en charge **Vulkan 1.3+**. Les très anciens GPU intégrés (comme Intel HD 530 / Skylake) ont un support Vulkan partiel : certains jeux DX12 récents peuvent échouer ou tourner lentement.
- **GPU passthrough en VM :** exécuter un logiciel 3D Windows à pleine vitesse dans QEMU/KVM requiert **deux GPU** (ou iGPU + dGPU) et le support matériel **IOMMU / VT-d**.

---

## Pourquoi Snap (`snapd`) n'est pas préinstallé ?

MAZZ OS privilégie **APT** (socle Debian stable), **Flatpak / Flathub** (standard bureau ouvert, décentralisé, sans démon propriétaire) et **Distrobox / Podman** (conteneurs OCI rootless). `snapd` n'est donc pas installé par défaut afin d'économiser la RAM, le temps de démarrage et d'éviter les montages `loop` permanents. Si vous avez absolument besoin d'un paquet uniquement publié en Snap, Debian 13 reste libre : `sudo apt install snapd` fonctionne normalement.

---

## Sécurité : Snapshots Btrfs & Sandbox

Avant d'installer un pack lourd, `mazz install` crée automatiquement un snapshot **Snapper** sur les installations Btrfs. En cas de régression :

```bash
mazz snapshot list
mazz snapshot restore <numero>
```

Pour exécuter un outil ou binaire non fiable **sans accès réseau ni accès à vos fichiers personnels (`$HOME`)** :

```bash
mazz sandbox run --ro ./fichier-a-inspecter -- file /work/fichier-a-inspecter
```
