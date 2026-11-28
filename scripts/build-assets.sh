#!/usr/bin/env bash
set -euo pipefail

echo "=== MAZZ OS — Pipeline d'assets (M2 SEED) ==="
python3 assets-pipeline/generate_artwork.py --out build/assets-preview
echo "Assets generes dans build/assets-preview/"
