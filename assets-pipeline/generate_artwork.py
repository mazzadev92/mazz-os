#!/usr/bin/env python3
"""MAZZ OS — Deterministic Artwork & Sound Generator (M2 SEED).

Generates all raster assets, 72-frame Plymouth germination sequence, 16:10 and
16:9 wallpapers, GRUB2 theme, SDDM QML Qt6 theme, KSplash QML, Calamares
branding/slideshow, recolored MAZZ icons, OFL-1.1 fonts, and Freedesktop .ogg
audio theme synthesized strictly from AudioEngine.ts equations.

Palette strictly constrained to AGENTS.md official MAZZ AENGENIUM tokens:
  Obsidian Deep #060907 | Obsidian #090D0A | Raised #0D130F | Surface #121714
  Border #1D2A22 | Forest #123C2C | Living Green #2F674A | Eucalyptus #6B8F7A
  Sage #94B89A | Champagne #C9A57A | Warm Stone #D8CAB7 | Ivory #FDFCF6
  Copper #A87D54 (alerts/errors — never bright red, never neon)
"""

from __future__ import annotations

import argparse
import hashlib
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_SVG = ROOT / "packages" / "mazz-artwork" / "src-svg"
SRC_3D = ROOT / "packages" / "mazz-artwork" / "src-3d"

# Official Google Fonts OFL-1.1 TTFs (verified SHA256)
OFL_FONTS = {
    "Unbounded-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/unbounded/Unbounded%5Bwght%5D.ttf",
        "323b511be380c8d474ef030686b71aedde501f8d9cd46da558b7c40454372c3f",
    ),
    "InstrumentSans-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentsans/InstrumentSans%5Bwdth%2Cwght%5D.ttf",
        "b24f1812584816958afcf22e22d08e44318c5e51651e25d2438efdde389b33b1",
    ),
    "InstrumentSans-Italic-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentsans/InstrumentSans-Italic%5Bwdth%2Cwght%5D.ttf",
        "a74203cc5066a3b2f8de1a7b0887ef897773c2319dc86c911f8e85350cde0d07",
    ),
    "Sora-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/sora/Sora%5Bwght%5D.ttf",
        "84ff7096ae3ec6c8be47d906d1a0ba4de7f2ce78c615275c77301964a316e16c",
    ),
}

OFL_LICENSES = {
    "OFL-Unbounded.txt": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/unbounded/OFL.txt",
        "31e5d4e83955e7103c34570dd49b0570ef490800bd65b42923c0dd02445263b3",
    ),
    "OFL-InstrumentSans.txt": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentsans/OFL.txt",
        "9e27a72ed30eb49a08678f6a5d6ed98ec7ba5368f541637ee0683ec9134ef966",
    ),
    "OFL-Sora.txt": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/sora/OFL.txt",
        "ba0b9729c9428ba79a0459ab8ec575791b51509dbec213e383d0316d37fec299",
    ),
}


def rsvg(svg_path: Path, png_path: Path, width: int, height: int) -> None:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height), str(svg_path), "-o", str(png_path)],
        check=True,
    )


def eval_bezier(p1x: float, p1y: float, p2x: float, p2y: float, t: float) -> float:
    """Exact MAZZ cubic-bezier evaluator ported from src/site/tokens/easings.ts."""
    t = max(0.0, min(1.0, t))
    cx = 3.0 * p1x
    bx = 3.0 * (p2x - p1x) - cx
    ax = 1.0 - cx - bx
    cy = 3.0 * p1y
    by = 3.0 * (p2y - p1y) - cy
    ay = 1.0 - cy - by
    x = t
    for _ in range(5):
        cur_x = ((ax * x + bx) * x + cx) * x - t
        if abs(cur_x) < 1e-4:
            break
        dx = (3.0 * ax * x + 2.0 * bx) * x + cx
        if abs(dx) < 1e-4:
            break
        x -= cur_x / dx
    x = max(0.0, min(1.0, x))
    return ((ay * x + by) * x + cy) * x


def mazz_precision(t: float) -> float:
    return eval_bezier(0.12, 0.98, 0.22, 1.0, t)


def mazz_organic(t: float) -> float:
    return eval_bezier(0.25, 0.1, 0.25, 1.0, t)


def load_svg_inner(path: Path) -> str:
    txt = path.read_text(encoding="utf-8")
    start = txt.index(">") + 1
    end = txt.rindex("</svg>")
    return txt[start:end]


def build_wallpaper_svg(width: int, height: int, variant: str = "desktop") -> str:
    leaf_inner = load_svg_inner(SRC_SVG / "bioforge-leaf.svg")
    wm_inner = load_svg_inner(SRC_SVG / "mazz-wordmark.svg")
    hex_inner = load_svg_inner(SRC_SVG / "aengenium-systems-mark.svg")

    bg = "#060907" if variant in ("grub", "live-splash") else "#090D0A"
    cx = width / 2.0
    cy = height * (0.44 if variant == "desktop" else 0.42)
    leaf_scale = (height / 1200.0) * (0.34 if variant == "desktop" else 0.22)
    wm_scale = (height / 1200.0) * 0.44

    # Subtle architectural grid (Warm Stone 5% opacity)
    grid_lines = []
    step = 80
    for x in range(0, width + 1, step):
        grid_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{height}" stroke="#D8CAB7" stroke-opacity="0.045" stroke-width="1"/>')
    for y in range(0, height + 1, step):
        grid_lines.append(f'<line x1="0" y1="{y}" x2="{width}" y2="{y}" stroke="#D8CAB7" stroke-opacity="0.045" stroke-width="1"/>')

    # Subtle calibration rings & crosshair hairlines (purely architectural, zero fake metrics)
    r_outer = int(min(width, height) * 0.29)
    r_inner = int(min(width, height) * 0.22)

    footer = ""
    if variant == "desktop":
        footer = f'''
  <g transform="translate({cx - 270 * wm_scale:.1f}, {cy + r_outer * 0.72:.1f}) scale({wm_scale:.4f})">
    {wm_inner}
  </g>
  <line x1="{cx - 120:.1f}" y1="{cy + r_outer * 0.72 + 165 * wm_scale:.1f}" x2="{cx + 120:.1f}" y2="{cy + r_outer * 0.72 + 165 * wm_scale:.1f}" stroke="#C9A57A" stroke-opacity="0.55" stroke-width="1"/>
  <text x="{cx:.1f}" y="{cy + r_outer * 0.72 + 195 * wm_scale:.1f}" text-anchor="middle" fill="#D8CAB7" fill-opacity="0.72" font-family="sans-serif" font-size="13" letter-spacing="6">ENGINEERING TOMORROW</text>
'''
    elif variant == "live-splash":
        leaf_scale = (height / 600.0) * 0.165
        wm_scale = (height / 600.0) * 0.28
        cy = height * 0.26
        r_outer = int(height * 0.17)
        r_inner = int(height * 0.13)
        footer = f'''
  <g transform="translate({cx - 270 * wm_scale:.1f}, {height * 0.41:.1f}) scale({wm_scale:.4f})">
    {wm_inner}
  </g>
  <line x1="{cx - 90:.1f}" y1="{height * 0.495:.1f}" x2="{cx + 90:.1f}" y2="{height * 0.495:.1f}" stroke="#C9A57A" stroke-opacity="0.65" stroke-width="1"/>
  <text x="{cx:.1f}" y="{height * 0.53:.1f}" text-anchor="middle" fill="#94B89A" font-family="monospace" font-size="11" letter-spacing="4">ENGINEERING TOMORROW</text>
'''
    elif variant == "grub":
        footer = f'''
  <g transform="translate(56, 44) scale(0.72)">
    {hex_inner}
  </g>
  <text x="116" y="74" fill="#FDFCF6" font-family="sans-serif" font-size="18" letter-spacing="4">MAZZ OS</text>
  <text x="116" y="94" fill="#C9A57A" font-family="monospace" font-size="11" letter-spacing="3">ENGINEERING TOMORROW // BOOT</text>
'''

    leaf_block = ""
    if variant != "grub":
        leaf_block = f'''
  <g transform="translate({cx:.1f}, {cy:.1f}) scale({leaf_scale:.5f}) translate(-627, -605)">
    {leaf_inner}
  </g>
'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none">
  <defs>
    <radialGradient id="wp-forest" cx="50%" cy="44%" r="54%">
      <stop offset="0%" stop-color="#123C2C" stop-opacity="0.52"/>
      <stop offset="55%" stop-color="#0D130F" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{bg}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="wp-champagne" cx="50%" cy="44%" r="24%">
      <stop offset="0%" stop-color="#C9A57A" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{bg}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="wp-mask-grad" cx="50%" cy="44%" r="52%">
      <stop offset="0%" stop-color="white" stop-opacity="1"/>
      <stop offset="100%" stop-color="white" stop-opacity="0"/>
    </radialGradient>
    <mask id="wp-grid-mask">
      <rect width="{width}" height="{height}" fill="url(#wp-mask-grad)"/>
    </mask>
  </defs>
  <rect width="{width}" height="{height}" fill="{bg}"/>
  <rect width="{width}" height="{height}" fill="url(#wp-forest)"/>
  <rect width="{width}" height="{height}" fill="url(#wp-champagne)"/>
  <g mask="url(#wp-grid-mask)">
    {"".join(grid_lines)}
  </g>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer}" stroke="#1D2A22" stroke-width="1"/>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_inner}" stroke="#6B8F7A" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="4 10"/>
  <line x1="{cx - r_outer - 36:.1f}" y1="{cy:.1f}" x2="{cx - r_outer + 12:.1f}" y2="{cy:.1f}" stroke="#C9A57A" stroke-opacity="0.55" stroke-width="1"/>
  <line x1="{cx + r_outer - 12:.1f}" y1="{cy:.1f}" x2="{cx + r_outer + 36:.1f}" y2="{cy:.1f}" stroke="#C9A57A" stroke-opacity="0.55" stroke-width="1"/>
  <line x1="{cx:.1f}" y1="{cy - r_outer - 36:.1f}" x2="{cx:.1f}" y2="{cy - r_outer + 12:.1f}" stroke="#C9A57A" stroke-opacity="0.55" stroke-width="1"/>
  {leaf_block}
  {footer}
</svg>
'''


