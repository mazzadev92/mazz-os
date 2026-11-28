# MAZZ OS — Checklist Bureau Complet (`DESKTOP_CHECKLIST.md`)

> À dérouler manuellement dans VirtualBox (et sur matériel réel) pour les ISO **SEED (M2)** et **SPROUT (M3)** afin de valider ce que la CI QEMU ne peut pas observer.

---

## 1. Session, ergonomie & identité visuelle
- [ ] Écran de connexion **SDDM** (carte Obsidian `#121714`, horloge `Unbounded`, focus Champagne, flash **Copper 150 ms** en tapant un faux mot de passe)
- [ ] Sélecteur de session **Wayland** et **X11** disponible et fonctionnel dans SDDM
- [ ] Panneau inférieur familier : monogramme hexagonal à gauche, barre des tâches, 4 bureaux virtuels nommés (**OBSERVER**, **MODÉLISER**, **PROTOTYPER**, **ÉPROUVER**), zone de notification et horloge à droite
- [ ] Ouverture du menu d'applications + recherche **KRunner** (`Alt+Espace`) fonctionnelle malgré Baloo désactivé
- [ ] Verrouillage d'écran (`Super+L`), veille, redémarrage et extinction propres
- [ ] Bascule **MAZZ — Mouvement réduit** (coupe les animations en 1 clic)
- [ ] Écran **À propos du système** (KInfoCenter) : logo Bioforge Leaf, nom `MAZZ OS`, liens corrects

## 2. Matériel, périphériques & stockage
- [ ] Changement de résolution (`1920×1200`) / multi-écrans dans `kscreen`
- [ ] Réseau **Ethernet / Wi-Fi** dans `plasma-nm` (y compris onglets VPN OpenVPN/WireGuard)
- [ ] **Volume audio** (`plasma-pa`) + test des sons MAZZ `.ogg` (chime Champagne / latch / Copper) + réglage luminosité (portable)
- [ ] Changement de langue / disposition clavier FR/EN dans Paramètres système
- [ ] Branchement clé USB **NTFS** et **exFAT** : montage auto (`udisks2`), lecture/écriture, éjection propre
- [ ] **Dolphin** : corbeille fonctionnelle, vignettes images/vidéos/PDF (`kdegraphics-thumbnailers`, `ffmpegthumbs`)
- [ ] **Capture d'écran** (`kde-spectacle`) fonctionnelle
- [ ] **Imprimante** : ouverture du module `print-manager` / CUPS et ajout d'imprimante disponible
- [ ] **Bluetooth** : affichage du module `bluedevil` dans Paramètres système

## 3. Logiciels, sécurité & cohérence visuelle
- [ ] **Discover** : affichage catalogue APT (PackageKit) **et** Flatpak (Flathub), installation d'une application sans terminal
- [ ] **Notification de mises à jour** fonctionnelle + vérification `systemctl status unattended-upgrades`
- [ ] **KWallet** déverrouillé automatiquement à la connexion (Firefox/Chromium ne redemande pas le mot de passe du trousseau)
- [ ] Cohérence visuelle sombre Obsidian/Champagne sur **Firefox ESR** (GTK), **LibreOffice** et au moins 2 applications **Flatpak**
- [ ] **Konsole** : Zsh + prompt Starship `◈`, `fastfetch`, `btop`, `bat` aux couleurs MAZZ
- [ ] **Pare-feu** visible dans Paramètres système (`plasma-firewall`) et `sudo ufw status` actif
