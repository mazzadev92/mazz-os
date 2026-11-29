# MAZZ Lab — Robotique & ROS 2 Jazzy

## Pourquoi un Lab isolé ?

ROS 2 (Jazzy Jalisco) cible officiellement **Ubuntu 24.04 LTS (Noble)** et n'est pas empaqueté nativement pour Debian 13 Trixie. Conformément à l'architecture 3 couches de MAZZ OS, cet environnement tourne dans un conteneur **Distrobox / Podman rootless** isolé, sans jamais polluer le système hôte.

Aucune image conteneur n'est embarquée dans l'ISO : l'image `ubuntu:24.04` est téléchargée à la première création.

## Utilisation

```bash
# 1. Créer le lab (télécharge Ubuntu 24.04 et installe ros-jazzy-ros-base + colcon)
mazz lab create robotics

# 2. Entrer dans le lab
mazz lab enter robotics

# 3. (Optionnel, dans le lab) Installer les outils graphiques complets + Gazebo + MoveIt 2
sudo apt update && sudo apt install -y ros-jazzy-desktop ros-jazzy-moveit ros-jazzy-ros-gz

# 4. Exporter RViz2 dans le menu MAZZ OS si souhaité
distrobox-export --app rviz2

# 5. Réinitialiser complètement le lab
mazz lab reset robotics
```

## Outils côté hôte (optionnel)

Pour piloter un bus CAN matériel depuis l'hôte, installez le méta-paquet `mazz-robotics` (`mazz install mazz-robotics`), qui fournit `can-utils`, `podman`, `distrobox` et les bibliothèques NumPy/SciPy.
