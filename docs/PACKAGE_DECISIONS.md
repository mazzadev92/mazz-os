# MAZZ OS — Registre des Décisions Paquets (`debian:trixie`)

> **Règle non négociable n°1 (`AGENTS.md`) :** aucun nom de paquet APT n'est jamais inventé ni supposé. Chaque paquet inscrit dans `iso-config/` ou `packages/meta/` doit être vérifié par `apt-cache policy <pkg>` dans un environnement `debian:trixie` (`main contrib non-free-firmware`) et consigné ici.

---

## 1. Légende des statuts

- `EN_ATTENTE_VERIF` : prévu par le cahier des charges, vérification `apt-cache policy` planifiée dans la phase correspondante.
- `VERIFIE_APT` : nom exact et version candidat confirmés dans `debian:trixie`.
- `REMPLACE_FLATPAK` : absent ou trop ancien dans `trixie`, fourni via Flatpak.
- `REMPLACE_LAB` : isolé volontairement dans un Lab Distrobox/Podman ou `uv`/`pixi` (conflits ABI/dépendances).
- `BUILD_SOURCE` : compilé / empaqueté depuis les sources dans notre dépôt APT `mazz-*`.

---

## 2. Décisions préliminaires verrouillées (Phase 0)

| Besoin | Décision / Candidat | Couche | Statut | Justification & preuve |
| --- | --- | --- | --- | --- |
| Compression RAM (ZRAM) | `systemd-zram-generator` (au lieu de `zram-tools`) | APT (Phase 1) | `EN_ATTENTE_VERIF` | Intégration systemd native + `zstd`. À confirmer par `apt-cache policy` en Phase 1. |
| ROS 2 + Gazebo + MoveIt2 | Lab Ubuntu 24.04 + ROS 2 Jazzy (`mazz-lab-robotics`) | `REMPLACE_LAB` | `VERROUILLE` | ROS 2 cible officiellement Ubuntu LTS, pas Debian Trixie ; évite toute casse glibc/Boost/Python. |
| OpenFOAM + Geant4 | Lab dédié (`mazz-lab-physics`) | `REMPLACE_LAB` | `VERROUILLE` | Chaînes de compilation C++/CMake/MPI isolées de la base Debian. |
| RDKit + stack Bio/Chimie Python | Environnement `uv` / `pixi` (`mazz-lab-bio-chem`) | `REMPLACE_LAB` | `VERROUILLE` | Évite les conflits NumPy/Python avec les outils système. |
| Sandbox analyse binaire | Conteneur réseau coupé + Bubblewrap/Firejail (`mazz-lab-cyber`) | `REMPLACE_LAB` | `VERROUILLE` | Isolation stricte du `$HOME` et du réseau pour tout binaire inconnu. |
| MAZZ Code & MazzRE | Paquets `.deb` propres (`packages/`) | `BUILD_SOURCE` | `VERROUILLE` | Logiciels natifs MAZZ ÆNGENIUM construits et signés dans le dépôt MAZZ. |

---

## 3. Journal de vérification `apt-cache policy` (à remplir à partir de la Phase 1)

| Phase | Paquet demandé | Nom vérifié `debian:trixie` | Version candidat | Composant (`main`/`contrib`/`non-free-firmware`) | Décision | Date |
| --- | --- | --- | --- | --- | --- | --- |
| Phase 1 | *(sera rempli dès l'audit `debian:trixie` de la Phase 1)* | — | — | — | `EN_ATTENTE_VERIF` | — |