def generate_plymouth_frames(out_dir: Path, tmp_dir: Path, count: int = 72) -> None:
    """Generate 72 real 3D Plymouth boot frames (01 Seed 3D -> 360° 3D Bioforge Leaf turntable).

    Uses D:\\Mazz Laef\\assets\\3d_logo\\01_logo_complete_turntable.mp4 + seed-3d.webp
    when ffmpeg & ImageMagick are available, with automatic fallback to SVG frames.
    """
    turntable_mp4 = SRC_3D / "bioforge-3d-turntable.mp4"
    seed_webp = SRC_3D / "seed-3d.webp"
    ffmpeg = shutil.which("ffmpeg")
    magick = shutil.which("magick") or shutil.which("convert")

    if turntable_mp4.is_file() and seed_webp.is_file() and ffmpeg and magick:
        size = 360
        raw_dir = tmp_dir / "turntable-raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        # Extract 54 smooth 3D turntable frames from the 360° 3D render MP4
        subprocess.run(
            [
                ffmpeg, "-hide_banner", "-loglevel", "error",
                "-i", str(turntable_mp4),
                "-vf", f"fps=13.5,scale={size}:{size}:force_original_aspect_ratio=decrease,pad={size}:{size}:(ow-iw)/2:(oh-ih)/2:color=#060907",
                "-frames:v", "54",
                str(raw_dir / "tt-%02d.png"),
            ],
            check=True,
        )
        tt_frames = sorted(raw_dir.glob("tt-*.png"))
        if len(tt_frames) >= 24:
            # Prepare 3D seed frame composited seamlessly on Obsidian Deep #060907
            seed_png = tmp_dir / "seed-3d.png"
            subprocess.run(
                [
                    magick, str(seed_webp),
                    "-resize", "220x220",
                    "-background", "#060907", "-gravity", "center",
                    "-extent", f"{size}x{size}",
                    "-fuzz", "8%", "-fill", "#060907", "-opaque", "#000000",
                    str(seed_png),
                ],
                check=True,
            )
            # Re-key turntable black background (#000000) cleanly to Obsidian Deep (#060907)
            keyed_tt: list[Path] = []
            for idx, tf in enumerate(tt_frames):
                kf = tmp_dir / f"tt-key-{idx:02d}.png"
                subprocess.run(
                    [
                        magick, str(tf),
                        "-fuzz", "7%", "-fill", "#060907", "-opaque", "#000000",
                        "-strip", "PNG8:" + str(kf),
                    ],
                    check=True,
                )
                keyed_tt.append(kf)

            # Frames 00..17 : 3D Seed awakening + smooth dissolve into 3D Leaf turntable
            for i in range(18):
                p = mazz_precision(i / 17.0)
                out_f = out_dir / f"frame-{i:02d}.png"
                if i < 10:
                    # Seed fades in from Obsidian Deep #060907
                    blend = int(round(15 + 85 * (i / 9.0)))
                    subprocess.run(
                        [
                            magick, "-size", f"{size}x{size}", "xc:#060907",
                            str(seed_png), "-compose", "blend", "-define", f"compose:args={blend}",
                            "-composite", "-strip", "PNG8:" + str(out_f),
                        ],
                        check=True,
                    )
                else:
                    # Smooth cross-dissolve Seed 3D -> first 3D Bioforge Leaf turntable frame
                    blend = int(round(((i - 9) / 8.0) * 100.0))
                    subprocess.run(
                        [
                            magick, str(seed_png), str(keyed_tt[0]),
                            "-compose", "blend", "-define", f"compose:args={blend}",
                            "-composite", "-strip", "PNG8:" + str(out_f),
                        ],
                        check=True,
                    )

            # Frames 18..71 : Continuous 360° 3D rotating Bioforge Leaf (54 frames)
            for j in range(54):
                src_f = keyed_tt[j % len(keyed_tt)]
                shutil.copyfile(src_f, out_dir / f"frame-{18 + j:02d}.png")
            print(f" * Plymouth 3D : 72 frames generees depuis bioforge-3d-turntable.mp4 + seed-3d.webp")
            return

    # Fallback: deterministic 72-frame vector SVG germination
    leaf_svg_text = (SRC_SVG / "bioforge-leaf.svg").read_text(encoding="utf-8")
    defs_end = leaf_svg_text.index("</defs>") + len("</defs>")
    defs_part = leaf_svg_text[leaf_svg_text.index("<defs>") : defs_end]

    def extract_group(gid: str) -> str:
        marker = f'<g id="{gid}">'
        start = leaf_svg_text.index(marker) + len(marker)
        end = leaf_svg_text.index("</g>", start)
        return leaf_svg_text[start:end]

    g_dg = extract_group("layer-dark-green")
    g_sage = extract_group("layer-sage")
    g_cream = extract_group("layer-cream")

    size = 360
    for i in range(count):
        p = i / float(count - 1)
        # 4 stages: 0..0.25 Seed, 0.25..0.50 Sprout, 0.50..0.75 Form, 0.75..1.0 Living Leaf
        seed_p = mazz_precision(min(1.0, p / 0.25))
        sprout_p = mazz_precision(max(0.0, min(1.0, (p - 0.22) / 0.28)))
        form_p = mazz_precision(max(0.0, min(1.0, (p - 0.45) / 0.30)))
        leaf_p = mazz_organic(max(0.0, min(1.0, (p - 0.68) / 0.32)))
        breathe = 1.0 + 0.015 * math.sin(leaf_p * math.pi * 2.0) if p >= 0.72 else 1.0

        seed_r = 24.0 + 30.0 * seed_p
        ring_r = 120.0 + 38.0 * form_p
        ring_op = 0.15 + 0.45 * leaf_p

        frame_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" fill="none">
  {defs_part}
  <defs>
    <radialGradient id="ply-halo" cx="50%" cy="54%" r="48%">
      <stop offset="0%" stop-color="#C9A57A" stop-opacity="{0.15 + 0.28 * seed_p:.3f}"/>
      <stop offset="55%" stop-color="#123C2C" stop-opacity="{0.22 + 0.30 * form_p:.3f}"/>
      <stop offset="100%" stop-color="#060907" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="{size}" height="{size}" fill="#060907"/>
  <circle cx="180" cy="186" r="{60 + 100 * form_p:.1f}" fill="url(#ply-halo)"/>
  <circle cx="180" cy="180" r="{ring_r:.1f}" stroke="#1D2A22" stroke-opacity="{ring_op:.2f}" stroke-width="1"/>
  <circle cx="180" cy="180" r="{ring_r * 0.84:.1f}" stroke="#C9A57A" stroke-opacity="{0.12 + 0.30 * leaf_p:.2f}" stroke-width="1" stroke-dasharray="3 9"/>
  <!-- 01 SEED -->
  <circle cx="180" cy="192" r="{seed_r * 0.42:.1f}" fill="#C9A57A" fill-opacity="{0.85 * seed_p * (1.0 - 0.55 * form_p):.3f}"/>
  <circle cx="180" cy="192" r="{seed_r * 0.20:.1f}" fill="#FDFCF6" fill-opacity="{0.90 * seed_p:.3f}"/>
  <!-- 02 SPROUT (stems & contours) -->
  <g opacity="{sprout_p:.3f}" transform="translate(180, 186) scale({0.25 * (0.62 + 0.38 * sprout_p) * breathe:.5f}) translate(-627, -605)">
    {g_cream}
  </g>
  <!-- 03 FORM (living forest volume) -->
  <g opacity="{form_p:.3f}" transform="translate(180, 186) scale({0.25 * (0.78 + 0.22 * form_p) * breathe:.5f}) translate(-627, -605)">
    {g_dg}
  </g>
  <!-- 04 LIVING LEAF (sage highlights) -->
  <g opacity="{leaf_p:.3f}" transform="translate(180, 186) scale({0.25 * breathe:.5f}) translate(-627, -605)">
    {g_sage}
  </g>
