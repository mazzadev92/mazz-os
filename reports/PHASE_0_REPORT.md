# Rapport de Fin de Phase — PHASE 0 : Fondations du Dépôt

- **Projet :** MAZZ OS (MAZZ ÆNGENIUM)
- **Branche Git :** `phase-0-foundations` (créée depuis `main`)
- **Date :** 2026-11-28
- **ISO générée :** Non (conforme au périmètre Phase 0)

---

## 1. Fait

### Gouvernance & règles du dépôt
- `AGENTS.md` : installé à la racine avec le Master Prompt verrouillé, les décisions figées (`Instrument Sans` UI / `Sora` titres secondaires & docs, Obsidian `#090D0A`, `systemd-zram-generator` à confirmer en Phase 1, build ISO GitHub Actions uniquement) et les garde-fous non négociables.
- `CAHIER_DES_CHARGES.md` : synchronisé sur la typographie verrouillée (section 4.3), l'arborescence complète (section 10.1) et les 7 décisions verrouillées (section 13).
- `.gitattributes` : force **LF (`eol=lf`)** sur `* text=auto eol=lf`, tous les scripts (`*.sh`, `*.py`, `*.mjs`), YAML, `Makefile`, configs (`*.conf`, `*.cfg`, `*.list`), hooks, `iso-config/**`, `packages/**`, `labs/**`, `scripts/**`, `.github/**`, `.gitattributes`, `.gitignore`, `NOTICE` ; `*.ps1` en `eol=crlf` ; marqueurs `binary` pour médias/polices/binaires.
- `.gitignore` : exclut `releases/`, `build/`, `*.iso`, `*.vdi`, caches `live-build` et tous les fichiers secrets/clés (`.env`, `*.key`, `*.pem`, `*.gpg`, `*.pgp`, `id_rsa*`, `id_ed25519*`, `private-keys-v1.d/`).
- `LICENSES.md` & `NOTICE` : mentions « basé sur Debian GNU/Linux 13 », non-affiliation Debian/Ubuntu/Kali, licences GPL/MIT/Apache et OFL-1.1 des polices.
- `README.md` : présentation MAZZ OS, liens docs, commandes `Makefile`, suivi des phases.

### Documentation technique (`docs/`)
- `docs/ARCHITECTURE.md` : architecture 3 couches, profils adaptatifs `vm` / `workstation` / `apex`, budgets ressources mesurables et flux GitOps.
- `docs/PACKAGE_DECISIONS.md` : registre structuré pour tracer chaque vérification `apt-cache policy <pkg>` dans `debian:trixie` dès la Phase 1.
- `docs/VIRTUALBOX_CHECKLIST.md` : protocole complet de test VirtualBox 7.2 (EFI, 4096 Mo, 2 vCPU, VMSVGA 128 Mo, 3D OFF, VDI 30 Go sur `D:`).

### Arborescence & automatisation (`Makefile` + `scripts/`)
- Dossiers créés conformément à la section 10.1 : `.github/workflows/`, `iso-config/{auto,config/{package-lists,includes.chroot,hooks/normal,bootloaders}}/`, `packages/{mazz-artwork,mazz-desktop-config,mazz-core-cli,mazz-forge,mazz-tessera,meta}/`, `labs/`, `assets-pipeline/`, `scripts/`, `docs/`, `reports/`, ainsi que `releases/` en local (ignoré par Git).
- `Makefile` : cibles `help`, `lint`, `assets`, `iso-local`, `vm-test`.
- `scripts/lint.py` : linter Python sans dépendance externe vérifiant arborescence, taille des fichiers (≤ 5 Mo), fins de ligne LF strictes, absence de secrets et clés privées GPG/SSH (noms + contenu), et syntaxe `.py` / `.sh` (`bash -n`) / `.json` / `.yml`.
- `scripts/iso-local.sh` : **bloqué par défaut** avec avertissement d'espace disque ; même avec `ALLOW_LOCAL_ISO=1`, vérifie que ≥ 35 Go libres sont disponibles avant toute exécution.
- `scripts/build-assets.sh` : point d'entrée Phase 2 (lecture seule sur `D:\Mazz Laef` et `D:\AENGENIUM website`).
- `scripts/vm-test.sh` & `scripts/vm-test.ps1` : assistant de création/lancement VM VirtualBox 7.2 conforme à la checklist.

### Git
- Dépôt initialisé sur `main`, branche `phase-0-foundations` avec commits atomiques et `core.autocrlf=false`.

---

## 2. Testé (avec sorties réelles)

