# MAZZ OS — Matrice de Couverture DA (`DESIGN_COVERAGE.md`)

Ce document trace l'application réelle de la charte **MAZZ ÆNGENIUM (« Living Engineering »)** sur toutes les surfaces du système (Avenant 3), ses écarts honnêtes, son audit de contraste WCAG 2.1 et ses limites connues.

---

## 1. Matrice de couverture par surface

| Surface | Moyen technique | Statut | Preuve | Limite connue / écart |
| --- | --- | --- | --- | --- |
| **GRUB** | `mazz-artwork` (`/boot/grub/themes/mazz/theme.txt`, fonds `#060907` 16:10 & 16:9, barre Champagne `#C9A57A`, `jetbrains-mono-16.pf2`) | **Fait** | Capture QEMU `01-bootloader.png` (UEFI) | En BIOS Live, Isolinux est utilisé avant l'installation ; le thème GRUB s'applique en UEFI et sur tout système installé. |
| **Plymouth** | `mazz-artwork` (`/usr/share/plymouth/themes/mazz-germination/`, 72 frames PNG Seed→Sprout→Form→Living Leaf, barre Champagne, repli texte natif) | **Fait** | Mesure taille initramfs/thème dans `size-report.txt` | À valider visuellement dans VirtualBox (QEMU TCG passe vite entre frames). |
| **SDDM (connexion)** | `mazz-artwork` (`/usr/share/sddm/themes/mazz-obsidian/Main.qml`, Qt6 pur, carte `#121714`, horloge `Unbounded`, focus Champagne, flash Copper 150 ms) | **Fait** | Test visuel à faire après déconnexion / sur système installé | Image HD statique en VM par choix de fluidité (pas de boucle vidéo sous VBS/NEM). |
| **Transition session (KSplash)** | `mazz-artwork` (`/usr/share/plasma/look-and-feel/org.mazz.obsidian/contents/splash/Splash.qml`, courbe `mazzPrecision` `[0.12, 0.98, 0.22, 1.0]`) | **Fait** | Code QML vérifié ; fluidité à confirmer en VM | — |
| **Écran de verrouillage** | `mazz-desktop-config` (`kscreenlockerrc` fond `MazzObsidian` 16:10 + Look-and-Feel `org.mazz.obsidian`) | **Fait** | Config verrouillée (réactivé 5 min après install Calamares) | Reprend le greeter Plasma Breeze habillé des couleurs `MazzObsidian.colors` et du fond MAZZ. |
| **Déconnexion / extinction** | Look-and-Feel `org.mazz.obsidian` + `MazzObsidian.colors` | **Partiel (hérité)** | Cohérence couleur Obsidian/Champagne/Copper | Pas de QML logout custom dédié en M2 (repose sur le dialogue Plasma 6 coloré par `MazzObsidian.colors`). |
| **Bureau Plasma** | `MazzObsidian.colors`, panneau familier bas, 4 bureaux virtuels (`OBSERVER`, `MODÉLISER`, `PROTOTYPER`, `ÉPROUVER`), fond `1920x1200` / `1920x1080` | **Fait** | Captures QEMU `03-final.png`, `04-menu.png` | — |
| **Fenêtres Qt / KDE** | `qt-style-kvantum` + thème `MazzObsidian` (bordures 1 px `#1D2A22`, rayons 4 px, focus Champagne) + décoration Breeze Tiny | **Fait** | Captures QEMU + contrôle Kvantum | — |
| **Applications GTK (Firefox, GIMP…)** | `MazzObsidian-GTK` (CSS GTK3 & GTK4 héritant de `Breeze-Dark`, licence GPL-2.0+, tous jetons recolorés) + `gtk-3.0/settings.ini` & `gtk-4.0/settings.ini` | **Fait** | Firefox ESR préinstallé dans SEED/SPROUT | Certaines apps libadwaita codées en dur ignorent partiellement `gtk-4.0/gtk.css` sans `GTK_THEME`. |
| **Applications Flatpak** | `/var/lib/flatpak/overrides/global` (`GTK_THEME`, `XCURSOR_THEME`, `QT_STYLE_OVERRIDE`, accès RO thèmes/icônes/polices) | **Fait** | Config vérifiée ; test 2 apps Flatpak à faire en VM (Discover) | Nécessite réseau pour télécharger les runtimes Flatpak en VM. |
| **Icônes** | `mazz-obsidian` héritant de `Papirus-Dark` (GPL-3.0) + monogramme hexagonal (`start-here-kde`) + squircle Bioforge (`mazz-os`) + dossiers recolorés Forest/Sage/Champagne | **Fait** | Génération vérifiée dans `mazz-artwork` | Les icônes d'applications tierces conservent Papirus-Dark. |
| **Curseurs** | `Bibata-Modern-Classic` (`bibata-cursor-theme`, GPL-3.0) | **Fait (base libre alignée)** | Paquet vérifié dans `trixie/main` | Curseur sombre/ivoire sobre très proche de la charte (pas de génération Xcursor custom from scratch). |
| **Terminal** | Konsole (`MazzObsidian.colorscheme` + `Mazz.profile`), Zsh, Starship (`◈`), `bat`, `btop`, `fastfetch` (logo MAZZ), `less` (`LESS_TERMCAP`), `nano` (`/etc/skel/.nanorc`) | **Fait** | Configs versionnées et vérifiées | `nano` utilise les 8/16 couleurs ANSI mappées par le profil Konsole MAZZ. |
| **Installeur Calamares** | `/etc/calamares/branding/mazz/` (sidebar `#0D130F`, actif Champagne `#C9A57A` / texte `#060907`, Bioforge Leaf, diaporama 4 slides *Engineering Tomorrow*) | **Fait** | Validation YAML CI ; validation visuelle en VM | — |
| **Notifications & sons** | Thème Freedesktop `.ogg` `/usr/share/sounds/mazz/` synthétisé depuis les équations exactes de `AudioEngine.ts` (528/432 Hz Champagne, 1200→300 Hz latch, Copper doux) | **Fait** | Génération `.ogg` via `oggenc` en CI | Rendu audio réel à valider dans VirtualBox (WASAPI). |
| **Fonds d'écran** | Statiques haute netteté `1920×1200` (16:10) & `1920×1080` (16:9) générés depuis les SVG Bioforge Leaf + Wordmark | **Fait** | Captures QEMU `03-final.png` | Version animée volontairement omise par défaut en VM (pas de coût GPU/CPU inutile) ; ajoutable en option. |
| **À propos / KInfoCenter** | `/etc/xdg/kcm-about-distrorc` + `/etc/os-release` (`LOGO=mazz-os`) | **Fait** | `compat-report.txt` CI | — |
| **Page de bienvenue** | `plasma-welcome` + page locale `/usr/share/mazz-os/welcome/index.html` aux jetons CSS MAZZ | **Fait** | Fichier empaqueté dans `mazz-desktop-config` | — |

