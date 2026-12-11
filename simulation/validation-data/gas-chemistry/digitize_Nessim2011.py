#!/usr/bin/env python3
"""Digitize Fig. 3 of Nessim et al., Carbon 49, 804-810 (2011), doi 10.1016/j.carbon.2010.10.018.

    python3 -I digitize_Nessim2011.py <path to the article PDF> [outdir]

Fig. 3 (PDF p. 5) is one 200 dpi color raster (867 x 1050 px): partial pressures of the volatile
organic compounds (top chart, log axis 1e-6 to 1 atm) and PAHs (bottom chart, 1e-11 to 1e-5 atm) in
the furnace exhaust against the gas preheat temperature (growth zone at 475 C). The same VOC data are
Fig. 9.4 of Nessim's 2009 MIT thesis (grayscale scan); see digitize_Nessim2009thesis.py.

The script extracts the image with poppler's `pdfimages`, finds the tick marks, fits the axis
calibrations (printing the residuals) and converts the marker centers listed in PICKS. The picks
were made by classifying each pixel to the nearest legend color, removing lines with a 5 px binary
opening, labeling the blobs and telling shapes apart by fill ratio (circles, squares, diamonds);
markers hidden behind others were read by hand on 3x zoomed crops (how = manual).
"""
from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

# chart, species, x_px, y_px, how, confidence
PICKS = [
    # ---- VOC chart (top); x columns: 0 C (109.7), 22 C (183.2), 710 (264.3), 730 (371.3), 750 (477.8), 770 (584.8)
    ("voc", "H2", 110.0, 59.0, "auto ring", "high"), ("voc", "H2", 183.0, 61.5, "auto ring", "high"),
    ("voc", "H2", 264.0, 62.5, "auto ring", "high"), ("voc", "H2", 371.5, 63.0, "auto ring", "high"),
    ("voc", "H2", 478.0, 62.5, "auto ring", "high"), ("voc", "H2", 585.0, 66.0, "auto ring", "high"),
    ("voc", "Ar", 110.0, 87.5, "auto ring", "medium"), ("voc", "Ar", 183.0, 80.0, "auto ring", "high"),
    ("voc", "Ar", 264.0, 79.5, "auto ring", "high"), ("voc", "Ar", 371.0, 79.0, "auto ring", "high"),
    ("voc", "Ar", 478.0, 81.5, "auto ring", "medium"), ("voc", "Ar", 585.0, 81.0, "auto ring", "high"),
    ("voc", "C2H4", 110.0, 92.0, "manual (two fragments under the Ar ring)", "medium"),
    ("voc", "C2H4", 183.4, 93.9, "auto", "high"), ("voc", "C2H4", 264.3, 100.5, "auto", "high"),
    ("voc", "C2H4", 371.4, 102.4, "auto", "high"), ("voc", "C2H4", 477.7, 103.5, "auto", "high"),
    ("voc", "C2H4", 584.9, 103.3, "auto", "high"),
    ("voc", "C2H6", 264.1, 145.1, "auto", "high"), ("voc", "C2H6", 371.4, 137.4, "auto", "high"),
    ("voc", "C2H6", 477.9, 127.9, "auto", "high"), ("voc", "C2H6", 584.9, 130.1, "auto", "high"),
    ("voc", "CH4", 109.7, 443.0, "auto", "high"), ("voc", "CH4", 264.6, 241.6, "auto (line attached)", "medium"),
    ("voc", "CH4", 371.4, 222.6, "auto", "high"), ("voc", "CH4", 477.7, 193.6, "auto", "high"),
    ("voc", "CH4", 584.9, 181.0, "auto", "high"),
    ("voc", "C3H6", 264.3, 270.5, "auto", "high"), ("voc", "C3H6", 371.3, 259.5, "auto", "high"),
    ("voc", "C3H6", 477.5, 252.4, "manual (merged with the benzene diamond; top marker)", "medium"),
    ("voc", "C3H6", 584.4, 254.4, "auto (partly hidden)", "medium"),
    ("voc", "C6H6", 183.4, 322.6, "auto", "high"), ("voc", "C6H6", 264.4, 331.2, "auto", "high"),
    ("voc", "C6H6", 371.4, 298.6, "auto", "high"),
    ("voc", "C6H6", 477.5, 260.4, "manual (merged with the propylene circle; bottom marker)", "medium"),
    ("voc", "C6H6", 583.7, 243.9, "auto (partly hidden by the arrowhead)", "medium"),
    ("voc", "1,3-C4H6", 264.4, 251.7, "auto", "high"), ("voc", "1,3-C4H6", 371.4, 241.4, "auto", "high"),
    ("voc", "1,3-C4H6", 477.7, 239.6, "auto", "high"),
    ("voc", "1,3-C4H6", 585.0, 243.3, "manual (mostly hidden behind the benzene diamond)", "low"),
    ("voc", "C4H4", 264.0, 308.5, "auto", "high"), ("voc", "C4H4", 478.0, 298.5, "auto", "high"),
    ("voc", "C4H4", 585.0, 305.5, "manual (top edge visible above the pentane square)", "low"),
    ("voc", "1,2-C4H6", 264.0, 344.0, "manual (fragments around the cyclohexane diamond)", "low"),
    ("voc", "1,2-C4H6", 371.0, 360.5, "auto", "high"), ("voc", "1,2-C4H6", 478.0, 332.0, "auto", "high"),
    ("voc", "1,2-C4H6", 585.0, 335.0, "auto", "high"),
    ("voc", "C3H4-p", 264.4, 378.4, "auto", "high"),
    ("voc", "C3H4-p", 371.7, 363.3, "manual (partly hidden)", "low"),
    ("voc", "C3H4-p", 478.0, 346.7, "manual (partly hidden)", "low"),
    ("voc", "C3H4-p", 584.6, 348.6, "auto", "high"),
    ("voc", "C5H10", 264.0, 406.0, "auto", "high"), ("voc", "C5H10", 371.0, 402.0, "auto", "high"),
    ("voc", "C5H10", 478.0, 398.0, "auto", "high"), ("voc", "C5H10", 584.9, 408.8, "auto", "high"),
    ("voc", "C5H12", 371.0, 333.5, "auto", "high"), ("voc", "C5H12", 478.0, 312.0, "auto", "high"),
    ("voc", "C5H12", 585.0, 308.0, "auto", "high"),
    ("voc", "C6-hexene/hexane", 264.0, 363.1, "auto (partly hidden)", "medium"),
    ("voc", "C6-hexene/hexane", 477.6, 413.4, "auto", "high"), ("voc", "C6-hexene/hexane", 584.5, 422.0, "auto", "high"),
    ("voc", "c-C6H12", 264.1, 352.4, "auto", "high"), ("voc", "c-C6H12", 371.1, 349.5, "auto", "high"),
    ("voc", "c-C6H12", 477.6, 350.6, "auto", "high"), ("voc", "c-C6H12", 584.6, 366.0, "auto", "high"),
    # ---- PAH chart (bottom); x columns: 22 C (124.0), 710 (242.1), 730 (337.3), 750 (432.7), 770 (528.0)
    ("pah", "naphthalene", 124.6, 684.4, "auto (partly hidden by acenaphthylene)", "medium"),
    ("pah", "naphthalene", 242.1, 729.1, "auto", "high"), ("pah", "naphthalene", 337.2, 723.0, "auto", "high"),
    ("pah", "naphthalene", 432.8, 695.5, "auto", "high"), ("pah", "naphthalene", 528.0, 662.2, "auto", "high"),
    ("pah", "acenaphthylene", 124.0, 693.4, "auto", "high"), ("pah", "acenaphthylene", 242.1, 698.1, "auto", "high"),
    ("pah", "acenaphthylene", 337.2, 690.5, "auto", "high"), ("pah", "acenaphthylene", 432.8, 711.1, "auto", "high"),
    ("pah", "acenaphthylene", 528.0, 709.5, "auto", "high"),
    ("pah", "acenaphthene", 123.9, 741.9, "auto", "high"),
    ("pah", "fluorene", 124.0, 753.5, "auto", "high"), ("pah", "fluorene", 242.1, 785.1, "auto", "high"),
    ("pah", "fluorene", 337.2, 783.5, "auto", "high"), ("pah", "fluorene", 432.8, 789.1, "auto", "high"),
    ("pah", "fluorene", 528.0, 788.8, "auto", "high"),
    ("pah", "phenanthrene", 124.0, 830.0, "auto", "high"), ("pah", "phenanthrene", 242.2, 811.5, "auto", "high"),
    ("pah", "phenanthrene", 337.4, 806.0, "auto", "high"), ("pah", "phenanthrene", 432.5, 806.2, "auto", "high"),
    ("pah", "phenanthrene", 528.0, 818.0, "auto", "high"),
    ("pah", "anthracene", 123.9, 868.8, "auto", "high"), ("pah", "anthracene", 242.1, 855.8, "auto", "high"),
    ("pah", "anthracene", 337.4, 849.1, "auto", "high"), ("pah", "anthracene", 432.8, 843.8, "auto", "high"),
    ("pah", "anthracene", 528.0, 862.0, "auto", "high"),
    ("pah", "pyrene", 337.5, 936.5, "auto", "high"), ("pah", "pyrene", 432.5, 901.5, "auto", "high"),
    ("pah", "pyrene", 528.0, 889.5, "auto", "high"),
    ("pah", "fluoranthene", 432.8, 910.6, "auto", "high"), ("pah", "fluoranthene", 528.0, 906.5, "auto", "high"),
    ("pah", "benz[a]anthracene", 528.0, 921.0, "auto", "high"), ("pah", "chrysene", 528.0, 930.5, "auto", "high"),
]