### 2.1 `wsl -d Debian -- make -C "/mnt/d/MAZZ OS" lint`
```text
make: Entering directory '/mnt/d/MAZZ OS'
=== MAZZ OS — make lint ===
Source des fichiers   : git ls-files (cached+untracked) (31 fichiers)
Structure verifiee    : 16 fichiers + 17 dossiers
Fins de ligne LF      : 29 fichiers controles
Scan secrets / cles   : 31 fichiers texte + noms controles
Syntaxe               : 1 .py | 3 .sh | 0 .json | 0 .yml/.yaml

OK — Tous les controles lint sont verts.
make: Leaving directory '/mnt/d/MAZZ OS'
```

### 2.2 `python scripts/lint.py` (sous Windows natif)
```text
=== MAZZ OS — make lint ===
Source des fichiers   : git ls-files (cached+untracked) (31 fichiers)
Structure verifiee    : 16 fichiers + 17 dossiers
Fins de ligne LF      : 29 fichiers controles
Scan secrets / cles   : 31 fichiers texte + noms controles
Syntaxe               : 1 .py | 3 .sh | 0 .json | 0 .yml/.yaml

OK — Tous les controles lint sont verts.
```

### 2.3 Vérification des fins de ligne (`git ls-files --eol`)
```text
i/lf    w/lf    attr/text eol=lf      	.gitattributes
i/none  w/none  attr/text eol=lf      	.github/workflows/.gitkeep
i/lf    w/lf    attr/text eol=lf      	.gitignore
i/lf    w/lf    attr/text eol=lf      	AGENTS.md
i/lf    w/lf    attr/text eol=lf      	CAHIER_DES_CHARGES.md
i/lf    w/lf    attr/text eol=lf      	LICENSES.md
i/lf    w/lf    attr/text eol=lf      	Makefile
i/lf    w/lf    attr/text eol=lf      	NOTICE
i/lf    w/lf    attr/text eol=lf      	README.md
i/lf    w/lf    attr/text eol=lf      	docs/ARCHITECTURE.md
i/lf    w/lf    attr/text eol=lf      	docs/PACKAGE_DECISIONS.md
i/lf    w/lf    attr/text eol=lf      	docs/VIRTUALBOX_CHECKLIST.md
i/lf    w/lf    attr/text eol=lf      	scripts/build-assets.sh
i/lf    w/lf    attr/text eol=lf      	scripts/iso-local.sh
i/lf    w/lf    attr/text eol=lf      	scripts/lint.py
i/lf    w/lf    attr/text eol=crlf    	scripts/vm-test.ps1
i/lf    w/lf    attr/text eol=lf      	scripts/vm-test.sh
```
*(Tous les `.gitkeep` sont à `i/none w/none attr/text eol=lf`.)*

### 2.4 Garde-fou `make iso-local` (blocage par défaut + garde-fou espace disque)
```text
$ wsl -d Debian -- make -C "/mnt/d/MAZZ OS" iso-local
[BLOQUE] make iso-local est desactivee par defaut (securite espace disque).
...
make: *** [Makefile:22: iso-local] Error 1
EXIT_CODE_ISO_LOCAL=2

$ wsl -d Debian -- make -C "/mnt/d/MAZZ OS" ALLOW_LOCAL_ISO=1 iso-local
[ERREUR] Espace libre insuffisant : 26 Go disponibles (minimum requis : 35 Go).
make: *** [Makefile:22: iso-local] Error 1
EXIT_CODE_ISO_LOCAL_FORCED=2
```

### 2.5 Cibles `make help`, `make assets`, `make vm-test` et `scripts/vm-test.ps1`
```text
$ wsl -d Debian -- make -C "/mnt/d/MAZZ OS" help
MAZZ OS — Cibles disponibles :
  make lint       - Verifie arborescence, taille (<5 Mo), fins de ligne LF, absence de secrets/cles, syntaxe
  make assets     - Point d'entree pipeline d'assets (Phase 2)
  make iso-local  - Desactivee par defaut (protection disque) ; requiert ALLOW_LOCAL_ISO=1 et >=35 Go libres
  make vm-test    - Aide / preparation du test VirtualBox 7.2 pour une ISO dans releases/

$ powershell -ExecutionPolicy Bypass -File ".\scripts\vm-test.ps1"
Aucune ISO presente dans releases/.
Profil VirtualBox verrouille (voir docs/VIRTUALBOX_CHECKLIST.md) :
  EFI: ON | RAM: 4096 Mo | vCPU: 2 | VMSVGA 128 Mo | 3D: OFF | VDI: 30 Go
```

