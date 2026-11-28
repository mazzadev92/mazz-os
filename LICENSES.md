# Licences — MAZZ OS

**MAZZ OS** est une distribution GNU/Linux indépendante construite par **MAZZ ÆNGENIUM**, **basée sur Debian GNU/Linux 13 (« Trixie »)**.

---

## 1. Composants propres MAZZ OS

Sauf mention contraire explicite dans un sous-répertoire de `packages/`, `scripts/`, `iso-config/` ou `labs/` :

- **Scripts de build, configurations `live-build`, CLI `mazz`, manifestes Labs, thèmes QML/KDE/Plymouth/GRUB :** publiés sous licence **GNU General Public License v3.0 (GPL-3.0-or-later)** ou **MIT** (précisé dans chaque paquet Debian `debian/copyright`).
- **Documentation (`CAHIER_DES_CHARGES.md`, `docs/`, `reports/`) :** © 2026 Eren Tipirdamaz / MAZZ ÆNGENIUM — usage et redistribution encadrés selon la licence du dépôt.
- **Éléments de marque (nom « MAZZ OS », « MAZZ ÆNGENIUM », « Bioforge Leaf », monogramme hexagonal ÆNGENIUM) :** droits réservés à Eren Tipirdamaz / MAZZ ÆNGENIUM. Toute redistribution modifiée de la distribution doit retirer les marques déposées/identitaires MAZZ ÆNGENIUM.

---

## 2. Logiciels tiers & socle amont

MAZZ OS assemble des paquets logiciels libres issus principalement de **Debian GNU/Linux** et de projets open source indépendants. Chaque paquet conserve sa propre licence d'origine (notamment **GPL-2.0**, **GPL-3.0**, **LGPL**, **MIT**, **BSD**, **Apache-2.0**, **MPL-2.0**). Les licences exactes de chaque paquet installé sur un système MAZZ OS sont disponibles dans `/usr/share/doc/<paquet>/copyright`.

Composants majeurs prévus dans l'architecture :
- **Noyau Linux :** GPL-2.0-only
- **Debian `live-build` & socle Debian :** GPL-3.0 / licences respectives Debian DFSG
- **KDE Plasma 6 / Qt6 / Kvantum :** GPL-2.0 / GPL-3.0 / LGPL-3.0
- **Calamares :** GPL-3.0-or-later
- **Podman / Distrobox :** Apache-2.0 / GPL-3.0
- **Snapper / Btrfs-progs / `grub-btrfs` :** GPL-2.0 / GPL-3.0
- **Starship / Zsh :** ISC / MIT-like
- **`llama.cpp` / `whisper.cpp` / `piper-tts` :** MIT

---

## 3. Polices de caractères (SIL Open Font License 1.1)

Les polices embarquées dans `mazz-artwork` sont toutes distribuées sous licence **SIL Open Font License (OFL) 1.1** :
- **Unbounded** — OFL-1.1
- **Instrument Sans** — OFL-1.1
- **Sora** — OFL-1.1
- **JetBrains Mono** — OFL-1.1

Les fichiers `OFL.txt` correspondants seront empaquetés dans `/usr/share/doc/mazz-artwork/copyright` dès la Phase 2.

---

## 4. Composants non-libres optionnels (Firmware)

Pour assurer la compatibilité matérielle de base (Wi-Fi/Intel/Realtek/microcodes CPU), l'ISO inclut les composants `non-free-firmware` de Debian 13. Les pilotes GPU propriétaires éventuels (ex. NVIDIA CUDA) ne sont jamais imposés dans l'ISO Core et restent strictement optionnels à la demande de l'utilisateur.
