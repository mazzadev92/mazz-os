# Rapport de Fin de Phase — PHASE 1 : Jalon M1 CORE (`v0.1.0-core`)

- **Projet :** MAZZ OS (MAZZ ÆNGENIUM)
- **Branche Git :** `phase-1-iso-core` → fusionnée dans `main`, tag `v0.1.0-core`
- **Run CI vert :** https://github.com/mazzadev92/mazz-os/actions/runs/46169003320
- **ISO locale :** `D:\MAZZ OS\releases\mazz-os-v0.1.0-core-amd64.iso`
- **SHA256 vérifié :** `47224909bb4e9f70eabe0cf9e503f4e392eb3af8208a0518ae665945b1f05eb3`
- **Taille exacte :** `1 694 498 816` octets (`1 694,50 Mo` / `1 616,00 MiB`) — plafond verrouillé : `2 600 000 000` octets (**marge : 905,5 Mo**)
- **Replis utilisés :** `NONE` *(VBox Guest Additions 7.2.8 Option A et `grub-btrfs v4.14` Option A tous deux réussis sans repli)*

---

## 1. Fait

- **Audit réel `debian:trixie`** consigné dans `docs/PACKAGE_DECISIONS.md` : confirmation de `systemd-zram-generator` (`1.2.1-2`), détection de l'absence de `virtualbox-guest-*` et `grub-btrfs`, scission des firmwares Intel (`firmware-intel-graphics` + `firmware-intel-sound`), dépendance dure de `dolphin` sur `baloo6`.
- **Configuration `live-build` hybride UEFI + BIOS (`iso-config/`) :**
  - `iso-config/auto/config` : `debian` `trixie`, `amd64`, `main contrib non-free non-free-firmware`, `--bootloaders "syslinux,grub-efi"`, compression squashfs `xz`, locale `fr_FR.UTF-8`, clavier `fr`, fuseau `Europe/Paris`, hostname `mazz`.
  - `iso-config/config/package-lists/mazz-core.list.chroot` : noyau `6.12.118-1`, KDE Plasma `6.3.6` minimal (sans `kde-full`, sans Akonadi/KMail, sans thème MAZZ), PipeWire, NetworkManager, firmware Intel/Realtek/Wi-Fi, `systemd-zram-generator`, `earlyoom`, `ufw`, `btrfs-progs`, `snapper`, `podman`, `distrobox`, `calamares`, `calamares-settings-debian`.
  - **Pool APT hors-ligne GRUB EFI + BIOS + LUKS2 (`0200-mazz-offline-apt-pool.hook.chroot`) :** 129 `.deb` (51 Mo) dans `/var/cache/mazz-local-repo` pour permettre une installation Calamares 100 % hors-ligne en EFI **et** en BIOS.
  - **`grub-btrfs v4.14` (Option A)** : commit `2fcfbe967637166b88dadd49c834807243a941bf`, tarball vérifié SHA256 `903d56425762daae598acb132d4f0f23ded87ab024da9e09cef9bbe305993f5b`.
  - **VirtualBox Guest Additions 7.2.8 (Option A)** : `VBoxGuestAdditions_7.2.8.iso` vérifié SHA256 `169acb9361ade42d32500f51b48ad366fdfdb094b5e3fb422d640c1416a6b216`, extraction user-space uniquement (`VBoxClient`, `VBoxControl`, `VBoxService`) sur modules noyau mainline Linux 6.12, zéro `gcc`/en-têtes dans l'ISO.
  - **Calamares Btrfs + EFI + BIOS + APT sans restriction :** sous-volumes `@`, `@home`, `@log`, `@cache` (`compress=zstd:1,space_cache=v2`), LUKS2 optionnel, post-install Snapper + snapshot `baseline-install` + `grub-btrfsd.service` + `update-grub` + retrait du pin temporaire anti-Akonadi + écriture des sources deb822 (`trixie`, `trixie-updates`, `trixie-security`, `trixie-backports` à priorité 100, `main contrib non-free non-free-firmware`) + multiarch `i386`.
- **CI GitHub Actions (`.github/workflows/build-iso.yml`) :** 3 jobs (`lint` → `build-iso` → `boot-smoke-test` QEMU BIOS & UEFI avec captures QMP `screendump`), publication artefacts ISO + `SHA256SUMS` + logs + captures.
- **Script VirtualBox (`scripts/vm-test.ps1`) :** support `-Firmware efi|bios`.

---

## 2. Testé automatiquement (avec preuves réelles)

### 2.1 Job `lint` (Run `46169003320`, 9 s)
- `make lint` vert avec `python3-yaml` : structure, fins de ligne LF, anti-secrets/anti-chemins Windows/anti-MAC, syntaxe `.py`, `.sh`, `.hook.chroot`, `auto/config` et tous les fichiers YAML Calamares + workflow.