---

## 2. Traduction honnête des animations (`MAZZ_EASINGS`)

- **QML (SDDM, KSplash) :** les courbes exactes de `easings.ts` (`mazzPrecision` = `cubic-bezier(0.12, 0.98, 0.22, 1.0)`) sont reproduites fidèlement via `Easing.BezierSpline`.
- **Plymouth :** les 72 frames sont pré-calculées en Python avec l'évaluateur exact `mazzPrecision` / `mazzOrganic` d'`easings.ts`.
- **KWin 6.3 (limite honnête documentée) :** KWin n'expose pas de courbe cubic-bezier personnalisée arbitraire par effet dans `kwinrc` sans compiler un effet C++ dédié. Nous appliquons donc l'approximation native la plus proche : `AnimationDurationFactor=0.5` (~220–250 ms, zéro effet élastique `wobblywindowsEnabled=false`), `0.25` (~120 ms) en profil VM sans flou (`blurEnabled=false`), et `0` via l'interrupteur unique **`MAZZ — Mouvement réduit`** (`mazz-reduced-motion`).

---

## 3. Audit de contraste WCAG 2.1 (palette officielle `AGENTS.md`)

Aucune couleur hors palette n'a été inventée. Toutes les paires calculées en Python :

| Texte | Fond | Ratio mesuré | Conformité WCAG 2.1 |
| --- | --- | --- | --- |
| Ivory `#FDFCF6` | Obsidian `#090D0A` | **19,03 : 1** | AA / AAA Normal |
| Ivory `#FDFCF6` | Raised `#0D130F` | **18,29 : 1** | AA / AAA Normal |
| Ivory `#FDFCF6` | Surface `#121714` | **17,64 : 1** | AA / AAA Normal |
| Warm Stone `#D8CAB7` | Obsidian `#090D0A` | **12,16 : 1** | AA / AAA Normal |
| Warm Stone `#D8CAB7` | Surface `#121714` | **11,27 : 1** | AA / AAA Normal |
| Sage `#94B89A` | Obsidian `#090D0A` | **8,93 : 1** | AA / AAA Normal |
| Champagne `#C9A57A` | Obsidian `#090D0A` | **8,52 : 1** | AA / AAA Normal |
| Champagne `#C9A57A` | Surface `#121714` | **7,90 : 1** | AA / AAA Normal |
| Eucalyptus `#6B8F7A` | Obsidian `#090D0A` | **5,44 : 1** | AA Normal |
| Eucalyptus `#6B8F7A` | Surface `#121714` | **5,04 : 1** | AA Normal |
| Copper `#A87D54` | Obsidian `#090D0A` | **5,33 : 1** | AA Normal |
| Copper `#A87D54` | Surface `#121714` | **4,94 : 1** | AA Normal |
| Obsidian Deep `#060907` | Champagne `#C9A57A` | **8,71 : 1** | AA / AAA Normal *(règle boutons/sélections)* |
| Obsidian Deep `#060907` | Copper `#A87D54` | **5,45 : 1** | AA Normal *(règle alertes pleines)* |
| Ivory `#FDFCF6` | Copper `#A87D54` | **3,57 : 1** | AA Large uniquement *(évité pour le texte courant)* |

- **Variante claire « MAZZ Ivory » :** notée comme travail futur après validation complète des 3 jalons sombres.
