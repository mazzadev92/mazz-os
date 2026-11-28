# MAZZ OS — Cahier des Charges Complet & Architecture Technique

> **Projet :** MAZZ OS *(by MAZZ ÆNGENIUM)*  
> **Signature :** *Engineering Tomorrow — Living Engineering*  
> **Principe fondateur :** *« Le réel n’est pas ce qui borne l’idée ; il est ce qui l’oblige à devenir juste. »*  
> **Initiateur :** Eren Tipirdamaz  
> **Version du document :** 1.0 (Cahier des Charges Maître)  
> **Date :** Novembre 2026

---

## 1. Vision & Positionnement Produit

### 1.1 Le concept : « Le Kali Linux de l’ingénieur R&D multidisciplinaire »
Là où **Kali Linux** rassemble un écosystème modulaire de référence pour la cybersécurité, **MAZZ OS** ambitionne de devenir la **station de travail souveraine, open source et multidisciplinaire de l’ingénieur R&D**, réunissant sous une même cohérence technique et esthétique l’ensemble des champs explorés par **MAZZ ÆNGENIUM** :

1. **Informatique & Technologie** *(développement système, IA locale, rétro-ingénierie, cybersécurité défensive)*
2. **Biologie, Chimie, Sciences & Physique** *(calcul scientifique, simulation CFD/FEM, bio-informatique, modélisation moléculaire)*
3. **Robotique, Électronique & Mécanique** *(CAO/FAO, circuits PCB, FPGA, systèmes embarqués, ROS 2)*
4. **Automobile, Aérospatial & Systèmes Critiques** *(bus CAN, télémétrie, drones/autopilotes, SDR/RF, simulations temps réel)*

### 1.2 La méthode ÆNGENIUM intégrée jusque dans l’OS
L’ergonomie du système reflète directement les 4 phases de travail de MAZZ ÆNGENIUM :
- **01 · OBSERVER** — Télémétrie système réelle, sondes matérielles, analyseurs de protocole, microscope binaire (*MazzRE*).
- **02 · MODÉLISER** — CAO 3D, schémas électroniques, simulations physiques, notebooks mathématiques.
- **03 · PROTOTYPER** — Compilation native, firmwares embarqués, impression 3D, jumeaux numériques robotiques, *MAZZ Code*.
- **04 · ÉPROUVER** — Benchmarks, sandboxes isolées, snapshots système réversibles, rapports reproductibles.

### 1.3 Différenciation clé (« Tony Stark » sans cliché)
Conformément à la direction artistique officielle de MAZZ ÆNGENIUM :
- **Zéro esthétique « hacker néon / Matrix »**, zéro fausses courbes animées ou données décoratives.
- **Souveraineté totale** : 100 % hors-ligne possible, zéro télémétrie, zéro compte obligatoire, zéro abonnement.
- **Écosystème maison natif** : MAZZ OS devient l’hôte naturel des logiciels MAZZ ÆNGENIUM existants (**MAZZ Code**, **MAZZ Reverse Engine / MazzRE**, **TESSERA**).
- **Efficience extrême** : conçu pour être fluide aussi bien sur une machine modeste ou en machine virtuelle (VirtualBox) que sur une station de calcul multi-GPU.

---

## 2. Audit Matériel & Contraintes Réelles (Station Hôte d’Eren)

L’analyse directe de la machine de développement révèle des caractéristiques déterminantes qui doivent piloter l’architecture de MAZZ OS dès le premier jour.

### 2.1 Inventaire matériel & logiciel mesuré

| Composant | Spécification réelle détectée | Impact direct sur MAZZ OS |
| --- | --- | --- |
| **Machine** | Lenovo `10FGS21K00` — Windows 11 Pro (Build 26200) | Poste de développement principal |
| **Processeur** | **Intel Core i5-6500** (Skylake, 4 cœurs / 4 threads, 3,20 GHz, AVX2) | Bon IPC single-core, 4 threads limitent les grosses compilations simultanées |
| **Mémoire vive** | **16 Go DDR4-2133** (8 + 4 + 4 Go ; **14,92 Go utilisables**) | 4 à 6 Go max allouables à VirtualBox ; ZRAM indispensable |
| **Carte graphique** | **Intel HD Graphics 530** (iGPU, 1 Go partagé, OpenGL 4.6, Vulkan 1.2, QuickSync VA-API) | **Aucun GPU NVIDIA dédié** → pas de CUDA local ; priorité Mesa `iris`/`anv` + Vulkan + CPU AVX2 |
| **Disque C:** | SSD SATA 256 Go (`SAMSUNG MZ7TY256HDHP`) — **14,3 Go libres** | **Critique** : WSL2 y réside ; impossible d’y compiler une grosse ISO sans saturer Windows |
| **Disque D:** | HDD SATA 7200 RPM 500 Go (`WDC WD5003ABYX`) — **25,4 Go libres** | Espace suffisant pour stocker les ISO (2–3 Go) et 1 VM dynamique, mais juste pour un chroot `live-build` complet |
| **Écran** | `1920 × 1200` (ratio 16:10) | Prévoir les fonds d’écran, GRUB et SDDM en 16:9 **et** 16:10 sans étirement |
| **Virtualisation** | **VirtualBox 7.2.8** + **WSL2 Debian 13.5 (Trixie)** + **VBS / Hyper-V actif** | Hyper-V actif fait tourner VirtualBox en mode NEM (plus lent en 3D logiciel) |

### 2.2 Les 5 décisions d’architecture imposées par cet audit

1. **IA Locale multi-backends (et non centrée uniquement sur CUDA)** :  
   MAZZ OS doit fonctionner impeccablement sur **CPU AVX2 + Intel Vulkan (`llama.cpp`) / OpenVINO** pour les machines sans carte dédiée, tout en proposant des paquets d’accélération modulaires (`mazz-gpu-intel`, `mazz-gpu-nvidia`, `mazz-gpu-amd`) et le **Cloud Burst gratuit (Colab/Kaggle)** hérité de MAZZ Code.
