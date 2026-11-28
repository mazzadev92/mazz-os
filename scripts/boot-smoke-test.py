#!/usr/bin/env python3
"""QEMU BIOS + UEFI boot smoke test with QMP screendump verification.

Boots a MAZZ OS hybrid ISO in QEMU (BIOS and/or UEFI via OVMF), captures QMP
screendumps at bootloader, mid-boot and final stages, converts PPM -> PNG with
zero external dependencies, and verifies the final screen is neither solid black
nor stuck on the initial bootloader screen.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path


def write_png(path: Path, width: int, height: int, rgb: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    stride = width * 3
    raw_rows = bytearray()
    for y in range(height):
        raw_rows.append(0)  # filter type None
        start = y * stride
        raw_rows.extend(rgb[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", ihdr))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(raw_rows), level=6)))
    png.extend(chunk(b"IEND", b""))
    path.write_bytes(bytes(png))


def read_ppm(path: Path) -> tuple[int, int, bytes]:
    data = path.read_bytes()
    if not data.startswith(b"P6"):
        raise ValueError(f"Format PPM inattendu dans {path}")
    idx = 2
    tokens: list[bytes] = []
    n = len(data)
    while len(tokens) < 3 and idx < n:
        while idx < n and data[idx] in b" \t\r\n":
            idx += 1
        if idx < n and data[idx] == ord("#"):
            while idx < n and data[idx] != ord("\n"):
                idx += 1
            continue
        start = idx
        while idx < n and data[idx] not in b" \t\r\n#":
            idx += 1
        if idx > start:
            tokens.append(data[start:idx])
    width, height, maxval = int(tokens[0]), int(tokens[1]), int(tokens[2])
    if maxval != 255:
        raise ValueError(f"maxval PPM non supporte : {maxval}")
    # Skip single whitespace byte after maxval
    if idx < n and data[idx] in b" \t\r\n":
        idx += 1
    rgb = data[idx : idx + width * height * 3]
    if len(rgb) != width * height * 3:
        raise ValueError(f"Donnees RGB tronquees dans {path}")
    return width, height, rgb


def analyze_frame(width: int, height: int, rgb: bytes) -> dict[str, float | int]:
    total_px = width * height
    step = max(1, total_px // 40000)  # Sample up to 40k pixels for speed
    lum_sum = 0.0
    non_black = 0
    colors: set[tuple[int, int, int]] = set()
    sampled = 0
    for px in range(0, total_px, step):
        o = px * 3
        r, g, b = rgb[o], rgb[o + 1], rgb[o + 2]
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        lum_sum += lum
        if r > 6 or g > 6 or b > 6:
            non_black += 1
        colors.add((r >> 3, g >> 3, b >> 3))
        sampled += 1
    return {
        "width": width,
        "height": height,
        "mean_luma": round(lum_sum / max(1, sampled), 2),
        "non_black_pct": round((non_black / max(1, sampled)) * 100.0, 2),
        "quantized_colors": len(colors),
    }


def diff_frames(
    a: tuple[int, int, bytes] | None, b: tuple[int, int, bytes] | None
) -> float:
    if a is None or b is None:
        return 100.0
    wa, ha, ra = a
    wb, hb, rb = b
    if wa != wb or ha != hb:
        return 100.0
    total_px = wa * ha
    step = max(1, total_px // 40000)
    changed = 0
    sampled = 0
    for px in range(0, total_px, step):
        o = px * 3
        if (
            abs(ra[o] - rb[o]) > 8
            or abs(ra[o + 1] - rb[o + 1]) > 8
            or abs(ra[o + 2] - rb[o + 2]) > 8
        ):
            changed += 1
        sampled += 1
    return round((changed / max(1, sampled)) * 100.0, 2)


class QmpClient:
    def __init__(self, sock_path: Path) -> None:
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(15.0)
        self.sock.connect(str(sock_path))
        self.buf = b""
        self._recv_json()  # Greeting
        self.cmd("qmp_capabilities")

    def _recv_json(self) -> dict:
        while True:
            while b"\n" not in self.buf:
                chunk = self.sock.recv(4096)
                if not chunk:
                    raise EOFError("Connexion QMP fermee")
                self.buf += chunk
            line, self.buf = self.buf.split(b"\n", 1)
            if not line.strip():
                continue
            msg = json.loads(line.decode("utf-8", errors="replace"))
            if "event" in msg:
                continue
            return msg

    def cmd(self, execute: str, arguments: dict | None = None) -> dict:
        payload: dict = {"execute": execute}
        if arguments is not None:
            payload["arguments"] = arguments
        self.sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
        return self._recv_json()

    def screendump(self, ppm_path: Path) -> tuple[int, int, bytes]:
        res = self.cmd("screendump", {"filename": str(ppm_path)})
        if "error" in res:
            raise RuntimeError(f"QMP screendump error: {res['error']}")
        return read_ppm(ppm_path)

    def send_key(self, key: str) -> None:
        self.cmd("send-key", {"keys": [{"type": "qcode", "data": key}]})

    def quit(self) -> None:
        try:
            self.cmd("quit")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


def find_ovmf() -> tuple[str, str | None]:
    candidates = [
        ("/usr/share/OVMF/OVMF_CODE_4M.fd", "/usr/share/OVMF/OVMF_VARS_4M.fd"),
        ("/usr/share/OVMF/OVMF_CODE.fd", "/usr/share/OVMF/OVMF_VARS.fd"),
        ("/usr/share/ovmf/OVMF.fd", None),
        ("/usr/share/qemu/OVMF.fd", None),
    ]
    for code, vars_fd in candidates:
        if os.path.isfile(code):
            return code, vars_fd if (vars_fd and os.path.isfile(vars_fd)) else None
    matches = glob.glob("/usr/share/**/*OVMF*CODE*.fd", recursive=True)
    if matches:
        return matches[0], None
    raise FileNotFoundError("Firmware OVMF introuvable sur le runner")


def run_mode(
    iso_path: Path,
    mode: str,
    out_dir: Path,
    timeout_s: int,
    memory_mb: int,
    cpus: int,
) -> dict:
    mode_dir = out_dir / mode
    mode_dir.mkdir(parents=True, exist_ok=True)
    has_kvm = os.path.exists("/dev/kvm") and os.access("/dev/kvm", os.R_OK | os.W_OK)

    with tempfile.TemporaryDirectory(prefix=f"mazz-qmp-{mode}-") as tmpdir:
        tmp = Path(tmpdir)
        qmp_sock = tmp / "qmp.sock"
        cmd = [
            "qemu-system-x86_64",
            "-m", str(memory_mb),
            "-smp", str(cpus),
            "-cdrom", str(iso_path),
            "-boot", "d",
            "-vga", "std",
            "-display", "none",
            "-no-reboot",
            "-qmp", f"unix:{qmp_sock},server,nowait",
            "-serial", f"file:{mode_dir / 'serial.log'}",
        ]
        if has_kvm:
            cmd.extend(["-enable-kvm", "-cpu", "host"])
        else:
            cmd.extend(["-cpu", "qemu64"])

        if mode == "uefi":
            ovmf_code, ovmf_vars = find_ovmf()
            if ovmf_vars:
                vars_copy = tmp / "OVMF_VARS.fd"
                shutil.copyfile(ovmf_vars, vars_copy)
                cmd.extend([
                    "-drive", f"if=pflash,format=raw,readonly=on,file={ovmf_code}",
                    "-drive", f"if=pflash,format=raw,file={vars_copy}",
                ])
            else:
                cmd.extend(["-bios", ovmf_code])

        print(f"[{mode.upper()}] Lancement QEMU (KVM={has_kvm}, timeout={timeout_s}s)...")
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        qmp: QmpClient | None = None
        result: dict = {
            "mode": mode,
            "kvm": has_kvm,
            "passed": False,
            "reason": "",
            "frames": {},
        }

        try:
            for _ in range(50):
                if qmp_sock.exists():
                    break
                time.sleep(0.2)
            qmp = QmpClient(qmp_sock)

            # 1. Bootloader capture (BIOS Isolinux timeout is 5s, so capture early!)
            if mode == "bios":
                boot_wait = 3 if has_kvm else 5
            else:
                boot_wait = 8 if has_kvm else 18
            time.sleep(boot_wait)
            boot_ppm = tmp / "01-bootloader.ppm"
            boot_frame = qmp.screendump(boot_ppm)
            write_png(mode_dir / "01-bootloader.png", *boot_frame)
            result["frames"]["bootloader"] = analyze_frame(*boot_frame)
            print(f"[{mode.upper()}] Bootloader capture: {result['frames']['bootloader']}")

            # Press Enter to boot default Live entry immediately
            qmp.send_key("ret")

            # 2. Poll until graphical desktop/SDDM appears or timeout
            start = time.monotonic()
            mid_captured = False
            last_frame = boot_frame
            best_frame = boot_frame
            best_score = -1.0
            poll_interval = 12 if has_kvm else 25
            stable_graphical_hits = 0

            while time.monotonic() - start < timeout_s:
                if proc.poll() is not None:
                    result["reason"] = f"QEMU s'est arrete prematurement (code={proc.returncode})"
                    break
                time.sleep(poll_interval)
                elapsed = int(time.monotonic() - start)
                cur_ppm = tmp / f"poll-{elapsed}.ppm"
                cur_frame = qmp.screendump(cur_ppm)
                stats = analyze_frame(*cur_frame)
                diff_boot = diff_frames(boot_frame, cur_frame)
                diff_prev = diff_frames(last_frame, cur_frame)
                print(
                    f"[{mode.upper()}] t=+{elapsed}s | {stats['width']}x{stats['height']} "
                    f"luma={stats['mean_luma']} non_black={stats['non_black_pct']}% "
                    f"colors={stats['quantized_colors']} diff_boot={diff_boot}% diff_prev={diff_prev}%"
                )

                if not mid_captured and elapsed >= (25 if has_kvm else 75):
                    write_png(mode_dir / "02-midboot.png", *cur_frame)
                    result["frames"]["midboot"] = stats
                    mid_captured = True

                # Score prefers high-res non-black graphical frames distinct from bootloader
                is_graphical = stats["width"] >= 800 and stats["non_black_pct"] >= 3.0 and stats["quantized_colors"] >= 8
                score = (100.0 if is_graphical else 0.0) + min(50.0, float(stats["quantized_colors"])) + diff_boot
                if score > best_score and diff_boot > 1.5:
                    best_score = score
                    best_frame = cur_frame

                # If we reached a graphical login/desktop (distinct from bootloader) and it stabilized, done!
                if is_graphical and diff_boot >= 5.0 and diff_prev <= 4.0 and elapsed >= (45 if has_kvm else 150):
                    stable_graphical_hits += 1
                    if stable_graphical_hits >= 2:
                        best_frame = cur_frame
                        break
                else:
                    stable_graphical_hits = 0

                last_frame = cur_frame

            # 3. Final capture & interactive menu/terminal check for SEED/SPROUT
            final_frame = best_frame
            write_png(mode_dir / "03-final.png", *final_frame)
            final_stats = analyze_frame(*final_frame)
            final_diff = diff_frames(boot_frame, final_frame)
            result["frames"]["final"] = final_stats
            result["diff_vs_bootloader_pct"] = final_diff

            # Extra captures when desktop is up (menu open + Konsole check)
            if final_stats["width"] >= 800 and final_diff >= 5.0:
                try:
                    qmp.send_key("meta_l")
                    time.sleep(5 if has_kvm else 12)
                    menu_frame = qmp.screendump(tmp / "04-menu.ppm")
                    write_png(mode_dir / "04-menu.png", *menu_frame)
                    result["frames"]["menu"] = analyze_frame(*menu_frame)
                except Exception:
                    pass

            if final_stats["mean_luma"] < 1.5 and final_stats["non_black_pct"] < 1.0:
                result["passed"] = False
                result["reason"] = "Ecran final noir"
            elif final_diff < 1.5:
                result["passed"] = False
                result["reason"] = f"Ecran final identique au bootloader (diff={final_diff}%)"
            else:
                result["passed"] = True
                result["reason"] = (
                    f"OK ({final_stats['width']}x{final_stats['height']}, "
                    f"luma={final_stats['mean_luma']}, diff_boot={final_diff}%)"
                )
        finally:
            if qmp is not None:
                qmp.quit()
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="MAZZ OS QEMU BIOS + UEFI boot smoke test")
    parser.add_argument("--iso", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--modes", nargs="+", default=["bios", "uefi"], choices=["bios", "uefi"])
    parser.add_argument("--memory", type=int, default=4096)
    parser.add_argument("--cpus", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=540, help="Timeout par mode en secondes (defaut 540s TCG / 180s KVM)")
    args = parser.parse_args()

    if not args.iso.is_file():
        print(f"ERREUR: ISO introuvable : {args.iso}", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    has_kvm = os.path.exists("/dev/kvm") and os.access("/dev/kvm", os.R_OK | os.W_OK)
    effective_timeout = min(args.timeout, 180) if has_kvm else args.timeout

    results = []
    all_passed = True
    for mode in args.modes:
        res = run_mode(args.iso, mode, args.out_dir, effective_timeout, args.memory, args.cpus)
        results.append(res)
        if not res["passed"]:
            all_passed = False

    summary_path = args.out_dir / "smoke-summary.json"
    summary_path.write_text(json.dumps({"iso": str(args.iso), "results": results}, indent=2), encoding="utf-8")
    print(f"\n=== RESUME SMOKE TEST ({summary_path}) ===")
    for r in results:
        print(f"  - {r['mode'].upper()}: {'PASS' if r['passed'] else 'FAIL'} — {r['reason']}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
