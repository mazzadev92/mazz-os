# MAZZ Lab — Analyse Défensive, Forensics & Rétro-ingénierie Clean-Room

## Cadre d'usage

Ce lab est conçu **exclusivement pour un usage défensif, d'audit et pédagogique** : analyse de firmwares, inspection statique de binaires appartenant à l'utilisateur, forensics mémoire et capture réseau d'étude. **Aucun outil offensif ni payload préconfiguré n'est inclus.**

## Deux niveaux d'isolation

1. **Lab Distrobox rootless (`mazz lab create cyber`)** : environnement d'analyse isolé du système hôte avec `binwalk`, `yara`, `gdb`, `lldb`, `strace`, `ltrace`, `binutils`, `tshark`.
2. **Sandbox éphémère sans réseau ni `$HOME` (`mazz sandbox run`)** : exécute un binaire ou outil d'inspection via **Bubblewrap** avec `--unshare-net` (aucun accès réseau) et un répertoire `$HOME` jetable vide (aucun accès aux fichiers personnels de l'utilisateur) :

```bash
# Inspecter un échantillon en lecture seule, sans réseau ni accès à $HOME
mazz sandbox run --ro ./echantillon.bin -- file /work/echantillon.bin
```

## Outils complémentaires (absents de Debian Trixie)

- **Ghidra** : archive officielle GitHub (`NationalSecurityAgency/ghidra`) + `default-jre` dans ce lab.
- **Rizin / Cutter** : AppImage officielle depuis `https://cutter.re/` ou compilation dans ce lab.
- **Volatility 3** : dans un environnement virtuel Python (`python3 -m venv ~/vol3 && ~/vol3/bin/pip install volatility3`).
