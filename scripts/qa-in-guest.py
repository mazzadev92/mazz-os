#!/usr/bin/env python3
"""MAZZ OS — In-Guest Automated Visual & System QA Harness (QA Build Only).

Runs automatically inside the non-distributed QA ISO under an X11 Plasma 6.3
session, captures all required surfaces & matrix variants (Avenant 4 Section 6),
collects systemd / journal / QML / RAM / OCR diagnostics, writes everything to
the attached virtio FAT32 volume (/dev/disk/by-label/MAZZ_QA), and shuts down.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

MOUNT_DIR = Path("/tmp/mazz-qa-mnt")
QML_ERROR_PATTERNS = [
    "ReferenceError",
    "TypeError",
    "Binding loop",
    "Cannot assign",
    "is not installed",
    "is not a type",
]


def log_serial(msg: str) -> None:
    line = f"[MAZZ-QA-GUEST] {msg}\n"
    try:
        with open("/tmp/mazz-qa-guest.log", "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass
    try:
        subprocess.run(["sudo", "sh", "-c", "cat >> /dev/ttyS0"], input=line, text=True, timeout=3)
    except Exception:
        pass


def run_cmd(cmd: list[str], env: dict | None = None, timeout: int = 30) -> tuple[int, str, str]:
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except Exception as exc:
        return 1, "", str(exc)


def mount_qa_disk() -> Path:
    MOUNT_DIR.mkdir(parents=True, exist_ok=True)
    for dev in ("/dev/disk/by-label/MAZZ_QA", "/dev/vda", "/dev/vda1", "/dev/sdb", "/dev/sdb1"):
        if os.path.exists(dev):
            rc, _, err = run_cmd(["sudo", "mount", "-o", "umask=000", dev, str(MOUNT_DIR)])
            if rc == 0:
                log_serial(f"Mounted {dev} on {MOUNT_DIR}")
                return MOUNT_DIR
            log_serial(f"Mount {dev} failed: {err.strip()}")
    fallback = Path("/tmp/mazz-qa-out")
    fallback.mkdir(parents=True, exist_ok=True)
    log_serial(f"Using fallback output dir {fallback}")
    return fallback


def scrot(out_png: Path) -> bool:
    rc, _, _ = run_cmd(["scrot", "-o", str(out_png)], timeout=15)
    return rc == 0 and out_png.is_file()


def launch_and_capture(
    cmd: list[str],
    out_png: Path,
    wait_s: float = 5.0,
    extra_env: dict[str, str] | None = None,
    post_keys: list[str] | None = None,
) -> dict:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(wait_s)
    if post_keys:
        for k in post_keys:
            run_cmd(["xdotool", "key", k], timeout=5)
            time.sleep(0.5)
    captured = scrot(out_png)
    proc.terminate()
    try:
        out, err = proc.communicate(timeout=4)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate(timeout=4)
    # Close any lingering single-instance GUI window (e.g., kate/dolphin) cleanly
    bin_name = Path(cmd[-1] if cmd[0] == "sudo" else cmd[0]).name
    if bin_name in ("kate", "dolphin", "konsole", "systemsettings", "plasma-discover", "firefox-esr", "gtk3-widget-factory", "gtk4-widget-factory"):
        run_cmd(["pkill", "-x", bin_name], timeout=3)
    time.sleep(0.8)
    return {
        "cmd": " ".join(cmd),
        "captured": captured,
        "stderr_tail": (err or "")[-1200:],
    }


def run_ocr(img: Path) -> str:
    if not shutil.which("tesseract") or not img.is_file():
        return ""
    rc, out, _ = run_cmd(["tesseract", str(img), "stdout", "-l", "fra+eng", "--psm", "6"], timeout=30)
    return out.strip() if rc == 0 else ""


def main() -> int:
    log_serial(f"Launching QA suite DISPLAY={os.environ.get('DISPLAY')} USER={os.environ.get('USER')}")
    # Wait for plasmashell to finish initial rendering
    time.sleep(12)
    out = mount_qa_disk()
    (out / "STARTED.txt").write_text(f"QA started DISPLAY={os.environ.get('DISPLAY')} USER={os.environ.get('USER')}\n", encoding="utf-8")
    shots = out / "shots"
    shots.mkdir(parents=True, exist_ok=True)

    report: dict = {
        "captures": {},
        "matrix": {},
        "ocr": {},
        "system": {},
        "qml_errors": [],
        "journal_errors": [],
    }

    # 1. Idle desktop + panel + baseline RAM & systemd metrics (before opening apps!)
    _, free_out, _ = run_cmd(["free", "-m"])
    _, sa_out, _ = run_cmd(["systemd-analyze"])
    _, blame_out, _ = run_cmd(["systemd-analyze", "blame"])
    _, chain_out, _ = run_cmd(["systemd-analyze", "critical-chain"])
    _, failed_out, _ = run_cmd(["systemctl", "--failed", "--no-legend", "--plain"])
    _, ps_out, _ = run_cmd(["ps", "-eo", "rss,comm,args", "--sort=-rss"])
    (out / "systemd-blame.txt").write_text(blame_out, encoding="utf-8")
    (out / "systemd-chain.txt").write_text(chain_out, encoding="utf-8")
    (out / "ps-rss.txt").write_text("\n".join(ps_out.splitlines()[:40]), encoding="utf-8")

    # Parse Mem used in MiB
    mem_used_mb = -1
    for line in free_out.splitlines():
        if line.startswith("Mem:"):
            parts = line.split()
            if len(parts) >= 3:
                mem_used_mb = int(parts[2])

    # Flag desktop processes > 150 MiB RSS
    heavy_procs = []
    for line in ps_out.splitlines()[1:30]:
        parts = line.strip().split(None, 2)
        if len(parts) >= 2 and parts[0].isdigit():
            rss_mb = round(int(parts[0]) / 1024.0, 1)
            if rss_mb > 150.0:
                heavy_procs.append({"comm": parts[1], "rss_mb": rss_mb})

    report["system"] = {
        "mem_used_mb": mem_used_mb,
        "free_m": free_out.strip(),
        "systemd_analyze": sa_out.strip(),
        "systemctl_failed": [l for l in failed_out.splitlines() if l.strip()],
        "heavy_procs_over_150mb": heavy_procs,
    }

    report["captures"]["01_desktop_idle"] = {"captured": scrot(shots / "01-desktop-idle.png")}

    # 1b. SDDM Greeter live test-mode capture in FR and EN + QML log inspection
    sddm_greeter = shutil.which("sddm-greeter-qt6") or shutil.which("sddm-greeter")
    if sddm_greeter:
        for lang_tag, lang_val in [("fr", "fr_FR.UTF-8"), ("en", "en_US.UTF-8")]:
            res_sddm = launch_and_capture(
                [sddm_greeter, "--test-mode", "--theme", "/usr/share/sddm/themes/mazz-obsidian"],
                shots / f"00-sddm-{lang_tag}.png",
                wait_s=4.0,
                extra_env={"LANG": lang_val, "LC_TIME": lang_val, "QT_LOGGING_RULES": "qt.qml.*=true"},
            )
            report["captures"][f"00_sddm_{lang_tag}"] = res_sddm
            for line in res_sddm.get("stderr_tail", "").splitlines():
                if any(pat in line for pat in QML_ERROR_PATTERNS):
                    report["qml_errors"].append(f"[sddm-{lang_tag}] {line.strip()[:220]}")

    # 2. Launcher open (Alt+F1 is KDE/Plasma standard launcher shortcut)
    run_cmd(["xdotool", "key", "Alt+F1"])
    time.sleep(2.5)
    report["captures"]["02_launcher_open"] = {"captured": scrot(shots / "02-launcher-open.png")}
    run_cmd(["xdotool", "key", "Escape"])
    time.sleep(1.0)

    # 3. Notification visual capture
    run_cmd(["notify-send", "-i", "dialog-information", "MAZZ OS", "Système vérifié — Living Engineering"])
    time.sleep(1.5)
    report["captures"]["03_notification"] = {"captured": scrot(shots / "03-notification.png")}
    time.sleep(1.5)

    # 4. Core Applications (Dolphin, Konsole, Kate, System Settings, Discover, Firefox, Calamares)
    apps = [
        ("04_dolphin", ["dolphin"], 5.0),
        ("05_konsole", ["konsole", "-e", "zsh", "-ic", "fastfetch; echo ''; echo 'MAZZ OS Terminal Ready'; sleep 10"], 5.0),
        ("06_kate", ["kate"], 5.0),
        ("07_systemsettings", ["systemsettings"], 6.0),
        ("08_discover", ["plasma-discover"], 7.0),
        ("09_firefox_welcome", ["firefox-esr", "file:///usr/share/mazz-os/welcome/index.html"], 9.0),
        ("10_calamares", ["sudo", "-E", "calamares", "-d"], 6.0),
    ]
    for key, cmd, wt in apps:
        report["captures"][key] = launch_and_capture(cmd, shots / f"{key}.png", wait_s=wt)

    # 5. Widget Galleries: Qt6 6-state (FR, EN, Pseudo +30%, Scale 150%, Scale 200%) + GTK3 + GTK4
    gallery_script = "/usr/local/bin/qa-qt6-gallery.py"
    for mode, env_extra in [
        ("fr", {"LANG": "fr_FR.UTF-8", "QT_SCALE_FACTOR": "1"}),
        ("en", {"LANG": "en_US.UTF-8", "QT_SCALE_FACTOR": "1"}),
        ("pseudo", {"LANG": "fr_FR.UTF-8", "QT_SCALE_FACTOR": "1"}),
    ]:
        env = os.environ.copy()
        env.update(env_extra)
        env["QT_STYLE_OVERRIDE"] = "kvantum"
        tab_rep = out / f"tab-{mode}.json"
        img_p = shots / f"11-qt6-gallery-{mode}.png"
        rc, _, err = run_cmd(
            ["python3", gallery_script, "--mode", mode, "--screenshot", str(img_p), "--tab-report", str(tab_rep)],
            env=env,
            timeout=25,
        )
        tab_data = json.loads(tab_rep.read_text(encoding="utf-8")) if tab_rep.is_file() else {}
        report["matrix"][f"qt6_{mode}"] = {"rc": rc, "captured": img_p.is_file(), "tab": tab_data, "err": err[-400:]}

    # High-DPI scale matrix (150% and 200%)
    for scale_lbl, scale_val in [("150", "1.5"), ("200", "2.0")]:
        env = os.environ.copy()
        env["QT_STYLE_OVERRIDE"] = "kvantum"
        env["QT_SCALE_FACTOR"] = scale_val
        img_p = shots / f"12-qt6-scale-{scale_lbl}.png"
        rc, _, _ = run_cmd(
            ["python3", gallery_script, "--mode", "fr", "--screenshot", str(img_p)],
            env=env,
            timeout=25,
        )
        report["matrix"][f"scale_{scale_lbl}"] = {"rc": rc, "captured": img_p.is_file()}

    # GTK3 & GTK4 widget factories (all 6 states via Tab/hover/GTK_THEME=MazzObsidian-GTK)
    if shutil.which("gtk3-widget-factory"):
        report["captures"]["13_gtk3_factory"] = launch_and_capture(
            ["gtk3-widget-factory"],
            shots / "13-gtk3-widget-factory.png",
            wait_s=5.0,
            extra_env={"GTK_THEME": "MazzObsidian-GTK"},
            post_keys=["Tab", "Tab", "Tab"],
        )
    if shutil.which("gtk4-widget-factory"):
        report["captures"]["14_gtk4_factory"] = launch_and_capture(
            ["gtk4-widget-factory"],
            shots / "14-gtk4-widget-factory.png",
            wait_s=5.0,
            extra_env={"GTK_THEME": "MazzObsidian-GTK"},
            post_keys=["Tab", "Tab"],
        )

    # 6. Multi-resolution matrix via xrandr (1920x1200, 1920x1080, 1366x768, 1280x720)
    _, xr_out, _ = run_cmd(["xrandr"])
    conn_out = None
    for line in xr_out.splitlines():
        if " connected" in line:
            conn_out = line.split()[0]
            break
    if conn_out:
        for res in ("1920x1200", "1920x1080", "1366x768", "1280x720"):
            rc, _, _ = run_cmd(["xrandr", "--output", conn_out, "--mode", res])
            if rc == 0:
                time.sleep(1.5)
                ok = scrot(shots / f"15-res-{res}.png")
                report["matrix"][f"res_{res}"] = {"supported": True, "captured": ok}
            else:
                report["matrix"][f"res_{res}"] = {"supported": False, "captured": False}
        run_cmd(["xrandr", "--output", conn_out, "--mode", "1280x800"])

    # 7. Reduced motion toggle verification
    rc_on, _, _ = run_cmd(["mazz-reduced-motion", "on"])
    _, val_on, _ = run_cmd(["kreadconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", "AnimationDurationFactor"])
    rc_off, _, _ = run_cmd(["mazz-reduced-motion", "off"])
    report["matrix"]["reduced_motion"] = {
        "rc_on": rc_on,
        "factor_when_on": val_on.strip(),
        "rc_off": rc_off,
        "ok": val_on.strip() == "0",
    }

    # 8. Lock screen capture
    run_cmd(["loginctl", "lock-session"])
    time.sleep(3.5)
    report["captures"]["16_lockscreen"] = {"captured": scrot(shots / "16-lockscreen.png")}

    # 9. OCR checks on key screenshots (if tesseract available)
    for tag, fname in [
        ("sddm_fr", "00-sddm-fr.png"),
        ("sddm_en", "00-sddm-en.png"),
        ("qt6_fr", "11-qt6-gallery-fr.png"),
        ("qt6_pseudo", "11-qt6-gallery-pseudo.png"),
        ("firefox_welcome", "09_firefox_welcome.png"),
        ("lockscreen", "16-lockscreen.png"),
    ]:
        txt = run_ocr(shots / fname)
        forbidden_hits = [w for w in ("Debian", "KDE", "Lorem", "TODO", "FIXME") if re.search(rf"\b{w}\b", txt, re.I)]
        report["ocr"][tag] = {"chars": len(txt), "sample": txt[:300], "forbidden_hits": forbidden_hits}

    # 10. Collect journal errors & QML error scan
    _, j_err, _ = run_cmd(["sudo", "journalctl", "-p", "err", "-b", "--no-pager"])
    _, j_user, _ = run_cmd(["journalctl", "--user", "-b", "--no-pager"])
    _, j_sddm, _ = run_cmd(["sudo", "journalctl", "-u", "sddm", "-b", "--no-pager"])
    (out / "journal-err.txt").write_text(j_err, encoding="utf-8")
    (out / "journal-user.txt").write_text(j_user[-40000:], encoding="utf-8")
    (out / "journal-sddm.txt").write_text(j_sddm[-20000:], encoding="utf-8")

    # Scan user + SDDM logs specifically for QML errors in MAZZ or Plasma components
    qml_hits: list[str] = list(report.get("qml_errors", []))
    for src_name, blob in [("user", j_user), ("sddm", j_sddm)]:
        for line in blob.splitlines():
            if any(pat in line for pat in QML_ERROR_PATTERNS):
                qml_hits.append(f"[{src_name}] {line.strip()[:220]}")
    report["qml_errors"] = qml_hits[:60]
    report["journal_errors"] = [l.strip() for l in j_err.splitlines() if l.strip() and not l.startswith("-- ")][:80]

    (out / "qa-results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "QA_COMPLETE").write_text("OK\n", encoding="utf-8")

    log_serial("QA complete, syncing and powering off...")
    run_cmd(["sync"])
    run_cmd(["sudo", "umount", str(MOUNT_DIR)])
    time.sleep(1)
    run_cmd(["sudo", "systemctl", "poweroff"])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        import traceback
        log_serial(f"FATAL QA ERROR: {exc}\n{traceback.format_exc()}")
        raise
