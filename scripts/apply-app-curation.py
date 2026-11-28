#!/usr/bin/env python3
"""Apply config/app-curation.yml to a target root filesystem (/usr/share/applications).

- Marks every technical/debug/duplicate .desktop matched by `hidden` with NoDisplay=true.
- Rewrites curated `visible` entries with clean FR/EN names, icons, comments, categories.
- Sanitizes residual 'Debian'/'KDE' branding from any remaining visible .desktop labels.
- Writes an audit report to /usr/share/mazz-os/app-curation-audit.json.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

import yaml


def parse_desktop_lines(text: str) -> list[str]:
    return text.splitlines()


def set_desktop_key(lines: list[str], key: str, value: str) -> list[str]:
    in_entry = False
    entry_end = len(lines)
    key_prefix = f"{key}="
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_entry:
                entry_end = idx
                break
            if stripped == "[Desktop Entry]":
                in_entry = True
        elif in_entry and line.startswith(key_prefix):
            lines[idx] = f"{key}={value}"
            return lines
    if not in_entry:
        lines.insert(0, "[Desktop Entry]")
        entry_end = 1
    lines.insert(entry_end, f"{key}={value}")
    return lines


def remove_localized_brand_keys(lines: list[str], prefixes: tuple[str, ...]) -> list[str]:
    """Remove non-FR/EN localized keys that carry upstream 'KDE'/'Debian' strings."""
    out: list[str] = []
    in_entry = False
    for line in lines:
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            in_entry = s == "[Desktop Entry]"
            out.append(line)
            continue
        if in_entry and any(line.startswith(p + "[") for p in prefixes):
            # Keep only [fr] and [en] localizations that we control explicitly
            if any(line.startswith(f"{p}[fr]=") or line.startswith(f"{p}[en]=") for p in prefixes):
                out.append(line)
            continue
        out.append(line)
    return out


def sanitize_brand_text(val: str) -> str:
    val = re.sub(r"\bKDE\s+Plasma\b", "MAZZ OS", val, flags=re.I)
    val = re.sub(r"\bKDE\b\s*", "", val, flags=re.I)
    val = re.sub(r"\bDebian\s+GNU/Linux\b", "MAZZ OS", val, flags=re.I)
    val = re.sub(r"\bDebian\b", "MAZZ OS", val, flags=re.I)
    val = re.sub(r"\s{2,}", " ", val).strip(" -–—:")
    return val or "MAZZ OS"


def apply_curation(root: Path, cfg_path: Path) -> dict:
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    visible_map: dict[str, dict] = cfg.get("visible", {})
    hidden_patterns: list[str] = cfg.get("hidden", [])

    apps_dir = root / "usr/share/applications"
    if not apps_dir.is_dir():
        return {"visible": [], "hidden": [], "sanitized": []}

    audit = {"visible": [], "hidden": [], "sanitized": []}

    for df in sorted(apps_dir.glob("*.desktop")):
        name = df.name
        text = df.read_text(encoding="utf-8", errors="replace")
        lines = parse_desktop_lines(text)

        if name in visible_map:
            spec = visible_map[name]
            lines = remove_localized_brand_keys(lines, ("Name", "GenericName", "Comment"))
            lines = set_desktop_key(lines, "NoDisplay", "false")
            if "name_en" in spec:
                lines = set_desktop_key(lines, "Name", spec["name_en"])
                lines = set_desktop_key(lines, "Name[en]", spec["name_en"])
            if "name_fr" in spec:
                lines = set_desktop_key(lines, "Name[fr]", spec["name_fr"])
            if "generic_en" in spec:
                lines = set_desktop_key(lines, "GenericName", spec["generic_en"])
                lines = set_desktop_key(lines, "GenericName[en]", spec["generic_en"])
            if "generic_fr" in spec:
                lines = set_desktop_key(lines, "GenericName[fr]", spec["generic_fr"])
            if "comment_en" in spec:
                lines = set_desktop_key(lines, "Comment", spec["comment_en"])
                lines = set_desktop_key(lines, "Comment[en]", spec["comment_en"])
            if "comment_fr" in spec:
                lines = set_desktop_key(lines, "Comment[fr]", spec["comment_fr"])
            if "icon" in spec:
                lines = set_desktop_key(lines, "Icon", spec["icon"])
            if "categories" in spec:
                lines = set_desktop_key(lines, "Categories", spec["categories"])
            df.write_text("\n".join(lines) + "\n", encoding="utf-8")
            audit["visible"].append(name)
            continue

        if any(fnmatch.fnmatch(name, pat) for pat in hidden_patterns):
            lines = set_desktop_key(lines, "NoDisplay", "true")
            df.write_text("\n".join(lines) + "\n", encoding="utf-8")
            audit["hidden"].append(name)
            continue

        # Any other .desktop: if already NoDisplay=true leave hidden, else sanitize branding
        already_hidden = any(
            l.strip().lower() in ("nodisplay=true", "hidden=true") for l in lines
        )
        if already_hidden:
            audit["hidden"].append(name)
            continue

        changed = False
        new_lines: list[str] = []
        in_entry = False
        for line in lines:
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                in_entry = s == "[Desktop Entry]"
                new_lines.append(line)
                continue
            if in_entry and "=" in line:
                k, v = line.split("=", 1)
                if k in ("Name", "Name[fr]", "GenericName", "GenericName[fr]", "Comment", "Comment[fr]"):
                    if re.search(r"\b(debian|kde)\b", v, re.I):
                        v2 = sanitize_brand_text(v)
                        line = f"{k}={v2}"
                        changed = True
            new_lines.append(line)
        if changed:
            df.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
            audit["sanitized"].append(name)
        audit["visible"].append(name)

    audit_out = root / "usr/share/mazz-os/app-curation-audit.json"
    audit_out.parent.mkdir(parents=True, exist_ok=True)
    audit_out.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply MAZZ OS application menu curation")
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    audit = apply_curation(args.root, args.config)
    print(
        f"OK — app-curation appliquee : {len(audit['visible'])} visibles, "
        f"{len(audit['hidden'])} masquees, {len(audit['sanitized'])} nettoyees."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
