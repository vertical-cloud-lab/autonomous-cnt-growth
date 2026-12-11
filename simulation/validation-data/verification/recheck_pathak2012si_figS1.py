#!/usr/bin/env python3
"""Independent re-extraction (cross-check) of Pathak et al. 2012 (ACS Nano 6, 2189) Supporting
Information Fig. S1, written by Run 10's main thread without looking at the batch 3 helper's
`forest-mechanics/digitize_pathak2012si.py`; the dataset itself is
`forest-mechanics/pathak2012si_figS1_viscoelastic.csv`. Comparison in VERIFICATION.md (07:32 row).

    python3 -I recheck_pathak2012si_figS1.py /path/to/nn300376j_si_002.pdf [out.csv]

The SI PDF (CaltechAUTHORS record ameq3-fts69, file nn300376j_si_002.pdf) draws Fig. S1 as vector
paths on its first page: each marker is an 8 x 8 pt circle (filled or open) and each error bar a
set of vertical line segments through the marker's center. x is calibrated on the tick-label centers
(shared by the three panels); y, per panel, on the tick marks next to each label. The script prints the
largest distance of any y tick mark (major or minor) from its calibrated value. A marker whose error bar is hidden by the marker itself is
written with sd empty and sd_note "bar within marker", meaning the SD is below half the marker height.
"""
from __future__ import annotations

import csv
import sys

import numpy as np
import pymupdf

PANELS = {  # y tick labels per panel: value -> label text
    "a": ("storage modulus", "MPa", ["0", "100", "200", "300", "400", "500"], (15, 225)),
    "b": ("loss modulus", "MPa", ["0", "10", "20", "30", "40", "50", "60"], (230, 437)),
    "c": ("tan delta", "-", ["0", "0.02", "0.04", "0.06", "0.08", "0.1", "0.12", "0.14"], (455, 650)),
}
X_LABELS = ["0", "10", "20", "30", "40", "50", "60"]
MARKER_PT = 8.0
NOMINAL_HZ = [1, 5, 10, 20, 30, 40, 50]  # the frequencies the markers sit at (the text: 1 to 50 Hz)


def main() -> int:
    page = pymupdf.open(sys.argv[1])[0]
    words = [(w[4], (w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in page.get_text("words")]
    xl = sorted([(x, float(t)) for t, x, y in words if t in X_LABELS and abs(y - 655.6) < 2])
    ax = np.polyfit([p for p, _ in xl], [v for _, v in xl], 1)
    cal = {}
    for k, (_, _, labels, (y0, y1)) in PANELS.items():
        pts = [(y, float(t)) for t, x, y in words if t in labels and x < 156 and y0 < y < y1]
        cal[k] = np.polyfit([y for y, _ in pts], [v for _, v in pts], 1)
    drawings = page.get_drawings()
    # refine: move each label's calibration point onto the nearest tick mark on the left frame
    for k, (_, _, labels, (y0, y1)) in PANELS.items():
        ticks = [d["rect"].y0 for d in drawings if d["rect"].height < 0.5 and 2 < d["rect"].width < 6
                 and 167.5 < d["rect"].x0 < 170.0 and y0 - 3 < d["rect"].y0 < y1]
        pts = [(y, float(t)) for t, x, y in words if t in labels and x < 156 and y0 < y < y1]
        snapped = [(min(ticks, key=lambda q: abs(q - y)), v) for y, v in pts]
        cal[k] = np.polyfit([y for y, _ in snapped], [v for _, v in snapped], 1)
    # y tick marks: short horizontal lines touching the left frame; report the calibration residual
    worst = 0.0
    for k, (_, _, labels, (y0, y1)) in PANELS.items():
        # tick marks start on the left frame line (x about 168.8 pt); error-bar caps at 1 Hz start right of it
        ticks = [d["rect"].y0 for d in drawings if d["rect"].height < 0.5 and 2 < d["rect"].width < 6
                 and 167.5 < d["rect"].x0 < 170.0 and y0 < d["rect"].y0 < y1]
        vals = np.polyval(cal[k], ticks)
        step = float(labels[1]) - float(labels[0])
        half = step / 2  # major ticks at the labels, minor ticks halfway
        worst = max(worst, max(abs(v - round(v / half) * half) / step for v in vals))
    print(f"largest y tick residual: {worst:.4f} of a label step", file=sys.stderr)
    marks = [d for d in drawings if "".join(i[0] for i in d["items"]) == "cccc"
             and abs(d["rect"].width - MARKER_PT) < 0.6 and d["rect"].x0 > 160]
    vlines = [d["rect"] for d in drawings if d["rect"].width < 0.5 and 0.5 < d["rect"].height < 40]
    rows = []
    for m in marks:
        cx, cy = (m["rect"].x0 + m["rect"].x1) / 2, (m["rect"].y0 + m["rect"].y1) / 2
        panel = next((k for k, v in PANELS.items() if v[3][0] < cy < v[3][1]), None)
        if panel is None:
            continue
        freq = float(np.polyval(ax, cx))
        nominal = min(NOMINAL_HZ, key=lambda f: abs(f - freq))
        if abs(nominal - freq) > 1.0:  # the legend markers in panel c sit near 8 Hz
            continue
        # the error bar: vertical segments at the marker's x, grown outward from the marker while they
        # touch (so a bar of the other series at the same frequency is not merged in)
        col = [r for r in vlines if abs((r.x0 + r.x1) / 2 - cx) < 0.6]
        top, bot = cy - MARKER_PT / 2, cy + MARKER_PT / 2
        grown = True
        while grown:
            grown = False
            for r in col:
                if r.y1 >= top - 0.6 and r.y0 <= bot + 0.6 and (r.y0 < top - 1e-6 or r.y1 > bot + 1e-6):
                    top, bot, grown = min(top, r.y0), max(bot, r.y1), True
        value = float(np.polyval(cal[panel], cy))
        half = (float(np.polyval(cal[panel], top)) - float(np.polyval(cal[panel], bot))) / 2
        visible = (bot - top) > MARKER_PT + 0.5
        state = "post-densification" if m.get("fill") is not None else "pre-densification"
        rows.append([panel, PANELS[panel][0], state, nominal, round(freq, 2), value, half if visible else None,
                     "" if visible else "bar within marker", PANELS[panel][1], cy])
    rows.sort(key=lambda r: (r[0], r[2], r[3]))
    # where the two states' markers at one frequency overlap, their error bars cannot be told apart
    ycen = {(r[0], r[2], r[3]): r[9] for r in rows}
    for r in rows:
        other = "pre-densification" if r[2] == "post-densification" else "post-densification"
        if (r[0], other, r[3]) in ycen and abs(ycen[(r[0], other, r[3])] - r[9]) < MARKER_PT:
            r[7] = (r[7] + "; " if r[7] else "") + "markers of the two states overlap, so the bar may belong to either"
            r[6] = None
    out = open(sys.argv[2], "w", newline="") if len(sys.argv) > 2 else sys.stdout
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["panel", "quantity", "state", "frequency_Hz", "frequency_read_Hz", "value", "sd", "sd_note", "unit"])
    for r in rows:
        dec = 4 if r[8] == "-" else 1
        w.writerow([r[0], r[1], r[2], r[3], f"{r[4]:.1f}", f"{r[5]:.{dec}f}",
                    "" if r[6] is None else f"{r[6]:.{dec}f}", r[7], r[8]])
    print(f"{len(rows)} markers", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
