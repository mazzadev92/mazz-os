# MAZZ OS

> **Engineering Tomorrow — Living Engineering**  
> Distribution GNU/Linux open source dédiée à l'ingénierie R&D multidisciplinaire, développée au sein de **MAZZ ÆNGENIUM** (*basée sur Debian 13 « Trixie »*).

---

## Vision

**MAZZ OS** rassemble sous un socle stable, souverain et optimisé l'ensemble des disciplines de l'ingénieur : informatique & IA locale, mécanique & CAO, électronique & FPGA, robotique (ROS 2), physique & simulation CFD/FEM, mathématiques, bio-chimie moléculaire, automobile/aérospatial et cybersécurité défensive / rétro-ingénierie.

- **Souveraineté totale :** zéro télémétrie, zéro compte obligatoire, fonctionnement 100 % hors-ligne après installation.
- **Architecture 3 couches :** socle Debian 13 `live-build` + méta-paquets `mazz-*`, Labs isolés Distrobox/Podman rootless (zéro conflit de dépendances), et écosystème natif MAZZ ÆNGENIUM (**MAZZ Code**, **MazzRE**, **TESSERA**, **MAZZ Forge**).
- **Direction Artistique « Living Engineering » :** thème KDE Plasma 6.3 unifié Qt6 (Obsidian `#090D0A`, Forest `#123C2C`, Sage `#94B89A`, Champagne `#C9A57A`, Copper `#A87D54`), zéro fausse donnée dans le HUD.
- **Fiabilité d'atelier :** Btrfs + compression `zstd:1` + snapshots automatiques `Snapper` bootables depuis GRUB.

---

## Documents de référence

- **[CAHIER_DES_CHARGES.md](CAHIER_DES_CHARGES.md)** — Document maître complet (vision, audit matériel, architecture, DA, méta-paquets, feuille de route).
- **[AGENTS.md](AGENTS.md)** — Règles d'ingénierie verrouillées et garde-fous non négociables.
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — Architecture technique en 3 couches et budgets ressources.
- **[docs/PACKAGE_DECISIONS.md](docs/PACKAGE_DECISIONS.md)** — Registre vérifié (`apt-cache policy`) de chaque paquet et stratégie de remplacement.
- **[docs/VIRTUALBOX_CHECKLIST.md](docs/VIRTUALBOX_CHECKLIST.md)** — Protocole de test systématique sous VirtualBox 7.2.
- **[LICENSES.md](LICENSES.md)** & **[NOTICE](NOTICE)** — Licences open source et mentions légales/marques.

---

## Commandes rapides (`Makefile`)

> **Important (Build ISO) :** la compilation complète des ISO s'effectue sur **GitHub Actions** afin de préserver l'espace disque local. La cible `make iso-local` est désactivée par défaut.

```bash
make lint        # Vérifie arborescence, taille des fichiers (< 5 Mo), fins de ligne LF, absence de secrets/clés
make assets      # Point d'entrée du pipeline de préparation des assets (Phase 2)
make iso-local   # Bloquée par défaut (avertissement espace disque ; nécessite ALLOW_LOCAL_ISO=1 + >= 35 Go libres)
make vm-test     # Prépare / guide le test VirtualBox 7.2 à partir d'une ISO dans releases/
```

Sous Windows sans `make` natif, les mêmes cibles s'exécutent directement via WSL2 Debian (`wsl -d Debian -- make lint`) ou via Python (`python scripts/lint.py`).

---

## Avancement par phases

- [x] **Phase 0** — Fondations du dépôt, règles, documentation, `Makefile` & `lint`
- [x] **Phase 1** — ISO Core bootable Debian 13 + KDE Plasma 6 minimal + CI GitHub Actions (M1 CORE `v0.1.0-core`)
- [ ] **Phase 2** — Identité visuelle complète (`mazz-artwork`, `mazz-desktop-config`, GRUB, Plymouth, SDDM, sons)
- [ ] **Phase 3** — Cœur système MAZZ (`mazz-core-cli`, `mazz-hw-adapt`, sandbox isolée)
- [ ] **Phase 4** — 12 méta-paquets `mazz-*`, Labs Distrobox, dépôt APT signé GPG (V0.2 « SPROUT »)
- [ ] **Phase 5** — `MAZZ Forge` (interface graphique Qt6/QML + Polkit)
- [ ] **Phase 6** — `TESSERA` (IA souveraine locale, voix offline, MCP, HUD réel 17 états — V0.3 « FORM »)
- [ ] **Phase 7** — Durcissement, Secure Boot, LUKS2, audit, release publique (V1.0 « LIVING LEAF »)