2. **Usine ISO Cloud-First (GitHub Actions) + Option Locale** :  
   Un build `live-build` consomme temporairement 15 à 35 Go d’espace disque. Avec 14,3 Go libres sur `C:` et 25,4 Go sur `D:`, compiler les ISO sur **GitHub Actions** (runners Ubuntu gratuits avec >70 Go SSD et CPU rapide) évite tout risque de saturation disque. L’ISO finale (~2,0 à 2,5 Go) est simplement téléchargée dans `D:\MAZZ OS\releases\` et testée dans VirtualBox. *(Si un disque externe USB3 ou 35 Go libres sur `D:` deviennent disponibles, le même script tournera aussi en local via WSL2 Debian 13.5 déplacé sur `D:`.)*
3. **ISO « Core » légère + Installation modulaire des disciplines** :  
   Plutôt qu’une ISO monolithique de 15 Go impossible à manipuler, l’ISO MAZZ OS reste compacte (**2,0 à 2,6 Go**), contenant le socle complet, toute la DA, les outils de base et le sélecteur **MAZZ Forge** permettant d’installer chaque discipline à la demande (en ligne ou via ISO d’extension offline optionnelle en V1.0).
4. **Mode VirtualBox First-Class (`mazz-hw-adapt`)** :  
   VirtualBox sous Windows 11 avec VBS/Hyper-V actif souffre si le compositeur bureau abuse du flou (blur) 3D. MAZZ OS pré-installe nativement `virtualbox-guest-utils` + `virtualbox-guest-x11`, détecte automatiquement la virtualisation (`systemd-detect-virt`) au démarrage et applique un profil graphique net, sans latence, à 0 % de saccade.
5. **Budget RAM maîtrisé (< 850 Mo au repos)** :  
   ZRAM (`zstd`), suppression des indexeurs gourmands (Baloo/Akonadi), et profilage précis des services pour que MAZZ OS soit ultra-réactif dès **4 Go de RAM** en VM et vole sur **16 Go** en natif.

---

## 3. Choix de la Distribution Socle & Architecture Logicielle

### 3.1 Comparatif technique des bases Linux (État de l’art fin 2026)

| Critère | **Debian 13 « Trixie » + `live-build`** *(Choix retenu)* | Arch Linux + `archiso` | Fedora Atomic / `bootc` | NixOS | Ubuntu LTS + Cubic |
| --- | --- | --- | --- | --- | --- |
| **Stabilité R&D long terme** | Excellente (ABI figée, noyau 6.12 LTS) | Moyenne (rolling, casse parfois CAO/IA) | Très bonne (rollbacks atomiques) | Excellente (reproductible) | Très bonne |
| **Contrôle complet de la marque** | Total (0 % bloat, recette Kali Linux) | Total | Bon (Containerfile OCI) | Total | Moyen (Snap, résidus Ubuntu) |
| **Catalogue scientifique natif** | Immense (64 000+ paquets `.deb`) | Très riche via AUR | Bon | Très bon mais non-FHS | Immense (PPAs, ROS 2 natif) |
| **Reproductibilité CI/CD (GitOps)** | Native (`live-build` en script pur) | Native (`archiso`) | Native (OCI/GitHub Actions) | Native (`flake.nix`) | Faible (Cubic est manuel/GUI) |
| **Prise en main utilisateur final** | Universelle (`apt`, `.deb`) | Intermédiaire / avancée | Déroutante (`/usr` lecture seule) | Courbe très raide | Universelle |
| **Synergie avec le PC d’Eren** | **WSL2 Debian 13.5 déjà présent** | Neutre | Nécessite Podman/Fedora | Neutre | Neutre |

### 3.2 Verdict : Debian 13 « Trixie » (Stable) + Architecture Hybride 3 Couches

Le point faible classique d’une distribution multidisciplinaire purement APT est le **conflit de dépendances** : ROS 2 cible officiellement Ubuntu, OpenFOAM/Geant4 demandent des chaînes C++/CMake précises, PyTorch/RDKit/FreeCAD ont des versions Python incompatibles, et la rétro-ingénierie de binaires inconnus exige une isolation stricte.

**MAZZ OS résout définitivement ce problème grâce à une architecture en 3 couches :**

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ COUCHE 3 — ÉCOSYSTÈME NATIF MAZZ ÆNGENIUM                                │
│  • MAZZ Code (IDE IA local)  • MazzRE (Qt6 Reverse Engineering)          │
│  • TESSERA Daemon & HUD      • MAZZ Forge (Gestionnaire de disciplines)  │
├──────────────────────────────────────────────────────────────────────────┤
│ COUCHE 2 — LABS ISOLÉS & REPRODUCTIBLES (Distrobox + Podman + uv/pixi)   │
│  • mazz-lab-robotics (Ubuntu + ROS 2 + Gazebo + MoveIt2, GUI exportées)  │
│  • mazz-lab-physics  (OpenFOAM + Geant4 + ElmerFEM + FEniCSx)            │
│  • mazz-lab-bio-chem (RDKit + PyMOL + GROMACS + BioPython via pixi/uv)   │
│  • mazz-lab-cyber    (Sandbox réseau coupé / Firejail / microVM analyse) │
├──────────────────────────────────────────────────────────────────────────┤
│ COUCHE 1 — SOCLE NATIF DEBIAN 13 « TRIXIE » + MÉTA-PAQUETS APT (mazz-*)  │
│  • Linux 6.12 LTS (option -rt) • Btrfs + Snapper • ZRAM zstd • PipeWire  │
│  • KDE Plasma 6.3 + Kvantum Qt6 unifié • Plymouth • SDDM • Calamares     │
│  • Outils natifs sans conflit : KiCad, FreeCAD, Blender, Wireshark, GCC  │
└──────────────────────────────────────────────────────────────────────────┘
```

> **Pourquoi cette architecture est supérieure :**  
> Un ingénieur peut lancer **Gazebo/ROS 2** (tournant dans `mazz-lab-robotics`) depuis le menu d’applications MAZZ OS exactement comme une application native, avec accès USB/série/GPU, **sans jamais corrompre la base Debian 13**.

---

## 4. Direction Artistique « Living Engineering » & Identité Visuelle

### 4.1 Synthèse des sources analysées (`D:\Mazz Laef`, `D:\AENGENIUM website`, `assets\3d_logo`)

