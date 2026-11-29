# MAZZ OS — Journal des Décisions & Itérations (`DECISIONS_LOG.md`)

Ce journal consigne chaque décision d'architecture, d'arbitrage autonome, de périmètre et chaque itération CI prise au fil des jalons **M1 (CORE)**, **M2 (SEED)** et **M3 (SPROUT)**.

---

## 1. Périmètre verrouillé (Prompt Autonome V2 + Avenants 1, 2, 3)

| Élément du `CAHIER_DES_CHARGES.md` | Statut V2 | Justification (1 phrase) |
| --- | --- | --- |
| TESSERA (daemon, widget présence 17 états, barre cognitive) & MCP | **Hors périmètre (reporté)** | Priorité absolue à un vrai OS Debian 13 installable, complet, habillé à la DA et doté d'un catalogue d'outils vérifiés. |
| IA locale (`llama.cpp`, Ollama, `whisper.cpp`, `piper-tts`, GGUF, OpenVINO, CUDA/ROCm IA) & `mazz-ai-tessera` | **Hors périmètre (reporté)** | Exclu volontairement jusqu'à validation complète de l'OS, du bureau et des méta-paquets R&D/généralistes. |
| MAZZ Forge (GUI), MAZZ Code, MazzRE, `mazz-hud` | **Hors périmètre (reporté)** | Seront réintégrés dans des phases dédiées après livraison des ISO CORE, SEED et SPROUT. |
| Accès logiciel généraliste complet (APT `non-free` + `backports`, multiarch `i386`, Flatpak/Flathub, AppImage, `.deb`, Distrobox, Wine/Steam) | **Intégré (Avenant 1)** | MAZZ OS est un vrai OS généraliste administré librement par son utilisateur, enrichi d'une couche ingénieur. |
| Bureau Plasma 6.3 complet (Discover/PackageKit, KWallet PAM, miniatures, USB NTFS/exFAT/MTP/SMB, imprimantes, Bluetooth, `unattended-upgrades`, `plasma-welcome`) | **Intégré en M2/M3 (Avenant 2)** | CORE reste minimal pour déboguer boot/Calamares ; SEED et SPROUT offrent un poste complet utilisable sans terminal. |
| DA complète sur toutes les surfaces + WCAG + `DESIGN_COVERAGE.md` | **Intégré en M2/M3 (Avenant 3)** | Cohérence visuelle intégrale du bootloader à l'extinction (Qt, GTK, Flatpak, Calamares, terminal, sons). |

---

## 2. Arbitrages verrouillés et techniques (M1 CORE)

