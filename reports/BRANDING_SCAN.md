# MAZZ OS — Rapport d'Audit Identité, Branding & Contraste (`scan-branding.py`)

**Statut global :** PASS (0 violation bloquante)

## 1. Audit Contraste WCAG 2.1 (Palette officielle)

| Paire | Premier plan | Arrière-plan | Ratio | Statut |
|---|---|---|---:|---|
| Ivory sur Obsidian | `#FDFCF6` | `#090D0A` | **19.03:1** | PASS |
| Warm Stone sur Obsidian | `#D8CAB7` | `#090D0A` | **12.16:1** | PASS |
| Sage sur Obsidian | `#94B89A` | `#090D0A` | **8.93:1** | PASS |
| Champagne sur Obsidian | `#C9A57A` | `#090D0A` | **8.52:1** | PASS |
| Eucalyptus sur Obsidian | `#6B8F7A` | `#090D0A` | **5.44:1** | PASS |
| Copper sur Obsidian | `#A87D54` | `#090D0A` | **5.33:1** | PASS |
| Ivory sur Surface | `#FDFCF6` | `#121714` | **17.64:1** | PASS |
| Warm Stone sur Surface | `#D8CAB7` | `#121714` | **11.27:1** | PASS |
| Champagne sur Surface | `#C9A57A` | `#121714` | **7.9:1** | PASS |
| Eucalyptus sur Surface | `#6B8F7A` | `#121714` | **5.04:1** | PASS |
| Obsidian Deep sur Champagne | `#060907` | `#C9A57A` | **8.71:1** | PASS |
| Obsidian Deep sur Copper | `#060907` | `#A87D54` | **5.45:1** | PASS |
| Ivory sur Forest | `#FDFCF6` | `#123C2C` | **11.96:1** | PASS |

## 2. Audit Chroot Construit

- `desktop-base` absent : **OUI**
- `calamares-settings-debian` absent : **OUI**
- Page *Mentions légales et licences* présente & conforme : **OUI**
- Entrées `.desktop` visibles : **19** (masquées : **125**)
- Binaires `Exec=` valides : **19 / 19** (cassés : **0**)
- Icônes résolues dans le thème : **19 / 19** (manquantes : **0**)
- Couverture directe `mazz-obsidian` sur le menu visible : **19 / 19 (100.0 %)**

### Entrées `.desktop` visibles conservées

| Fichier | Nom affiché | Icône |
|---|---|---|
| `firefox-esr.desktop` | Navigateur Web | `web-browser` |
| `gdebi.desktop` | Installeur de paquets | `system-software-install` |
| `mazz-install.desktop` | Installer MAZZ OS | `mazz-os` |
| `mazz-reduced-motion.desktop` | Mouvement réduit | `mazz-reduced-motion` |
| `mazz-welcome.desktop` | Bienvenue sur MAZZ OS | `mazz-os` |
| `org.kde.ark.desktop` | Archives | `mazz-ark` |
| `org.kde.discover.desktop` | Logiciels | `system-software-install` |
| `org.kde.dolphin.desktop` | Fichiers | `system-file-manager` |
| `org.kde.gwenview.desktop` | Images | `mazz-gwenview` |
| `org.kde.kate.desktop` | Éditeur de texte | `accessories-text-editor` |
| `org.kde.kcalc.desktop` | Calculatrice | `accessories-calculator` |
| `org.kde.kinfocenter.desktop` | À propos du système | `mazz-info` |
| `org.kde.konsole.desktop` | Terminal | `utilities-terminal` |
| `org.kde.okular.desktop` | Visionneuse PDF | `mazz-okular` |
| `org.kde.plasma-systemmonitor.desktop` | Moniteur système | `utilities-system-monitor` |
| `org.kde.skanlite.desktop` | Numérisation | `scanner` |
| `org.kde.spectacle.desktop` | Capture d'écran | `mazz-spectacle` |
| `systemsettings.desktop` | Paramètres | `preferences-system` |
| `vlc.desktop` | Lecteur multimédia | `mazz-media` |

## 3. Violations bloquantes

- Aucune violation détectée.