L’inspection complète des dossiers révèle une identité visuelle exceptionnellement mature, cohérente et déjà riche en assets exploitables :

- **Système de couleurs officiel** (`src/site/tokens/colors.ts` & `tokens.css`) : une esthétique **Obsidienne profonde + Verts organiques minéraux (Forêt, Eucalyptus, Sauge) + Or Champagne de précision + Pierre chaude + Cuivre thermique**.
- **Point d’attention identitaire à arbitrer (Emblème principal)** :
  - Le site live (`D:\AENGENIUM website`) et le studio Remotion (`D:\Mazz Laef`) utilisent activement l’emblème 3D **Bioforge Leaf** (`bioforge-leaf.glb`, `01_logo_complete.glb`, 8 composants décomposés + animations turntable `.mp4` + séquence 4 étapes `Seed → Sprout → Form → Living Leaf`).
  - Le document `DIRECTION_ARTISTIQUE_OFFICIELLE.md` introduit également un **Monogramme Hexagonal « A »** géométrique (`public/brand/aengenium-systems-mark.svg`).
  - **Recommandation pour MAZZ OS :** utiliser **les deux en complémentarité fonctionnelle** (sauf décision contraire de ta part) :
    - **Bioforge Leaf 3D** → Splash Boot Plymouth (germination 4 phases), SDDM Login, fonds d’écran, avatar TESSERA, écran « À propos du système ».
    - **Monogramme Hexagonal ÆNGENIUM (SVG)** → Micro-icônes système (16 px / 24 px), icône de lanceur de menu, prompt terminal, glyphe GRUB minimal et barre d’état où un logo 3D détaillé perdrait en lisibilité.

### 4.2 Palette système officielle MAZZ OS (Tokens KDE / Qt6 / GTK / Terminal)

| Token | Hexadécimal | Usage système dans MAZZ OS |
| --- | --- | --- |
| **Obsidian Deep** | `#060907` | Fond GRUB, Plymouth, arrière-plan absolu |
| **Obsidian** | `#090D0A` | Fond de fenêtres principal, fond terminal |
| **Obsidian Raised** | `#0D130F` | Barres latérales, panneaux KDE, menus contextuels |
| **Obsidian Surface** | `#121714` | Cartes, champs de saisie, modales HUD |
| **Obsidian Border** | `#1D2A22` | Bordures techniques 1 px, séparateurs de grille |
| **Forest** | `#123C2C` | Ombres de profondeur, état `sleep` TESSERA, sélections passives |
| **Living Green** | `#2F674A` | État actif discret, absorption mémoire, validation secondaire |
| **Eucalyptus** | `#6B8F7A` | Structures secondaires, icônes inactives, liens |
| **Sage Green** | `#94B89A` | Signaux actifs, statut OK, prompt git, courbes télémétrie |
| **Champagne** | `#C9A57A` | **Accent primaire** : focus clavier, barres de progression, sélection active, repères de précision |
| **Warm Stone** | `#D8CAB7` | Texte secondaire, légendes, grille technique (opacité 5–20 %) |
| **Ivory** | `#FDFCF6` | Texte principal haute lisibilité |
| **Copper** | `#A87D54` | **Avertissements, erreurs & alertes thermiques** *(cuivre mat, jamais de rouge criard)* |

### 4.3 Typographie officielle *(verrouillée)*
Polices embarquées nativement dans `/usr/share/fonts/mazz/` (reprises de `D:\AENGENIUM website\public\fonts` + fontes open source complètes sous licence OFL-1.1) :
- **Titres & Display (SDDM, Splash, En-têtes MAZZ Forge) :** `Unbounded` (graisses 200–400)
- **Interface système principale (KDE, GTK, Applications) :** **`Instrument Sans`** *(verrouillé)*
- **Titres secondaires & documentation :** `Sora`
- **Terminal, Code, HUD & Télémétrie :** `JetBrains Mono` (avec ligatures)
- **Wordmark « mazz » :** géométrie vectorisée issue de `D:\Mazz Laef\src\svg\MazzWordmark.tsx` (zéro dépendance police manquante)
- **Fond principal verrouillé :** **Obsidian `#090D0A`** (abandon définitif de `#1A1A1A` de l’ancienne planche)

### 4.4 Langage de mouvement (`MAZZ_EASINGS`)
Traduit directement de `src/site/tokens/easings.ts` et `MOTION_LANGUAGE.md` vers KWin & QML :
- **Ouverture/alignement de fenêtres & outils (`mazzPrecision`)** : rapide, arrêt net amorti (`220–300 ms`), **zéro rebond élastique**.
- **Transitions de panneaux & tiroirs (`mazzSoftSnap`)** : fluide et feutrée (`250 ms`).
- **Respiration TESSERA (`mazzInhale` / `mazzExhale`)** : cycle lent 4–7 secondes en veille, pause immédiate si fenêtre plein écran ou mode économie actif.
- **Accessibilité & Performance** : bascule « Mouvement réduit » native désactivant toute boucle continue.

### 4.5 Chaîne complète des animations système (du BIOS au Bureau)

