#!/usr/bin/env python3
"""Digitize Brieland-Shoultz et al. 2014 (Adv. Funct. Mater. 24, 5728) Fig. 6a and 6b: compressive
modulus and strength against density of Al2O3-coated CNT forest micropillars (the "CNT-Al2O3 [this
study]" diamonds only).

    python3 -I digitize_brieland2014.py /path/to/100_brieland_14_ALDscaling.pdf [out.csv]

The figure is a raster (one embedded image on PDF page index 6, printed p. 5734). The script renders
that region at 400 dpi, checks the axis calibration against the drawn gridlines (prints the median
offset), and converts the marker centers below to data. Isolated diamonds were located as connected
components of the dark outline after a 5 x 5 binary opening (which removes the thin fit line and the
gridlines); diamonds that touch another marker were read by eye on 4x zoomed crops with a pixel ruler.

Calibration (frame and gridlines of each panel, log axes):
  panel a: density 20 kg/m3 at x = 193.5 px, 2000 at x = 1261 (533.75 px per decade);
           modulus 100 GPa at y = 392, 1e-4 GPa at y = 1346 (159.0 px per decade)
  panel b: density 20 kg/m3 at x = 194.5 px, 2000 at x = 1267.5 (536.5 px per decade);
           strength 1000 MPa at y = 1492.5, 0.01 MPa at y = 2463 (194.1 px per decade)
"""
from __future__ import annotations

import csv
import sys

import numpy as np
import pymupdf
from scipy.signal import find_peaks

PAGE, CLIP, DPI = 6, (49, 76, 289, 550), 400
A = dict(x0=193.5, ppx=533.75, y_top=392.0, ppy=159.0, top_log=2.0)        # modulus, GPa
B = dict(x0=194.5, ppx=536.5, y_top=1492.5, ppy=194.1, top_log=3.0)        # strength, MPa
# (x_px, y_px, how): marker centers at 400 dpi in the clip above
DIAMONDS_A = [(396.0, 1005.5, "auto"), (451.5, 994.5, "auto"), (544.0, 948.0, "eye"), (680.5, 843.0, "auto"),
              (904.25, 639.5, "eye"), (1040.0, 508.0, "auto"), (1086.75, 499.75, "eye"), (1111.25, 489.25, "eye")]
DIAMONDS_B = [(683.5, 2058.5, "auto"), (909.0, 1808.0, "auto"), (1046.5, 1651.0, "auto"),
              (1092.5, 1627.5, "eye"), (1118.75, 1619.0, "eye")]


def gridline_offset(img: np.ndarray, rows: tuple[int, int], cols: tuple[int, int], top: float, ppd: float, ndec: int) -> float:
    prof = 255 - img[rows[0]:rows[1], cols[0]:cols[1]].astype(float).mean(1)
    pk, _ = find_peaks(prof, prominence=8, distance=4)
    pred = [top + k * ppd for k in range(ndec + 1)] + [top + (k + 1 - np.log10(m)) * ppd for k in range(ndec) for m in range(2, 10)]
    return float(np.median([min(abs(r + rows[0] - p) for p in pred) for r in pk]))


def main() -> int:
    doc = pymupdf.open(sys.argv[1])
    pix = doc[PAGE].get_pixmap(dpi=DPI, clip=pymupdf.Rect(*CLIP), colorspace=pymupdf.csGRAY)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    print(f"panel a: median gridline offset {gridline_offset(img, (385, 1352), (200, 1255), 392.0, 159.0, 6):.2f} px", file=sys.stderr)
    print(f"panel b: median gridline offset {gridline_offset(img, (1488, 2468), (200, 1260), 1492.5, 194.1, 5):.2f} px", file=sys.stderr)
    def unc(px: float, ppd: float) -> float:  # percent change for a reading error of px pixels on a log axis
        return round(100 * (10 ** (px / ppd) - 1), 1)

    def read(cal: dict, x: float, y: float) -> tuple[float, float]:
        return 20 * 10 ** ((x - cal["x0"]) / cal["ppx"]), 10 ** (cal["top_log"] - (y - cal["y_top"]) / cal["ppy"])

    px = {"auto": 1.5, "eye": 3.0}  # marker-center reading error, before adding the gridline residual in quadrature
    res = {"a": 0.73, "b": 0.27}
    out = open(sys.argv[2], "w", newline="") if len(sys.argv) > 2 else sys.stdout
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["point", "coated", "density_kg_m3", "density_unc_percent", "modulus_GPa", "modulus_unc_percent", "modulus_reading",
                "strength_density_kg_m3", "strength_MPa", "strength_unc_percent", "strength_reading"])
    nb = len(DIAMONDS_A) - len(DIAMONDS_B)  # strength panel shows the densest five samples only
    for i, (x, y, how) in enumerate(DIAMONDS_A):
        ea = (px[how] ** 2 + res["a"] ** 2) ** 0.5
        rho, e = read(A, x, y)
        row = [i + 1, "no" if i == 0 else "yes", round(rho, 1), unc(ea, A["ppx"]), round(e, 4 if e < 1 else 2), unc(ea, A["ppy"]), how]
        if i >= nb:
            xb, yb, hb = DIAMONDS_B[i - nb]
            eb = (px[hb] ** 2 + res["b"] ** 2) ** 0.5
            rb, sb = read(B, xb, yb)
            row += [round(rb, 1), round(sb, 3 if sb < 10 else 1), unc(eb, B["ppy"]), hb]
        else:
            row += ["", "", "", ""]
        w.writerow(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
