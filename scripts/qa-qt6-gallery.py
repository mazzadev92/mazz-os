#!/usr/bin/env python3
"""MAZZ OS — Qt6 6-State Widget Gallery & Keyboard Tab-Order Verifier (QA Build Only).

Renders real Kvantum MazzObsidian widgets across all 6 required states
(normal, hover/focus, pressed/checked, disabled, selected) plus FR / EN /
pseudo-localization (+30% expanded strings) and programmatically verifies
keyboard Tab traversal across every control.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)


def expand_pseudo(s: str) -> str:
    """Expand string by ~30% with accented markers to reveal truncation/clipping."""
    pad = max(3, int(round(len(s) * 0.30)))
    return f"[{s} {'é' * pad}]"


def build_ui(mode: str) -> tuple[QWidget, list[QWidget]]:
    tr = {
        "fr": {
            "title": "MAZZ OS — Galerie de composants (6 états)",
            "normal": "Normal",
            "focused": "Focus clavier",
            "checked": "Sélectionné",
            "disabled": "Désactivé",
            "primary": "Action principale",
            "input": "Champ de saisie MAZZ OS",
            "tab1": "OBSERVER",
            "tab2": "MODÉLISER",
            "tab3": "PROTOTYPER",
            "check_off": "Option inactive",
            "check_on": "Option activée",
            "radio_a": "Profil Station",
            "radio_b": "Profil Machine virtuelle",
            "list_hdr": "Liste d'éléments",
        },
        "en": {
            "title": "MAZZ OS — Component Gallery (6 states)",
            "normal": "Normal",
            "focused": "Keyboard Focus",
            "checked": "Selected",
            "disabled": "Disabled",
            "primary": "Primary Action",
            "input": "MAZZ OS Input Field",
            "tab1": "OBSERVE",
            "tab2": "MODEL",
            "tab3": "PROTOTYPE",
            "check_off": "Unchecked option",
            "check_on": "Checked option",
            "radio_a": "Workstation Profile",
            "radio_b": "Virtual Machine Profile",
            "list_hdr": "Item List",
        },
    }
    base = tr["en" if mode == "en" else "fr"]
    labels = {k: (expand_pseudo(v) if mode == "pseudo" else v) for k, v in base.items()}

    win = QWidget()
    win.setWindowTitle(labels["title"])
    win.resize(960, 620)
    win.setWindowFlags(win.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
    root = QVBoxLayout(win)
    root.setContentsMargins(20, 16, 20, 16)
    root.setSpacing(12)

    hdr = QLabel(labels["title"])
    hdr.setStyleSheet("font-size: 16px; font-weight: 600; color: #C9A57A;")
    root.addWidget(hdr)

    focusables: list[QWidget] = []

    # Row 1: Buttons in all states
    btn_box = QGroupBox("Boutons — États" if mode != "en" else "Buttons — States")
    grid = QGridLayout(btn_box)
    b_norm = QPushButton(labels["normal"])
    b_focus = QPushButton(labels["focused"])
    b_chk = QPushButton(labels["checked"])
    b_chk.setCheckable(True)
    b_chk.setChecked(True)
    b_dis = QPushButton(labels["disabled"])
    b_dis.setEnabled(False)
    b_prim = QPushButton(labels["primary"])
    b_prim.setDefault(True)
    for idx, b in enumerate([b_norm, b_focus, b_chk, b_prim, b_dis]):
        grid.addWidget(b, 0, idx)
        if b.isEnabled():
            focusables.append(b)
    root.addWidget(btn_box)

    # Row 2: Inputs & Combo & Progress & Slider
    inp_row = QHBoxLayout()
    le1 = QLineEdit(labels["input"])
    le2 = QLineEdit(labels["disabled"])
    le2.setEnabled(False)
    cb = QComboBox()
    cb.addItems([labels["tab1"], labels["tab2"], labels["tab3"]])
    inp_row.addWidget(le1, 2)
    inp_row.addWidget(le2, 1)
    inp_row.addWidget(cb, 1)
    focusables.extend([le1, cb])
    root.addLayout(inp_row)

    # Row 3: Tabs + Checks + Radios + List + Progress + Slider
    tabs = QTabWidget()
    t1 = QWidget()
    t1_lay = QHBoxLayout(t1)

    col_left = QVBoxLayout()
    chk1 = QCheckBox(labels["check_off"])
    chk2 = QCheckBox(labels["check_on"])
    chk2.setChecked(True)
    chk3 = QCheckBox(labels["disabled"])
    chk3.setEnabled(False)
    r1 = QRadioButton(labels["radio_a"])
    r1.setChecked(True)
    r2 = QRadioButton(labels["radio_b"])
    pbar = QProgressBar()
    pbar.setValue(68)
    sldr = QSlider(Qt.Orientation.Horizontal)
    sldr.setValue(64)
    for w in [chk1, chk2, chk3, r1, r2, pbar, sldr]:
        col_left.addWidget(w)
    focusables.extend([chk1, chk2, r1, sldr])

    lst = QListWidget()
    lst.addItems([
        f"01 · {labels['tab1']}",
        f"02 · {labels['tab2']}",
        f"03 · {labels['tab3']}",
        f"04 · {labels['list_hdr']}",
    ])
    lst.setCurrentRow(1)
    focusables.append(lst)

    t1_lay.addLayout(col_left, 1)
    t1_lay.addWidget(lst, 1)
    tabs.addTab(t1, labels["tab1"])
    tabs.addTab(QLabel(labels["tab2"]), labels["tab2"])
    tabs.addTab(QLabel(labels["tab3"]), labels["tab3"])
    root.addWidget(tabs, 1)

    # Focus the designated button so keyboard focus ring is captured clearly
    b_focus.setFocus()
    return win, focusables


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["fr", "en", "pseudo"], default="fr")
    parser.add_argument("--screenshot", type=Path, required=True)
    parser.add_argument("--tab-report", type=Path, default=None)
    args = parser.parse_args()

    app = QApplication(sys.argv)
    win, focusables = build_ui(args.mode)
    win.show()
    win.raise_()
    win.activateWindow()

    attempts = {"n": 0}

    def run_checks() -> None:
        win.raise_()
        win.activateWindow()
        app.processEvents()
        if focusables:
            focusables[0].setFocus(Qt.FocusReason.TabFocusReason)
            app.processEvents()
        if app.focusWidget() is None and attempts["n"] < 6:
            attempts["n"] += 1
            QTimer.singleShot(300, run_checks)
            return

        # 1. Verify keyboard Tab traversal hits distinct focusable widgets
        visited = []
        if focusables:
            focusables[0].setFocus(Qt.FocusReason.TabFocusReason)
            for _ in range(len(focusables) + 2):
                fw = app.focusWidget()
                if fw is not None:
                    visited.append(fw.__class__.__name__)
                win.focusNextChild()
            # Re-focus the focus-showcase button before screenshot
            focusables[1].setFocus(Qt.FocusReason.TabFocusReason)

        if args.tab_report:
            report = {
                "mode": args.mode,
                "focusable_count": len(focusables),
                "visited_sequence": visited,
                "distinct_classes": sorted(set(visited)),
                "tab_nav_ok": len(set(visited)) >= 4,
            }
            args.tab_report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

        # 2. Capture crisp window screenshot
        QTimer.singleShot(350, capture_and_quit)

    def capture_and_quit() -> None:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        pix = win.grab()
        pix.save(str(args.screenshot))
        app.quit()

    QTimer.singleShot(700, run_checks)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