### 2.2 Job `build-iso` (Run `46169003320`, 14 m 10 s)
```text
ISO_FILE=mazz-os-v0.1.0-core-amd64.iso
ISO_BYTES=1694498816
ISO_MB=1694.50
ISO_MIB=1616.00
ISO_MAX_BYTES=2600000000

=== FALLBACKS ===
NONE

=== EL TORITO (BIOS + UEFI) ===
El Torito boot img :   1  BIOS  y   none  0x0000  0x00      4        1799  (/isolinux/isolinux.bin)
El Torito boot img :   2  UEFI  y   none  0x0000  0x00   6656         135  (/boot/grub/efi.img)
```
Hooks vérifiés dans `build.log` :
- `Session SDDM Live détectée : plasmax11`
- `Pool hors-ligne généré : 129 paquets .deb (51 Mo)`
- `grub-btrfs v4.14 (2fcfbe967637166b88dadd49c834807243a941bf) installé avec succès.`
- `VirtualBox Guest Additions 7.2.8 user-space installés (3 binaires, zéro gcc/headers).`

### 2.3 Job `boot-smoke-test` QEMU BIOS + UEFI (Run `46169003320`, 9 m 33 s)
```json
{
  "bios": { "passed": true, "reason": "OK (1280x800, luma=104.59, diff_boot=100.0%)" },
  "uefi": { "passed": true, "reason": "OK (1280x800, luma=104.57, diff_boot=100.0%)" }
}
```
Inspection visuelle des captures `build/m1-core-smoke/{bios,uefi}/03-final.png` : écran graphique Plasma 6.3 en français (`samedi 28 novembre 2026`, heure `Europe/Paris`) atteint dans les deux modes BIOS et UEFI. *(Note : l'écran capturé est l'écran verrouillé / SDDM Breeze ; en M2 SEED nous désactiverons le verrouillage d'inactivité en session Live pour capturer aussi le bureau ouvert avec panneau et menu.)*

### 2.4 Intégrité du téléchargement local
```text
EXPECTED=47224909bb4e9f70eabe0cf9e503f4e392eb3af8208a0518ae665945b1f05eb3
ACTUAL  =47224909bb4e9f70eabe0cf9e503f4e392eb3af8208a0518ae665945b1f05eb3
SHA256_MATCH=OK
```

---

## 3. Non testé (à valider par l'utilisateur dans VirtualBox 7.2)

- Installation Calamares complète sur disque vierge 30 Go Btrfs en **EFI** et en **BIOS**, puis reboot sur le disque installé.
- Mesures en VM VirtualBox 7.2 sur système installé : `systemctl --failed`, `free -m` (≤ 850 Mo), `systemd-analyze` (≤ 25 s), `btrfs subvolume list /` (`@`, `@home`, `@log`, `@cache`, `compress=zstd:1`), `swapon --show` (`zram0`), `ufw status`, entrée snapshot `grub-btrfs` dans GRUB, redimensionnement `1920×1200` et presse-papiers partagé `VBoxClient`.
- Détection dual-boot Windows réelle par `os-prober`.

---

## 4. Supposé

- Les binaires user-space `VBoxClient` 7.2.8 s'interfacent sans régression avec le pilote noyau mainline `vboxguest` de Linux 6.12.118 sous VirtualBox 7.2.8 (à confirmer visuellement dans ta VM).
- Le premier démarrage de `snapper --no-dbus -c root create-config /` dans le chroot Calamares se déroule sans conflit avec les sous-volumes créés par Calamares (à vérifier sur disque vierge).

---

## 5. Risques & points d'attention notés pour M2 SEED

- Le top 50 `size-report.txt` montre que `firmware-netronome` (144 Mo), `firmware-atheros` (97 Mo), `firmware-marvell-prestera` (60 Mo) et `libqt6webenginecore6` (186 Mo) sont les plus gros blocs décompressés ; pour M2 SEED (plafond 3,0 Go) et M3 SPROUT (3,4 Go), la marge reste confortable (~905 Mo libres sur M1).
- Sur la session Live, KScreenLocker verrouille l'écran après inactivité : à désactiver en session Live en M2 pour que les captures QEMU montrent le bureau complet avec panneau et menu ouvert.

---

## 6. Commandes de test utilisateur (VirtualBox 7.2)

```powershell
# VM EFI
.\scripts\vm-test.ps1 -Firmware efi -IsoPath ".\releases\mazz-os-v0.1.0-core-amd64.iso" -Create
# VM BIOS
.\scripts\vm-test.ps1 -Firmware bios -IsoPath ".\releases\mazz-os-v0.1.0-core-amd64.iso" -Create
```
Puis suivre `docs/VIRTUALBOX_CHECKLIST.md`.

---

## 7. Prochaine étape

Fusion dans `main`, tag `v0.1.0-core`, création de la branche `phase-2-identity` pour le jalon **M2 SEED** (bureau complet Avenant 2 + identité visuelle complète MAZZ ÆNGENIUM Avenant 3).