Grâce aux assets déjà présents dans `D:\AENGENIUM website\assets\3d_logo\` (9 fichiers `.glb` décomposés + 9 vidéos `*_turntable.mp4`) et au studio Remotion `D:\Mazz Laef\src\remotion\`, voici la chaîne d’industrialisation :

| Étape de démarrage | Technologie Linux | Rendu visuel MAZZ OS | Pipeline de production depuis tes assets |
| --- | --- | --- | --- |
| **1. Bootloader** | **GRUB2** (`/boot/grub/themes/mazz`) | Fond `#060907`, grille technique Warm Stone 5 %, sélection Champagne 1 px, police `JetBrains Mono` | Génération PNG 1920×1200 + 1920×1080 depuis `bioforge-leaf-cutout.webp` + `aengenium-systems-mark.svg` |
| **2. Boot Splash** | **Plymouth** (script Lua/Two-Step) | **Germination 4 phases** (`01 Seed → 02 Sprout → 03 Form → 04 Living Leaf`) + barre Champagne + vraie ligne de statut systemd | Export automatisé Remotion (`LogoReveal` / `MazzSplashScreen`) en **60–90 frames PNG indexées** (< 15 Mo dans l’initramfs) |
| **3. Écran de login** | **SDDM** (Thème QML Qt6) | Carte Obsidienne verre dépoli, mot de passe focus Champagne, flash Copper 150 ms si erreur, horloge `Unbounded`, sélecteur profil/session | Intégration de `01_logo_complete_turntable.mp4` (boucle silencieuse VA-API en bare-metal ; image HD statique en profil VM) |
| **4. Transition session** | **KSplash QML** (KDE Plasma 6) | Fondu continu de l’emblème complet vers le bureau sans flash noir ni saut visuel | Réutilisation directe des assets SDDM + barre de chargement Champagne |
| **5. Bureau & Applications** | **KDE Plasma 6.3 + Kvantum + Breeze-MAZZ** | Bordures fines 1 px (`#1D2A22`), rayons contenus (`4–8 px`), thèmes unifiés **Qt6 + GTK3/4 + Flatpak** | **Avantage massif de KDE/Qt6 :** FreeCAD, MazzRE, Wireshark, ParaView, Gazebo et KiCad héritent automatiquement du thème MAZZ ! |
| **6. Fond d’écran** | **Statique HD + Dynamique optionnel** | Wallpaper architectural sombre (Obsidian + éclairage zénithal Forest/Champagne + grille discrète) ; mode animé optionnel (pause auto dès qu’une fenêtre est maximisée) | Rendus 4K/16:10 depuis Blender/Three.js (`01_logo_complete.glb` + `07_part_orbital_ring.glb`) |
| **7. Design Sonore** | **Freedesktop Sound Theme** (`mazz-audio`) | Carillon harmonique Champagne (528 Hz / 432 Hz) au login/succès ; clic mécanique CAD (1200→300 Hz) pour outils ; tonalité Copper douce pour alertes | Script Python synthétisant des `.ogg` ultra-légers reproduisant exactement les équations de `AudioEngine.ts` (désactivable en 1 clic) |

---

## 5. Environnement Bureau, Ergonomie & HUD Ingénieur

### 5.1 Choix du Bureau : KDE Plasma 6.3 (Wayland + X11)
- **Pourquoi KDE Plasma 6 :** personnalisation quasi illimitée (QML, KWin scripts, Kvantum), consommation RAM remarquablement basse (~700 Mo une fois délesté de Baloo/PIM), gestion multi-écrans et HiDPI exemplaire, et **cohérence Qt6 totale** avec les grands logiciels d’ingénierie et **MazzRE**.
- **Mode hybride Fenêtré + Tiling Clavier :** intégration optionnelle du tiling KWin (raccourcis `Super + Flèches`, zones d’ancrage CAO/Terminal/Docs) activable en 1 raccourci.
- **4 Espaces de travail pré-configurés :**
  - `01 · OBSERVER` (Monitoring, navigateur recherche, notes, MazzRE)
  - `02 · MODÉLISER` (FreeCAD, KiCad, Blender, simulateurs)
  - `03 · PROTOTYPER` (MAZZ Code, terminaux, builds, robotique)
  - `04 · ÉPROUVER` (Sandboxes, benchmarks, tests, rapports)

### 5.2 Le HUD « Tony Stark » Réel (`mazz-hud`)
Un panneau de bureau discret (widget Plasma QML natif + profil Conky léger en mode VM) ancré sur le bord droit ou invoqué par `Super + H` :
- **Télémétrie 100 % authentique** : charge par cœur CPU, fréquences, températures capteurs (`lm-sensors`), RAM + taux compression ZRAM, usage GPU Intel/NVIDIA/AMD, débit réseau réel, espace disque Btrfs.
- **État des Labs & Services** : conteneurs Distrobox actifs (`robotics`, `physics`, `cyber-sandbox`), statut du moteur IA local (`llama-server`), état du pare-feu / VPN / sandbox.
- **Barre de Présence Cognitive TESSERA** : indicateur organique reflétant les 17 états opérationnels (`idle`, `listening`, `thinking`, `planning`, `searching`, `tool`, `coding`, `memory`, `learning`, `speaking`, `success`, `error`, `sleep`, `consolidating`, `boot`).

### 5.3 Terminal Maison (`mazz-shell`)
- **Émulateur :** `Konsole` (intégration Qt6 parfaite) ou `Alacritty` (accélération GPU ultra-rapide), fond `#090D0A` opacité 95 %, police `JetBrains Mono`.
- **Shell :** `Zsh` + `Starship` prompt sur mesure (affiche le chemin, branche Git, environnement Python/`uv`, nom du Lab Distrobox actif, code de retour en Copper si erreur).
- **Suite CLI moderne pré-installée :** `eza`, `bat`, `ripgrep`, `fd`, `fzf`, `zoxide`, `tmux`, `btop`, `git-delta`, `jq`, `yq`, `fastfetch` (avec fiche système MAZZ OS).

---

## 6. Catalogue Modulaire des Méta-Paquets & Labs (`mazz-*`)

Sur le modèle éprouvé de Kali Linux (`kali-tools-*`), tout est découpé en **12 profils métiers**. L’utilisateur choisit ce qu’il installe depuis **MAZZ Forge** ou via `sudo apt install mazz-<discipline>` / `mazz lab enable <lab>`.

