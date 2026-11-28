# MAZZ OS — Checklist de Relecture Humaine (VirtualBox & Matériel Réel)

> **Objet (Avenant 4, §9) :** valider ce qu'aucune CI automatisée ne peut juger à votre place — la fluidité perçue, l'élégance des transitions, l'absence de scintillement, le confort typographique et la cohérence sensorielle globale.

---

## 0. Pré-requis VirtualBox 7.2 (Windows 11 + Hyper-V/VBS actif)

```powershell
# Exemple de lancement propre en UEFI ou BIOS
.\scripts\vm-test.ps1 -IsoPath ".\releases\mazz-os-v0.1.0-seed-amd64.iso" -Firmware efi
```

Réglages recommandés : **4096 Mo RAM**, **2 vCPU**, **VMSVGA 128 Mo**, **Accélération 3D DÉSACTIVÉE** en mode NEM, résolution **1920×1200** (ou 1280×800 en fenêtre).

---

## 1. Chaîne de démarrage & transitions (zéro trace Debian/Linux/KDE)

- [ ] **Bootloader (BIOS Isolinux & UEFI GRUB)** : la feuille Bioforge 3D est nette, centrée en haut, **jamais recouverte** par une boîte noire ; l'entrée sélectionnée porte le liseré gauche Champagne `#C9A57A` ; aucune mention Debian/Linux.
- [ ] **Transition Bootloader → Plymouth** : pas de flash blanc ni de texte noyau/systemd qui défile avant l'apparition du logo 3D.
- [ ] **Plymouth 3D (`mazz-germination`)** : la graine 3D évolue vers la rotation 360° de la feuille Bioforge sur fond `#060907` sans carré noir visible autour du halo ; la barre de progression Champagne est fine et fluide.
- [ ] **Transition Plymouth → Bureau (Live) / SDDM (Installé)** : enchaînement calme sur fond sombre, sans écran gris ni saut de résolution brutal.
- [ ] **SDDM (après installation ou test `noautologin`)** :
  - [ ] Horloge `Unbounded` lisible, date en **français** (`Samedi 28 novembre 2026`).
  - [ ] Fond Obsidian calme (aucun logo ni wordmark en double derrière la carte).
  - [ ] Pilule **Session** affiche proprement `MAZZ Desktop (X11)` ou `MAZZ Desktop (Wayland)` sans déborder ni toucher les boutons `Redémarrer` / `Éteindre`.
  - [ ] Navigation `Tab` parcourt chaque champ et bouton avec un anneau de focus Champagne `2 px` net ; erreur de mot de passe déclenche un flash Copper `150 ms` (jamais de rouge vif).

---

## 2. Bureau, esthétique & « Zéro AI slop »

- [ ] **Fond d'écran & panneau** : feuille Bioforge 3D nette, panneau inférieur `40 px` `#0D130F` avec filet supérieur `1 px #1D2A22`, icône hexagonale MAZZ en bas à gauche, sélecteur des 4 bureaux (`OBSERVER`, `MODÉLISER`, `PROTOTYPER`, `ÉPROUVER`).
- [ ] **Curseur (`MazzObsidian-Cursors`)** : pointe géométrique sombre cerclée d'ivoire avec détail Champagne, fluide, jamais de curseur X11 brut noir/blanc.
- [ ] **Décoration de fenêtres (`MazzObsidian` Aurorae)** : barre de titre `#0D130F` active / `#090D0A` inactive, boutons minimalistes, survol de la croix Fermer en **Copper `#A87D54`** (jamais rouge vif).
- [ ] **Menu d'applications** : propre, court, traduit en français, **aucune** entrée technique parasite (`Qt Designer`, `Avahi`, `KMenuEdit`, doublons), icônes harmonisées.
- [ ] **Applications Qt (Dolphin, Konsole, Kate, Paramètres, Logiciels)** : palette Obsidian/Champagne cohérente, zéro aspect Breeze reconnaissable, aucun texte tronqué.
- [ ] **Terminal (Konsole + Zsh + Starship + `fastfetch`)** : prompt hexagonal MAZZ sobre, lisible, `fastfetch` affiche le monogramme MAZZ OS sans trace Debian.
- [ ] **Applications GTK (Firefox ESR, GDebi)** : page d'accueil *Bienvenue sur MAZZ OS*, thème sombre assorti, signets MAZZ propres.
- [ ] **À propos & Mentions légales** : *À propos du système* renvoie vers la page sobre *Mentions légales et licences* (crédit honnête Debian GNU/Linux + KDE Plasma + OFL-1.1).

---

## 3. Installeur Calamares, Btrfs, Snapper & Extinction

- [ ] **Calamares** : branding 100 % MAZZ OS (barre latérale `#0D130F`, étape active `#C9A57A` / texte `#060907`), diaporama 4 étapes (`01 OBSERVER` → `04 ÉPROUVER`), aucune occurrence de « Debian ».
- [ ] **Installation sur disque virtuel vierge** : Btrfs `@ @home @log @cache` (`compress=zstd:1`), LUKS2 optionnel, redémarrage sur système installé.
- [ ] **GRUB installé** : masqué par défaut (accès par touche `Maj`/`Échap` maintenue), snapshots Btrfs listés via `grub-btrfs`.
- [ ] **Extinction / Redémarrage** : dialogue de sortie MAZZ sur voile sombre puis Plymouth extinction 3D sans texte système.

---

## 4. Ressenti & Performance

- [ ] Fluidité générale en VM sans 3D : aucun ralentissement dû à du flou (blur désactivé automatiquement en VM).
- [ ] Mode **Mouvement réduit** (depuis le menu ou `mazz-reduced-motion on`) : coupe instantanément toutes les animations.
- [ ] Audio système (si carte son active en VM) : timbre sobre MAZZ, zéro son agressif.
