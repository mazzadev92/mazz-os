# MAZZ OS — Design System Officiel (`Living Engineering`)

> **Statut :** Source de vérité visuelle & ergonomique de MAZZ OS (SEED & SPROUT), conforme à `AGENTS.md`, au cahier des charges `CAHIER_DES_CHARGES.md` et à l'Avenant 4.
> **Règle absolue :** aucun composant visuel n'est implémenté sans sa fiche dans ce document. Toute couleur hors palette, tout effet décoratif sans fonction, tout texte tronqué ou état manquant est interdit (« zéro AI slop »).

---

## 1. Principes directeurs

1. **Identité propre, jamais déguisée :** MAZZ OS possède une direction artistique cohérente du premier écran de démarrage (GRUB) jusqu'à l'extinction (Plymouth shutdown). Aucune trace visuelle de Debian, KDE ou « Linux » dans l'interface quotidienne ; les mentions légales et licences open-source sont regroupées sobrement dans la page *Mentions légales et licences* accessible depuis *À propos*.
2. **Précision instrumentale :** géométrie orthogonale, filets de 1 px (`#1D2A22`), grille stricte de 4 px, rayons sobres (`4 px` et `8 px`), un unique accent actif (**Champagne `#C9A57A`**), zéro lueur néon, zéro verre dépoli par défaut, zéro emoji dans l'UI système.
3. **Lisibilité vérifiée (WCAG 2.1 AA minimum) :** chaque couple texte/fond respecte un contraste ≥ 4.5:1 (texte normal) et ≥ 3:1 (grands titres et éléments graphiques).
4. **Sobriété en cas d'ambiguïté :** lorsque la DA officielle ne tranche pas un détail d'ergonomie bureau, le choix le plus sobre et lisible est retenu et consigné explicitement ci-dessous.

---

## 2. Palette officielle et rôles (verrouillée — aucune couleur hors palette)

| Jeton | Hex | RGB | Rôle exclusif | Contraste sur `#090D0A` |
|---|---|---|---|---|
| **Obsidian Deep** | `#060907` | `6, 9, 7` | Fond boot (GRUB, Plymouth), texte sur fond Champagne ou Copper, cadre extrême | 1.03:1 |
| **Obsidian** | `#090D0A` | `9, 13, 10` | Fond principal des fenêtres, bureau, champs saisis, terminal | — (base) |
| **Raised** | `#0D130F` | `13, 19, 15` | Barre de titre active, panneau système, barres d'outils, en-têtes, lignes alternées | 1.08:1 |
| **Surface** | `#121714` | `18, 23, 20` | Cartes, panneaux latéraux, boutons normaux, menus contextuels, dialogues | 1.14:1 |
| **Border** | `#1D2A22` | `29, 42, 34` | Bordure standard `1 px`, séparateurs, pistes de barres de progression et sliders | 1.38:1 |
| **Forest** | `#123C2C` | `18, 60, 44` | Sélection inactive, survol léger d'élément de liste, fond de badge neutre | 1.65:1 |
| **Living Green** | `#2F674A` | `47, 103, 74` | État actif secondaire, icônes dossiers, barre de titre active accent discret | 3.21:1 |
| **Eucalyptus** | `#6B8F7A` | `107, 143, 122` | Texte tertiaire, libellés désactivés, métadonnées secondaires, raccourcis clavier | **5.44:1** (AA) |
| **Sage** | `#94B89A` | `148, 184, 154` | Liens, succès, validation positive, bordure au survol (`hover`) | **8.93:1** (AAA) |
| **Champagne** | `#C9A57A` | `201, 165, 122` | **Accent unique de précision** : bouton primaire, sélection active, anneau de focus clavier, curseur actif, progression | **8.52:1** (AAA) |
| **Warm Stone** | `#D8CAB7` | `216, 202, 183` | Texte secondaire, descriptions, titres inactifs, contenu de liste non sélectionné | **12.16:1** (AAA) |
| **Ivory** | `#FDFCF6` | `253, 252, 246` | Texte principal, titres, libellés de boutons sur fond sombre | **19.03:1** (AAA) |
| **Copper** | `#A87D54` | `168, 125, 84` | Alertes, erreurs, action destructive, bouton Fermer au survol (**jamais de rouge vif**) | **5.33:1** (AA) |

