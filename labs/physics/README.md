# MAZZ Lab — Physique, CFD & Éléments Finis

## Objectif

Fournir un bac de calcul scientifique reproductible et isolé (Debian 13 Trixie rootless) pour les solveurs lourds (OpenFOAM, FEniCSx, Gmsh, ParaView, Octave) ainsi que la compilation depuis les sources de solveurs absents des dépôts Debian (Geant4, ElmerFEM, CalculiX).

## Utilisation

```bash
# Créer le lab
mazz lab create physics

# Entrer dans le lab
mazz lab enter physics

# Réinitialiser
mazz lab reset physics
```

## Solveurs complémentaires (absents de Debian Trixie)

- **ElmerFEM** : compilation CMake depuis `https://github.com/ElmerCSC/elmerfem` (toutes les dépendances `gfortran`, `cmake`, `openmpi` sont présentes dans ce lab).
- **Geant4** : compilation CMake depuis `https://geant4.web.cern.ch/` dans `~/labs-build/geant4`.
- **CalculiX (`ccx`)** : compilation depuis les sources officielles ou via `conda`/`pixi` dans ce lab.
