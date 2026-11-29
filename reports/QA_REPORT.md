# MAZZ OS — Rapport QA Automatisée (Avenant 4, Section 6)

**Statut global :** FAIL (1 blocage(s))

## 1. Métriques système mesurées (VM QEMU 4 Go RAM)

- **RAM utilisée au repos :** `1034 Mo` (budget Avenant 2 : ≤ 1050 Mo bureau complet / ≤ 850 Mo minimal)
- **Temps de démarrage (`systemd-analyze`) :** `Startup finished in 11.500s (kernel) + 42.955s (userspace) = 54.456s 
graphical.target reached after 42.949s in userspace.`
- **`systemctl --failed` :** `0 unité(s)`
- **Processus bureau > 150 Mo RSS :** `[{'comm': 'plasmashell', 'rss_mb': 344.8}, {'comm': 'kwin_x11', 'rss_mb': 238.2}, {'comm': 'kded6', 'rss_mb': 170.2}]`

## 2. Captures de surfaces & transitions

| Surface / Transition | Statut |
|---|---|
| Transition `uefi_grub` | 1280x800, luma=16.68, non_black=100.0% |
| Transition `plymouth` | 1280x800, luma=0.0, non_black=0.0% |
| Transition `prelogin_or_desktop` | 1280x800, luma=19.52, non_black=100.0% |
| Capture `01_desktop_idle` | CAPTURED |
| Capture `00_sddm_fr` | CAPTURED |
| Capture `00_sddm_en` | CAPTURED |
| Capture `02_launcher_open` | CAPTURED |
| Capture `03_notification` | CAPTURED |
| Capture `04_dolphin` | CAPTURED |
| Capture `05_konsole` | CAPTURED |
| Capture `06_kate` | CAPTURED |
| Capture `07_systemsettings` | CAPTURED |
| Capture `08_discover` | CAPTURED |
| Capture `09_firefox_welcome` | CAPTURED |
| Capture `10_calamares` | CAPTURED |
| Capture `13_gtk3_factory` | CAPTURED |
| Capture `14_gtk4_factory` | CAPTURED |
| Capture `16_lockscreen` | CAPTURED |

## 3. Matrice multi-résolutions, échelles, langues & pseudo-l10n

| Test | Résultat |
|---|---|
| `qt6_fr` | `{"rc": 0, "captured": true, "tab": {"mode": "fr", "focusable_count": 11, "visited_sequence": [], "distinct_classes": [], "tab_nav_ok": false` |
| `qt6_en` | `{"rc": 0, "captured": true, "tab": {"mode": "en", "focusable_count": 11, "visited_sequence": ["QPushButton", "QPushButton", "QPushButton", "` |
| `qt6_pseudo` | `{"rc": 0, "captured": true, "tab": {"mode": "pseudo", "focusable_count": 11, "visited_sequence": ["QPushButton", "QPushButton", "QPushButton` |
| `scale_150` | `{"rc": 0, "captured": true}` |
| `scale_200` | `{"rc": 0, "captured": true}` |
| `res_1920x1200` | `{"supported": false, "captured": false}` |
| `res_1920x1080` | `{"supported": true, "captured": true}` |
| `res_1366x768` | `{"supported": false, "captured": false}` |
| `res_1280x720` | `{"supported": false, "captured": false}` |
| `reduced_motion` | `{"rc_on": 0, "factor_when_on": "0", "rc_off": 0, "ok": true}` |

## 4. Contrôles QML, Journal & OCR

- Erreurs QML MAZZ : **0** (total brut session : 0)
- Erreurs `journalctl -p err -b` hors allowlist VM : **34** (total brut : 34)
- OCR `sddm_fr` : 7 car., violations=[]
- OCR `sddm_en` : 21 car., violations=[]
- OCR `qt6_fr` : 299 car., violations=[]
- OCR `qt6_pseudo` : 0 car., violations=[]
- OCR `firefox_welcome` : 73 car., violations=[]
- OCR `lockscreen` : 482 car., violations=[]

## 5. Blocages & Notes

- [FAIL] Navigation clavier Tab echouee sur galerie Qt6 (fr)
- [NOTE] 34 entree(s) journalctl -p err hors allowlist VM (voir journal-err.txt)