| Méta-paquet / Lab | Couche | Contenu principal | Cas d’usage ingénieur |
| --- | --- | --- | --- |
| **`mazz-core`** | APT (Obligatoire) | Socle Debian 13, Plasma 6, thème MAZZ, Plymouth/SDDM, `mazz-shell`, `mazz-forge`, `mazz-hud`, `mazz-hw-adapt`, Snapper/Btrfs, Podman + Distrobox, Firejail | Base minimale ultra-fluide (< 2,5 Go ISO) |
| **`mazz-dev`** | APT + App Natif | GCC/G++, Clang/LLVM, Rust (`rustup`), Python 3 + `uv`, Node.js, Go, Julia, CMake, Ninja, GDB/LLDB, Git, VSCodium, **MAZZ Code (Linux natif)** | Développement bas niveau, systèmes, web, prototypage rapide |
| **`mazz-cad-mech`** | APT / Flatpak | FreeCAD (dernière stable), Blender, OpenSCAD, LibreCAD, Gmsh, CalculiX, OrcaSlicer / PrusaSlicer, MeshLab | Conception mécanique 3D, maillage FEM, impression 3D |
| **`mazz-elec-embedded`** | APT | KiCad, ngspice, PulseView / sigrok, PlatformIO, Arduino CLI, OpenOCD, STM32/ESP toolchains, Picocom, **Verilator + Yosys + GTKWave** (FPGA/HDL) | PCB, simulation analogique/numérique, microcontrôleurs, FPGA |
| **`mazz-robotics`** | **Distrobox Lab** (Ubuntu) | **ROS 2** (Jazzy/Kilted), Gazebo Harmonic, MoveIt 2, RViz2, Foxglove Studio, OpenCV, Eigen, Drake | Robotique autonome, cinématique, SLAM, jumeaux numériques |
| **`mazz-physics-sim`** | **Distrobox Lab** + APT | OpenFOAM, ElmerFEM, ParaView, **Geant4**, FEniCSx, GNU Octave, SciPy, NumPy, Matplotlib | CFD (mécanique des fluides), thermique, électromagnétisme, physique nucléaire/particules |
| **`mazz-math-data`** | APT + `uv` | JupyterLab, SageMath, SymPy, Maxima, R + RStudio, DuckDB, Polars, GNUPlot | Calcul symbolique, statistiques, modélisation mathématique, analyse de données |
| **`mazz-bio-chem`** | **Lab `pixi`/`uv`** + APT | Avogadro 2, **RDKit**, PyMOL, **GROMACS**, Biopython, OpenBabel, Bio-outils open source | Chimie moléculaire, dynamique moléculaire, bio-informatique |
| **`mazz-auto-aero`** | APT + Lab | **`can-utils`**, SavvyCAN, **QGroundControl**, ArduPilot SITL, JSBSim, OpenVSP, **GNU Radio**, GQRX, RTL-SDR / HackRF tools | Automobile (bus CAN/OBD), drones/aéronautique, RF/télémétrie, systèmes exigeants |
| **`mazz-cyber-re`** | APT + **Lab Sandbox** | **MAZZ Reverse Engine (MazzRE Qt6)**, Ghidra, Rizin / Cutter, Wireshark, nmap, Binwalk, GDB+pwndbg, YARA, Volatility 3, + `mazz-lab-cyber` (sans réseau) | Sécurité défensive, analyse binaire, forensics, Clean-Room RE |
| **`mazz-ai-tessera`** | Natif + `uv` | **`llama.cpp`** (AVX2 + Vulkan), Ollama, **`whisper.cpp`** (voix → texte local), **`piper-tts`** (texte → voix local), MCP Bridge, **TESSERA Presence HUD** | Assistant IA souverain hors-ligne, agents MCP, voix locale |
| **`mazz-research-docs`** | APT / Flatpak | TeX Live + **Typst**, Zotero, Obsidian / Logseq, Pandoc, Inkscape, GIMP, Draw.io | Rédaction scientifique, notes de recherche, schémas vectoriels, publications |

### Paquets matériels transverses (auto-détectés)
- `mazz-gpu-intel` : Mesa `iris`, `mesa-vulkan-drivers` (`anv`), `intel-media-va-driver-non-free`, `intel-gpu-tools`, support OpenVINO.
- `mazz-gpu-amd` : Mesa `radeonsi`, `radv`, VA-API, stack ROCm optionnelle.
- `mazz-gpu-nvidia` : Pilote propriétaire Debian/NVIDIA + CUDA Toolkit + NVIDIA Container Toolkit (pour Distrobox/Podman).
- `mazz-vm-guest` : `virtualbox-guest-utils`, `virtualbox-guest-x11`, `qemu-guest-agent`, `spice-vdagent`.

---

## 7. TESSERA — Assistant IA Souverain Intégré à l’OS

### 7.1 Architecture cognitive locale
TESSERA n’est pas un simple chatbot dans une fenêtre : c’est un **service système souverain (`tessera-daemon`)** exposé sur bus local (`localhost` / socket Unix) et piloté par le protocole **MCP (Model Context Protocol)**.

- **Invocation instantanée :** raccourci global `Super + Espace` (texte ou maintien vocal *Push-to-Talk* via `whisper.cpp`, sans écoute micro permanente par défaut pour la vie privée).
- **Synthèse vocale locale :** `piper-tts` (voix FR/EN naturelles, latence < 200 ms sur CPU i5-6500).
- **Sécurité Zero-Trust (héritée de MAZZ Code) :** toute action système proposée par TESSERA (modification de fichier, commande shell, lancement de simulation, installation de paquet) affiche une carte de validation claire (`ToolExecutionCard`) exigeant l’accord explicite de l’utilisateur.
- **Intégration outils ingénieur :** connecteurs MCP natifs vers le terminal, la documentation locale, **MAZZ Code**, **MazzRE** (qui possède déjà un serveur MCP !) et les scripts FreeCAD / Python.

### 7.2 Stratégie de modèles adaptée à chaque matériel

| Profil matériel | Moteur d’inférence | Modèles GGUF recommandés | Mémoire requise | Vitesse cible |
| --- | --- | --- | --- | --- |
| **VirtualBox (4–6 Go RAM)** | **Mode Pont Hôte** *(recommandé)* vers `llama-server` Windows, ou CPU 1.5B local | Qwen2.5-Coder-1.5B / Llama-3.2-1B (local) ou modèle hôte via réseau VM | 0 à 1,5 Go dans la VM | Fluide |
| **Station i5-6500 / 16 Go RAM (Intel HD 530)** | `llama.cpp` AVX2 + Vulkan | Qwen2.5-Coder-3B / 7B (`Q4_K_M`) ou DeepSeek-R1-Distill-7B + **Cloud Burst** (Colab/Kaggle) | 2,5 à 5 Go RAM | 8–18 tok/s (3B) |
| **Station GPU dédiée (8–24 Go VRAM)** | `llama.cpp` CUDA / ROCm | Modèles 14B à 32B (`Q4_K_M` / `Q6_K`) + Vision multimodale | 8 à 20 Go VRAM | 35–80+ tok/s |

