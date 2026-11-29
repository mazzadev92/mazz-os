# MAZZ OS M3 SPROUT — Rapport de Résolution & Preuve d'Installation des Outils

- **Date (UTC) :** `2026-11-29 16:01:04 UTC`
- **Environnement :** Conteneur `debian:trixie` vierge configuré à l'identique du système installé (`main contrib non-free non-free-firmware`, `trixie-backports` priorité `100`, multiarch `i386`, dépôt local `/var/cache/mazz-meta-repo`).

---

## 1. Contrôles transverses (Multiarch `i386`, Flathub, `mazz-core-cli`)

- **Multiarch `i386` :** `PASS` (`dpkg --print-foreign-architectures` -> `i386`)
- **Flathub (`flatpak remote-ls flathub`) :** `PASS` (10 entrées d'échantillon vérifiées)

### Échantillon `flatpak remote-ls flathub` (10 premières lignes)
```text
ai.jan.Jan	Jan
ai.lmstudio.lm-studio	lm-studio
ai.loomfy.Loomfy	Loomfy
ai.opencode.opencode	opencode
app.authpass.AuthPass	AuthPass
app.bluebubbles.BlueBubbles	BlueBubbles
app.cantara.Cantara	Cantara
app.chunker.chunker	chunker
app.comaps.comaps	comaps
app.crankboy.crankboy-manager	crankboy-manager
```

---

## 2. Résolution APT de TOUS les 18 méta-paquets (`apt-get install --simulate`)

| Méta-paquet | Statut | Nouveaux paquets | Résumé APT |
| --- | --- | ---: | --- |
| `mazz-core` | **PASS** | `47` | `2 upgraded, 47 newly installed, 0 to remove and 1 not upgraded.` |
| `mazz-dev` | **PASS** | `490` | `0 upgraded, 490 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-cad-mech` | **PASS** | `535` | `0 upgraded, 535 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-elec-embedded` | **PASS** | `266` | `0 upgraded, 266 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-robotics` | **PASS** | `37` | `2 upgraded, 37 newly installed, 0 to remove and 1 not upgraded.` |
| `mazz-physics-sim` | **PASS** | `656` | `1 upgraded, 656 newly installed, 0 to remove and 2 not upgraded.` |
| `mazz-math-data` | **PASS** | `949` | `0 upgraded, 949 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-bio-chem` | **PASS** | `201` | `0 upgraded, 201 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-auto-aero` | **PASS** | `544` | `0 upgraded, 544 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-cyber-re` | **PASS** | `244` | `0 upgraded, 244 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-research-docs` | **PASS** | `461` | `0 upgraded, 461 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-apps-office` | **PASS** | `586` | `0 upgraded, 586 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-apps-media` | **PASS** | `800` | `0 upgraded, 800 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-apps-gaming` | **PASS** | `422` | `1 upgraded, 422 newly installed, 0 to remove and 2 not upgraded.` |
| `mazz-apps-internet` | **PASS** | `188` | `0 upgraded, 188 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-apps-virtualization` | **PASS** | `233` | `2 upgraded, 233 newly installed, 0 to remove and 1 not upgraded.` |
| `mazz-apps-system` | **PASS** | `194` | `0 upgraded, 194 newly installed, 0 to remove and 3 not upgraded.` |
| `mazz-gpu-nvidia` | **PASS** | `6` | `0 upgraded, 6 newly installed, 0 to remove and 3 not upgraded.` |

---

## 3. Installation RÉELLE dans le conteneur (`mazz-dev`, `mazz-math-data`, `mazz-research-docs`)

| Binaire | Commande | Version réelle mesurée |
| --- | --- | --- |
| `gcc` | `gcc --version` | `gcc (Debian 14.2.0-19) 14.2.0` |
| `g++` | `g++ --version` | `g++ (Debian 14.2.0-19) 14.2.0` |
| `clang` | `clang --version` | `Debian clang version 19.1.7 (3+b1)` |
| `rustc` | `rustc --version` | `rustc 1.85.1 (4eb161250 2025-03-15) (built from a source tarball)` |
| `cargo` | `cargo --version` | `cargo 1.85.1 (d73d2caf9 2024-12-31)` |
| `go` | `go version` | `go version go1.24.4 linux/amd64` |
| `node` | `node --version` | `v20.19.2` |
| `python3` | `python3 --version` | `Python 3.13.5` |
| `cmake` | `cmake --version` | `cmake version 3.31.6` |
| `ninja` | `ninja --version` | `1.12.1` |
| `gdb` | `gdb --version` | `GNU gdb (Debian 16.3-1) 16.3` |
| `maxima` | `maxima --version` | `Maxima 5.47.0` |
| `R` | `R --version` | `R version 4.5.0 (2025-04-11) -- "How About a Twenty-Six"` |
| `gnuplot` | `gnuplot --version` | `gnuplot 6.0 patchlevel 2` |
| `pandoc` | `pandoc --version` | `pandoc 3.1.11.1` |
| `pdflatex` | `pdflatex --version` | `pdfTeX 3.141592653-2.6-1.40.26 (TeX Live 2025/dev/Debian)` |

---

## 4. Tests unitaires `mazz` CLI, `mazz-hw-adapt`, 4 Labs & Preuve réelle `mazz sandbox run`

**Statut :** `PASS` (tous les tests exécutés sans aucun `skip`, y compris la preuve réelle `bwrap` : réseau bloqué + `$HOME` invisible + montage `--ro` non inscriptible).

```text
test_nvidia_detected_recommends_optional_pack (work.packages.mazz-core-cli.tests.test_mazz_cli.TestHardwareAdaptation.test_nvidia_detected_recommends_optional_pack) ... ok
test_vm_profile_virtualbox_4gb (work.packages.mazz-core-cli.tests.test_mazz_cli.TestHardwareAdaptation.test_vm_profile_virtualbox_4gb) ... ok
test_workstation_intel_16gb_ssd (work.packages.mazz-core-cli.tests.test_mazz_cli.TestHardwareAdaptation.test_workstation_intel_16gb_ssd) ... ok
test_all_four_labs_present_and_valid (work.packages.mazz-core-cli.tests.test_mazz_cli.TestLabManifests.test_all_four_labs_present_and_valid) ... ok
test_robotics_uses_ubuntu_2404_and_cyber_is_isolated (work.packages.mazz-core-cli.tests.test_mazz_cli.TestLabManifests.test_robotics_uses_ubuntu_2404_and_cyber_is_isolated) ... ok
test_catalog_has_18_meta_packages (work.packages.mazz-core-cli.tests.test_mazz_cli.TestMazzCli.test_catalog_has_18_meta_packages) ... ok
test_install_rejects_unknown_and_accepts_known (work.packages.mazz-core-cli.tests.test_mazz_cli.TestMazzCli.test_install_rejects_unknown_and_accepts_known) ... Erreur : méta-paquet(s) MAZZ inconnu(s) : nonexistent-pack
Astuce : lancez `mazz list` pour voir les 18 méta-paquets officiels.
ok
test_list_and_lab_commands (work.packages.mazz-core-cli.tests.test_mazz_cli.TestMazzCli.test_list_and_lab_commands) ... ok
test_real_bwrap_sandbox_blocks_network_and_real_home (work.packages.mazz-core-cli.tests.test_mazz_cli.TestMazzCli.test_real_bwrap_sandbox_blocks_network_and_real_home)
Real execution proof: inside `mazz sandbox run`, real $HOME is invisible and network is down. ... ok
test_sandbox_argv_defaults_no_net_and_isolated_home (work.packages.mazz-core-cli.tests.test_mazz_cli.TestMazzCli.test_sandbox_argv_defaults_no_net_and_isolated_home) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.080s

OK
```