def grp(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 2:
            out.append(float(np.mean(cur)))
            cur = []
        cur.append(i)
    if cur:
        out.append(float(np.mean(cur)))
    return out


def main() -> int:
    pdf, outdir = sys.argv[1], Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdfimages", "-f", "5", "-l", "5", "-png", pdf, f"{td}/p5"], check=True)
        a = np.asarray(Image.open(Path(td) / "p5-000.png").convert("RGB")).astype(int)
    g = a.sum(axis=2)

    def rowticks(x0, x1, y0, y1):
        s = (g[y0:y1, x0:x1] < 300).sum(axis=1)
        return grp([y0 + i for i in range(len(s)) if s[i] >= 4])

    def colticks(y0, y1, x0, x1):
        s = (g[y0:y1, x0:x1] < 300).sum(axis=0)
        return grp([x0 + j for j in range(len(s)) if s[j] >= 4])

    # VOC chart: frame y 40.5 (1e0) and 485.5 (1e-6); inner ticks at 1e-1 ... 1e-5
    vy = [40.5] + rowticks(95, 102, 42, 485) + [485.5]
    vfit = np.polyfit(vy, [0, -1, -2, -3, -4, -5, -6], 1)
    vxt = [t for t in colticks(42, 49, 95, 637) if t > 240]          # 710 ... 770 C
    vxfit = np.polyfit(vxt, 710 + 10 * np.arange(len(vxt)), 1)
    vlt = [t for t in colticks(42, 49, 95, 637) if t < 185]          # 0, 5, 10, 15, 20 C
    vlfit = np.polyfit(vlt, 5 * np.arange(len(vlt)), 1)
    # PAH chart: frame y 621.5 (1e-5) and 985 (1e-11)
    py_ = [621.5] + rowticks(90, 97, 623, 984) + [985.0]
    pfit = np.polyfit(py_, [-5, -6, -7, -8, -9, -10, -11], 1)
    pxt = [t for t in colticks(623, 630, 90, 574) if t > 230]        # 710 ... 770 C
    pxfit = np.polyfit(pxt, 710 + 10 * np.arange(len(pxt)), 1)
    plfit = np.polyfit([88.5, 123.5, 159.5], [20, 22, 24], 1)       # frame = 20 C, ticks 22 and 24 C
    for name, ys, fit, vals in (("VOC y", vy, vfit, range(0, -7, -1)), ("PAH y", py_, pfit, range(-5, -12, -1))):
        print(f"{name}: {len(ys)} ticks, {-1 / fit[0]:.2f} px/decade, max residual "
              f"{np.abs(np.polyval(fit, ys) - np.array(list(vals))).max():.4f} decade")
    print(f"VOC x: ticks {['%.1f' % t for t in vxt]} -> {1 / vxfit[0]:.3f} px/C; PAH x: {['%.1f' % t for t in pxt]} -> {1 / pxfit[0]:.3f} px/C")

    rows = []
    for chart, sp, x, y, how, conf in PICKS:
        if chart == "voc":
            T = np.polyval(vxfit, x) if x > 205 else np.polyval(vlfit, x)
            lp = np.polyval(vfit, y)
        else:
            T = np.polyval(pxfit, x) if x > 190 else np.polyval(plfit, x)
            lp = np.polyval(pfit, y)
        rows.append([chart, sp, round(float(T), 1), f"{10 ** lp:.3g}", round(float(lp), 3), how, conf, x, y])
    with open(outdir / "Nessim2011_fig3_digitized.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["chart", "species", "T_axis_C", "p_atm", "log10_p", "how", "confidence", "x_px", "y_px"])
        w.writerows(rows)
    for r in rows:
        print(r[:7])
    return 0


if __name__ == "__main__":
    sys.exit(main())
