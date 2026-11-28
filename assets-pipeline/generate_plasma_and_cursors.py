#!/usr/bin/env python3
"""MAZZ OS — Bespoke Plasma 6 SVG Theme, Aurorae Decoration, Icon Set,
Xcursor Binary Generator, and MAZZ Launcher Plasmoid (Avenant 4).

Strictly adheres to docs/DESIGN_SYSTEM.md tokens:
  Obsidian Deep #060907 | Obsidian #090D0A | Raised #0D130F | Surface #121714
  Border #1D2A22 | Forest #123C2C | Living Green #2F674A | Eucalyptus #6B8F7A
  Sage #94B89A | Champagne #C9A57A | Warm Stone #D8CAB7 | Ivory #FDFCF6
  Copper #A87D54 (never bright red, never neon)
"""

from __future__ import annotations

import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_SVG = ROOT / "packages" / "mazz-artwork" / "src-svg"


def rsvg(svg_path: Path, png_path: Path, width: int, height: int) -> None:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height), str(svg_path), "-o", str(png_path)],
        check=True,
    )


# ---------------------------------------------------------------------------
# Minimal PNG RGBA reader (stdlib only) + Xcursor v1.0 binary encoder
# ---------------------------------------------------------------------------
def read_png_rgba(path: Path) -> tuple[int, int, bytes]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG: {path}")
    pos = 8
    width = height = bit_depth = color_type = 0
    idat = bytearray()
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        cdata = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", cdata)
        elif ctype == b"IDAT":
            idat.extend(cdata)
        elif ctype == b"IEND":
            break
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(f"Unsupported PNG format ({bit_depth}, {color_type}) in {path}")
    bpp = 4 if color_type == 6 else 3
    raw = zlib.decompress(bytes(idat))
    stride = width * bpp
    out = bytearray(width * height * 4)
    prev_row = bytearray(stride)

    def paeth(a: int, b: int, c: int) -> int:
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        if pa <= pb and pa <= pc:
            return a
        return b if pb <= pc else c

    idx = 0
    for y in range(height):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx : idx + stride])
        idx += stride
        for i in range(stride):
            left = row[i - bpp] if i >= bpp else 0
            up = prev_row[i]
            up_left = prev_row[i - bpp] if i >= bpp else 0
            if ftype == 1:
                row[i] = (row[i] + left) & 0xFF
            elif ftype == 2:
                row[i] = (row[i] + up) & 0xFF
            elif ftype == 3:
                row[i] = (row[i] + ((left + up) >> 1)) & 0xFF
            elif ftype == 4:
                row[i] = (row[i] + paeth(left, up, up_left)) & 0xFF
        prev_row = row
        dst = y * width * 4
        if bpp == 4:
            out[dst : dst + width * 4] = row
        else:
            for x in range(width):
                out[dst + x * 4 + 0] = row[x * 3 + 0]
                out[dst + x * 4 + 1] = row[x * 3 + 1]
                out[dst + x * 4 + 2] = row[x * 3 + 2]
                out[dst + x * 4 + 3] = 255
    return width, height, bytes(out)