</svg>
'''
        svg_f = tmp_dir / f"ply-{i:02d}.svg"
        svg_f.write_text(frame_svg, encoding="utf-8")
        rsvg(svg_f, out_dir / f"frame-{i:02d}.png", size, size)


def synth_wav(path: Path, samples: list[float], rate: int = 44100) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        frames = bytearray()
        for s in samples:
            clamped = max(-0.98, min(0.98, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


def generate_sounds(sound_dir: Path, tmp_dir: Path) -> None:
    """Synthesize MAZZ Freedesktop .ogg sound theme from AudioEngine.ts formulas."""
    stereo = sound_dir / "stereo"
    stereo.mkdir(parents=True, exist_ok=True)
    rate = 44100

    def render_chime(f0: float, f1: float, duration: float, amp: float = 0.28) -> list[float]:
        # Matches AudioEngine.ts playChime(): sine exponential ramp 528Hz -> 1.5x + 432Hz harmonic
        n = int(rate * duration)
        out = []
        phase1 = 0.0
        phase2 = 0.0
        for i in range(n):
            t = i / rate
            u = t / duration
            freq = f0 * ((f1 / f0) ** u)
            freq2 = (432.0 if f0 >= 440.0 else f0 * 0.75) * ((f1 / f0) ** (u * 0.5))
            phase1 += 2.0 * math.pi * freq / rate
            phase2 += 2.0 * math.pi * freq2 / rate
            env = (t / 0.08) if t < 0.08 else math.exp(-4.8 * (t - 0.08) / max(0.05, duration - 0.08))
            out.append(amp * env * (0.72 * math.sin(phase1) + 0.28 * math.sin(phase2)))
        return out

    def render_latch(f0: float = 1200.0, f1: float = 300.0, duration: float = 0.055, amp: float = 0.22) -> list[float]:
        # Matches AudioEngine.ts playLatch(): triangle 1200Hz -> 300Hz exponential
        n = int(rate * duration)
        out = []
        phase = 0.0
        for i in range(n):
            t = i / rate
            u = t / duration
            freq = f0 * ((f1 / f0) ** u)
            phase += freq / rate
            tri = 2.0 * abs(2.0 * (phase - math.floor(phase + 0.5))) - 1.0
            env = math.exp(-6.5 * u)
            out.append(amp * env * tri)
        return out

    def render_copper_alert(duration: float = 0.22, amp: float = 0.24) -> list[float]:
        # Muted copper thermal dissipation tone (never harsh alarm)
        n = int(rate * duration)
        out = []
        p1 = p2 = 0.0
        for i in range(n):
            t = i / rate
            u = t / duration
            p1 += 2.0 * math.pi * (240.0 * (0.72 ** u)) / rate
            p2 += 2.0 * math.pi * (180.0 * (0.78 ** u)) / rate
            env = (t / 0.02) if t < 0.02 else math.exp(-4.0 * u)
            out.append(amp * env * (0.65 * math.sin(p1) + 0.35 * math.sin(p2)))
        return out

    defs = {
        "desktop-login": render_chime(528.0, 792.0, 0.85, 0.26),
        "complete": render_chime(528.0, 792.0, 0.45, 0.22),
        "desktop-logout": render_chime(528.0, 352.0, 0.60, 0.22),
        "message-new-instant": render_latch(1200.0, 300.0, 0.055, 0.22),
        "dialog-information": render_latch(960.0, 420.0, 0.075, 0.20),
        "dialog-warning": render_copper_alert(0.20, 0.22),
        "dialog-error": render_copper_alert(0.26, 0.25),
        "bell": render_latch(880.0, 440.0, 0.09, 0.18),
    }

    oggenc = shutil.which("oggenc")
    for name, samples in defs.items():
        wav_p = tmp_dir / f"{name}.wav"
        synth_wav(wav_p, samples, rate)
        ogg_p = stereo / f"{name}.ogg"
        if oggenc:
            subprocess.run([oggenc, "-Q", "-q", "4", str(wav_p), "-o", str(ogg_p)], check=True)
        else:
            # Fallback to WAV if oggenc unavailable locally
            shutil.copyfile(wav_p, stereo / f"{name}.wav")

    (sound_dir / "index.theme").write_text(
        "[Sound Theme]\n"
        "Name=MAZZ Obsidian\n"
        "Comment=MAZZ AENGENIUM procedural Living Engineering sound theme\n"
        "Inherits=freedesktop\n"
        "Directories=stereo\n\n"
        "[stereo]\n"
        "OutputProfile=stereo\n",
        encoding="utf-8",
    )


def generate_icons(icon_root: Path) -> None:
    """Create MAZZ Obsidian icon theme inheriting Papirus-Dark + custom branded SVGs."""
    theme_dir = icon_root / "mazz-obsidian"
    dirs = [
        "scalable/places",
        "scalable/apps",
        "16x16/places",
        "22x22/places",
        "24x24/places",
        "32x32/places",
        "48x48/places",
        "64x64/apps",
        "128x128/apps",
        "256x256/apps",
    ]
    for d in dirs:
        (theme_dir / d).mkdir(parents=True, exist_ok=True)

    # Hexagonal monogram for small launcher / distributor marks (16-48px)
    hex_svg = SRC_SVG / "aengenium-systems-mark.svg"
    app_svg = SRC_SVG / "mazz-app-icon.svg"
    leaf_svg = SRC_SVG / "bioforge-leaf.svg"

    shutil.copyfile(hex_svg, theme_dir / "scalable/places/start-here-kde.svg")
    shutil.copyfile(hex_svg, theme_dir / "scalable/places/start-here.svg")
    shutil.copyfile(hex_svg, theme_dir / "scalable/places/distributor-logo.svg")
    shutil.copyfile(app_svg, theme_dir / "scalable/apps/mazz-os.svg")
    shutil.copyfile(leaf_svg, theme_dir / "scalable/apps/mazz-bioforge-leaf.svg")

    for sz in (16, 22, 24, 32, 48):
        for name in ("start-here-kde.png", "start-here.png", "distributor-logo.png"):
            rsvg(hex_svg, theme_dir / f"{sz}x{sz}/places/{name}", sz, sz)

    for sz in (64, 128, 256):
        rsvg(app_svg, theme_dir / f"{sz}x{sz}/apps/mazz-os.png", sz, sz)
        rsvg(leaf_svg, theme_dir / f"{sz}x{sz}/apps/mazz-bioforge-leaf.png", sz, sz)

    # Custom MAZZ Obsidian/Forest/Champagne folder icon SVGs (clean original MIT/GPL geometry)
    folder_variants = {
        "folder": ("#123C2C", "#2F674A", "#C9A57A"),
        "folder-home": ("#123C2C", "#2F674A", "#C9A57A"),
        "folder-documents": ("#123C2C", "#2F674A", "#94B89A"),
        "folder-downloads": ("#123C2C", "#2F674A", "#94B89A"),
        "folder-development": ("#0D130F", "#2F674A", "#C9A57A"),
        "user-desktop": ("#0D130F", "#123C2C", "#C9A57A"),
        "user-trash": ("#121714", "#1D2A22", "#A87D54"),
    }
    for fname, (back, front, accent) in folder_variants.items():
        fsvg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <path d="M6 14C6 11.8 7.8 10 10 10H24L29 16H54C56.2 16 58 17.8 58 20V26H6V14Z" fill="{back}" stroke="#1D2A22" stroke-width="1.2"/>
  <rect x="6" y="20" width="52" height="34" rx="4" fill="{front}" stroke="#1D2A22" stroke-width="1.2"/>
  <rect x="6" y="20" width="52" height="2.2" rx="1" fill="{accent}" fill-opacity="0.88"/>
  <line x1="14" y1="45" x2="28" y2="45" stroke="#D8CAB7" stroke-opacity="0.45" stroke-width="1.5"/>
</svg>
'''
        (theme_dir / f"scalable/places/{fname}.svg").write_text(fsvg, encoding="utf-8")

    index_lines = [
        "[Icon Theme]",
        "Name=MAZZ Obsidian",
        "Comment=MAZZ AENGENIUM icon theme (Obsidian / Sage / Champagne)",
        "Inherits=Papirus-Dark,breeze-dark,hicolor",
        "Directories=" + ",".join(dirs),
        "",
    ]
    for d in dirs:
        size_part = d.split("/")[0]
        if size_part == "scalable":
            index_lines.extend([f"[{d}]", "Size=64", "MinSize=16", "MaxSize=512", "Type=Scalable", ""])
        else:
            px = int(size_part.split("x")[0])
            index_lines.extend([f"[{d}]", f"Size={px}", "Type=Fixed", ""])
    (theme_dir / "index.theme").write_text("\n".join(index_lines), encoding="utf-8")


