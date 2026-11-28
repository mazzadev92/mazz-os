#!/usr/bin/env python3
"""One-time read-only extraction of exact SVG brand masters from source folders."""

from __future__ import annotations

import json
import pathlib
import re

OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / "packages" / "mazz-artwork" / "src-svg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Exact hexagonal monogram SVG (read-only)
hex_src = pathlib.Path(r"D:\AENGENIUM website\public\brand\aengenium-systems-mark.svg").read_text(encoding="utf-8")
(OUT_DIR / "aengenium-systems-mark.svg").write_text(hex_src.replace("\r\n", "\n"), encoding="utf-8", newline="\n")

# 2. Exact Bioforge Leaf paths from paths.ts (read-only)
paths_ts = pathlib.Path(r"D:\Mazz Laef\src\assets\paths.ts").read_text(encoding="utf-8")


def extract_array(name: str) -> list[dict[str, str]]:
    match = re.search(rf"export const {name}: PathData\[\] = (\[.*?\]);", paths_ts, re.S)
    if not match:
        raise ValueError(f"Array not found: {name}")
    return json.loads(match.group(1))


cream = extract_array("CREAM_PATHS")
sage = extract_array("SAGE_PATHS")
dark_green = extract_array("DARK_GREEN_PATHS")


def make_bioforge_svg(squircle: bool = False) -> str:
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="120 20 1014 1170" fill="none">',
        "  <defs>",
        '    <radialGradient id="mazz-core-glow" cx="50%" cy="54%" r="48%">',
        '      <stop offset="0%" stop-color="#C9A57A" stop-opacity="0.38"/>',
        '      <stop offset="55%" stop-color="#123C2C" stop-opacity="0.28"/>',
        '      <stop offset="100%" stop-color="#090D0A" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <linearGradient id="mazz-cream" x1="0%" y1="0%" x2="100%" y2="100%">',
        '      <stop offset="0%" stop-color="#FDFCF6"/>',
        '      <stop offset="55%" stop-color="#D8CAB7"/>',
        '      <stop offset="100%" stop-color="#C9A57A"/>',
        "    </linearGradient>",
        '    <linearGradient id="mazz-sage" x1="0%" y1="100%" x2="100%" y2="0%">',
        '      <stop offset="0%" stop-color="#6B8F7A"/>',
        '      <stop offset="100%" stop-color="#94B89A"/>',
        "    </linearGradient>",
        '    <linearGradient id="mazz-forest" x1="0%" y1="0%" x2="100%" y2="100%">',
        '      <stop offset="0%" stop-color="#2F674A"/>',
        '      <stop offset="100%" stop-color="#123C2C"/>',
        "    </linearGradient>",
        "  </defs>",
    ]
    if squircle:
        lines.extend([
            '  <rect x="148" y="48" width="958" height="1114" rx="220" fill="#090D0A" stroke="#C9A57A" stroke-width="16" stroke-opacity="0.85"/>',
            '  <rect x="176" y="76" width="902" height="1058" rx="196" fill="url(#mazz-core-glow)" stroke="#1D2A22" stroke-width="6"/>',
            '  <g transform="translate(627,605) scale(0.76) translate(-627,-605)">',
        ])
    else:
        lines.append("  <g>")
    lines.append('    <g id="layer-dark-green">')
    for p in dark_green:
        lines.append(f'      <path id="{p["id"]}" d="{p["d"]}" fill="url(#mazz-forest)"/>')
    lines.append("    </g>")
    lines.append('    <g id="layer-sage">')
    for p in sage:
        lines.append(f'      <path id="{p["id"]}" d="{p["d"]}" fill="url(#mazz-sage)"/>')
    lines.append("    </g>")
    lines.append('    <g id="layer-cream">')
    for p in cream:
        lines.append(f'      <path id="{p["id"]}" d="{p["d"]}" fill="url(#mazz-cream)"/>')
    lines.append("    </g>")
    lines.append("  </g>")
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


(OUT_DIR / "bioforge-leaf.svg").write_text(make_bioforge_svg(squircle=False), encoding="utf-8", newline="\n")
(OUT_DIR / "mazz-app-icon.svg").write_text(make_bioforge_svg(squircle=True), encoding="utf-8", newline="\n")

wordmark_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 140" fill="none">
  <defs>
    <linearGradient id="mazz-wm" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FDFCF6"/>
      <stop offset="55%" stop-color="#FDFCF6"/>
      <stop offset="100%" stop-color="#D8CAB7"/>
    </linearGradient>
  </defs>
  <path d="M 30 110 L 30 46 C 30 26, 46 16, 68 16 C 88 16, 102 26, 110 44 C 118 26, 134 16, 154 16 C 176 16, 192 28, 192 48 L 192 110 L 168 110 L 168 52 C 168 40, 160 34, 146 34 C 132 34, 122 42, 122 56 L 122 110 L 98 110 L 98 52 C 98 40, 90 34, 76 34 C 62 34, 54 42, 54 56 L 54 110 Z" fill="url(#mazz-wm)"/>
  <path d="M 215 64 C 215 34, 238 16, 272 16 C 306 16, 328 34, 328 62 L 328 110 L 306 110 L 306 96 C 298 106, 284 112, 268 112 C 238 112, 218 94, 218 70 C 218 46, 238 34, 270 34 L 304 34 L 304 60 C 304 80, 292 92, 272 92 C 254 92, 242 82, 242 70 C 242 58, 252 50, 272 50 L 290 50 L 290 44 C 286 36, 278 32, 268 32 C 250 32, 238 42, 238 56 Z" fill="url(#mazz-wm)"/>
  <path d="M 350 20 L 426 20 L 426 38 L 382 92 L 428 92 L 428 110 L 348 110 L 348 94 L 392 38 L 350 38 Z" fill="url(#mazz-wm)"/>
  <path d="M 444 20 L 520 20 L 520 38 L 476 92 L 522 92 L 522 110 L 442 110 L 442 94 L 486 38 L 444 38 Z" fill="url(#mazz-wm)"/>
</svg>
"""
(OUT_DIR / "mazz-wordmark.svg").write_text(wordmark_svg, encoding="utf-8", newline="\n")

for f in sorted(OUT_DIR.glob("*.svg")):
    print(f"{f.name:30s} {f.stat().st_size:7d} bytes")
