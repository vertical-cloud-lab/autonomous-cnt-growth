#!/usr/bin/env python3
"""The 4:26 still for the v5 re-cut: what Facilities must tell us about each candidate room, counted from the
checklist itself (design/lab-layout/site-requirements.md), so the picture cannot drift from the document.

    python design/v4-mechanical-fixes/site_figure.py      # writes out/site_checklist.png (1920 x 1080)

A row counts as "Facilities to supply" for a room when that room's cell asks for an answer or a measurement
("Facilities", "EHS", "OIT", "to measure", "To check"); rows whose cells say "none needed" are left out.
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "design" / "lab-layout" / "site-requirements.md"
ASK = re.compile(r"Facilities|EHS|OIT|to measure|To measure|To check|to check")


def count() -> list[tuple[str, int, int, int]]:
    """[(section, rows, Rob's lab asks, Tidy room asks)] in the document's order."""
    out, sec = [], None
    for line in SRC.read_text().splitlines():
        if line.startswith("## ") and line[3:4].isdigit():
            sec = re.sub(r"^\d+\.\s*", "", line[3:]).strip()
            out.append([sec, 0, 0, 0])
        elif sec and line.startswith("| ") and not line.startswith("| Item") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4:
                continue
            out[-1][1] += 1
            out[-1][2] += bool(ASK.search(cells[2]))
            out[-1][3] += bool(ASK.search(cells[3]))
    return [tuple(r) for r in out if r[1]]


SHORT = {"Cooling water and room temperature": "Cooling water, room temperature",
         "Fire protection and gas detection": "Fire protection, gas detection",
         "Doors and the delivery path": "Doors, delivery path", "Gases and compressed air": "Gases, compressed air"}


def figure(rows) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = sorted(rows, key=lambda r: r[2])
    n_rob, n_tidy = sum(r[2] for r in rows), sum(r[3] for r in rows)
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    fig.subplots_adjust(left=0.40, right=0.95, top=0.84, bottom=0.12)
    y = list(range(len(rows)))
    ax.barh(y, [r[2] for r in rows], height=0.62, color="#2f6db5")
    for v, r in zip(y, rows):
        ax.text(r[2] + 0.12, v, f"{r[2]}", fontsize=30, va="center", color="#222")
    ax.set_yticks(y, [SHORT.get(r[0], r[0]) for r in rows], fontsize=30)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(r[2] for r in rows) + 1.2)
    ax.set_xticks([])
    for sp in ("top", "right", "bottom", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_xlabel("open items in Rob's lab", fontsize=30)
    fig.text(0.03, 0.93, f"Each room has {n_rob} items to answer or measure",
             fontsize=44, fontweight="bold", va="center", color="#111")
    fig.text(0.03, 0.025, f"REAL  \u00b7  rows counted in design/lab-layout/site-requirements.md; the Tidy room "
             f"needs {n_tidy}", fontsize=24, color="#888")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    for t in fig.findobj(plt.Text):
        if t.get_text() and t.get_visible():
            b = t.get_window_extent(r)
            assert b.x0 >= -0.5 and b.x1 <= fig.bbox.width + 0.5, f"clipped: {t.get_text()!r}"
    out = HERE / "out" / "site_checklist.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    return out


if __name__ == "__main__":
    rows = count()
    for r in rows:
        print(f"{r[0]:45s} rows {r[1]:2d}  Rob's lab {r[2]:2d}  Tidy room {r[3]:2d}")
    print("wrote", figure(rows))