### Règles strictes de contraste sur fonds colorés
- Texte sur **Champagne `#C9A57A`** → **Obsidian Deep `#060907`** uniquement (**8.71:1**, AAA).
- Texte sur **Copper `#A87D54`** → **Obsidian Deep `#060907`** uniquement (**5.45:1**, AA). **Interdit** d'utiliser Ivory `#FDFCF6` sur Copper (3.57:1 insuffisant).
- Texte sur **Forest `#123C2C`** → **Ivory `#FDFCF6`** uniquement (**11.53:1**, AAA).

---

## 3. Grille, espacements, rayons, bordures, élévation et ombres

### 3.1 Grille & échelle d'espacements (base `4 px`)
| Jeton | Valeur | Usage |
|---|---|---|
| `space-1` | `4 px` | Espacement interne minimal (icône-texte compact, marge interne barre de progression) |
| `space-2` | `8 px` | Espacement entre contrôles voisins, marge interne bouton vertical, écart de grille serrée |
| `space-3` | `12 px` | Marge interne horizontale de bouton / champ de saisie, espacement de liste |
| `space-4` | `16 px` | Marge interne de carte / boîte de dialogue, séparation entre groupes de contrôles |
| `space-6` | `24 px` | Marge principale de fenêtre / vue, séparation de sections |
| `space-8` | `32 px` | Respiration majeure (écran de connexion, écran de bienvenue, diaporama Calamares) |

### 3.2 Rayons de courbure (strictement deux valeurs)
- `radius-sm = 4 px` : boutons, champs de texte, entrées de menu, badges, infobulles, onglets, barres de défilement, cases à cocher.
- `radius-md = 8 px` : cartes, panneaux flottants, fenêtres de dialogue, menus déroulants, lanceur, notifications, OSD.
- *Cas particulier :* boutons radio et indicateurs ponctuels : circulaires (`50 %`). Panneau système ancré bord-à-bord : `0 px`.

### 3.3 Bordures
- Bordure standard : **`1 px solid #1D2A22`** sur toute surface détachée ou contrôle interactif.
- Bordure survol (`hover`) : **`1 px solid #94B89A`**.
- Bordure focus clavier (`focus-visible`) : **`2 px solid #C9A57A`** (ou `1 px #C9A57A` + anneau externe `1 px #C9A57A`, toujours nettement perceptible au clavier).
- Bordure erreur / alerte : **`1 px solid #A87D54`**.

