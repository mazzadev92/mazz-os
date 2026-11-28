#!/usr/bin/env bash
set -euo pipefail

MIN_FREE_GB=35

if [[ "${ALLOW_LOCAL_ISO:-0}" != "1" ]]; then
  cat <<'EOF'
[BLOQUE] make iso-local est desactivee par defaut (securite espace disque).

Raison :
  Un build live-build Debian complet consomme 15 a 35 Go temporaires.
  L'audit machine releve ~14 Go libres sur C: (ou reside WSL2) et ~25 Go sur D:.

Voie officielle recommandee :
  Utiliser le workflow GitHub Actions (.github/workflows/build-iso.yml, Phase 1)
  puis telecharger uniquement l'ISO finale (~2,2 Go) dans releases/.

Pour forcer malgre tout un build local (ex. disque externe ou >= 35 Go liberes) :
  ALLOW_LOCAL_ISO=1 make iso-local
EOF
  exit 1
fi

avail_gb=$(df -BG --output=avail . | tail -n 1 | tr -dc '0-9')
if [[ -z "${avail_gb}" || "${avail_gb}" -lt "${MIN_FREE_GB}" ]]; then
  echo "[ERREUR] Espace libre insuffisant : ${avail_gb:-0} Go disponibles (minimum requis : ${MIN_FREE_GB} Go)." >&2
  exit 1
fi

if [[ ! -x "iso-config/auto/config" ]]; then
  echo "[INFO] Aucune configuration live-build prete (iso-config/auto/config sera cree en Phase 1)." >&2
  exit 1
fi

echo "[INFO] Demarrage du build local autorise (${avail_gb} Go disponibles)..."
cd iso-config
sudo lb clean
sudo lb config
sudo lb build