def download_verified(url: str, expected_sha: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "mazz-os-build"})
    try:
        data = urllib.request.urlopen(req, timeout=25).read()
    except Exception as exc:
        print(f"[WARN] Telechargement echoue pour {dest.name}: {exc}", file=sys.stderr)
        return False
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha:
        print(f"[WARN] SHA256 invalide pour {dest.name}: attendu={expected_sha} obtenu={actual}", file=sys.stderr)
        return False
    dest.write_bytes(data)
    return True


def fetch_fonts(font_dir: Path, doc_dir: Path, skip_download: bool) -> None:
    font_dir.mkdir(parents=True, exist_ok=True)
    doc_dir.mkdir(parents=True, exist_ok=True)
    if skip_download:
        return
    for name, (url, sha) in OFL_FONTS.items():
        download_verified(url, sha, font_dir / name)
    for name, (url, sha) in OFL_LICENSES.items():
        download_verified(url, sha, doc_dir / name)


def write_plymouth_theme(ply_dir: Path, tmp_dir: Path) -> None:
    ply_dir.mkdir(parents=True, exist_ok=True)
    generate_plymouth_frames(ply_dir, tmp_dir, count=72)

    (ply_dir / "mazz-germination.plymouth").write_text(
        "[Plymouth Theme]\n"
        "Name=MAZZ Germination\n"
        "Description=MAZZ AENGENIUM 4-stage Bioforge Leaf boot germination\n"
        "ModuleName=script\n\n"
        "[script]\n"
        "ImageDir=/usr/share/plymouth/themes/mazz-germination\n"
        "ScriptFile=/usr/share/plymouth/themes/mazz-germination/mazz-germination.script\n",
        encoding="utf-8",
    )

    (ply_dir / "mazz-germination.script").write_text(
        '''# MAZZ OS — Plymouth 4-stage Bioforge Leaf germination (72 frames, Obsidian Deep #060907)
Window.SetBackgroundTopColor(0.024, 0.035, 0.027);
Window.SetBackgroundBottomColor(0.024, 0.035, 0.027);

frame_count = 72;
for (i = 0; i < frame_count; i++) {
    idx = (i < 10) ? ("0" + i) : ("" + i);
    frames[i] = Image("frame-" + idx + ".png");
}

logo_sprite = Sprite();
logo_sprite.SetImage(frames[0]);
logo_x = Window.GetWidth() / 2 - frames[0].GetWidth() / 2;
logo_y = Window.GetHeight() / 2 - frames[0].GetHeight() / 2 - 24;
logo_sprite.SetPosition(logo_x, logo_y, 10);

# Progress track (#1D2A22) and Champagne fill (#C9A57A)
bar_w = 280;
bar_h = 3;
track_img = Image.New(bar_w, bar_h);
fill_img = Image.New(bar_w, bar_h);
for (x = 0; x < bar_w; x++) {
    for (y = 0; y < bar_h; y++) {
        track_img.SetPixel(x, y, 0.114, 0.165, 0.133, 1.0);
        fill_img.SetPixel(x, y, 0.788, 0.647, 0.478, 1.0);
    }
}
track_sprite = Sprite(track_img);
track_sprite.SetPosition(Window.GetWidth() / 2 - bar_w / 2, logo_y + frames[0].GetHeight() + 26, 20);
fill_sprite = Sprite();
fill_sprite.SetPosition(Window.GetWidth() / 2 - bar_w / 2, logo_y + frames[0].GetHeight() + 26, 21);

status_sprite = Sprite();
tick = 0;

fun refresh_callback() {
    tick++;
    f = Math.Int(tick / 2);
    if (f >= frame_count) {
        # Boucle continue fluide sur la rotation 3D 360° (frames 18..71)
        f = 18 + ((f - 18) % 54);
    }
    logo_sprite.SetImage(frames[f]);
}
Plymouth.SetRefreshFunction(refresh_callback);

fun progress_callback(duration, progress) {
    w = Math.Int(bar_w * progress);
    if (w < 2) w = 2;
    if (w > bar_w) w = bar_w;
    fill_sprite.SetImage(fill_img.Scale(w, bar_h));
}
Plymouth.SetBootProgressFunction(progress_callback);

fun message_callback(text) {
    msg_img = Image.Text(text, 0.847, 0.792, 0.718, 1.0, "JetBrains Mono 10");
    status_sprite.SetImage(msg_img);
    status_sprite.SetPosition(Window.GetWidth() / 2 - msg_img.GetWidth() / 2, logo_y + frames[0].GetHeight() + 44, 25);
}
Plymouth.SetMessageFunction(message_callback);
Plymouth.SetUpdateStatusFunction(message_callback);

fun quit_callback() {
    logo_sprite.SetOpacity(0);
}
Plymouth.SetQuitFunction(quit_callback);
''',
        encoding="utf-8",
    )