---

## 8. Optimisation Bas Niveau, Stabilité & Sécurité

### 8.1 Profilage performance (`mazz-hw-adapt.service`)
Un script systemd léger exécuté au boot détecte l’environnement (`systemd-detect-virt`, GPU PCI IDs, RAM totale, SSD vs HDD) et applique automatiquement l’un des 3 profils (modifiable manuellement dans **MAZZ Forge**) :

1. **`VM / ECO`** *(activé auto sous VirtualBox)* :
   - Désactive le flou KWin (blur/translucency lourd) et le fond d’écran vidéo.
   - Force des animations courtes (`120 ms`), active ZRAM `zstd` (50 % RAM) + `earlyoom`.
   - Préfère la session X11/VMSVGA si l’accélération 3D hôte est absente.
2. **`WORKSTATION`** *(activé auto en bare-metal sur i5-6500 / Intel HD 530)* :
   - Active Wayland + Mesa `iris` + Vulkan + VA-API QuickSync.
   - ZRAM `zstd` (50 % RAM, `vm.swappiness=180`), `ananicy-cpp`, `irqbalance`, `power-profiles-daemon`.
   - Active le fond d’écran dynamique avec pause automatique dès qu’une fenêtre occupe l’écran.
3. **`APEX`** *(stations multi-cœurs + GPU dédié)* :
   - Débloque tous les effets visuels 60 fps, gouverneur `performance` lors des compilations/simulations, accélération CUDA/ROCm dans les Labs Podman/Distrobox.

### 8.2 Fiabilité système : Btrfs + Snapshots automatiques
Un OS d’ingénieur subit des expérimentations (pilotes, noyaux RT, compilations). MAZZ OS configure par défaut à l’installation :
- Système de fichiers **Btrfs** avec sous-volumes propres (`@`, `@home`, `@log`, `@cache`) et compression transparente `zstd:1` (gain de 20 à 35 % d’espace disque + lecture plus rapide).
- **Snapshots automatiques** (`Snapper` + `grub-btrfs`) avant chaque `apt upgrade` ou installation de discipline : en cas de casse, un reboot permet de revenir à l’état sain précédent directement depuis le menu GRUB en 5 secondes.

### 8.3 Durcissement & Souveraineté
- Pare-feu `ufw` (`nftables`) actif par défaut (entrées bloquées, sorties autorisées).
- Chiffrement disque complet **LUKS2** proposé en 1 case dans Calamares.
- **Zéro télémétrie** (aucun service de diagnostic distant, DNS-over-TLS configurable via `systemd-resolved`).
- Commande `mazz sandbox <programme>` : exécute un binaire suspect ou non vérifié dans un bac à sable isolé sans accès réseau ni accès au `/home` personnel.

---

## 9. Outils Maison & Expérience Premier Démarrage

### 9.1 `MAZZ Forge` (Application GUI Qt6 / QML)
Lancée automatiquement au premier boot (puis accessible depuis le menu), elle centralise :
1. **Sélecteur de disciplines** : cocher/décocher les 12 packs (`mazz-dev`, `mazz-cad-mech`, `mazz-robotics`, etc.) avec estimation de taille disque avant téléchargement.
2. **Sélecteur de profil matériel** : `VM / ECO`, `WORKSTATION`, `APEX` + diagnostic matériel rapide.
3. **Gestionnaire de Labs** : créer, démarrer, réinitialiser ou supprimer un Lab Distrobox (`robotics`, `physics`, `bio-chem`, `cyber-sandbox`).
4. **Centre TESSERA** : téléchargement de modèles GGUF locaux, configuration voix (`whisper.cpp`/`piper-tts`), mode Pont Hôte ou Cloud Burst.
5. **Time Machine Btrfs** : création et restauration visuelle de snapshots système.

### 9.2 CLI unifié `mazz`
Interface ligne de commande cohérente pour l’automatisation et les power-users :
```bash
mazz doctor                       # Audit matériel, GPU, capteurs, VirtualBox, espace disque
mazz profile set workstation      # Change le profil de performance et compositeur
mazz install cad-mech elec        # Installe les méta-paquets de disciplines
mazz lab enter robotics           # Ouvre un shell dans le Lab ROS 2 / Gazebo
mazz sandbox run ./suspect.bin    # Exécute un binaire en isolation complète sans réseau
mazz snapshot create "pre-rt"     # Crée un instantané Btrfs bootable depuis GRUB
```

### 9.3 Installeur Calamares brandé MAZZ OS
- Interface sombre Obsidian/Champagne identique au bureau.
- Diaporama présentant la philosophie *Engineering Tomorrow* et les 4 champs d’exploration pendant la copie des fichiers.
- Partitionnement automatique Btrfs + ZRAM + chiffrement LUKS2 optionnel.
- Choix de la langue (**FR / EN** natifs dès l’écran 1), du clavier et des méta-paquets initiaux.

---

## 10. Usine de Fabrication (Build Pipeline), Structure du Projet & Protocole VirtualBox

### 10.1 Structure cible du dépôt `D:\MAZZ OS\`