### 3.4 Élévation & ombres (une seule ombre définie, zéro blur décoratif)
MAZZ OS hiérarchise les surfaces par **luminance d'obsidienne + filet `1 px #1D2A22`**, jamais par flou ou verre dépoli :
- **Niveau 0 (Base)** : `#090D0A` (fond fenêtre, canvas).
- **Niveau 1 (Chrome / Barres)** : `#0D130F` + séparateur `1 px #1D2A22` (panneau système, barre de titre, barre d'outils).
- **Niveau 2 (Surface / Carte / Contrôle)** : `#121714` + bordure `1 px #1D2A22`.
- **Niveau 3 (Popup / Menu / Dialogue / OSD)** : `#121714` + bordure `1 px #1D2A22` + ombre unique sobre `0 8px 24px rgba(6, 9, 7, 0.55)` (désactivée en profil VM / mouvement réduit).

---

## 4. Échelle typographique

| Rôle | Famille | Graisse | Taille | Interligne | Tracking |
|---|---|---|---|---|---|
| **Display / Horloge SDDM-Lock** | `Unbounded` | 300 (Light) | `48–56 px` | `1.1` | `+0.02em` |
| **Titre H1 (Écrans, Bienvenue)** | `Unbounded` | 300 (Light) | `24 px` | `1.2` | `+0.02em` |
| **Titre H2 / Section** | `Sora` | 500 (Medium) | `16 px` | `1.35` | `0` |
| **Titre barre de fenêtre** | `Instrument Sans` | 600 (SemiBold) | `13 px` | `1.25` | `+0.01em` |
| **Interface standard (UI / Boutons / Menus)** | `Instrument Sans` | 400 / 500 | `13 px` (`10 pt`) | `1.4` | `0` |
| **Texte compact / Badges / Pied de page** | `Instrument Sans` | 400 | `11 px` (`8.5 pt`) | `1.35` | `+0.01em` |
| **Code / Terminal / Monospace / Raccourcis** | `JetBrains Mono` | 400 | `12–13 px` (`10 pt`) | `1.45` | `0` |

*Décision de sobriété :* la barre de titre des fenêtres utilise `Instrument Sans SemiBold 13 px` (et non `Unbounded`, trop large pour des titres de fenêtres longs en FR/pseudo-l10n) afin d'éviter toute troncature prématurée. `Unbounded` reste réservé aux grands titres de marque, horloges SDDM/Verrouillage et écrans plein cadre.

---

## 5. Matrice des 6 états obligatoires (chaque composant interactif)

Tout bouton, champ, onglet, case, radio, élément de liste, élément de menu et contrôle fenêtre implémente explicitement ces **6 états** :

| État | Fond | Bordure | Texte / Icône | Note |
|---|---|---|---|---|
| **1. Normal** | `#121714` (secondaire) / `#C9A57A` (primaire) | `1 px #1D2A22` / `1 px #C9A57A` | `#FDFCF6` / `#060907` | Zéro dégradé |
| **2. Survol (`hover`)** | `#123C2C` (secondaire) / `#D8CAB7` (primaire) | `1 px #94B89A` / `1 px #D8CAB7` | `#FDFCF6` / `#060907` | Transition nette `160 ms` |
| **3. Appuyé (`pressed`)** | `#2F674A` (secondaire) / `#C9A57A` (primaire) | `1 px #C9A57A` | `#FDFCF6` / `#060907` | Arrêt amorti, zéro décalage |
| **4. Focus clavier (`focus`)** | Fond courant | **`2 px #C9A57A`** (anneau visible) | Texte courant | Atteignable via `Tab` |
| **5. Désactivé (`disabled`)** | `#0D130F` | `1 px #1D2A22` | `#6B8F7A` (5.44:1 AA) | Non cliquable |
| **6. Sélectionné / Actif (`selected` / `checked`)** | `#C9A57A` (bouton/onglet/ligne active) ou `#123C2C` + barre gauche `2 px #C9A57A` (navigation) | `1 px #C9A57A` | `#060907` (sur Champagne) / `#FDFCF6` (sur Forest) | Univoque |

*Action destructive / bouton Fermer :* normal neutre (`#D8CAB7`), survol fond `#A87D54` + icône `#060907`, appuyé `#A87D54` + bordure `#FDFCF6`. Jamais de rouge vif.

---

## 6. Mouvement & profils matériels

- **Courbe précision (`MAZZ_PRECISION`)** : `cubic-bezier(0.12, 0.98, 0.22, 1.0)` — durée `220 ms` (ouverture/fermeture popup, focus, transition état).
- **Courbe organique (`MAZZ_ORGANIC`)** : `cubic-bezier(0.25, 0.1, 0.25, 1.0)` — durée `280 ms` (apparition fenêtre, KSplash).
- **Alerte Copper** : flash contenu `150 ms` sur la bordure d'erreur (SDDM, verrouillage).
- **Zéro rebond élastique**, zéro wobble, zéro boucle infinie sur le bureau (sauf boot Plymouth 3D qui s'arrête au lancement SDDM).
- **Profil VM (`systemd-detect-virt != none`)** : `blurEnabled=false`, `contrastEnabled=false`, `AnimationDurationFactor=0.25` (~60–75 ms), zéro fond animé.
- **Mode Mouvement réduit (`mazz-reduced-motion`)** : `AnimationDurationFactor=0`, désactivation des animations QML.

---

## 7. Règles d'iconographie & curseurs

### 7.1 Icônes (`mazz-obsidian`)
- **Grille de construction** : `24 × 24 px` (zone de sécurité `2 px`, zone active `20 × 20 px`) et `64 × 64 px` pour les icônes applicatives/dossiers.
- **Épaisseur de trait** : `1.75 px` sur grille `24 px` (`2 px` sur `64 px`), extrémités arrondies (`stroke-linecap="round"`), jonctions arrondies (`stroke-linejoin="round"`).
- **Palette d'icônes** :
  - Symboliques / panneau / barre d'outils : monochrome `#FDFCF6` (normal), `#C9A57A` (actif/accent), `#A87D54` (alerte), `#6B8F7A` (désactivé).
  - Dossiers & emplacements : corps `#123C2C` / `#2F674A`, liseré supérieur `2 px` `#C9A57A` ou `#94B89A`, filet `#1D2A22`.
  - Applications système clés : tuile `#0D130F` (rayon `12 px` sur `64 px`), filet `1.5 px #1D2A22`, symbole géométrique clair `#FDFCF6` + détail unique `#C9A57A` ou `#94B89A`.
  - Emblèmes système : Monogramme hexagonal (`aengenium-systems-mark.svg`) pour `start-here`, `start-here-kde`, `distributor-logo` (16–48 px) ; Bioforge Leaf 3D/SVG pour `mazz-os` (64–256 px).
- **Restyling automatique** : toutes les icônes héritées de `Papirus-Dark` / `breeze-dark` non dessinées à la main sont scannées et normalisées vers la palette MAZZ Obsidian via le script de couverture, qui mesure et rapporte le pourcentage exact de couverture dans `docs/DESIGN_COVERAGE.md`. **Zéro `image-missing` toléré.**

### 7.2 Curseurs (`MazzObsidian-Cursors`)
- **Tailles binaires Xcursor générées** : `24 px`, `32 px`, `48 px`, `64 px`.
- **Style** : pointe géométrique nette à 28° (remplissage `#090D0A`, contour extérieur net `1.5 px #FDFCF6`, liseré interne de précision `#C9A57A` sur la pointe). Variantes complètes : `default`/`left_ptr`, `pointer`/`hand2`, `text`/`xterm`, `wait`/`watch`, `progress`/`left_ptr_watch`, `crosshair`, `move`/`fleur`, `not-allowed`, redimensionnements (`ns-resize`, `ew-resize`, `nesw-resize`, `nwse-resize`, `col-resize`, `row-resize`).

---

## 8. Fiches détaillées des 11 couches sur mesure (Avenant 4, Section 3)

### Couche 1 — Chaîne de démarrage (`GRUB → Plymouth → SDDM → KSplash → Lock → Logout → OSD`)
- **GRUB (Live & Installé)** : fond `#060907` avec Bioforge Leaf 3D en partie supérieure (`0–50 %` hauteur, jamais recouvert par le menu), menu propre centré en partie basse (`54–84 %`), curseur de sélection `#121714` + barre gauche `4 px #C9A57A` + texte `#C9A57A`, police embarquée `JetBrains Mono 16` (`.pf2`), compte à rebours discret `4 px` Champagne, `terminal_output gfxterm` initialisé avant le thème. Sur système installé mono-OS : `GRUB_TIMEOUT_STYLE=hidden` (`GRUB_TIMEOUT=2`), toujours accessible via `Maj`/`Échap`, snapshots Btrfs intégrés via `grub-btrfs`.
- **Plymouth (`mazz-germination`)** : fond `#060907`, 72 frames PNG8 (graine 3D → rotation 360° Bioforge Leaf 3D), barre de progression `280 × 3 px` (`#1D2A22` / `#C9A57A`), texte statut `JetBrains Mono 10` `#D8CAB7`, même thème utilisé à l'extinction et au redémarrage sans texte noyau/systemd (`quiet splash loglevel=3 systemd.show_status=false rd.udev.log_level=3 vt.global_cursor_default=0`).
- **SDDM (`mazz-obsidian`)** : fond dédié calme Obsidian (`#090D0A` + grille architecturale subtile, **sans** feuille ni wordmark en double derrière la carte), horloge `Unbounded 56 px` + date strictement localisée (`LANG=fr_FR.UTF-8` par défaut), carte centrée `384 px` (`#121714`, bordure `1 px #1D2A22`, rayon `8 px`), logo 3D unique `64 px`, champs utilisateur & mot de passe `40 px` (focus `2 px #C9A57A`, erreur `#A87D54`), bouton primaire `CONNEXION` Champagne `#C9A57A` / texte `#060907`, barre inférieure avec pilule session affichant le **nom propre** (`MAZZ Desktop (X11)` / `MAZZ Desktop (Wayland)`, jamais le chemin fichier, `elide: Text.ElideRight`), boutons `Redémarrer` et `Éteindre` avec les 6 états complets et navigation clavier `Tab` intégrale.
- **Look-and-Feel unique (`org.mazz.os.desktop`)** :
  - `contents/splash/Splash.qml` (KSplash) : transition directe sur `#090D0A`, logo 3D `128 px`, barre `240 × 3 px` Champagne, zéro texte superflu.
  - `contents/lockscreen/LockScreen.qml` : même langage exact que SDDM (horloge, date localisée, carte obsidienne, champ mot de passe focus Champagne, flash Copper 150 ms, `Tab` complet).
  - `contents/logout/Logout.qml` : voile `#060907` (opacité 0.85), carte centrée `460 px`, actions `Verrouiller`, `Déconnexion`, `Redémarrer`, `Éteindre`, `Annuler` avec 6 états + raccourcis clavier `Échap`/`Entrée`/`Tab`.
  - `contents/osd/OsdItem.qml` : capsule `#121714`, bordure `1 px #1D2A22`, rayon `8 px`, icône `24 px`, barre de niveau `4 px` Champagne `#C9A57A`, pourcentage `JetBrains Mono 12 px`.

### Couche 2 — Style Plasma SVG (`MazzObsidian` dans `/usr/share/plasma/desktoptheme/MazzObsidian/`)
- Fichier `colors` calé bit-à-bit sur `MazzObsidian.colors` (Obsidian `#090D0A`, Raised `#0D130F`, Surface `#121714`, Champagne `#C9A57A`).
- SVGs sur mesure avec préfixes 9-slices complets (`center`, `top`, `bottom`, `left`, `right`, `topleft`, `topright`, `bottomleft`, `bottomright`, `hint-*-margin`) :
  - `widgets/panel-background.svg` (`#0D130F`, filet supérieur `1 px #1D2A22`, zéro flou),
  - `dialogs/background.svg` (`#121714`, bordure `1 px #1D2A22`, rayon `8 px`),
  - `widgets/tooltip.svg` (`#121714`, bordure `1 px #C9A57A` subtil ou `#1D2A22`, rayon `4 px`),
  - `widgets/tasks.svg` (états `normal`, `hover`, `focus`, `minimized`, `attention` Copper `#A87D54`, barre active `2 px #C9A57A`),
  - `widgets/button.svg` (6 états complets),
  - `widgets/lineedit.svg` (`base`, `hover`, `focus` `#C9A57A`),
  - `widgets/bar_meter_horizontal.svg` & `widgets/slider.svg`,
  - `widgets/scrollbar.svg`, `widgets/calendar.svg`, `widgets/checkmarks.svg`, `widgets/frame.svg`, `widgets/background.svg`.

### Couche 3 — Décoration de fenêtres Aurorae (`MazzObsidian` dans `/usr/share/aurorae/themes/MazzObsidian/`)
- `MazzObsidianrc` : `TitleHeight=30`, `ButtonWidth=28`, `ButtonHeight=28`, `ButtonSpacing=4`, `BorderLeft=1`, `BorderRight=1`, `BorderBottom=1`, rayon supérieur `8 px`.
- `decoration.svg` : barre de titre active `#0D130F` + filet `1 px #1D2A22`, inactive `#090D0A` + filet `1 px #1D2A22`.
- `close.svg`, `maximize.svg`, `restore.svg`, `minimize.svg` : tous les états Aurorae (`active`, `hover`, `pressed`, `inactive`, `deactivated`), bouton Fermer au survol sur pastille **Copper `#A87D54`** avec croix `#060907` (jamais rouge vif).

### Couche 4 — Style des widgets Qt (`MazzObsidian` Kvantum complet)
- Refonte intégrale de `MazzObsidian.svg` et `MazzObsidian.kvconfig` (zéro héritage visuel Breeze reconnaissable) couvrant **tous les widgets Qt** dans les 6 états :
  - `button` (normal, hover/focused, pressed, toggled, disabled),
  - `lineedit` / `spinbox` / `combobox` (normal, hover, focused `2 px #C9A57A`, disabled),
  - `tab` + `tabframe` (indicateur supérieur `2 px #C9A57A` sur onglet actif),
  - `itemview` / `menu` / `menuitem` / `menubar` / `menubaritem`,
  - `scrollbar` (`groove` `#090D0A`, `slider` `#1D2A22`, hover `#6B8F7A`, pressed `#C9A57A`),
  - `slider` (piste `4 px #1D2A22`, remplissage `#C9A57A`, poignée `14 px` `#FDFCF6` cerclée `#C9A57A`),
  - `checkbox` & `radiobutton` (normal, hover, pressed, checked `#C9A57A` + coche `#060907`, disabled),
  - `progress` & `progress-pattern` (`4 px` `#1D2A22` / `#C9A57A`),
  - `header` (tableaux), `tooltip`, `panel` / `groupbox`, `toolbar`, `focus` (rectangle pointillé/continu `#C9A57A`).

### Couche 5 & 6 — Icônes (`mazz-obsidian`) & Curseurs (`MazzObsidian-Cursors`)
- Décrits en section 7 ; 100 % des icônes visibles dans panneau, menu, Dolphin, Paramètres système, Discover, Konsole, Calamares et notifications sont fournies dans `mazz-obsidian` + couverture totale mesurée en CI.

### Couche 7 — Lanceur d'applications (`org.mazz.launcher` avec repli propre)
- Plasmoïde QML maison `org.mazz.launcher` :
  - Barre de recherche auto-focus (`Instrument Sans 13 px`, bordure `#C9A57A` au focus),
  - Onglets de navigation : **Tout / Disciplines** (`OBSERVER`, `MODÉLISER`, `PROTOTYPER`, `ÉPROUVER`, `Bureautique`, `Internet`, `Multimédia`, `Système`), **Récents**,
  - Grille/liste lisible sans troncature (`elide: Text.ElideRight`),
  - Pied de panneau : profil utilisateur + boutons `Verrouiller`, `Redémarrer`, `Éteindre` (6 états + `Tab`),
  - **Règle de repli stricte (Avenant 4, §3.7)** : si la QA CI relève une seule erreur QML (`ReferenceError`, `TypeError`, `Binding loop`, `Cannot assign`, composant introuvable) ou défaut visuel sur `org.mazz.launcher`, la configuration bascule proprement sur `org.kde.plasma.kickoff` intégralement habillé en `MazzObsidian` avec l'icône hexagonale MAZZ.

### Couche 8 — Panneau système, Barre des tâches, Zone de notification, Horloge & Calendrier
- Panneau inférieur fixe hauteur `40 px`, fond `#0D130F`, filet supérieur `1 px #1D2A22`.
- Ordre gauche → droite : `[MAZZ Launcher] | [Sélecteur 4 bureaux OBSERVER/MODÉLISER/PROTOTYPER/ÉPROUVER] | [Gestionnaire de tâches icônes+libellés sobres] | [Zone de notification épurée] | [Horloge HH:mm + Date courte FR]`.
- Zéro widget décoratif, zéro météo factice, zéro indicateur vide.

### Couche 9 — Applications natives, GTK3/4, Flatpak & Navigateur
- **Applications Qt/Plasma** (Dolphin, Konsole, Kate, Discover, Paramètres système, Spectacle, Okular, Gwenview) : héritent automatiquement de `MazzObsidian.colors` + `MazzObsidian` Kvantum + `MazzObsidian` Aurorae + `mazz-obsidian` icônes ; fichiers de configuration par défaut livrés dans `/etc/skel/.config/` (Dolphin sans panneaux encombrants, Kate en palette Obsidian/Champagne, Konsole en `MazzObsidian.colorscheme` + `JetBrains Mono 11`).
- **GTK3 & GTK4 (`MazzObsidian-GTK`)** : feuilles CSS autonomes et complètes couvrant les 6 états pour `button`, `entry`, `notebook/tab`, `treeview/listview`, `menu/popover`, `scrollbar`, `scale`, `checkbutton`, `radiobutton`, `switch`, `progressbar`, `headerbar`, `tooltip` — validées en CI sur `gtk3-widget-factory` et `gtk4-widget-factory`.
- **Flatpak** : overrides globaux `GTK_THEME=MazzObsidian-GTK`, `ICON_THEME=mazz-obsidian`, `QT_STYLE_OVERRIDE=kvantum`, montage lecture seule de `xdg-data/themes`, `xdg-data/icons`, `xdg-config/Kvantum`.
- **Firefox ESR** : `policies.json` système (page d'accueil `file:///usr/share/mazz-os/welcome/index.html`, favoris MAZZ propres, télémétrie/Pocket/Sponsored désactivés, thème sombre par défaut).

### Couche 10 — Installeur Calamares (`branding/mazz` autonome, zéro `calamares-settings-debian`)
- `calamares-settings-debian` retiré de l'ISO ; configuration complète 100 % MAZZ (`/etc/calamares/settings.conf`, `/etc/calamares/modules/*.conf`, `/usr/lib/calamares/modules/*`, `/usr/share/applications/mazz-install.desktop`).
- Barre latérale `#0D130F`, étape active `#C9A57A` / texte `#060907`, diaporama QML 4 étapes (`01 OBSERVER` → `04 ÉPROUVER`) sur `#090D0A`, copies FR/EN relues sans aucune occurrence de Debian.

### Couche 11 — Écran de bienvenue & Mentions légales
- `/usr/share/mazz-os/welcome/index.html` : page statique ultra-sobre sur `#090D0A`, 4 cartes utiles (Logiciels, Packs métiers, Snapshots Btrfs, Accessibilité/VM) + lien direct vers **Mentions légales et licences** (`/usr/share/mazz-os/legal/index.html`).
- `/usr/share/mazz-os/legal/index.html` : accessible également depuis `À propos` (`kcm-about-distrorc`), détaille honnêtement le socle Debian GNU/Linux 13 (« Trixie »), KDE Plasma 6.3, le noyau Linux 6.12 LTS et l'ensemble des licences (GPL, LGPL, MIT, Apache-2.0, OFL-1.1).
