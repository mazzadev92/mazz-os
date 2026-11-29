# MAZZ Lab — Bio-informatique & Cheminformatique

## Objectif

Fournir un environnement isolé **Distrobox / Podman rootless** dédié à la modélisation moléculaire, la cheminformatique et la bio-informatique (`RDKit`, `Biopython`, `OpenBabel`, `PyMOL`, `Avogadro 2`, `GROMACS`), compatible avec des environnements Python `uv` / `pixi` par projet.

## Utilisation

```bash
# Créer le lab
mazz lab create bio-chem

# Entrer dans le lab
mazz lab enter bio-chem

# Exemple avec uv pour un projet isole
python3 -m venv ~/bio-venv && source ~/bio-venv/bin/activate

# Réinitialiser
mazz lab reset bio-chem
```