```text
D:\MAZZ OS\
├── CAHIER_DES_CHARGES.md           # Présent document maître
├── AGENTS.md                       # Master prompt & règles non négociables du workspace
├── README.md                       # Présentation, commandes et avancement par phases
├── LICENSES.md                     # Licences open source (GPL, MIT, OFL-1.1, marques)
├── NOTICE                          # Mentions légales et non-affiliation (Debian/Ubuntu/Kali)
├── .gitignore                      # Exclusions strictes (releases/, build/, *.iso, secrets)
├── .gitattributes                  # LF forcé (eol=lf) sur scripts, YAML, Makefile, live-build
├── Makefile                        # Cibles unifiées (lint, assets, iso-local, vm-test)
├── docs/
│   ├── ARCHITECTURE.md             # Architecture 3 couches, budgets ressources, profils
│   ├── PACKAGE_DECISIONS.md        # Registre vérifié apt-cache policy (debian:trixie)
│   └── VIRTUALBOX_CHECKLIST.md     # Protocole de validation VirtualBox à chaque ISO
├── reports/                        # Rapports de fin de phase (PHASE_X_REPORT.md)
├── scripts/                        # Scripts utilitaires (lint.py, iso-local.sh, vm-test.ps1)
├── .github/workflows/
│   ├── build-iso.yml               # Usine ISO automatisée (Debian 13 + live-build sur runner Cloud)
│   └── build-deb-repo.yml          # Compilation & signature GPG des paquets mazz-*
├── iso-config/                     # Configuration Debian live-build (GitOps reproductible)
│   ├── auto/                       # Scripts auto/config, auto/build, auto/clean
│   ├── config/package-lists/       # Listes de paquets Core ISO (plasma, network, vm-guest, tools)
│   ├── config/includes.chroot/     # Fichiers système injectés (/etc, /usr/share, skel KDE)
│   ├── config/hooks/normal/        # Scripts de durcissement, nettoyage, activation services
│   └── config/bootloaders/         # Thèmes GRUB2 & Isolinux MAZZ OS
├── packages/                       # Sources des paquets .deb MAZZ OS
│   ├── mazz-artwork/               # Wallpapers, icônes, polices, GRUB, Plymouth, SDDM, sons
│   ├── mazz-desktop-config/        # Thème KDE Plasma 6, Kvantum, Konsole, Starship, HUD
│   ├── mazz-core-cli/              # Outil CLI `mazz` + service `mazz-hw-adapt`
│   ├── mazz-forge/                 # App GUI Qt6/QML gestionnaire de disciplines & Labs
│   ├── mazz-tessera/               # Daemon IA local + barre cognitive Plasma
│   └── meta/                       # Définitions equivs/dpkg des 12 méta-paquets mazz-*
├── labs/                           # Manifestes déclaratifs Distrobox/Podman (robotics, physics, bio, cyber)
├── assets-pipeline/                # Scripts d’export depuis D:\Mazz Laef & D:\AENGENIUM website
└── releases/                       # ISO téléchargées pour test local (gitignored)
```

### 10.2 Stratégie de build adaptée à ton disque dur