### 2.6 Taille maximale des fichiers suivis par Git (< 5 Mo)
```text
Name                       KB
----                       --
CAHIER_DES_CHARGES.md   40,67
lint.py                  9,77
AGENTS.md                7,21
ARCHITECTURE.md          4,92
README.md                3,69
LICENSES.md              2,71
PACKAGE_DECISIONS.md     2,56
vm-test.ps1              2,36
VIRTUALBOX_CHECKLIST.md  1,88
NOTICE                   1,44
```
Plus gros fichier versionné : `40,67 Ko` (seuil maximal autorisé : `5 120 Ko`).

### 2.7 Historique Git sur `phase-0-foundations` (avant ajout de ce rapport)
```text
4e4a40c (HEAD -> phase-0-foundations) fix(git): enforce eol=lf on root dotfiles and mark Phase 0 in README
3582922 build(repo): scaffold repository tree, Makefile and verification scripts
fd56fba docs: add architecture, package decisions register and VirtualBox checklist
d4af693 chore(governance): add AGENTS.md, licenses, trademark notice and README
1d5f573 (main) docs: initialize repository with master specification and LF rules
```

---

## 3. Non testé

- **Création réelle d'une VM via `scripts/vm-test.ps1 -Create` :** non exécutée car aucune ISO n'existe en Phase 0 (sera testée dès le premier artefact ISO en Phase 1).
- **Exécution de `make lint` dans un runner GitHub Actions Linux :** aucun workflow YAML n'est encore créé avant la Phase 1.
- **Validation syntaxique YAML dans `scripts/lint.py` :** aucun fichier `.yml`/`.yaml` présent en Phase 0 (0 fichier YAML à tester ; la présence de `PyYAML` sera vérifiée en Phase 1).
- **Tests négatifs d'injection de secret/clé GPG ou CRLF :** le détecteur a tourné sur le dépôt sain (0 faux positif) mais aucun fichier piégé temporaire n'a été injecté.
- **Vérification `apt-cache policy` des paquets Debian Trixie :** relève de la Phase 1 (non exécutée en Phase 0).

---

## 4. Supposé

- Un dépôt distant GitHub (`github.com/mazzadev92/...`) sera associé avant le lancement du workflow CI `build-iso.yml` en Phase 1 afin d'exécuter `live-build` sur les runners GitHub Actions.
- `systemd-zram-generator` est supposé présent dans `debian:trixie` jusqu'à preuve formelle par `apt-cache policy systemd-zram-generator` en Phase 1.
- Les dossiers sources `D:\Mazz Laef` et `D:\AENGENIUM website` resteront accessibles localement en lecture seule lors de la Phase 2 (`make assets`).

---

## 5. Risques identifiés

| Risque | Niveau | Mitigation en place |
| --- | --- | --- |
| Présence d'un espace dans le chemin local `D:\MAZZ OS` pouvant casser des scripts non quotés | Moyenne | Tous les scripts shell quotent systématiquement leurs variables (`"${VAR}"`) ; test réel réussi avec `make -C "/mnt/d/MAZZ OS"`. |
| Absence de `make` natif dans Windows PowerShell (présent uniquement dans WSL2 Debian) | Faible | `make` testé fonctionnel via `wsl -d Debian -- make ...` et `scripts/lint.py` fonctionne aussi directement sous `python` Windows. |
| Absence de `PyYAML` dans WSL2 Debian pour contrôler les futurs workflows YAML en Phase 1 | Faible | `scripts/lint.py` signale explicitement si `PyYAML` est absent au lieu de faire un faux positif vert ; on validera YAML avec `python3-yaml` dès la Phase 1. |

---

## 6. Commandes de test utilisateur

Depuis PowerShell dans `D:\MAZZ OS` :

```powershell
# 1. Vérifier l'état Git, la branche et l'historique atomique
git status
git log --oneline --decorate

# 2. Vérifier les fins de ligne LF forcées
git ls-files --eol

# 3. Lancer make lint via WSL2 Debian (et/ou directement sous Windows Python)
wsl -d Debian -- make -C "/mnt/d/MAZZ OS" lint
python .\scripts\lint.py

# 4. Vérifier que le garde-fou iso-local bloque bien par défaut
wsl -d Debian -- make -C "/mnt/d/MAZZ OS" iso-local

# 5. Vérifier le script VirtualBox sans ISO
powershell -ExecutionPolicy Bypass -File .\scripts\vm-test.ps1
```

---

## 7. Prochaine étape

Attente de ta validation explicite de la **Phase 0** (et fusion éventuelle de `phase-0-foundations` dans `main`) avant d'entrer en **Mode Planning** pour la **Phase 1 — ISO Core bootable (V0.1 « SEED », partie système)**.
