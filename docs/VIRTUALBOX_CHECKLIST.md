# MAZZ OS — Checklist de Test VirtualBox (à chaque ISO)

> À exécuter après chaque téléchargement d'ISO dans `releases/` et à joindre (avec logs et captures d'écran) au rapport de phase `reports/PHASE_X_REPORT.md`.

---

## 1. Configuration VM verrouillée (VirtualBox 7.2 sous Windows 11 + Hyper-V/VBS)

- [ ] **Type / Version :** Linux / Debian (64-bit)
- [ ] **Firmware :** EFI activé (`--firmware efi`)
- [ ] **Mémoire vive :** `4096 Mo` (test Core) ou `6144 Mo` (test CAO/Labs)
- [ ] **Processeurs :** `2 vCPU` (cap 100 %)
- [ ] **Affichage :** contrôleur **VMSVGA**, **128 Mo VRAM**, **Accélération 3D désactivée** (obligatoire en V0.1 sous VBS/NEM)
- [ ] **Disque virtuel :** VDI dynamique **30 Go** stocké sur `D:`
- [ ] **Réseau :** NAT (ou Host-Only additionnel en Phase 6 pour le Pont IA Hôte)
- [ ] **Audio :** Intel HD Audio (WASAPI hôte)

---

## 2. Protocole de validation à chaque ISO

- [ ] **Boot Live :** GRUB → Plymouth → SDDM → bureau Plasma, sans écran noir ni blocage
- [ ] **Affichage dynamique :** redimensionnement `1920 × 1200` fonctionnel (Guest Additions actifs)
- [ ] **Installation Calamares :** installation complète sur disque vierge 30 Go en **Btrfs** (`@`, `@home`, `@log`, `@cache`, `zstd:1`) + redémarrage propre sur le disque installé
- [ ] **Santé systemd :** `systemctl --failed` strictement vide
- [ ] **Budget RAM :** `free -m` ≤ **850 Mo** utilisés au repos en VM 4 Go
- [ ] **Temps de boot :** `systemd-analyze` ≤ **25 s**
- [ ] **Outils MAZZ (à partir de la Phase 3) :** `mazz doctor`, `mazz profile`, création snapshot Snapper + restauration bootable depuis GRUB
- [ ] **Périphériques & réseau :** son audible (ou mute propre), clavier FR, réseau NAT, `sudo apt update` fonctionnel
- [ ] **Preuves archivées :** captures d'écran de chaque étape (GRUB, Plymouth, SDDM, bureau, terminal) + sorties texte jointes au rapport de phase