- **Voie principale (Recommandée) — Build Cloud GitHub Actions :**
  - Chaque push sur `main` ou tag `v0.x` lance `live-build` dans un conteneur Debian 13 Trixie propre sur GitHub Actions.
  - Temps de compilation estimé : **12 à 18 minutes**.
  - Zéro Go consommé sur `C:` ou `D:` pendant le build ; seul l’artefact final `mazz-os-v0.1-amd64.iso` (~2,2 Go) est téléchargé dans `D:\MAZZ OS\releases\`.
- **Voie secondaire (Locale) — WSL2 Debian 13.5 :**
  - Utilisable **uniquement** après avoir libéré ~35 Go sur `D:` (ou branché un SSD externe) et déplacé l’instance WSL2 hors de `C:` (`wsl --export Debian ...` puis `wsl --import Debian D:\WSL\Debian ...`).
  - Idéale pour itérer rapidement en local sur les thèmes KDE, les scripts Plymouth et les paquets `.deb` légers (qui, eux, ne pèsent que quelques dizaines de Mo et peuvent déjà être packagés localement dans ton WSL2 actuel !).

### 10.3 Protocole de test & configuration optimale VirtualBox 7.2.8

Pour garantir une VM fluide malgré **VBS / Hyper-V actif** et **16 Go RAM hôte** :

| Paramètre VirtualBox | Valeur recommandée | Justification |
| --- | --- | --- |
| **Type / Version** | Linux / Debian (64-bit) | Compatibilité ACPI/EFI native |
| **Firmware** | **EFI activé** | Teste le vrai démarrage UEFI + GRUB2 moderne |
| **RAM** | **4096 Mo** (test Core) à **6144 Mo** (test CAO/Labs) | Laisse 9–10 Go libres à Windows 11 hôte |
| **Processeurs** | **2 vCPU** (ou 3 max, Cap 100 %) | Évite la contention sur un i5-6500 (4 threads) |
| **Vidéo** | **128 Mo VRAM**, contrôleur **VMSVGA** | Support résolution dynamique `1920 × 1200` |
| **Accélération 3D** | **Désactivée en V0.1** (activable une fois Guest Additions validés) | Évite les écrans noirs Qt6/Wayland sous NEM/VBS |
| **Stockage** | Disque **VDI dynamique 30 Go** sur `D:` (SSD externe si dispo) | N’occupe réellement que ~6–8 Go au départ |
| **Audio** | Intel HD Audio (WASAPI hôte) | Validation du thème sonore `mazz-audio` |
| **Réseau** | NAT (ou Host-Only pour tester le pont TESSERA vers hôte) | Accès APT + communication sécurisée hôte/VM |

---

## 11. Feuille de Route par Jalons & Critères de Validation (KPI)

### Jalon V0.1 — « SEED » *(Socle bootable & Identité visuelle)*
- **Objectif :** Démarrer une vraie ISO **MAZZ OS** dans VirtualBox 7.2.8 avec toute l’identité visuelle et sonore.
- **Livrables :**
  - Dépôt Git initialisé + workflow GitHub Actions `build-iso.yml` fonctionnel.
  - Paquet `mazz-artwork` (GRUB, Plymouth germination 4 phases, SDDM, polices, wallpapers, sons `.ogg`).
  - Paquet `mazz-desktop-config` (KDE Plasma 6.3 thème Obsidian/Champagne/Sage, Kvantum Qt6, `mazz-shell`).
  - Paquet `mazz-core-cli` (`mazz doctor`, `mazz-hw-adapt` avec détection auto VirtualBox).
- **Critères d’acceptation (KPI) :**
  - Taille ISO ≤ **2,6 Go**.
  - Temps de boot Live/Installé ≤ **25 s en VirtualBox** (≤ 12 s en bare-metal SSD).
  - RAM consommée au bureau au repos ≤ **850 Mo**.
  - Résolution `1920 × 1200` fluide, zéro erreur `systemctl --failed`.

### Jalon V0.2 — « SPROUT » *(Écosystème R&D & Labs)*
- **Objectif :** Transformer le socle en véritable station d’ingénierie multidisciplinaire modulaire.
- **Livrables :**
  - Dépôt APT officiel MAZZ OS signé GPG (hébergé sur GitHub Pages / Cloudflare R2).
  - Création des **12 méta-paquets `mazz-*`** et des **4 Labs Distrobox** (`robotics`, `physics`, `bio-chem`, `cyber-sandbox`).
  - Application GUI **MAZZ Forge** v1 (installation 1-clic des disciplines et gestion des Labs).
  - Portage et empaquetage `.deb` Linux natifs de **MAZZ Code** et **MAZZ Reverse Engine (MazzRE)**.
- **Critères d’acceptation :**
  - Lancement réussi d’une simulation FreeCAD + un circuit KiCad + RViz2/ROS 2 en conteneur graphique sans conflit de dépendances.
  - Exécution d’un binaire test dans `mazz sandbox` vérifiée sans accès réseau ni lecture `/home`.

### Jalon V0.3 — « FORM » *(Intelligence Souveraine & HUD)*
- **Objectif :** Activer l’expérience « Tony Stark » utile avec TESSERA et la télémétrie temps réel.
- **Livrables :**
  - `tessera-daemon` + `llama.cpp` (Vulkan/AVX2) + `whisper.cpp` + `piper-tts`.
  - Widget Plasma **Barre de Présence Cognitive** (17 états TESSERA) et **HUD télémétrie réelle** (`Super + H`).
  - Connecteurs MCP locaux (Terminal, Fichiers, MazzRE, MAZZ Code) avec validation Zero-Trust.
  - Mode Pont IA Hôte↔VM pour tester TESSERA confortablement depuis VirtualBox.
- **Critères d’acceptation :**
  - Réponse vocale et textuelle 100 % hors-ligne opérationnelle ; latence interface bureau inchangée en veille.

### Jalon V1.0 — « LIVING LEAF » *(Release Publique Souveraine)*
- **Objectif :** Système installable en production sur n’importe quel PC d’ingénieur et publiable sur le site MAZZ ÆNGENIUM.
- **Livrables :**
  - Installeur **Calamares** complet (Btrfs + Snapper + grub-btrfs + LUKS2 + choix des disciplines).
  - Support testé des 3 profils GPU (`Intel`, `AMD`, `NVIDIA`) et Secure Boot (si requis).
  - Page officielle **MAZZ OS** publiée sur `mazz-aengenium.mazz.workers.dev` avec ISO vérifiées SHA-256, signatures GPG et documentation bilingue FR/EN.

---

## 12. Risques Techniques & Plans de Mitigation

| Risque identifié | Gravité | Plan de mitigation intégré |
| --- | --- | --- |
| Saturation du disque `C:` (14 Go libres) ou `D:` (25 Go libres) lors d’un build local | **Élevée** | Compilation des ISO déportée sur **GitHub Actions** ; seuls les paquets `.deb` légers et l’ISO finale (~2,2 Go) touchent le disque local. |
| Lenteur / lag graphique dans VirtualBox 7.2.8 à cause de VBS/Hyper-V | **Élevée** | Pré-installation Guest Additions + `mazz-hw-adapt` désactivant le blur 3D et activant un rendu net 2D/VMSVGA automatiquement en VM. |
| Conflits de versions Python / C++ / Qt entre ROS 2, OpenFOAM, RDKit et Debian | **Élevée** | Isolation systématique des stacks mouvantes dans des **Labs Distrobox/Podman** et environnements `uv`/`pixi` ; base Debian 13 intacte. |
| Inférence IA trop lente sur CPU i5-6500 sans GPU NVIDIA | **Moyenne** | Modèles quantifiés 3B–4B (`Q4_K_M`) par défaut + mode Pont Hôte en VM + intégration **Cloud Burst gratuit** (Colab/Kaggle) de MAZZ Code. |
| Confusion visuelle entre Bioforge Leaf et Monogramme Hexagonal | **Faible** | Charte clarifiée : complémentarité assumée (3D Leaf pour les moments immersifs, Hexagone SVG pour les micro-icônes système) — à valider avant V0.1. |
| Maintenance lourde d’une distro complète par un seul créateur | **Élevée** | Ne jamais recompiler les 64 000 paquets Debian : s’appuyer à 98 % sur les dépôts officiels Debian 13 Security/Stable, et ne maintenir que les paquets propres `mazz-*` (10 à 15 paquets légers). |

---

## 13. Décisions Verrouillées (Actées avant Phase 0)

Les arbitrages initiaux ont été officiellement tranchés et verrouillés dans `AGENTS.md` :

1. **Emblèmes :** complémentarité validée — **Bioforge Leaf** pour le boot (Plymouth), le login (SDDM), les fonds d’écran, « À propos » et TESSERA ; **Monogramme hexagonal SVG** pour les micro-icônes 16–48 px, le prompt terminal et GRUB minimal.
2. **Fabrication des ISO :** **GitHub Actions uniquement** par défaut (protection de l’espace disque local `C:` / `D:`). `make iso-local` est désactivée par défaut avec garde-fou d’espace disque.
3. **Nommage technique :** système `mazz-os`, paquets `mazz-*`, hostname par défaut `mazz`.
4. **Périmètre V0.1 (« SEED ») :** ISO Core légère (≤ 2,6 Go) concentrée sur Debian 13 + KDE Plasma 6 minimal + Calamares Btrfs + identité visuelle complète + fluidité VirtualBox ; disciplines R&D ajoutées en Phase 4 (V0.2).
5. **Charte graphique verrouillée :** fond **Obsidian `#090D0A`**, typo UI **`Instrument Sans`** (`Sora` réservée aux titres secondaires et à la documentation), `Unbounded` pour les titres display, `JetBrains Mono` pour terminal/HUD.
6. **ZRAM :** **`systemd-zram-generator`** retenu par principe, à confirmer formellement via `apt-cache policy` dans `debian:trixie` lors de la Phase 1.
7. **Hygiène dépôt :** `.gitattributes` imposant **LF (`eol=lf`)** sur tous les scripts/configs Linux et contrôle automatique anti-secrets / anti-clés GPG dans `make lint`.