def write_xcursor(dest: Path, images: list[tuple[int, int, int, int, bytes]]) -> None:
    """Write an Xcursor v1.0 binary file from [(size, xhot, yhot, delay_ms, rgba_bytes), ...]."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    ntoc = len(images)
    header_size = 16
    toc_size = ntoc * 12
    chunk_offset = header_size + toc_size

    toc_entries = bytearray()
    chunks = bytearray()
    for sz, xhot, yhot, delay, rgba in images:
        # Premultiplied ARGB little-endian pixels (Xcursor spec 0xfffd0002)
        pixels = bytearray(sz * sz * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            if a == 0:
                pr = pg = pb = 0
            elif a == 255:
                pr, pg, pb = r, g, b
            else:
                pr = (r * a + 127) // 255
                pg = (g * a + 127) // 255
                pb = (b * a + 127) // 255
            pixels[i + 0] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a
        # Image chunk header = 36 bytes
        chunk_hdr = struct.pack(
            "<9I",
            36,          # header size
            0xFFFD0002,  # XCURSOR_IMAGE_TYPE
            sz,          # nominal size subtype
            1,           # image version
            sz,          # width
            sz,          # height
            xhot,        # xhot
            yhot,        # yhot
            delay,       # delay ms
        )
        toc_entries.extend(struct.pack("<3I", 0xFFFD0002, sz, chunk_offset))
        chunks.extend(chunk_hdr)
        chunks.extend(pixels)
        chunk_offset += len(chunk_hdr) + len(pixels)

    file_hdr = struct.pack("<4s3I", b"Xcur", header_size, 0x00010000, ntoc)
    dest.write_bytes(file_hdr + bytes(toc_entries) + bytes(chunks))


# ---------------------------------------------------------------------------
# Layer 6 — Bespoke MAZZ Obsidian Cursor Theme (24 / 32 / 48 / 64 px)
# ---------------------------------------------------------------------------
def generate_cursors(icons_root: Path, tmp_dir: Path) -> None:
    cdir = icons_root / "MazzObsidian-Cursors"
    cur_bin = cdir / "cursors"
    cur_bin.mkdir(parents=True, exist_ok=True)

    # All SVGs drawn on a 32x32 viewBox with hotspot normalized to 32x32
    cursor_defs: dict[str, tuple[str, int, int, list[str]]] = {
        "default": (
            '<path d="M5 3L5 25L10.5 19.5L15 28L18.2 26.5L13.8 18L21.5 18Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.6" stroke-linejoin="round"/>'
            '<path d="M7.4 7.4L7.4 16.5L11.6 14.5Z" fill="#C9A57A"/>',
            5, 3,
            ["left_ptr", "arrow", "top_left_arrow", "dnd-none", "dnd-move"],
        ),
        "pointer": (
            '<path d="M13 4C11.8 4 11 4.9 11 6V16L8.8 14.3C7.9 13.6 6.6 13.8 6 14.7C5.5 15.5 5.7 16.6 6.4 17.3L12.2 24.4C13.3 25.7 14.8 26.5 16.6 26.5H20.5C23.5 26.5 26 24 26 21V14.5C26 13.4 25.1 12.5 24 12.5C23.3 12.5 22.7 12.8 22.4 13.3C22.1 12.3 21.2 11.6 20.1 11.6C19.4 11.6 18.8 11.9 18.4 12.4C18 11.5 17.1 10.9 16 10.9C15.6 10.9 15.3 11 15 11.1V6C15 4.9 14.1 4 13 4Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.6" stroke-linejoin="round"/>'
            '<circle cx="13" cy="7.5" r="1.4" fill="#C9A57A"/>',
            13, 4,
            ["hand", "hand1", "hand2", "pointing_hand", "grab", "openhand"],
        ),
        "text": (
            '<path d="M11 5H21M11 27H21M16 5V27" stroke="#090D0A" stroke-width="4.2" stroke-linecap="round"/>'
            '<path d="M11 5H21M11 27H21M16 5V27" stroke="#FDFCF6" stroke-width="1.8" stroke-linecap="round"/>'
            '<circle cx="16" cy="16" r="1.8" fill="#C9A57A"/>',
            16, 16,
            ["xterm", "ibeam", "vertical-text"],
        ),
        "wait": (
            '<circle cx="16" cy="16" r="10.5" fill="#090D0A" stroke="#1D2A22" stroke-width="2"/>'
            '<path d="M16 5.5 A10.5 10.5 0 0 1 26.5 16" fill="none" stroke="#C9A57A" stroke-width="2.4" stroke-linecap="round"/>'
            '<circle cx="16" cy="16" r="2.2" fill="#94B89A"/>',
            16, 16,
            ["watch", "clock"],
        ),
        "progress": (
            '<path d="M4 3L4 21L8.5 16.8L12 23.5L14.6 22.2L11.2 15.6L17.5 15.6Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.5" stroke-linejoin="round"/>'
            '<circle cx="22.5" cy="22.5" r="5.5" fill="#090D0A" stroke="#1D2A22" stroke-width="1.6"/>'
            '<path d="M22.5 17 A5.5 5.5 0 0 1 28 22.5" fill="none" stroke="#C9A57A" stroke-width="1.8" stroke-linecap="round"/>',
            4, 3,
            ["left_ptr_watch", "half-busy"],
        ),
        "crosshair": (
            '<path d="M16 4V12M16 20V28M4 16H12M20 16H28" stroke="#090D0A" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M16 4V12M16 20V28M4 16H12M20 16H28" stroke="#FDFCF6" stroke-width="1.6" stroke-linecap="round"/>'
            '<circle cx="16" cy="16" r="2" fill="#C9A57A"/>',
            16, 16,
            ["cross", "tcross", "cell", "plus"],
        ),
        "move": (
            '<path d="M16 4L12 8H14.5V14.5H8V12L4 16L8 20V17.5H14.5V24H12L16 28L20 24H17.5V17.5H24V20L28 16L24 12V14.5H17.5V8H20Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.4" stroke-linejoin="round"/>'
            '<circle cx="16" cy="16" r="1.8" fill="#C9A57A"/>',
            16, 16,
            ["fleur", "all-scroll", "size_all", "grabbing", "closedhand"],
        ),
        "not-allowed": (
            '<circle cx="16" cy="16" r="10" fill="#090D0A" stroke="#A87D54" stroke-width="2.4"/>'
            '<line x1="9.5" y1="9.5" x2="22.5" y2="22.5" stroke="#A87D54" stroke-width="2.4" stroke-linecap="round"/>',
            16, 16,
            ["no-drop", "crossed_circle", "forbidden", "circle"],
        ),
        "ns-resize": (
            '<path d="M16 4L11 10H14.5V22H11L16 28L21 22H17.5V10H21Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.5" stroke-linejoin="round"/>'
            '<line x1="16" y1="11" x2="16" y2="21" stroke="#C9A57A" stroke-width="1.6"/>',
            16, 16,
            ["sb_v_double_arrow", "size_ver", "v_double_arrow", "n-resize", "s-resize", "row-resize", "top_side", "bottom_side"],
        ),
        "ew-resize": (
            '<path d="M4 16L10 11V14.5H22V11L28 16L22 21V17.5H10V21Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.5" stroke-linejoin="round"/>'
            '<line x1="11" y1="16" x2="21" y2="16" stroke="#C9A57A" stroke-width="1.6"/>',
            16, 16,
            ["sb_h_double_arrow", "size_hor", "h_double_arrow", "e-resize", "w-resize", "col-resize", "left_side", "right_side"],
        ),
        "nwse-resize": (
            '<g transform="rotate(45 16 16)">'
            '<path d="M4 16L10 11V14.5H22V11L28 16L22 21V17.5H10V21Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.5" stroke-linejoin="round"/>'
            '<line x1="11" y1="16" x2="21" y2="16" stroke="#C9A57A" stroke-width="1.6"/>'
            '</g>',
            16, 16,
            ["size_fdiag", "nw-resize", "se-resize", "top_left_corner", "bottom_right_corner"],
        ),
        "nesw-resize": (
            '<g transform="rotate(-45 16 16)">'
            '<path d="M4 16L10 11V14.5H22V11L28 16L22 21V17.5H10V21Z" '
            'fill="#090D0A" stroke="#FDFCF6" stroke-width="1.5" stroke-linejoin="round"/>'
            '<line x1="11" y1="16" x2="21" y2="16" stroke="#C9A57A" stroke-width="1.6"/>'
            '</g>',
            16, 16,
            ["size_bdiag", "ne-resize", "sw-resize", "top_right_corner", "bottom_left_corner"],
        ),
    }

    sizes = (24, 32, 48, 64)
    for name, (inner, hx, hy, aliases) in cursor_defs.items():
        svg_file = tmp_dir / f"cur-{name}.svg"
        svg_file.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{inner}</svg>',
            encoding="utf-8",
        )
        imgs: list[tuple[int, int, int, int, bytes]] = []
        for sz in sizes:
            png_file = tmp_dir / f"cur-{name}-{sz}.png"
            rsvg(svg_file, png_file, sz, sz)
            w, h, rgba = read_png_rgba(png_file)
            assert w == sz and h == sz
            imgs.append((sz, int(round(hx * sz / 32.0)), int(round(hy * sz / 32.0)), 50, rgba))
        write_xcursor(cur_bin / name, imgs)
        for alias in aliases:
            link = cur_bin / alias
            if link.exists() or link.is_symlink():
                link.unlink()
            os.symlink(name, link)

    (cdir / "index.theme").write_text(
        "[Icon Theme]\n"
        "Name=MAZZ Obsidian Cursors\n"
        "Comment=MAZZ AENGENIUM geometric precision cursor theme (24/32/48/64px)\n"
        "Inherits=default\n",
        encoding="utf-8",
    )

    # Set system-wide X11/Wayland default cursor fallback
    default_dir = icons_root / "default"
    default_dir.mkdir(parents=True, exist_ok=True)
    (default_dir / "index.theme").write_text(
        "[Icon Theme]\n"
        "Name=Default\n"
        "Comment=MAZZ OS Default Cursor Theme\n"
        "Inherits=MazzObsidian-Cursors\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Layer 2 — Bespoke Plasma 6 SVG Desktop Theme (MazzObsidian)
# ---------------------------------------------------------------------------
def make_9slice_svg(
    fill: str,
    border: str,
    radius: int = 8,
    prefix: str = "",
    margin: int = 6,
    top_accent: str | None = None,
    border_width: int = 1,
) -> str:
    """Build a crisp Plasma 6 KSvg 9-slice element group (no blur, exact 1px border)."""
    p = f"{prefix}-" if prefix else ""
    r = max(2, radius)
    # 64x64 coordinate box: corners r x r, center (64-2r) x (64-2r)
    c = 64 - 2 * r
    x2 = 64 - r
    accent_top = ""
    if top_accent:
        accent_top = f'<rect x="{r}" y="0" width="{c}" height="2" fill="{top_accent}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <g id="{p}center">
    <rect x="{r}" y="{r}" width="{c}" height="{c}" fill="{fill}"/>
  </g>
  <g id="{p}top">
    <rect x="{r}" y="0" width="{c}" height="{r}" fill="{fill}"/>
    <rect x="{r}" y="0" width="{c}" height="{border_width}" fill="{border}"/>
    {accent_top}
  </g>
  <g id="{p}bottom">
    <rect x="{r}" y="{x2}" width="{c}" height="{r}" fill="{fill}"/>
    <rect x="{r}" y="{64 - border_width}" width="{c}" height="{border_width}" fill="{border}"/>
  </g>
  <g id="{p}left">
    <rect x="0" y="{r}" width="{r}" height="{c}" fill="{fill}"/>
    <rect x="0" y="{r}" width="{border_width}" height="{c}" fill="{border}"/>
  </g>
  <g id="{p}right">
    <rect x="{x2}" y="{r}" width="{r}" height="{c}" fill="{fill}"/>
    <rect x="{64 - border_width}" y="{r}" width="{border_width}" height="{c}" fill="{border}"/>
  </g>
  <g id="{p}topleft">
    <path d="M 0 {r} Q 0 0 {r} 0 L {r} {r} Z" fill="{fill}"/>
    <path d="M 0.5 {r} Q 0.5 0.5 {r} 0.5" fill="none" stroke="{border}" stroke-width="{border_width}"/>
  </g>
  <g id="{p}topright">
    <path d="M {x2} 0 Q 64 0 64 {r} L {x2} {r} Z" fill="{fill}"/>
    <path d="M {x2} 0.5 Q 63.5 0.5 63.5 {r}" fill="none" stroke="{border}" stroke-width="{border_width}"/>
  </g>
  <g id="{p}bottomleft">
    <path d="M 0 {x2} L {r} {x2} L {r} 64 Q 0 64 0 {x2} Z" fill="{fill}"/>
    <path d="M 0.5 {x2} Q 0.5 63.5 {r} 63.5" fill="none" stroke="{border}" stroke-width="{border_width}"/>
  </g>
  <g id="{p}bottomright">
    <path d="M {x2} {x2} L 64 {x2} Q 64 64 {x2} 64 Z" fill="{fill}"/>
    <path d="M 63.5 {x2} Q 63.5 63.5 {x2} 63.5" fill="none" stroke="{border}" stroke-width="{border_width}"/>
  </g>
  <rect id="{p}hint-top-margin" x="28" y="0" width="4" height="{margin}" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-bottom-margin" x="28" y="{64 - margin}" width="4" height="{margin}" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-left-margin" x="0" y="28" width="{margin}" height="4" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-right-margin" x="{64 - margin}" y="28" width="{margin}" height="4" fill="#2F674A" opacity="0.01"/>
  <rect id="hint-stretch-borders" x="72" y="0" width="4" height="4" fill="#2F674A" opacity="0.01"/>
</svg>
'''


def make_multi_state_9slice_svg(states: list[tuple[str, str, str, int, str | None]]) -> str:
    """Combine multiple prefixed 9-slice groups into a single Plasma SVG (tasks, button, lineedit)."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="256" viewBox="0 0 640 256">']
    for idx, (prefix, fill, border, radius, accent) in enumerate(states):
        ox = (idx % 6) * 80
        oy = (idx // 6) * 80
        r = max(2, radius)
        c = 64 - 2 * r
        x2 = 64 - r
        p = f"{prefix}-" if prefix else ""
        acc = f'<rect x="{ox + r}" y="{oy + 62}" width="{c}" height="2" fill="{accent}"/>' if accent else ""
        parts.append(f'''
  <g id="{p}center"><rect x="{ox + r}" y="{oy + r}" width="{c}" height="{c}" fill="{fill}"/></g>
  <g id="{p}top"><rect x="{ox + r}" y="{oy}" width="{c}" height="{r}" fill="{fill}"/><rect x="{ox + r}" y="{oy}" width="{c}" height="1" fill="{border}"/></g>
  <g id="{p}bottom"><rect x="{ox + r}" y="{oy + x2}" width="{c}" height="{r}" fill="{fill}"/><rect x="{ox + r}" y="{oy + 63}" width="{c}" height="1" fill="{border}"/>{acc}</g>
  <g id="{p}left"><rect x="{ox}" y="{oy + r}" width="{r}" height="{c}" fill="{fill}"/><rect x="{ox}" y="{oy + r}" width="1" height="{c}" fill="{border}"/></g>
  <g id="{p}right"><rect x="{ox + x2}" y="{oy + r}" width="{r}" height="{c}" fill="{fill}"/><rect x="{ox + 63}" y="{oy + r}" width="1" height="{c}" fill="{border}"/></g>
  <g id="{p}topleft"><path d="M {ox} {oy + r} Q {ox} {oy} {ox + r} {oy} L {ox + r} {oy + r} Z" fill="{fill}"/></g>
  <g id="{p}topright"><path d="M {ox + x2} {oy} Q {ox + 64} {oy} {ox + 64} {oy + r} L {ox + x2} {oy + r} Z" fill="{fill}"/></g>
  <g id="{p}bottomleft"><path d="M {ox} {oy + x2} L {ox + r} {oy + x2} L {ox + r} {oy + 64} Q {ox} {oy + 64} {ox} {oy + x2} Z" fill="{fill}"/></g>
  <g id="{p}bottomright"><path d="M {ox + x2} {oy + x2} L {ox + 64} {oy + x2} Q {ox + 64} {oy + 64} {ox + x2} {oy + 64} Z" fill="{fill}"/></g>
  <rect id="{p}hint-top-margin" x="{ox + 28}" y="{oy}" width="4" height="4" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-bottom-margin" x="{ox + 28}" y="{oy + 60}" width="4" height="4" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-left-margin" x="{ox}" y="{oy + 28}" width="8" height="4" fill="#2F674A" opacity="0.01"/>
  <rect id="{p}hint-right-margin" x="{ox + 56}" y="{oy + 28}" width="8" height="4" fill="#2F674A" opacity="0.01"/>''')
    parts.append('\n  <rect id="hint-stretch-borders" x="0" y="248" width="4" height="4" fill="#2F674A" opacity="0.01"/>\n</svg>\n')
    return "".join(parts)


def generate_plasma_desktoptheme(out: Path) -> None:
    theme_dir = out / "usr/share/plasma/desktoptheme/MazzObsidian"
    for sub in ("widgets", "dialogs", "opaque/widgets", "opaque/dialogs"):
        (theme_dir / sub).mkdir(parents=True, exist_ok=True)

    (theme_dir / "metadata.json").write_text(
        '{\n'
        '  "KPlugin": {\n'
        '    "Id": "MazzObsidian",\n'
        '    "Name": "MAZZ Obsidian",\n'
        '    "Description": "MAZZ AENGENIUM Living Engineering Plasma Desktop Style (Obsidian / Champagne)",\n'
        '    "License": "GPL-3.0-or-later",\n'
        '    "Version": "0.1",\n'
        '    "Authors": [{ "Name": "MAZZ AENGENIUM" }]\n'
        '  },\n'
        '  "X-Plasma-API": "5.0",\n'
        '  "X-Plasma-FallbackTheme": "breeze-dark"\n'
        '}\n',
        encoding="utf-8",
    )

    colors_src = ROOT / "packages/mazz-desktop-config/root/usr/share/color-schemes/MazzObsidian.colors"
    if colors_src.is_file():
        shutil.copyfile(colors_src, theme_dir / "colors")

    panel_svg = make_9slice_svg("#0D130F", "#1D2A22", radius=2, margin=4)
    dialog_svg = make_9slice_svg("#121714", "#1D2A22", radius=8, margin=8)
    tooltip_svg = make_9slice_svg("#121714", "#1D2A22", radius=4, margin=6)
    bg_svg = make_9slice_svg("#090D0A", "#1D2A22", radius=8, margin=8)
    frame_svg = make_multi_state_9slice_svg([
        ("plain", "#0D130F", "#1D2A22", 4, None),
        ("raised", "#121714", "#1D2A22", 4, None),
        ("sunken", "#090D0A", "#1D2A22", 4, None),
    ])

    for target in (theme_dir / "widgets/panel-background.svg", theme_dir / "opaque/widgets/panel-background.svg"):
        target.write_text(panel_svg, encoding="utf-8")
    for target in (theme_dir / "dialogs/background.svg", theme_dir / "opaque/dialogs/background.svg"):
        target.write_text(dialog_svg, encoding="utf-8")
    for target in (theme_dir / "widgets/tooltip.svg", theme_dir / "opaque/widgets/tooltip.svg"):
        target.write_text(tooltip_svg, encoding="utf-8")
    (theme_dir / "widgets/background.svg").write_text(bg_svg, encoding="utf-8")
    (theme_dir / "widgets/frame.svg").write_text(frame_svg, encoding="utf-8")

    # Taskbar item states: normal, hover, focus (active Champagne underline), minimized, attention (Copper)
    tasks_svg = make_multi_state_9slice_svg([
        ("normal", "#0D130F", "#0D130F", 4, None),
        ("hover", "#123C2C", "#1D2A22", 4, "#94B89A"),
        ("focus", "#121714", "#1D2A22", 4, "#C9A57A"),
        ("minimized", "#090D0A", "#1D2A22", 4, "#6B8F7A"),
        ("attention", "#121714", "#A87D54", 4, "#A87D54"),
    ])
    (theme_dir / "widgets/tasks.svg").write_text(tasks_svg, encoding="utf-8")

    # Plasma buttons (all states)
    btn_svg = make_multi_state_9slice_svg([
        ("normal", "#121714", "#1D2A22", 4, None),
        ("hover", "#123C2C", "#94B89A", 4, None),
        ("pressed", "#2F674A", "#C9A57A", 4, None),
        ("focus", "#121714", "#C9A57A", 4, "#C9A57A"),
        ("toolbutton-hover", "#123C2C", "#94B89A", 4, None),
        ("toolbutton-pressed", "#2F674A", "#C9A57A", 4, None),
    ])
    (theme_dir / "widgets/button.svg").write_text(btn_svg, encoding="utf-8")

    # Plasma LineEdit (base, hover, focus Champagne)
    le_svg = make_multi_state_9slice_svg([
        ("base", "#090D0A", "#1D2A22", 4, None),
        ("hover", "#090D0A", "#94B89A", 4, None),
        ("focus", "#090D0A", "#C9A57A", 4, "#C9A57A"),
    ])
    (theme_dir / "widgets/lineedit.svg").write_text(le_svg, encoding="utf-8")

    # Progress bar / OSD horizontal meter
    bar_svg = make_multi_state_9slice_svg([
        ("bar-inactive", "#1D2A22", "#1D2A22", 2, None),
        ("bar-active", "#C9A57A", "#C9A57A", 2, None),
    ])
    (theme_dir / "widgets/bar_meter_horizontal.svg").write_text(bar_svg, encoding="utf-8")

    # Slider & Scrollbar
    slider_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="64" viewBox="0 0 128 64">\n'
        '  <g id="groove-center"><rect x="4" y="10" width="24" height="4" fill="#1D2A22"/></g>\n'
        '  <g id="groove-left"><rect x="0" y="10" width="4" height="4" rx="2" fill="#1D2A22"/></g>\n'
        '  <g id="groove-right"><rect x="28" y="10" width="4" height="4" rx="2" fill="#1D2A22"/></g>\n'
        '  <g id="groove-highlight-center"><rect x="4" y="26" width="24" height="4" fill="#C9A57A"/></g>\n'
        '  <g id="groove-highlight-left"><rect x="0" y="26" width="4" height="4" rx="2" fill="#C9A57A"/></g>\n'
        '  <g id="groove-highlight-right"><rect x="28" y="26" width="4" height="4" rx="2" fill="#C9A57A"/></g>\n'
        '  <g id="horizontal-slider-handle"><circle cx="56" cy="16" r="7" fill="#FDFCF6" stroke="#C9A57A" stroke-width="2"/></g>\n'
        '  <g id="horizontal-slider-hover"><circle cx="80" cy="16" r="7" fill="#C9A57A" stroke="#FDFCF6" stroke-width="2"/></g>\n'
        '  <g id="horizontal-slider-focus"><circle cx="104" cy="16" r="8" fill="#FDFCF6" stroke="#C9A57A" stroke-width="2.5"/></g>\n'
        '  <g id="vertical-slider-handle"><circle cx="56" cy="44" r="7" fill="#FDFCF6" stroke="#C9A57A" stroke-width="2"/></g>\n'
        '  <g id="vertical-slider-hover"><circle cx="80" cy="44" r="7" fill="#C9A57A" stroke="#FDFCF6" stroke-width="2"/></g>\n'
        '  <g id="vertical-slider-focus"><circle cx="104" cy="44" r="8" fill="#FDFCF6" stroke="#C9A57A" stroke-width="2.5"/></g>\n'
        '</svg>\n'
    )
    (theme_dir / "widgets/slider.svg").write_text(slider_svg, encoding="utf-8")

    # Calendar highlight
    cal_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="32" viewBox="0 0 96 32">\n'
        '  <g id="event"><circle cx="16" cy="16" r="3" fill="#C9A57A"/></g>\n'
        '  <g id="today"><rect x="34" y="2" width="28" height="28" rx="4" fill="#123C2C" stroke="#C9A57A" stroke-width="1.5"/></g>\n'
        '</svg>\n'
    )
    (theme_dir / "widgets/calendar.svg").write_text(cal_svg, encoding="utf-8")