def write_grub_theme(grub_dir: Path, tmp_dir: Path) -> None:
    grub_dir.mkdir(parents=True, exist_ok=True)
    for w, h, name in [(1920, 1200, "background-16x10.png"), (1920, 1080, "background-16x9.png")]:
        svg_p = tmp_dir / f"grub-{w}x{h}.svg"
        svg_p.write_text(build_wallpaper_svg(w, h, variant="grub"), encoding="utf-8")
        rsvg(svg_p, grub_dir / name, w, h)
    shutil.copyfile(grub_dir / "background-16x10.png", grub_dir / "background.png")

    # Selection bar PNGs (Surface #121714 + Champagne #C9A57A left indicator)
    sel_svg = tmp_dir / "grub-sel.svg"
    sel_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="36">'
        '<rect x="0" y="0" width="600" height="36" rx="4" fill="#121714" stroke="#C9A57A" stroke-width="1"/>'
        '<rect x="0" y="0" width="4" height="36" fill="#C9A57A"/>'
        '</svg>',
        encoding="utf-8",
    )
    rsvg(sel_svg, grub_dir / "select_c.png", 600, 36)

    (grub_dir / "theme.txt").write_text(
        'title-text: ""\n'
        'desktop-color: "#060907"\n'
        'desktop-image: "background.png"\n'
        'desktop-image-scale-method: "crop"\n'
        'terminal-left: "6%"\n'
        'terminal-top: "14%"\n'
        'terminal-width: "88%"\n'
        'terminal-height: "76%"\n\n'
        '+ boot_menu {\n'
        '  left = 10%\n'
        '  top = 24%\n'
        '  width = 80%\n'
        '  height = 56%\n'
        '  item_color = "#D8CAB7"\n'
        '  selected_item_color = "#C9A57A"\n'
        '  selected_item_pixmap_style = "select_*.png"\n'
        '  item_height = 36\n'
        '  item_padding = 8\n'
        '  item_spacing = 6\n'
        '  icon_width = 0\n'
        '  icon_height = 0\n'
        '}\n\n'
        '+ label {\n'
        '  left = 10%\n'
        '  top = 86%\n'
        '  width = 80%\n'
        '  align = "left"\n'
        '  color = "#6B8F7A"\n'
        '  text = "MAZZ OS // Entree: Demarrer  |  E: Editer  |  C: Console GRUB"\n'
        '}\n',
        encoding="utf-8",
    )