| Date | Décision | Justification (1 phrase) |
| --- | --- | --- |
| 2026-11-28 | Dépôt GitHub `mazzadev92/mazz-os` en **PUBLIC** | Le quota gratuit d'artefacts GitHub Actions d'un dépôt privé est insuffisant pour stocker les ISO CORE/SEED/SPROUT. |
| 2026-11-28 | Renforcement de `scripts/lint.py` (chemins de profils utilisateurs Windows, adresses MAC, YAML Calamares) + anonymisation des numéros de modèle matériel dans `CAHIER_DES_CHARGES.md` | Garantit l'absence permanente de fuite machine/utilisateur avant tout push public. |
| 2026-11-28 | VirtualBox Guest Additions : **Option A** (`VBoxGuestAdditions_7.2.8.iso`, SHA256 officiel `169acb9361ade42d32500f51b48ad366fdfdb094b5e3fb422d640c1416a6b216`, extraction user-space uniquement en s'appuyant sur `vboxguest`/`vboxsf` du noyau 6.12) | Fournit `VBoxClient` (auto-resize + presse-papiers) sans embarquer `gcc` ni les en-têtes noyau dans l'ISO, avec repli propre vers Option B. |
| 2026-11-28 | `grub-btrfs` : **Option A** (`Antynea/grub-btrfs` tag `v4.14`, commit SHA `2fcfbe967637166b88dadd49c834807243a941bf`, tarball SHA256 `903d56425762daae598acb132d4f0f23ded87ab024da9e09cef9bbe305993f5b`) | Absent de Debian Trixie ; l'installation épinglée par commit SHA + hash de scripts POSIX purs garantit les snapshots bootables dans GRUB dès M1. |
| 2026-11-28 | ZRAM : `systemd-zram-generator` (`1.2.1-2`, `trixie/main`, `zstd`, 50 % RAM) | Confirmé présent par `apt-cache policy` et plus propre que `zram-tools` sous systemd. |
| 2026-11-28 | Pinning anti-Akonadi/KMail retiré en fin d'installation Calamares | Empêche le gonflement de l'ISO pendant le build tout en laissant l'utilisateur 100 % libre d'installer n'importe quel paquet sur son système installé (Avenant 1). |
| 2026-11-28 | Plafonds ISO CI par jalon : CORE `2 600 000 000` o, SEED `3 000 000 000` o, SPROUT `3 400 000 000` o | Suit exactement les plafonds de l'Avenant 2 section 5 avec échec CI bloquant si dépassement. |

---

## 3. Journal des itérations CI

| Jalon | Itération | Run CI | Statut | Diagnostic & action |
| --- | --- | --- | --- | --- |
| M1 CORE | 1 | `46167751567` | Partiel (Build OK, Smoke skipped) | `if: ${{ inputs.run_smoke_test != false }}` évalué à faux sur événement `push` et `chroot dpkg-query` vide après build. Corrigé par `if: ${{ github.event_name == 'push' || inputs.run_smoke_test }}` et `dpkg-query --admindir=chroot/var/lib/dpkg`. |
| M1 CORE | 2 | `46169003320` | **VERT (3/3 jobs)** | ISO `1 694 498 816` o (≤ 2,6 Go), 0 fallback, El Torito BIOS+UEFI validé, QEMU BIOS+UEFI PASS, SHA256 vérifié localement, tag `v0.1.0-core`. |
| M2 SEED | 1 | `46174762874` | Échec `dpkg` (`mazz-desktop-config`) | Conflit conffile `/etc/nanorc` déjà possédé par `nano`. Déplacé dans `/etc/skel/.nanorc` (`mazz-artwork` 3D 72 frames = 0,64 MiB déjà vert). |
| M2 SEED | 2 | `46175363023` | VERT (pré-Avenant 4) | ISO `2 034 827 264` o ; inspection captures QEMU révèle 3 défauts (boîte noire GRUB, date EN SDDM, débordement pilule session). |
| M2 SEED | 3 | `46180917308` | Build/Smoke VERT, QA timeout | Refonte Avenant 4 (`DESIGN_SYSTEM.md`, `scan-branding.py` PASS, suppression `calamares-settings-debian`, Plasma SVG/Aurorae/Xcursors). QA timeout dû à autologin non déclenché. |
| M2 SEED | 4 | `46184479194` | Build/Smoke VERT, QA timeout | BIOS Isolinux + UEFI GRUB 1280×800 + SDDM FR (`MAZZ Desktop (X11)`) + 17/17 (100 %) icônes MAZZ validés ; cause QA identifiée via `overlayfs` + serial log : `user-setup` absent (`--apt-recommends false`). |
| M2 SEED | 5 | `46192123505` | Build/Smoke VERT, QA `PermissionError` | Ajout `user-setup` + `live-tools` : autologin bureau + menu 4 disciplines fonctionnels ! 2 corrections : `user-fullname=MAZZ` + avatar hexagonal, et `/tmp/mazz-qa-mnt` dans `qa-in-guest.py`. |
| M2 SEED | 6 | `46256075703` | Build/Smoke VERT, QA `BrokenPipeError` | Suite QA exécutée jusqu'à extinction propre (`433 s`), `MAZZ` + avatar hexagonal confirmés ; fermeture QMP gracieuse ajoutée dans `run-qa-suite.py`. |
| M2 SEED | 7 | `46258555809` | **LIVRÉ (`v0.1.0-seed`)** | ISO `2 007 367 680` o (≤ 3,0 Go), 0 fallback, `BRANDING_SCAN=PASS (17/17=100 %)`, RAM repos `1 034 Mo` (≤ 1 050 Mo), `0` failed, `0` erreur QML, `0` fuite OCR. Retouches Kvantum (cases/onglet) reportées honnêtement au 1er commit M3 SPROUT. |
| M3 SPROUT | 1 | `46261976656` | Build/Smoke VERT, Proof/QA à corriger | ISO `2 063 597 568` o (≤ 3,4 Go), `BRANDING_SCAN=PASS (19/19=100 %)`, `0` failed (`mazz-hw-adapt` OK). 3 correctifs identifiés : bootstrap `ca-certificates` avant HTTPS dans `sprout-tools-proof`, suppression `frame=true` + `[Checkbox]` Kvantum, verrouillage focus X11 `qt6_fr`. |
| M3 SPROUT | 2 | `46264611551` | Build/Smoke/**QA VERT**, 1 ligne test | `QA_REPORT.md` 100 % `PASS` (`1 004 Mo` RAM, `qt6_fr/en/pseudo` 3/3 PASS, 0 bleu Kvantum, cases/radios visibles), 18/18 méta-paquets PASS, 16/16 sondes `--version` PASS ; seul `import sys` manquait dans `test_mazz_cli.py` pour la preuve `bwrap` Linux. |
| M3 SPROUT | 3 | `46281482414` | **LIVRÉ — 5/5 JOBS VERTS (`v0.2.0-sprout`)** | ISO `2 063 597 568` o (≤ 3,4 Go), SHA256 `c9c61284...9d34ab` vérifié, 18/18 méta-paquets PASS, 3 packs installés + 16 `--version` PASS, Flathub & `i386` PASS, 10/10 tests (0 skip, preuve réelle `bwrap` sans réseau ni `$HOME`), BIOS+UEFI PASS, QA PASS (`1 040 Mo`, `0` failed, `0` erreur QML, `0` violation OCR). |