# ---------------------------------------------------------------------------
# Layer 3 — Bespoke Aurorae Window Decoration (MazzObsidian)
# ---------------------------------------------------------------------------
def generate_aurorae_theme(out: Path) -> None:
    adir = out / "usr/share/aurorae/themes/MazzObsidian"
    adir.mkdir(parents=True, exist_ok=True)

    (adir / "metadata.desktop").write_text(
        "[Desktop Entry]\n"
        "Name=MAZZ Obsidian\n"
        "Comment=MAZZ AENGENIUM bespoke window decoration (Obsidian / Champagne / Copper)\n"
        "X-KDE-PluginInfo-Author=MAZZ AENGENIUM\n"
        "X-KDE-PluginInfo-Name=MazzObsidian\n"
        "X-KDE-PluginInfo-Version=0.1\n"
        "X-KDE-PluginInfo-License=GPL-3.0-or-later\n",
        encoding="utf-8",
    )

    (adir / "MazzObsidianrc").write_text(
        "[General]\n"
        "TitleAlignment=Left\n"
        "TitleVerticalAlignment=Center\n"
        "TitleEdgeTop=4\n"
        "TitleEdgeBottom=4\n"
        "TitleEdgeLeft=12\n"
        "TitleEdgeRight=12\n"
        "TitleHeight=30\n"
        "ButtonWidth=28\n"
        "ButtonHeight=28\n"
        "ButtonSpacing=4\n"
        "ButtonMarginTop=1\n"
        "ExplicitButtonSpacer=4\n"
        "ActiveTextColor=#FDFCF6\n"
        "InactiveTextColor=#6B8F7A\n"
        "UseTextShadow=false\n"
        "LeftButtonSpacing=4\n"
        "RightButtonSpacing=4\n\n"
        "[Layout]\n"
        "BorderLeft=1\n"
        "BorderRight=1\n"
        "BorderBottom=1\n"
        "BorderTop=30\n"
        "PaddingLeft=0\n"
        "PaddingRight=0\n"
        "PaddingTop=0\n"
        "PaddingBottom=0\n",
        encoding="utf-8",
    )

    # decoration.svg: active (#0D130F titlebar + 1px #1D2A22) and inactive (#090D0A titlebar)
    dec_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120" viewBox="0 0 240 120">
  <!-- Active window frame -->
  <g id="decoration-center"><rect x="10" y="34" width="60" height="40" fill="#090D0A"/></g>
  <g id="decoration-top"><rect x="10" y="4" width="60" height="30" fill="#0D130F"/><rect x="10" y="4" width="60" height="1" fill="#1D2A22"/><rect x="10" y="33" width="60" height="1" fill="#1D2A22"/></g>
  <g id="decoration-bottom"><rect x="10" y="74" width="60" height="2" fill="#1D2A22"/></g>
  <g id="decoration-left"><rect x="8" y="34" width="2" height="40" fill="#1D2A22"/></g>
  <g id="decoration-right"><rect x="70" y="34" width="2" height="40" fill="#1D2A22"/></g>
  <g id="decoration-topleft"><path d="M 8 12 Q 8 4 10 4 L 10 34 L 8 34 Z" fill="#0D130F"/><rect x="8" y="4" width="2" height="1" fill="#1D2A22"/></g>
  <g id="decoration-topright"><path d="M 70 4 Q 72 4 72 12 L 72 34 L 70 34 Z" fill="#0D130F"/><rect x="70" y="4" width="2" height="1" fill="#1D2A22"/></g>
  <g id="decoration-bottomleft"><rect x="8" y="74" width="2" height="2" fill="#1D2A22"/></g>
  <g id="decoration-bottomright"><rect x="70" y="74" width="2" height="2" fill="#1D2A22"/></g>

  <!-- Inactive window frame -->
  <g id="decoration-inactive-center"><rect x="110" y="34" width="60" height="40" fill="#090D0A"/></g>
  <g id="decoration-inactive-top"><rect x="110" y="4" width="60" height="30" fill="#090D0A"/><rect x="110" y="4" width="60" height="1" fill="#1D2A22"/><rect x="110" y="33" width="60" height="1" fill="#1D2A22"/></g>
  <g id="decoration-inactive-bottom"><rect x="110" y="74" width="60" height="2" fill="#1D2A22"/></g>
  <g id="decoration-inactive-left"><rect x="108" y="34" width="2" height="40" fill="#1D2A22"/></g>
  <g id="decoration-inactive-right"><rect x="170" y="34" width="2" height="40" fill="#1D2A22"/></g>
  <g id="decoration-inactive-topleft"><rect x="108" y="4" width="2" height="30" fill="#090D0A"/></g>
  <g id="decoration-inactive-topright"><rect x="170" y="4" width="2" height="30" fill="#090D0A"/></g>
  <g id="decoration-inactive-bottomleft"><rect x="108" y="74" width="2" height="2" fill="#1D2A22"/></g>
  <g id="decoration-inactive-bottomright"><rect x="170" y="74" width="2" height="2" fill="#1D2A22"/></g>
