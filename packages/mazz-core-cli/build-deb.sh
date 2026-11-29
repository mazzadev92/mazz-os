#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="${1:-build/debs}"
VERSION="${2:-0.2.0}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

mkdir -p "${OUT_DIR}"
STAGE="$(mktemp -d)"
trap 'rm -rf "${STAGE}"' EXIT

mkdir -p "${STAGE}/DEBIAN" "${STAGE}/usr/share/mazz-os/labs"
cp -a "${SCRIPT_DIR}/root/." "${STAGE}/"
cp -a "${REPO_ROOT}/labs/." "${STAGE}/usr/share/mazz-os/labs/"

chmod 755 "${STAGE}/usr/local/bin/mazz" "${STAGE}/usr/local/sbin/mazz-hw-adapt"
chmod 644 "${STAGE}/etc/systemd/system/mazz-hw-adapt.service"

# Enable mazz-hw-adapt.service cleanly in systemd wants (works both live & chroot)
mkdir -p "${STAGE}/etc/systemd/system/multi-user.target.wants"
ln -sf /etc/systemd/system/mazz-hw-adapt.service \
  "${STAGE}/etc/systemd/system/multi-user.target.wants/mazz-hw-adapt.service"

cat > "${STAGE}/DEBIAN/control" <<EOF
Package: mazz-core-cli
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: all
Maintainer: MAZZ AENGENIUM <dev@aengenium.local>
Depends: python3, python3-yaml, bubblewrap
Recommends: podman, distrobox, snapper
Description: MAZZ OS minimal CLI, hardware adaptation service and Lab manifests
 Provides the native mazz CLI (doctor, list, install, remove, lab, snapshot,
 sandbox, profile), the mazz-hw-adapt.service hardware profiler and the
 official rootless Distrobox/Podman Lab manifests.
EOF

cat > "${STAGE}/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if [ -d /run/systemd/system ] && command -v systemctl >/dev/null 2>&1; then
  systemctl daemon-reload >/dev/null 2>&1 || true
fi
exit 0
EOF
chmod 755 "${STAGE}/DEBIAN/postinst"

DEB_PATH="${OUT_DIR}/mazz-core-cli_${VERSION}_all.deb"
dpkg-deb --root-owner-group --build "${STAGE}" "${DEB_PATH}" >/dev/null
echo "OK — construit : ${DEB_PATH}"
