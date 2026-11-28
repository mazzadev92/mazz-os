#!/usr/bin/env bash
set -euo pipefail

ISO_FILE=$(find releases -maxdepth 1 -type f -name '*.iso' 2>/dev/null | sort | tail -n 1 || true)

if [[ -z "${ISO_FILE}" ]]; then
  cat <<'EOF'
=== MAZZ OS — Test VirtualBox 7.2 ===
Aucune ISO trouvee dans releases/.

Etapes attendues a partir de la Phase 1 :
  1. Telecharger l'artefact ISO genere par GitHub Actions dans D:\MAZZ OS\releases\
  2. Depuis PowerShell Windows, lancer :
       .\scripts\vm-test.ps1 -IsoPath ".\releases\mazz-os-v0.1-amd64.iso" -Create
  3. Derouler integralement la checklist : docs/VIRTUALBOX_CHECKLIST.md
EOF
  exit 0
fi

echo "ISO detectee : ${ISO_FILE}"
echo "Depuis PowerShell Windows, lance :"
echo "  .\\scripts\\vm-test.ps1 -IsoPath \"${ISO_FILE}\" -Create"