</svg>
'''
    (adir / "decoration.svg").write_text(dec_svg, encoding="utf-8")

    def write_btn(fname: str, glyph_fn, is_close: bool = False) -> None:
        # 5 states required by Aurorae: active, hover, pressed, inactive, deactivated
        states = [
            ("active-center", 0, "none", "none", "#D8CAB7"),
            ("hover-center", 32, "#A87D54" if is_close else "#123C2C", "#A87D54" if is_close else "#94B89A", "#060907" if is_close else "#FDFCF6"),
            ("pressed-center", 64, "#A87D54" if is_close else "#C9A57A", "#FDFCF6" if is_close else "#C9A57A", "#060907"),
            ("inactive-center", 96, "none", "none", "#6B8F7A"),
            ("deactivated-center", 128, "none", "none", "#1D2A22"),
        ]
        groups = []
        for gid, ox, bg, stroke, fg in states:
            bg_rect = "" if bg == "none" else f'<rect x="{ox + 2}" y="2" width="24" height="24" rx="4" fill="{bg}" stroke="{stroke}" stroke-width="1"/>'
            groups.append(
                f'  <g id="{gid}">'
                f'<rect x="{ox}" y="0" width="28" height="28" fill="none"/>'
                f'{bg_rect}'
                f'{glyph_fn(ox, fg)}'
                f'</g>'
            )
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="28" viewBox="0 0 160 28">\n' + "\n".join(groups) + "\n</svg>\n"
        (adir / fname).write_text(svg, encoding="utf-8")

    write_btn(
        "close.svg",
        lambda ox, fg: f'<path d="M {ox + 10} 10 L {ox + 18} 18 M {ox + 18} 10 L {ox + 10} 18" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>',
        is_close=True,
    )
    write_btn(
        "maximize.svg",
        lambda ox, fg: f'<rect x="{ox + 9.5}" y="9.5" width="9" height="9" rx="1.2" fill="none" stroke="{fg}" stroke-width="1.5"/>',
    )
    write_btn(
        "restore.svg",
        lambda ox, fg: (
            f'<rect x="{ox + 9}" y="11" width="7.5" height="7.5" rx="1" fill="none" stroke="{fg}" stroke-width="1.4"/>'
            f'<path d="M {ox + 11.5} 11 V 9 H {ox + 19} V 16.5 H {ox + 16.5}" fill="none" stroke="{fg}" stroke-width="1.4"/>'
        ),
    )
    write_btn(
        "minimize.svg",
        lambda ox, fg: f'<line x1="{ox + 9.5}" y1="16.5" x2="{ox + 18.5}" y2="16.5" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>',
    )


# ---------------------------------------------------------------------------
# Layer 5 — Expanded Bespoke MAZZ Icon Theme (100% visible apps + panel + UI)
# ---------------------------------------------------------------------------
def tile_app_svg(glyph: str, accent: str = "#C9A57A") -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">\n'
        '  <rect x="4" y="4" width="56" height="56" rx="12" fill="#0D130F" stroke="#1D2A22" stroke-width="1.5"/>\n'
        f'  <rect x="4" y="4" width="56" height="3" rx="1.5" fill="{accent}" fill-opacity="0.85"/>\n'
        f'  {glyph}\n'
        '</svg>\n'
    )


def symbolic_svg(glyph: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">\n'
        f'  {glyph}\n'
        '</svg>\n'
    )


def generate_extended_icons(icons_root: Path) -> None:
    theme_dir = icons_root / "mazz-obsidian"
    extra_dirs = [
        "scalable/apps",
        "scalable/places",
        "scalable/categories",
        "scalable/status",
        "scalable/actions",
        "scalable/devices",
    ]
    for d in extra_dirs:
        (theme_dir / d).mkdir(parents=True, exist_ok=True)

    # 1. Bespoke 64x64 application icons (100% of curated visible menu apps + Calamares)
    app_icons: dict[str, str] = {
        "system-file-manager": tile_app_svg(
            '<path d="M14 21C14 19.3 15.3 18 17 18H27L31 22H47C48.7 22 50 23.3 50 25V44C50 45.7 48.7 47 47 47H17C15.3 47 14 45.7 14 44V21Z" fill="#123C2C" stroke="#94B89A" stroke-width="1.8"/>'
            '<line x1="14" y1="27" x2="50" y2="27" stroke="#C9A57A" stroke-width="2"/>',
            "#C9A57A",
        ),
        "utilities-terminal": tile_app_svg(
            '<path d="M18 24L28 32L18 40" stroke="#C9A57A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            '<line x1="32" y1="40" x2="46" y2="40" stroke="#FDFCF6" stroke-width="3" stroke-linecap="round"/>',
            "#C9A57A",
        ),
        "web-browser": tile_app_svg(
            '<circle cx="32" cy="33" r="15" stroke="#FDFCF6" stroke-width="2"/>'
            '<ellipse cx="32" cy="33" rx="7" ry="15" stroke="#94B89A" stroke-width="1.6"/>'
            '<line x1="17" y1="33" x2="47" y2="33" stroke="#C9A57A" stroke-width="1.8"/>',
            "#94B89A",
        ),
        "system-software-install": tile_app_svg(
            '<rect x="18" y="22" width="28" height="25" rx="4" fill="#123C2C" stroke="#94B89A" stroke-width="1.8"/>'
            '<path d="M25 22V19C25 16.2 28.1 14 32 14C35.9 14 39 16.2 39 19V22" stroke="#C9A57A" stroke-width="2"/>'
            '<path d="M32 28V40M27 35L32 40L37 35" stroke="#FDFCF6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
            "#C9A57A",
        ),
        "preferences-system": tile_app_svg(
            '<line x1="18" y1="24" x2="46" y2="24" stroke="#6B8F7A" stroke-width="2.2" stroke-linecap="round"/>'
            '<circle cx="27" cy="24" r="4" fill="#C9A57A"/>'
            '<line x1="18" y1="34" x2="46" y2="34" stroke="#6B8F7A" stroke-width="2.2" stroke-linecap="round"/>'
            '<circle cx="38" cy="34" r="4" fill="#94B89A"/>'
            '<line x1="18" y1="44" x2="46" y2="44" stroke="#6B8F7A" stroke-width="2.2" stroke-linecap="round"/>'
            '<circle cx="24" cy="44" r="4" fill="#FDFCF6"/>',
            "#94B89A",
        ),
        "accessories-text-editor": tile_app_svg(
            '<rect x="17" y="16" width="30" height="34" rx="3" fill="#121714" stroke="#94B89A" stroke-width="1.8"/>'
            '<line x1="23" y1="25" x2="41" y2="25" stroke="#C9A57A" stroke-width="2.2" stroke-linecap="round"/>'
            '<line x1="23" y1="33" x2="39" y2="33" stroke="#FDFCF6" stroke-width="2" stroke-linecap="round"/>'
            '<line x1="23" y1="41" x2="34" y2="41" stroke="#6B8F7A" stroke-width="2" stroke-linecap="round"/>',
            "#C9A57A",
        ),
        "mazz-okular": tile_app_svg(
            '<path d="M19 16H37L45 24V48H19V16Z" fill="#121714" stroke="#FDFCF6" stroke-width="1.8" stroke-linejoin="round"/>'
            '<path d="M37 16V24H45" stroke="#C9A57A" stroke-width="1.8" stroke-linejoin="round"/>'
            '<line x1="24" y1="32" x2="40" y2="32" stroke="#C9A57A" stroke-width="2" stroke-linecap="round"/>'
            '<line x1="24" y1="39" x2="36" y2="39" stroke="#94B89A" stroke-width="2" stroke-linecap="round"/>',
            "#94B89A",
        ),
        "mazz-gwenview": tile_app_svg(
            '<rect x="15" y="19" width="34" height="26" rx="3" fill="#121714" stroke="#94B89A" stroke-width="1.8"/>'
            '<circle cx="24" cy="27" r="3" fill="#C9A57A"/>'
            '<path d="M16 42L27 32L34 38L40 33L48 42" stroke="#FDFCF6" stroke-width="2" stroke-linejoin="round"/>',
            "#94B89A",
        ),
        "mazz-spectacle": tile_app_svg(
            '<path d="M17 25V19H23M47 25V19H41M17 41V47H23M47 41V47H41" stroke="#C9A57A" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="32" cy="33" r="6" stroke="#FDFCF6" stroke-width="2"/>',
            "#C9A57A",
        ),
        "mazz-ark": tile_app_svg(
            '<rect x="17" y="18" width="30" height="30" rx="4" fill="#123C2C" stroke="#94B89A" stroke-width="1.8"/>'
            '<line x1="32" y1="18" x2="32" y2="48" stroke="#C9A57A" stroke-width="2" stroke-dasharray="3 3"/>'
            '<rect x="28" y="29" width="8" height="8" rx="1.5" fill="#C9A57A"/>',
            "#C9A57A",
        ),
        "accessories-calculator": tile_app_svg(
            '<rect x="19" y="16" width="26" height="34" rx="3" fill="#121714" stroke="#94B89A" stroke-width="1.8"/>'
            '<rect x="23" y="20" width="18" height="7" rx="1.5" fill="#123C2C" stroke="#C9A57A" stroke-width="1.2"/>'
            '<circle cx="26" cy="34" r="2" fill="#FDFCF6"/><circle cx="32" cy="34" r="2" fill="#FDFCF6"/><circle cx="38" cy="34" r="2" fill="#C9A57A"/>'
            '<circle cx="26" cy="42" r="2" fill="#FDFCF6"/><circle cx="32" cy="42" r="2" fill="#FDFCF6"/><circle cx="38" cy="42" r="2" fill="#C9A57A"/>',
            "#94B89A",
        ),
        "utilities-system-monitor": tile_app_svg(
            '<rect x="15" y="19" width="34" height="26" rx="3" fill="#090D0A" stroke="#1D2A22" stroke-width="1.8"/>'
            '<path d="M18 35H24L28 24L33 41L37 31H46" stroke="#C9A57A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
            "#C9A57A",
        ),
        "mazz-info": tile_app_svg(
            '<circle cx="32" cy="33" r="14" stroke="#94B89A" stroke-width="2"/>'
            '<line x1="32" y1="30" x2="32" y2="40" stroke="#FDFCF6" stroke-width="2.6" stroke-linecap="round"/>'
            '<circle cx="32" cy="24.5" r="1.8" fill="#C9A57A"/>',
            "#94B89A",
        ),
        "mazz-reduced-motion": tile_app_svg(
            '<circle cx="32" cy="33" r="13" stroke="#6B8F7A" stroke-width="1.8" stroke-dasharray="4 4"/>'
            '<rect x="26" y="26" width="4" height="14" rx="1" fill="#C9A57A"/>'
            '<rect x="34" y="26" width="4" height="14" rx="1" fill="#C9A57A"/>',
            "#C9A57A",
        ),
        "mazz-media": tile_app_svg(
            '<circle cx="32" cy="33" r="14" fill="#123C2C" stroke="#94B89A" stroke-width="1.8"/>'
            '<path d="M28 26L40 33L28 40Z" fill="#C9A57A"/>',
            "#C9A57A",
        ),
        "scanner": tile_app_svg(
            '<rect x="16" y="20" width="32" height="24" rx="3" fill="#121714" stroke="#94B89A" stroke-width="1.8"/>'
            '<line x1="16" y1="32" x2="48" y2="32" stroke="#C9A57A" stroke-width="2.4"/>',
            "#C9A57A",
        ),
    }
    # Aliases so upstream icon names also resolve directly inside mazz-obsidian
    app_aliases = {
        "firefox-esr": "web-browser",
        "plasmadiscover": "system-software-install",
        "org.kde.dolphin": "system-file-manager",
        "org.kde.konsole": "utilities-terminal",
        "org.kde.kate": "accessories-text-editor",
        "org.kde.okular": "mazz-okular",
        "org.kde.gwenview": "mazz-gwenview",
        "org.kde.spectacle": "mazz-spectacle",
        "org.kde.ark": "mazz-ark",
        "org.kde.kcalc": "accessories-calculator",
        "org.kde.plasma-systemmonitor": "utilities-system-monitor",
        "org.kde.kinfocenter": "mazz-info",
        "calamares": "mazz-os",
        "vlc": "mazz-media",
    }
    for name, content in app_icons.items():
        (theme_dir / f"scalable/apps/{name}.svg").write_text(content, encoding="utf-8")
    for alias, target in app_aliases.items():
        src = theme_dir / f"scalable/apps/{target}.svg"
        if src.is_file():
            shutil.copyfile(src, theme_dir / f"scalable/apps/{alias}.svg")

    # 2. Discipline categories (OBSERVER / MODELISER / PROTOTYPER / EPROUVER)
    cat_icons = {
        "mazz-cat-observer": symbolic_svg('<circle cx="12" cy="12" r="8" stroke="#94B89A" stroke-width="1.75"/><circle cx="12" cy="12" r="3" fill="#C9A57A"/>'),
        "mazz-cat-modeliser": symbolic_svg('<polygon points="12,3 20,7.5 20,16.5 12,21 4,16.5 4,7.5" stroke="#94B89A" stroke-width="1.75"/><path d="M12 12V21M12 12L20 7.5M12 12L4 7.5" stroke="#C9A57A" stroke-width="1.5"/>'),
        "mazz-cat-prototyper": symbolic_svg('<path d="M8 7L3 12L8 17M16 7L21 12L16 17M14 5L10 19" stroke="#C9A57A" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'),
        "mazz-cat-eprouver": symbolic_svg('<path d="M12 3L19 6V12C19 16.5 15.8 19.6 12 21C8.2 19.6 5 16.5 5 12V6L12 3Z" stroke="#94B89A" stroke-width="1.75"/><path d="M9 12L11 14L15.5 9.5" stroke="#C9A57A" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'),
    }
    for name, content in cat_icons.items():
        (theme_dir / f"scalable/categories/{name}.svg").write_text(content, encoding="utf-8")

    # 3. Symbolic panel, tray, notification & power action icons (24x24, 1.75px stroke)
    status_icons = {
        "dialog-information": symbolic_svg('<circle cx="12" cy="12" r="9" stroke="#94B89A" stroke-width="1.75"/><line x1="12" y1="10.5" x2="12" y2="16" stroke="#FDFCF6" stroke-width="1.75" stroke-linecap="round"/><circle cx="12" cy="7.5" r="1" fill="#C9A57A"/>'),
        "dialog-warning": symbolic_svg('<path d="M12 3L21 19H3L12 3Z" stroke="#A87D54" stroke-width="1.75" stroke-linejoin="round"/><line x1="12" y1="9.5" x2="12" y2="13.5" stroke="#A87D54" stroke-width="1.75" stroke-linecap="round"/><circle cx="12" cy="16.5" r="1" fill="#A87D54"/>'),
        "dialog-error": symbolic_svg('<circle cx="12" cy="12" r="9" stroke="#A87D54" stroke-width="1.75"/><path d="M9 9L15 15M15 9L9 15" stroke="#A87D54" stroke-width="1.75" stroke-linecap="round"/>'),
        "audio-volume-high": symbolic_svg('<path d="M4 9H8L13 5V19L8 15H4V9Z" stroke="#FDFCF6" stroke-width="1.75" stroke-linejoin="round"/><path d="M16 9C17.4 10.5 17.4 13.5 16 15M18.5 6.5C21.2 9.5 21.2 14.5 18.5 17.5" stroke="#C9A57A" stroke-width="1.75" stroke-linecap="round"/>'),
        "audio-volume-medium": symbolic_svg('<path d="M4 9H8L13 5V19L8 15H4V9Z" stroke="#FDFCF6" stroke-width="1.75" stroke-linejoin="round"/><path d="M16 9C17.4 10.5 17.4 13.5 16 15" stroke="#C9A57A" stroke-width="1.75" stroke-linecap="round"/>'),
        "audio-volume-low": symbolic_svg('<path d="M4 9H8L13 5V19L8 15H4V9Z" stroke="#FDFCF6" stroke-width="1.75" stroke-linejoin="round"/>'),
        "audio-volume-muted": symbolic_svg('<path d="M4 9H8L13 5V19L8 15H4V9Z" stroke="#6B8F7A" stroke-width="1.75" stroke-linejoin="round"/><path d="M16 9L21 15M21 9L16 15" stroke="#A87D54" stroke-width="1.75" stroke-linecap="round"/>'),
        "network-wired": symbolic_svg('<rect x="4" y="4" width="16" height="12" rx="2" stroke="#FDFCF6" stroke-width="1.75"/><path d="M12 16V20M7 20H17" stroke="#C9A57A" stroke-width="1.75" stroke-linecap="round"/>'),
        "network-wireless-signal-excellent": symbolic_svg('<path d="M3 9C8 4.5 16 4.5 21 9M6.5 12.5C9.5 9.8 14.5 9.8 17.5 12.5M10 16C11.1 15 12.9 15 14 16" stroke="#FDFCF6" stroke-width="1.75" stroke-linecap="round"/><circle cx="12" cy="19" r="1.4" fill="#C9A57A"/>'),
    }
    for name, content in status_icons.items():
        (theme_dir / f"scalable/status/{name}.svg").write_text(content, encoding="utf-8")

    action_icons = {
        "system-shutdown": symbolic_svg('<path d="M12 4V11M7.2 6.8A7 7 0 1 0 16.8 6.8" stroke="#A87D54" stroke-width="1.8" stroke-linecap="round"/>'),
        "system-reboot": symbolic_svg('<path d="M18 12A6 6 0 1 1 16.2 7.8M18 4V8H14" stroke="#94B89A" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'),
        "system-lock-screen": symbolic_svg('<rect x="5" y="11" width="14" height="9" rx="2" stroke="#FDFCF6" stroke-width="1.75"/><path d="M8 11V8A4 4 0 0 1 16 8V11" stroke="#C9A57A" stroke-width="1.75"/>'),
        "system-log-out": symbolic_svg('<path d="M10 4H6A2 2 0 0 0 4 6V18A2 2 0 0 0 6 20H10M15 8L20 12L15 16M9 12H20" stroke="#D8CAB7" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'),
        "edit-find": symbolic_svg('<circle cx="10.5" cy="10.5" r="6" stroke="#FDFCF6" stroke-width="1.75"/><line x1="15" y1="15" x2="20" y2="20" stroke="#C9A57A" stroke-width="2" stroke-linecap="round"/>'),
        "window-close": symbolic_svg('<path d="M6 6L18 18M18 6L6 18" stroke="#FDFCF6" stroke-width="1.8" stroke-linecap="round"/>'),
    }
    for name, content in action_icons.items():
        (theme_dir / f"scalable/actions/{name}.svg").write_text(content, encoding="utf-8")

    # Update index.theme to expose all directories cleanly
    idx_path = theme_dir / "index.theme"
    all_dirs = [
        "scalable/places", "scalable/apps", "scalable/categories",
        "scalable/status", "scalable/actions", "scalable/devices",
        "16x16/places", "22x22/places", "24x24/places", "32x32/places", "48x48/places",
        "64x64/apps", "128x128/apps", "256x256/apps",
    ]
    lines = [
        "[Icon Theme]",
        "Name=MAZZ Obsidian",
        "Comment=MAZZ AENGENIUM bespoke icon theme (Obsidian / Sage / Champagne / Copper)",
        "Inherits=Papirus-Dark,breeze-dark,hicolor",
        "Directories=" + ",".join(all_dirs),
        "",
    ]
    for d in all_dirs:
        sp = d.split("/")[0]
        if sp == "scalable":
            lines.extend([f"[{d}]", "Size=64", "MinSize=16", "MaxSize=512", "Type=Scalable", ""])
        else:
            px = int(sp.split("x")[0])
            lines.extend([f"[{d}]", f"Size={px}", "Type=Fixed", ""])
    idx_path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Layer 7 — Custom QML MAZZ Launcher Plasmoid (org.mazz.launcher)
# ---------------------------------------------------------------------------
def generate_mazz_launcher(out: Path) -> None:
    pdir = out / "usr/share/plasma/plasmoids/org.mazz.launcher"
    ui_dir = pdir / "contents/ui"
    ui_dir.mkdir(parents=True, exist_ok=True)

    (pdir / "metadata.json").write_text(
        '{\n'
        '  "KPlugin": {\n'
        '    "Id": "org.mazz.launcher",\n'
        '    "Name": "MAZZ Launcher",\n'
        '    "Description": "Lanceur sur mesure MAZZ OS avec recherche et disciplines",\n'
        '    "Icon": "start-here",\n'
        '    "Category": "Application Launchers",\n'
        '    "License": "GPL-3.0-or-later",\n'
        '    "Version": "0.1"\n'
        '  },\n'
        '  "KPackageStructure": "Plasma/Applet",\n'
        '  "X-Plasma-API-Minimum-Version": "6.0"\n'
        '}\n',
        encoding="utf-8",
    )

    # Clean Plasma 6 QML launcher with zero external fragile modules, search, categories & power bar
    (ui_dir / "main.qml").write_text(
        '''import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.kicker as Kicker
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    switchWidth: Kirigami.Units.gridUnit * 20
    switchHeight: Kirigami.Units.gridUnit * 24

    Kicker.RootModel {
        id: rootModel
        autoPopulate: true
        appNameFormat: 0
        flat: true
        sorted: true
        showSeparators: false
        showAllApps: true
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
    }

    compactRepresentation: MouseArea {
        id: compactBtn
        implicitWidth: 36
        implicitHeight: 36
        hoverEnabled: true
        activeFocusOnTab: true
        onClicked: root.expanded = !root.expanded
        Keys.onReturnPressed: root.expanded = !root.expanded
        Keys.onSpacePressed: root.expanded = !root.expanded

        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: 4
            color: root.expanded ? "#123C2C" : (compactBtn.containsMouse ? "#121714" : "transparent")
            border.color: compactBtn.activeFocus ? "#C9A57A" : (root.expanded ? "#C9A57A" : (compactBtn.containsMouse ? "#94B89A" : "transparent"))
            border.width: compactBtn.activeFocus ? 2 : 1

            Kirigami.Icon {
                anchors.centerIn: parent
                width: 22
                height: 22
                source: "start-here"
            }
        }
    }

    fullRepresentation: Rectangle {
        id: panel
        Layout.minimumWidth: 520
        Layout.minimumHeight: 460
        Layout.preferredWidth: 540
        Layout.preferredHeight: 500
        color: "#090D0A"
        border.color: "#1D2A22"
        border.width: 1
        radius: 8

        property string selectedFilter: "ALL"

        function matchesFilter(appName, appDesc) {
            var q = searchInput.text.trim().toLowerCase()
            var n = (appName || "").toLowerCase()
            var d = (appDesc || "").toLowerCase()
            if (q.length > 0 && n.indexOf(q) === -1 && d.indexOf(q) === -1) {
                return false
            }
            if (selectedFilter === "ALL") return true
            if (selectedFilter === "OBSERVER") {
                return /moniteur|system|parametres|settings|terminal|fichiers|files|propos|about|bienvenue|welcome|installer/.test(n + " " + d)
            }
            if (selectedFilter === "MODELISER") {
                return /pdf|image|calc|editeur|editor|office|science|cad|blender|freecad/.test(n + " " + d)
            }
            if (selectedFilter === "PROTOTYPER") {
                return /editeur|editor|terminal|code|dev|logiciel|software|paquet|package/.test(n + " " + d)
            }
            if (selectedFilter === "EPROUVER") {
                return /navigateur|browser|web|capture|screenshot|archive|media|lecteur|scanner|mouvement/.test(n + " " + d)
            }
            return true
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 16
            spacing: 12

            // Header + Search input
            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Kirigami.Icon {
                    width: 24
                    height: 24
                    source: "start-here"
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 36
                    radius: 4
                    color: "#121714"
                    border.color: searchInput.activeFocus ? "#C9A57A" : "#1D2A22"
                    border.width: searchInput.activeFocus ? 2 : 1

                    TextInput {
                        id: searchInput
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        verticalAlignment: TextInput.AlignVCenter
                        color: "#FDFCF6"
                        selectionColor: "#C9A57A"
                        selectedTextColor: "#060907"
                        font.family: "Instrument Sans"
                        font.pixelSize: 13
                        clip: true

                        Text {
                            anchors.fill: parent
                            verticalAlignment: Text.AlignVCenter
                            text: "Rechercher une application..."
                            color: "#6B8F7A"
                            font.family: "Instrument Sans"
                            font.pixelSize: 13
                            visible: searchInput.text.length === 0
                        }
                    }
                }
            }

            // Discipline tabs
            RowLayout {
                Layout.fillWidth: true
                spacing: 6

                Repeater {
                    model: [
                        { id: "ALL", label: "Tout" },
                        { id: "OBSERVER", label: "OBSERVER" },
                        { id: "MODELISER", label: "MODÉLISER" },
                        { id: "PROTOTYPER", label: "PROTOTYPER" },
                        { id: "EPROUVER", label: "ÉPROUVER" }
                    ]

                    delegate: Rectangle {
                        required property var modelData
                        property bool isSel: panel.selectedFilter === modelData.id
                        height: 28
                        Layout.fillWidth: true
                        radius: 4
                        color: isSel ? "#C9A57A" : (tabMa.containsMouse ? "#123C2C" : "#121714")
                        border.color: isSel ? "#C9A57A" : (tabMa.containsMouse ? "#94B89A" : "#1D2A22")
                        border.width: 1

                        Text {
                            anchors.centerIn: parent
                            text: modelData.label
                            color: isSel ? "#060907" : "#D8CAB7"
                            font.family: "JetBrains Mono"
                            font.pixelSize: 10
                            font.bold: isSel
                            elide: Text.ElideRight
                        }

                        MouseArea {
                            id: tabMa
                            anchors.fill: parent
                            hoverEnabled: true
                            onClicked: panel.selectedFilter = modelData.id
                        }
                    }
                }
            }

            // Application list
            ListView {
                id: appList
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                spacing: 4
                model: rootModel.count > 0 ? rootModel.modelForRow(0) : null

                delegate: Item {
                    required property int index
                    required property var model
                    property bool shown: panel.matchesFilter(model.display, model.description)
                    width: appList.width
                    height: shown ? 44 : 0
                    visible: shown

                    Rectangle {
                        anchors.fill: parent
                        radius: 4
                        color: itemMa.pressed ? "#2F674A" : (itemMa.containsMouse ? "#123C2C" : "#121714")
                        border.color: itemMa.containsMouse ? "#94B89A" : "#1D2A22"
                        border.width: 1

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 10
                            spacing: 10

                            Kirigami.Icon {
                                width: 24
                                height: 24
                                source: model.decoration || "mazz-os"
                            }

                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1

                                Text {
                                    Layout.fillWidth: true
                                    text: model.display || ""
                                    color: "#FDFCF6"
                                    font.family: "Instrument Sans"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    elide: Text.ElideRight
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: model.description || ""
                                    color: "#6B8F7A"
                                    font.family: "Instrument Sans"
                                    font.pixelSize: 11
                                    elide: Text.ElideRight
                                    visible: text.length > 0
                                }
                            }
                        }

                        MouseArea {
                            id: itemMa
                            anchors.fill: parent
                            hoverEnabled: true
                            onClicked: {
                                appList.model.trigger(index, "", null)
                                root.expanded = false
                            }
                        }
                    }
                }
            }

            // Footer separator + identity
            Rectangle {
                Layout.fillWidth: true
                height: 1
                color: "#1D2A22"
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Text {
                    Layout.fillWidth: true
                    text: "MAZZ OS // LIVING ENGINEERING"
                    color: "#6B8F7A"
                    font.family: "JetBrains Mono"
                    font.pixelSize: 10
                    elide: Text.ElideRight
                }
            }
        }

        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) {
                    searchInput.text = ""
                    searchInput.forceActiveFocus()
                }
            }
        }
    }
}
''',
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate bespoke Plasma SVG theme, Aurorae, Icons, Cursors & Launcher")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mazz-plasma-") as td:
        tmp = Path(td)
        generate_plasma_desktoptheme(out)
        generate_aurorae_theme(out)
        generate_extended_icons(out / "usr/share/icons")
        generate_cursors(out / "usr/share/icons", tmp)
        generate_mazz_launcher(out)

    print(f"OK — Plasma SVG, Aurorae, Icones etendus, Curseurs Xcursor & MAZZ Launcher generes dans {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
