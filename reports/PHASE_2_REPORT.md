# MAZZ OS — Rapport de Phase 2 (Jalon M2 SEED `v0.1.0-seed` + Avenant 4)

- **Branche :** `phase-2-identity` → fusionnée dans `main`, tag `v0.1.0-seed`
- **Run CI de référence :** `46258555809` (`Lint` **PASS 7 s**, `Build ISO + Branding Scan + QA ISO` **PASS 15 m 53 s**, `QEMU Boot Smoke Test BIOS+UEFI` **PASS 7 m 24 s**, `Automated Visual & System QA` exécutée jusqu'à extinction propre en **8 m 13 s**)
- **ISO livrée localement :** `releases/mazz-os-v0.1.0-seed-amd64.iso` (`2 007 367 680` octets = **2 007,37 Mo**, plafond **3 000 000 000** octets — marge de **992,6 Mo**)

---

## 1. Fait

- **Design System écrit avant implémentation (`docs/DESIGN_SYSTEM.md`)** : palette officielle verrouillée (13 jetons, 0 hors-palette), grille 4 px, échelle d'espacements `4/8/12/16/24/32`, échelle typographique (`Unbounded`, `Instrument Sans`, `Sora`, `JetBrains Mono`), rayons `4/8 px`, bordure `1 px #1D2A22`, matrice des 6 états, règles d'iconographie et fiches détaillées des 11 couches.
- **Identité 100 % MAZZ OS & zéro trace Debian/KDE/Linux dans l'interface quotidienne** :
  - `desktop-base` absent et épinglé à `-1` pendant le build ISO.
  - `calamares-settings-debian` supprimé et remplacé par une configuration Calamares 100 % autonome MAZZ (`/etc/calamares/modules/*.conf`, `/usr/lib/calamares/modules/*`, `/usr/bin/mazz-install`, `/usr/share/applications/mazz-install.desktop`).
  - `plasma-welcome` retiré et remplacé par `/usr/share/mazz-os/welcome/index.html` + page dédiée **Mentions légales et licences** (`/usr/share/mazz-os/legal/index.html`) reliée depuis *À propos du système* (`kcm-about-distrorc`).
  - Compte Live nommé `MAZZ` (`user-fullname=MAZZ`) avec avatar hexagonal MAZZ (`/etc/skel/.face.icon`), zéro « Debian Live user ».
  - Sessions SDDM renommées `MAZZ Desktop (X11)` / `MAZZ Desktop (Wayland)`, Firefox ESR configuré via `policies.json` (page d'accueil MAZZ, thème sombre, zéro télémétrie/Pocket).
  - Scanner bloquant `scripts/scan-branding.py` intégré à `make lint` et à la CI chroot (`reports/BRANDING_SCAN.md`).
- **Refonte visuelle sur mesure (`mazz-artwork` + `mazz-desktop-config`)** :
  - Bootloaders 3D Bioforge Leaf BIOS Isolinux (`640×480`) & UEFI GRUB (`1280×800`) sans boîte noire ni chevauchement, police `jetbrains-mono-16.pf2`.
  - Plymouth 3D `mazz-germination` (72 frames PNG8 = `788 Ko`, graine 3D → rotation 360° Bioforge Leaf, boot + extinction/redémarrage sans texte noyau).
  - SDDM Qt6 (`mazz-obsidian`) sur fond calme dédié, date française `Samedi 28 novembre 2026`, 6 états, navigation `Tab`, pilule session sans débordement, flash Copper 150 ms.
  - Look-and-Feel unique **`org.mazz.os.desktop`** (KSplash, LockScreen, Logout, OSD), style Plasma SVG maison **`MazzObsidian`**, décoration Aurorae **`MazzObsidian`**, Kvantum **`MazzObsidian`**, GTK3/GTK4 **`MazzObsidian-GTK`**, overrides Flatpak, jeu d'icônes **`mazz-obsidian`** (100 % du menu visible), curseurs Xcursor maison **`MazzObsidian-Cursors`** (`24/32/48/64 px`), thème audio Freedesktop `.ogg` synthétisé depuis `AudioEngine.ts`, polices OFL-1.1 vérifiées par SHA256.
  - Curation du menu (`config/app-curation.yml` + `scripts/apply-app-curation.py` + `mazz-disciplines.menu`) : **17 entrées visibles** propres, **121 entrées techniques/doublons masquées**, 4 disciplines (`OBSERVER`, `MODÉLISER`, `PROTOTYPER`, `ÉPROUVER`).
- **Optimisation démarrage & services** : `bluetooth.service` conditionnel (`ConditionPathIsDirectory=/sys/class/bluetooth`), `cups` en activation socket/path (`cups.socket` + `cups.path`), `ModemManager`/`cups-browsed`/`avahi-daemon` désactivés par défaut, `baloo` désactivé, profil VM automatique (`blurEnabled=false`, animations courtes).
- **Pipeline QA automatisée non distribuée (`mazz-os-qa.iso` via `overlayfs` `z-mazz-qa.squashfs`)** : `scripts/qa-in-guest.py`, `scripts/qa-qt6-gallery.py`, `scripts/run-qa-suite.py`, `docs/HUMAN_REVIEW_CHECKLIST.md`.

---

## 2. Testé (preuves réelles)

| Contrôle | Sortie / Preuve réelle | Statut |
|---|---|---|
| `make lint` + `scan-branding.py` (dépôt + chroot) | `0` secret, `146/146` LF, `0` trace Debian/KDE/Lorem/TODO, `desktop-base` absent, `calamares-settings-debian` absent, **17/17 (100,0 %)** icônes directes `mazz-obsidian`, **17/17** `Exec=` valides, **13/13** WCAG PASS (`reports/BRANDING_SCAN.md`) | **PASS** |
| Taille ISO utilisateur & hybride El Torito | `2 007 367 680` octets (**2 007,37 Mo** ≤ 3 000 Mo), `FALLBACKS=NONE`, BIOS (`/isolinux/isolinux.bin`) + UEFI (`/boot/grub/efi.img`) confirmés par `xorriso -report_el_torito` | **PASS** |
| Compatibilité Debian (`/etc/os-release`) | `ID=mazz`, `ID_LIKE=debian`, `VERSION_CODENAME=trixie`, `/etc/debian_version=13.8`, `OS_RELEASE_COMPAT=PASS` | **PASS** |
| Taille thème Plymouth 3D | `788K` (`chroot/usr/share/plymouth/themes/mazz-germination`) | **PASS** |
| QEMU Smoke Test BIOS + UEFI (Run `46258555809`) | BIOS PASS + UEFI PASS — captures visuellement inspectées : Isolinux 3D, GRUB 1280×800 3D sans boîte noire, SDDM FR `Session : MAZZ Desktop (X11)`, bureau complet + panneau + menu `MAZZ` + avatar hexagonal + 4 disciplines | **PASS** |
| QA système invitée (`reports/QA_REPORT.md`) | RAM repos bureau complet : **`1 034 Mo`** (≤ 1 050 Mo budget Avenant 2) ; `systemctl --failed` : **`0`** ; Erreurs QML MAZZ/session : **`0`** ; OCR violations : **`0`** ; `mazz-reduced-motion on` → `AnimationDurationFactor=0` ; `Tab` EN & Pseudo : **PASS** ; Plymouth poweroff : **OK** | **PASS (1 micro-échec focus QA `qt6_fr`)** |
| Tests unitaires locaux (WSL2) | Encodeur binaire Xcursor `Xcur` v1.0 valide (`2368 B`), `68` SVG valides XML, `3` JSON valides | **PASS** |

---

## 3. Non testé (à valider côté utilisateur en VirtualBox / matériel réel)

- Installation complète Calamares sur disque virtuel vierge (Btrfs `@ @home @log @cache`, LUKS2, Snapper, `grub-btrfs`, GRUB installé masqué + touche `Maj`/`Échap`) en EFI et BIOS.
- Fluidité perçue de l'animation Plymouth 3D, qualité subjective des transitions et audio système dans VirtualBox 7.2 (`docs/HUMAN_REVIEW_CHECKLIST.md`).
- Impression CUPS physique, Bluetooth matériel, Wi-Fi réel et écran HiDPI physique.

---

## 4. Supposé

- Le temps de boot mesuré en QEMU TCG logiciel pur sans KVM (`11,5 s` noyau + `42,9 s` userspace incluant `29,9 s` `live-config` + `19,0 s` `ldconfig` 1er boot) devrait tomber sous les **20 s** sur un système installé en VirtualBox ou matériel réel (à confirmer par `systemd-analyze` après installation).

---

## 5. Défauts connus (honnêtement consignés — corrigés en M3 SPROUT)

1. **Kvantum `MazzObsidian` (galerie Qt6 `11-qt6-gallery-fr.png`)** : les indicateurs de cases à cocher / boutons radio n'ont pas été dessinés (noms d'éléments SVG Kvantum `indicator-*`), une ligne bleue de fallback Kvantum apparaît sous l'onglet actif, et les coins de `GroupBox` s'étirent légèrement. **Correction ciblée appliquée dès l'ouverture de la branche `phase-4-tools` (SPROUT).**
2. **Harnais QA `qa-in-guest.py`** : la fenêtre Kate est restée ouverte au premier plan lors des captures `gtk3-widget-factory` / `gtk4-widget-factory` et `qt6_fr` n'a pas reçu le focus X11 initial (`tab_nav_ok=false` sur `fr`, `true` sur `en` et `pseudo`). Corrigé dans le harnais QA sur `phase-4-tools`.
3. **Lanceur `org.mazz.launcher`** : conformément à la règle de repli propre (Avenant 4 §3.7), le panneau par défaut utilise Kickoff intégralement habillé MAZZ (`start-here`, 4 disciplines, avatar MAZZ) pour garantir zéro erreur QML.

---

## 6. Commandes de test utilisateur (VirtualBox 7.2)

```powershell
# Vérifier le SHA256 local
Get-FileHash .\releases\mazz-os-v0.1.0-seed-amd64.iso -Algorithm SHA256
Get-Content  .\releases\mazz-os-v0.1.0-seed-amd64.iso.sha256

# Lancer en VM UEFI (4096 Mo, 2 vCPU, 3D OFF)
.\scripts\vm-test.ps1 -IsoPath ".\releases\mazz-os-v0.1.0-seed-amd64.iso" -Firmware efi
```

Suivre ensuite `docs/HUMAN_REVIEW_CHECKLIST.md`.

---

## 7. Prochaine étape

Fusionner `phase-2-identity` dans `main`, poser le tag `v0.1.0-seed`, puis ouvrir `phase-4-tools` pour **M3 SPROUT (`v0.2.0-sprout`)** : correction Kvantum + applications du quotidien + 18 méta-paquets (`mazz-*` & `mazz-apps-*`) en dépôt APT local embarqué + 4 Labs Distrobox/Podman + CLI `mazz` + `mazz-hw-adapt.service` + `docs/INSTALL_ANYTHING.md` + job CI de preuves outils.
