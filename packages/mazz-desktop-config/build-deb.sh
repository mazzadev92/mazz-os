#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${1:-${ROOT_DIR}/build/debs}"
PKG_VER="${2:-0.1.0}"
STAGE="$(mktemp -d /tmp/mazz-desktop-deb.XXXXXX)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p "$OUT_DIR" "$STAGE/DEBIAN" "$STAGE/usr/share/mazz-os"
cp -a "${ROOT_DIR}/packages/mazz-desktop-config/root/." "$STAGE/"
chmod 755 "$STAGE/usr/local/bin/mazz-reduced-motion"

# Embarque la configuration de curation applicative & son script d'application
cp -f "${ROOT_DIR}/config/app-curation.yml" "$STAGE/usr/share/mazz-os/app-curation.yml"
cp -f "${ROOT_DIR}/scripts/apply-app-curation.py" "$STAGE/usr/share/mazz-os/apply-app-curation.py"
chmod 755 "$STAGE/usr/share/mazz-os/apply-app-curation.py"

# Applique le fond d'écran MAZZ Obsidian, le panneau sur mesure (40px), le sélecteur de 4 bureaux
# et le lanceur MAZZ (avec repli propre vers kickoff habillé si activé) à la 1re connexion Plasma
mkdir -p "$STAGE/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates"
cat > "$STAGE/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/99-mazz-obsidian-defaults.js" <<'JSEOF'
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/MazzObsidian/contents/images/1920x1200.png");
    d.writeConfig("FillMode", 2);
}

var allPanels = panels();
for (var p = 0; p < allPanels.length; p++) {
    var panel = allPanels[p];
    panel.height = 40;
    panel.floating = false;
    var widgets = panel.widgets();
    var hasPager = false;
    for (var w = 0; w < widgets.length; w++) {
        if (widgets[w].type === "org.kde.plasma.pager") {
            hasPager = true;
        }
        if (widgets[w].type === "org.kde.plasma.kickoff" || widgets[w].type === "org.mazz.launcher") {
            widgets[w].currentConfigGroup = ["General"];
            widgets[w].writeConfig("icon", "start-here");
            widgets[w].writeConfig("showActionButtonCaptions", true);
        }
        if (widgets[w].type === "org.kde.plasma.digitalclock") {
            widgets[w].currentConfigGroup = ["Appearance"];
            widgets[w].writeConfig("showDate", true);
            widgets[w].writeConfig("dateFormat", "shortDate");
            widgets[w].writeConfig("use24hFormat", 2);
        }
    }
    if (!hasPager) {
        panel.addWidget("org.kde.plasma.pager");
    }
}
JSEOF

# Active le profil VM léger automatiquement si exécuté en VM (sans 3D hôte)
mkdir -p "$STAGE/usr/local/sbin" "$STAGE/etc/xdg/autostart"
cat > "$STAGE/usr/local/sbin/mazz-session-profile" <<'SHEOF'
#!/usr/bin/env bash
set -euo pipefail
VIRT=$(systemd-detect-virt 2>/dev/null || echo "none")
if [[ "$VIRT" != "none" ]]; then
  kwriteconfig6 --file kdeglobals --group KDE --key AnimationDurationFactor "0.25" 2>/dev/null || true
  kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled "false" 2>/dev/null || true
  kwriteconfig6 --file kwinrc --group Plugins --key contrastEnabled "false" 2>/dev/null || true
fi
SHEOF
chmod 755 "$STAGE/usr/local/sbin/mazz-session-profile"

cat > "$STAGE/etc/xdg/autostart/mazz-session-profile.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=MAZZ Session Hardware Profile
Exec=/usr/local/sbin/mazz-session-profile
OnlyShowIn=KDE;
NoDisplay=true
X-KDE-autostart-phase=1
EOF

cat > "$STAGE/DEBIAN/control" <<EOF
Package: mazz-desktop-config
Version: ${PKG_VER}
Section: misc
Priority: optional
Architecture: all
Maintainer: MAZZ AENGENIUM <dev@aengenium.local>
Depends: mazz-artwork, qt-style-kvantum, breeze-gtk-theme, kde-config-gtk-style, python3-yaml
Recommends: zsh, starship, fastfetch, btop, bat, eza
Description: MAZZ OS unified Plasma 6, Kvantum, GTK3/4, Flatpak, Firefox and shell theme
 Applies the official MAZZ AENGENIUM Obsidian/Champagne/Sage/Copper palette,
 bespoke Aurorae/Plasma/Kvantum/GTK3-4 6-state styles, curated application menu,
 4 named virtual desktops (OBSERVER/MODELISER/PROTOTYPER/EPROUVER),
 VM-safe animation profile, reduced-motion toggle, legal page and terminal stack.
EOF

dpkg-deb --root-owner-group --build "$STAGE" "${OUT_DIR}/mazz-desktop-config_${PKG_VER}_all.deb"
echo "Built: ${OUT_DIR}/mazz-desktop-config_${PKG_VER}_all.deb"
