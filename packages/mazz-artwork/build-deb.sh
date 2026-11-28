#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${1:-${ROOT_DIR}/build/debs}"
PKG_VER="${2:-0.1.0}"
STAGE="$(mktemp -d /tmp/mazz-artwork-deb.XXXXXX)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p "$OUT_DIR" "$STAGE/DEBIAN"

python3 "${ROOT_DIR}/assets-pipeline/generate_artwork.py" \
  --out "$STAGE" \
  --bootloaders-out "${ROOT_DIR}/iso-config/config/bootloaders"

python3 "${ROOT_DIR}/assets-pipeline/generate_plasma_and_cursors.py" \
  --out "$STAGE"

cat > "$STAGE/DEBIAN/control" <<EOF
Package: mazz-artwork
Version: ${PKG_VER}
Section: misc
Priority: optional
Architecture: all
Maintainer: MAZZ AENGENIUM <dev@aengenium.local>
Depends: plymouth, plymouth-themes, fonts-jetbrains-mono
Recommends: papirus-icon-theme
Description: MAZZ OS bespoke visual & audio identity (Living Engineering)
 Contains GRUB2 theme, 72-frame 3D Bioforge Leaf Plymouth theme (boot & shutdown),
 SDDM Qt6 theme, unified org.mazz.os.desktop Look-and-Feel (KSplash, LockScreen,
 Logout, OSD), MazzObsidian Plasma SVG theme, Aurorae window decoration,
 bespoke icon & Xcursor themes, MAZZ Launcher plasmoid, Calamares branding,
 OFL-1.1 fonts, and procedural Freedesktop .ogg sound theme.
EOF

cat > "$STAGE/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if command -v fc-cache >/dev/null 2>&1; then
  fc-cache -f /usr/share/fonts/mazz 2>/dev/null || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f -t /usr/share/icons/mazz-obsidian 2>/dev/null || true
fi
if command -v plymouth-set-default-theme >/dev/null 2>&1 && [ -d /usr/share/plymouth/themes/mazz-germination ]; then
  plymouth-set-default-theme mazz-germination || true
fi
exit 0
EOF
chmod 755 "$STAGE/DEBIAN/postinst"

# Generate GRUB .pf2 font if grub-mkfont and JetBrains Mono exist (installed + live bootloader)
if command -v grub-mkfont >/dev/null 2>&1; then
  JBM=$(find /usr/share/fonts -name 'JetBrainsMono-Regular.ttf' 2>/dev/null | head -n 1 || true)
  if [ -n "$JBM" ]; then
    grub-mkfont -s 16 -o "$STAGE/boot/grub/themes/mazz/jetbrains-mono-16.pf2" "$JBM" || true
    mkdir -p "${ROOT_DIR}/iso-config/config/bootloaders/grub-pc/live-theme"
    cp -f "$STAGE/boot/grub/themes/mazz/jetbrains-mono-16.pf2" \
      "${ROOT_DIR}/iso-config/config/bootloaders/grub-pc/live-theme/jetbrains-mono-16.pf2" || true
  fi
fi

dpkg-deb --root-owner-group --build "$STAGE" "${OUT_DIR}/mazz-artwork_${PKG_VER}_all.deb"
echo "Built: ${OUT_DIR}/mazz-artwork_${PKG_VER}_all.deb"