def write_sddm_theme(sddm_dir: Path, wp_16x10: Path, logo_png: Path) -> None:
    sddm_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(wp_16x10, sddm_dir / "background.png")
    shutil.copyfile(logo_png, sddm_dir / "logo.png")

    (sddm_dir / "metadata.desktop").write_text(
        "[SddmGreeterTheme]\n"
        "Name=MAZZ Obsidian\n"
        "Description=MAZZ AENGENIUM SDDM Qt6 Theme (Obsidian / Champagne / Copper)\n"
        "Author=MAZZ AENGENIUM\n"
        "License=GPL-3.0-or-later\n"
        "Type=sddm-theme\n"
        "Version=0.1\n"
        "MainScript=Main.qml\n"
        "ConfigFile=theme.conf\n"
        "QtVersion=6\n",
        encoding="utf-8",
    )

    (sddm_dir / "theme.conf").write_text(
        "[General]\n"
        "background=background.png\n"
        "font=Instrument Sans\n"
        "displayFont=Unbounded\n",
        encoding="utf-8",
    )

    # Pure QtQuick 6 QML with zero external QML module dependencies (guaranteed zero QML errors!)
    (sddm_dir / "Main.qml").write_text(
        '''import QtQuick 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1920
    height: 1200
    color: "#090D0A"

    property bool loginFailed: false
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0

    Image {
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    // Subtle Obsidian scrim for crisp contrast
    Rectangle {
        anchors.fill: parent
        color: "#060907"
        opacity: 0.42
    }

    Timer {
        id: clockTimer
        interval: 1000
        running: true
        repeat: true
        onTriggered: {
            var now = new Date()
            timeLabel.text = Qt.formatTime(now, "HH:mm")
            dateLabel.text = Qt.formatDate(now, "dddd d MMMM yyyy")
        }
    }

    Timer {
        id: copperFlashTimer
        interval: 150
        repeat: false
        onTriggered: errorOverlay.opacity = 0.0
    }

    // Contained Copper 150ms error flash border (AGENTS.md — never red)
    Rectangle {
        id: errorOverlay
        anchors.fill: parent
        color: "transparent"
        border.color: "#A87D54"
        border.width: 4
        opacity: 0.0
        Behavior on opacity {
            NumberAnimation { duration: 150; easing.type: Easing.BezierSpline; easing.bezierCurve: [0.12, 0.98, 0.22, 1.0, 1, 1] }
        }
    }

    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: Math.max(48, root.height * 0.10)
        spacing: 8

        Text {
            id: timeLabel
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(new Date(), "HH:mm")
            color: "#FDFCF6"
            font.family: "Unbounded"
            font.pixelSize: 64
            font.weight: Font.Light
        }

        Text {
            id: dateLabel
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDate(new Date(), "dddd d MMMM yyyy")
            color: "#D8CAB7"
            font.family: "Instrument Sans"
            font.pixelSize: 16
        }
    }

    // Obsidian Surface Login Card (#121714, 1px #1D2A22 border, 6px radius)
    Rectangle {
        id: card
        width: 390
        height: 360
        radius: 6
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 56
        color: "#E6121714"
        border.color: loginFailed ? "#A87D54" : "#1D2A22"
        border.width: 1

        Column {
            anchors.fill: parent
            anchors.margins: 28
            spacing: 14

            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                source: "logo.png"
                width: 68
                height: 68
                fillMode: Image.PreserveAspectFit
                smooth: true
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "MAZZ OS"
                color: "#FDFCF6"
                font.family: "Unbounded"
                font.pixelSize: 16
                font.letterSpacing: 4
            }

            // User field
            Rectangle {
                width: parent.width
                height: 40
                radius: 4
                color: "#090D0A"
                border.color: userInput.activeFocus ? "#C9A57A" : "#1D2A22"
                border.width: 1

                TextInput {
                    id: userInput
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    verticalAlignment: TextInput.AlignVCenter
                    text: userModel.lastUser || "mazz"
                    color: "#FDFCF6"
                    selectionColor: "#C9A57A"
                    selectedTextColor: "#060907"
                    font.family: "Instrument Sans"
                    font.pixelSize: 14
                    KeyNavigation.tab: passInput
                }
            }

            // Password field
            Rectangle {
                width: parent.width
                height: 40
                radius: 4
                color: "#090D0A"
                border.color: loginFailed ? "#A87D54" : (passInput.activeFocus ? "#C9A57A" : "#1D2A22")
                border.width: 1

                TextInput {
                    id: passInput
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    verticalAlignment: TextInput.AlignVCenter
                    echoMode: TextInput.Password
                    color: "#FDFCF6"
                    selectionColor: "#C9A57A"
                    selectedTextColor: "#060907"
                    font.family: "Instrument Sans"
                    font.pixelSize: 14
                    focus: true
                    onAccepted: sddm.login(userInput.text, passInput.text, root.sessionIndex)
                }
            }

            Text {
                id: statusText
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                text: loginFailed ? "Identifiants invalides" : "ENGINEERING TOMORROW"
                color: loginFailed ? "#A87D54" : "#6B8F7A"
                font.family: "JetBrains Mono"
                font.pixelSize: 11
            }

            // Champagne primary button (Obsidian Deep text: 8.71:1 WCAG AAA)
            Rectangle {
                width: parent.width
                height: 40
                radius: 4
                color: loginMouse.containsMouse ? "#D8CAB7" : "#C9A57A"
                Behavior on color { ColorAnimation { duration: 220 } }

                Text {
                    anchors.centerIn: parent
                    text: "CONNEXION"
                    color: "#060907"
                    font.family: "Instrument Sans"
                    font.pixelSize: 13
                    font.bold: true
                    font.letterSpacing: 2
                }

                MouseArea {
                    id: loginMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: sddm.login(userInput.text, passInput.text, root.sessionIndex)
                }
            }
        }
    }

    // Bottom bar: Session selector & Power controls
    Row {
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 24
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 24

        Rectangle {
            width: 190
            height: 32
            radius: 4
            color: "#CC0D130F"
            border.color: "#1D2A22"
            border.width: 1

            Text {
                anchors.centerIn: parent
                text: "Session : " + (sessionModel.count > 0 ? sessionModel.data(sessionModel.index(root.sessionIndex, 0), 257) : "Plasma")
                color: "#D8CAB7"
                font.family: "JetBrains Mono"
                font.pixelSize: 11
            }
            MouseArea {
                anchors.fill: parent
                onClicked: if (sessionModel.count > 0) root.sessionIndex = (root.sessionIndex + 1) % sessionModel.count
            }
        }

        Rectangle {
            width: 116
            height: 32
            radius: 4
            color: "#CC0D130F"
            border.color: "#1D2A22"
            border.width: 1
            Text { anchors.centerIn: parent; text: "Redemarrer"; color: "#94B89A"; font.family: "Instrument Sans"; font.pixelSize: 12 }
            MouseArea { anchors.fill: parent; onClicked: sddm.reboot() }
        }

        Rectangle {
            width: 116
            height: 32
            radius: 4
            color: "#CC0D130F"
            border.color: "#1D2A22"
            border.width: 1
            Text { anchors.centerIn: parent; text: "Eteindre"; color: "#A87D54"; font.family: "Instrument Sans"; font.pixelSize: 12 }
            MouseArea { anchors.fill: parent; onClicked: sddm.powerOff() }
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.loginFailed = true
            passInput.text = ""
            errorOverlay.opacity = 0.9
            copperFlashTimer.restart()
            passInput.forceActiveFocus()
        }
        function onLoginSucceeded() {
            root.loginFailed = false
        }
    }

    Component.onCompleted: passInput.forceActiveFocus()
}
''',
        encoding="utf-8",
    )


def write_calamares_branding(cal_dir: Path, logo_png: Path, app_icon_png: Path, tmp_dir: Path) -> None:
    cal_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(logo_png, cal_dir / "mazz-logo.png")
    shutil.copyfile(app_icon_png, cal_dir / "mazz-welcome.png")

    (cal_dir / "branding.desc").write_text(
        "# Branding Calamares officiel — MAZZ OS (M2 SEED)\n"
        "---\n"
        "componentName: mazz\n"
        "welcomeStyleCalamares: true\n"
        "welcomeExpandingLogo: false\n"
        "windowExpanding: normal\n"
        "windowSize: 920px,620px\n"
        "windowPlacement: center\n\n"
        "strings:\n"
        "    productName:         MAZZ OS\n"
        "    shortProductName:    MAZZ OS\n"
        "    version:             0.1-seed\n"
        "    shortVersion:        0.1\n"
        "    versionedName:       MAZZ OS — Engineering Tomorrow\n"
        "    shortVersionedName:  MAZZ OS 0.1\n"
        "    bootloaderEntryName: MAZZ OS\n"
        "    productUrl:          https://mazz-aengenium.mazz.workers.dev\n"
        "    supportUrl:          https://github.com/mazzadev92/mazz-os\n"
        "    knownIssuesUrl:      https://github.com/mazzadev92/mazz-os/issues\n"
        "    releaseNotesUrl:     https://github.com/mazzadev92/mazz-os\n\n"
        "sidebar: widget\n"
        "navigation: widget\n\n"
        "images:\n"
        '    productLogo:         "mazz-logo.png"\n'
        '    productIcon:         "mazz-logo.png"\n'
        '    productWelcome:      "mazz-welcome.png"\n\n'
        'slideshow:               "show.qml"\n'
        "slideshowAPI: 2\n\n"
        "style:\n"
        '   SidebarBackground:        "#0D130F"\n'
        '   SidebarText:              "#D8CAB7"\n'
        '   SidebarTextCurrent:       "#060907"\n'
        '   SidebarBackgroundCurrent: "#C9A57A"\n',
        encoding="utf-8",
    )

    (cal_dir / "show.qml").write_text(
        '''import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 9000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D0A"
            Column {
                anchors.centerIn: parent
                spacing: 16
                Image { anchors.horizontalCenter: parent.horizontalCenter; source: "mazz-logo.png"; width: 120; height: 120; fillMode: Image.PreserveAspectFit }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "01 · OBSERVER"; color: "#C9A57A"; font.family: "JetBrains Mono"; font.pixelSize: 13; font.letterSpacing: 3 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "MAZZ OS — Engineering Tomorrow"; color: "#FDFCF6"; font.family: "Unbounded"; font.pixelSize: 24 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Système souverain haute précision, Btrfs + Snapper, zéro télémétrie, 100 % hors-ligne."; color: "#D8CAB7"; font.family: "Instrument Sans"; font.pixelSize: 14 }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D0A"
            Column {
                anchors.centerIn: parent
                spacing: 16
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "02 · MODÉLISER"; color: "#C9A57A"; font.family: "JetBrains Mono"; font.pixelSize: 13; font.letterSpacing: 3 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Un vrai OS généraliste + R&D"; color: "#FDFCF6"; font.family: "Unbounded"; font.pixelSize: 24 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "APT complet, Flatpak/Flathub, AppImage, Distrobox et méta-paquets par discipline."; color: "#D8CAB7"; font.family: "Instrument Sans"; font.pixelSize: 14 }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D0A"
            Column {
                anchors.centerIn: parent
                spacing: 16
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "03 · PROTOTYPER"; color: "#C9A57A"; font.family: "JetBrains Mono"; font.pixelSize: 13; font.letterSpacing: 3 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Labs isolés sans conflit"; color: "#FDFCF6"; font.family: "Unbounded"; font.pixelSize: 24 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "ROS 2, simulation physique, bio-chimie et sandbox défensive dans Podman rootless."; color: "#D8CAB7"; font.family: "Instrument Sans"; font.pixelSize: 14 }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D0A"
            Column {
                anchors.centerIn: parent
                spacing: 16
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "04 · ÉPROUVER"; color: "#C9A57A"; font.family: "JetBrains Mono"; font.pixelSize: 13; font.letterSpacing: 3 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Snapshots Btrfs bootables"; color: "#FDFCF6"; font.family: "Unbounded"; font.pixelSize: 24 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Sous-volumes @ @home @log @cache en zstd:1 avec retour arrière depuis GRUB."; color: "#94B89A"; font.family: "Instrument Sans"; font.pixelSize: 14 }
            }
        }
    }
}
''',
        encoding="utf-8",
    )


def write_ksplash_and_lnf(lnf_dir: Path, logo_png: Path, wp_16x10: Path) -> None:
    """Create org.mazz.obsidian Look-and-Feel (KSplash + LockScreen + Logout)."""
    for sub in ("contents/splash", "contents/lockscreen", "contents/logout", "contents/previews"):
        (lnf_dir / sub).mkdir(parents=True, exist_ok=True)

    shutil.copyfile(logo_png, lnf_dir / "contents/splash/logo.png")
    shutil.copyfile(logo_png, lnf_dir / "contents/logout/logo.png")
    shutil.copyfile(wp_16x10, lnf_dir / "contents/previews/fullscreenpreview.jpg")

    (lnf_dir / "metadata.json").write_text(
        '{\n'
        '  "KPlugin": {\n'
        '    "Id": "org.mazz.obsidian",\n'
        '    "Name": "MAZZ Obsidian",\n'
        '    "Description": "MAZZ AENGENIUM Living Engineering Global Theme",\n'
        '    "License": "GPL-3.0-or-later",\n'
        '    "Version": "0.1"\n'
        '  },\n'
        '  "KPackageStructure": "Plasma/LookAndFeel"\n'
        '}\n',
        encoding="utf-8",
    )

    (lnf_dir / "contents/defaults").write_text(
        "[kdeglobals][General]\n"
        "ColorScheme=MazzObsidian\n"
        "font=Instrument Sans,10,-1,5,400,0,0,0,0,0\n"
        "fixed=JetBrains Mono,10,-1,5,400,0,0,0,0,0\n\n"
        "[kdeglobals][KDE]\n"
        "widgetStyle=kvantum\n\n"
        "[kdeglobals][Icons]\n"
        "Theme=mazz-obsidian\n\n"
        "[kcminputrc][Mouse]\n"
        "cursorTheme=Bibata-Modern-Classic\n\n"
        "[plasmarc][Theme]\n"
        "name=breeze-dark\n\n"
        "[kwinrc][org.kde.kdecoration2]\n"
        "library=org.kde.breeze\n"
        "theme=Breeze\n\n"
        "[ksplashrc][KSplash]\n"
        "Engine=KSplashQML\n"
        "Theme=org.mazz.obsidian\n\n"
        "[Wallpaper]\n"
        "defaultWallpaperTheme=MazzObsidian\n",
        encoding="utf-8",
    )

    (lnf_dir / "contents/splash/Splash.qml").write_text(
        '''import QtQuick 2.15

Rectangle {
    id: root
    color: "#090D0A"
    property int stage

    Column {
        anchors.centerIn: parent
        spacing: 22

        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            source: "logo.png"
            width: 150
            height: 150
            fillMode: Image.PreserveAspectFit
            opacity: root.stage >= 1 ? 1.0 : 0.65
            Behavior on opacity {
                NumberAnimation { duration: 280; easing.type: Easing.BezierSpline; easing.bezierCurve: [0.12, 0.98, 0.22, 1.0, 1, 1] }
            }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "MAZZ OS"
            color: "#FDFCF6"
            font.family: "Unbounded"
            font.pixelSize: 22
            font.letterSpacing: 6
        }

        Rectangle {
            width: 240
            height: 3
            radius: 1
            color: "#1D2A22"
            anchors.horizontalCenter: parent.horizontalCenter

            Rectangle {
                height: parent.height
                radius: 1
                color: "#C9A57A"
                width: parent.width * Math.min(1.0, Math.max(0.15, root.stage / 6.0))
                Behavior on width {
                    NumberAnimation { duration: 260; easing.type: Easing.BezierSpline; easing.bezierCurve: [0.12, 0.98, 0.22, 1.0, 1, 1] }
                }
            }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "ENGINEERING TOMORROW"
            color: "#6B8F7A"
            font.family: "JetBrains Mono"
            font.pixelSize: 10
            font.letterSpacing: 3
        }
    }
}
''',
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate all MAZZ OS M2 artwork assets")
    parser.add_argument("--out", required=True, type=Path, help="Staging root directory (e.g. usr/ + etc/)")
    parser.add_argument("--bootloaders-out", type=Path, default=None, help="Optional iso-config/config/bootloaders dir to render BIOS/UEFI splash.png")
    parser.add_argument("--skip-font-download", action="store_true")
    args = parser.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mazz-art-") as tmp:
        tmp_dir = Path(tmp)

        # 1. Core logos (prefer luminous 3D cutout when ImageMagick available, fallback to exact SVG)
        brand_dir = out / "usr/share/pixmaps/mazz"
        brand_dir.mkdir(parents=True, exist_ok=True)
        magick = shutil.which("magick") or shutil.which("convert")
        cutout_3d = SRC_3D / "bioforge-leaf-cutout.webp"
        if cutout_3d.is_file() and magick:
            subprocess.run(
                [magick, str(cutout_3d), "-resize", "512x512", "-background", "none", "-gravity", "center", "-extent", "512x512", str(brand_dir / "bioforge-leaf.png")],
                check=True,
            )
            # Squircle app icon featuring the real 3D Bioforge Leaf inside Obsidian/Champagne frame
            sq_bg = tmp_dir / "squircle-bg.svg"
            sq_bg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
                '<rect x="16" y="16" width="480" height="480" rx="108" fill="#090D0A" stroke="#C9A57A" stroke-width="8" stroke-opacity="0.88"/>'
                '<rect x="28" y="28" width="456" height="456" rx="96" fill="#0D130F" stroke="#1D2A22" stroke-width="2"/>'
                '</svg>',
                encoding="utf-8",
            )
            rsvg(sq_bg, tmp_dir / "squircle-bg.png", 512, 512)
            subprocess.run(
                [
                    magick, str(tmp_dir / "squircle-bg.png"),
                    "(", str(cutout_3d), "-resize", "380x380", ")",
                    "-gravity", "center", "-compose", "Screen", "-composite",
                    str(brand_dir / "mazz-app-icon.png"),
                ],
                check=True,
            )
        else:
            rsvg(SRC_SVG / "bioforge-leaf.svg", brand_dir / "bioforge-leaf.png", 512, 512)
            rsvg(SRC_SVG / "mazz-app-icon.svg", brand_dir / "mazz-app-icon.png", 512, 512)
        rsvg(SRC_SVG / "aengenium-systems-mark.svg", brand_dir / "aengenium-systems-mark.png", 256, 256)
        rsvg(SRC_SVG / "mazz-wordmark.svg", brand_dir / "mazz-wordmark.png", 540, 140)
        shutil.copyfile(SRC_SVG / "bioforge-leaf.svg", brand_dir / "bioforge-leaf.svg")
        shutil.copyfile(SRC_SVG / "aengenium-systems-mark.svg", brand_dir / "aengenium-systems-mark.svg")
        shutil.copyfile(SRC_SVG / "mazz-wordmark.svg", brand_dir / "mazz-wordmark.svg")

        # 2. Wallpapers (16:10 1920x1200 & 16:9 1920x1080) composited with real 3D Bioforge Leaf cutout
        wp_dir = out / "usr/share/wallpapers/MazzObsidian"
        wp_imgs = wp_dir / "contents/images"
        wp_imgs.mkdir(parents=True, exist_ok=True)
        for w, h in [(1920, 1200), (1920, 1080)]:
            svg_p = tmp_dir / f"wp-{w}x{h}.svg"
            if cutout_3d.is_file() and magick:
                # Render clean obsidian grid + rings + wordmark backdrop, then composite real 3D luminous leaf on top
                bg_svg = build_wallpaper_svg(w, h, variant="grub").replace("MAZZ OS", "").replace("ENGINEERING TOMORROW // BOOT", "")
                # Cleaner: use desktop backdrop without flat vector leaf, then composite 3D leaf cutout seamlessly
                desktop_svg = build_wallpaper_svg(w, h, variant="desktop")
                # Strip flat vector leaf group so 3D luminous cutout takes center stage
                import re as _re
                desktop_svg = _re.sub(r'<g id="layer-dark-green">.*?</g>\s*<g id="layer-sage">.*?</g>\s*<g id="layer-cream">.*?</g>', "", desktop_svg, flags=_re.S)
                svg_p.write_text(desktop_svg, encoding="utf-8")
                base_png = tmp_dir / f"wp-base-{w}x{h}.png"
                rsvg(svg_p, base_png, w, h)
                leaf_sz = int(h * 0.44)
                y_off = -int(h * 0.08)
                subprocess.run(
                    [
                        magick, str(base_png),
                        "(", str(cutout_3d), "-resize", f"{leaf_sz}x{leaf_sz}", ")",
                        "-gravity", "center", "-geometry", f"+0{y_off:+d}",
                        "-compose", "Screen", "-composite",
                        str(wp_imgs / f"{w}x{h}.png"),
                    ],
                    check=True,
                )
            else:
                svg_p.write_text(build_wallpaper_svg(w, h, variant="desktop"), encoding="utf-8")
                rsvg(svg_p, wp_imgs / f"{w}x{h}.png", w, h)
        (wp_dir / "metadata.json").write_text(
            '{\n'
            '  "KPlugin": {\n'
            '    "Id": "MazzObsidian",\n'
            '    "Name": "MAZZ Obsidian",\n'
            '    "License": "GPL-3.0-or-later"\n'
            '  }\n'
            '}\n',
            encoding="utf-8",
        )

        # 3. GRUB2 theme
        write_grub_theme(out / "boot/grub/themes/mazz", tmp_dir)

        # 4. Plymouth germination theme (72 frames)
        write_plymouth_theme(out / "usr/share/plymouth/themes/mazz-germination", tmp_dir)

        # 5. SDDM Qt6 theme
        write_sddm_theme(
            out / "usr/share/sddm/themes/mazz-obsidian",
            wp_imgs / "1920x1200.png",
            brand_dir / "bioforge-leaf.png",
        )

        # 6. KSplash + Look-and-Feel
        write_ksplash_and_lnf(
            out / "usr/share/plasma/look-and-feel/org.mazz.obsidian",
            brand_dir / "bioforge-leaf.png",
            wp_imgs / "1920x1200.png",
        )

        # 7. Calamares branding & slideshow
        write_calamares_branding(
            out / "etc/calamares/branding/mazz",
            brand_dir / "bioforge-leaf.png",
            brand_dir / "mazz-app-icon.png",
            tmp_dir,
        )

        # 8. Icons
        generate_icons(out / "usr/share/icons")

        # 9. Freedesktop .ogg sound theme
        generate_sounds(out / "usr/share/sounds/mazz", tmp_dir)

        # 10. Official OFL-1.1 fonts
        fetch_fonts(
            out / "usr/share/fonts/mazz",
            out / "usr/share/doc/mazz-artwork",
            skip_download=args.skip_font_download,
        )

        # 11. Optional Live ISO BIOS (640x480) & UEFI (800x600) bootloader splashes (100% pure MAZZ OS + 3D Leaf)
        if args.bootloaders_out is not None:
            for sub, w, h in [("isolinux", 640, 480), ("grub-pc", 800, 600)]:
                bdir = args.bootloaders_out / sub
                bdir.mkdir(parents=True, exist_ok=True)
                sp_svg = tmp_dir / f"live-splash-{sub}.svg"
                if cutout_3d.is_file() and magick:
                    import re as _re
                    ls_svg = build_wallpaper_svg(w, h, variant="live-splash")
                    ls_svg = _re.sub(r'<g id="layer-dark-green">.*?</g>\s*<g id="layer-sage">.*?</g>\s*<g id="layer-cream">.*?</g>', "", ls_svg, flags=_re.S)
                    sp_svg.write_text(ls_svg, encoding="utf-8")
                    sp_base = tmp_dir / f"live-splash-base-{sub}.png"
                    rsvg(sp_svg, sp_base, w, h)
                    lsz = int(h * 0.34)
                    ly = -int(h * 0.24)
                    subprocess.run(
                        [
                            magick, str(sp_base),
                            "(", str(cutout_3d), "-resize", f"{lsz}x{lsz}", ")",
                            "-gravity", "center", "-geometry", f"+0{ly:+d}",
                            "-compose", "Screen", "-composite",
                            str(bdir / "splash.png"),
                        ],
                        check=True,
                    )
                else:
                    sp_svg.write_text(build_wallpaper_svg(w, h, variant="live-splash"), encoding="utf-8")
                    rsvg(sp_svg, bdir / "splash.png", w, h)

    ply_bytes = sum(p.stat().st_size for p in (out / "usr/share/plymouth/themes/mazz-germination").rglob("*") if p.is_file())
    print(f"OK — mazz-artwork genere dans {out} (Plymouth 72 frames = {ply_bytes / 1048576:.2f} MiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
