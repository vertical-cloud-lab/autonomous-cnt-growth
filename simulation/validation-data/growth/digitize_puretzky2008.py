#!/usr/bin/env python3
"""Digitize Puretzky et al. 2008 (Nanotechnology 19, 055605), Fig. 3a and 3b: VA-CNT array length vs
time from real-time video imaging (C2H2/H2/Ar, 730 C, 750 Torr), including pauses, regrowth and
sudden termination, and three repeat runs. Source copy: the ORNL group web page PDF (authors' copy).

    python3 -I digitize_puretzky2008.py /tmp/.../puretzky2008_ornl.pdf [out_dir]

Fig. 3 is one 1071 x 492 px RGB raster on PDF page 3. Axes are calibrated by least squares on the
tick marks (found from darkness profiles inside each frame; residual printed). Fig. 3a and curve 3
of Fig. 3b are black filled circles (centroids after a 5 x 5 binary opening). Curves 1 (dark gray,
gray level about 104, dense squares) and 2 (light gray, about 180, diamonds joined by a line) of
Fig. 3b are traced as the mean row of their gray level in each pixel column and resampled every
1 min. Labels, leader lines and the inset of Fig. 3b are masked out.
"""
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage

PAGE = 3


def load(pdf):
    doc = pymupdf.open(pdf)
    page = doc[PAGE - 1]
    big = [im for im in page.get_images(full=True) if im[2] > 500][0]
    pix = pymupdf.Pixmap(doc, big[0])
    if pix.n - pix.alpha >= 4:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
    return arr.astype(float).mean(axis=2)


def refine(g, approx, axis, band, half=3):
    out = []
    for p in approx:
        if axis == "y":
            w = (255 - g[p - half:p + half + 1, band[0]:band[1]]).sum(axis=1)
        else:
            w = (255 - g[band[0]:band[1], p - half:p + half + 1]).sum(axis=0)
        out.append(p - half + float((w * np.arange(len(w))).sum() / w.sum()))
    return out


def fit(px, val, name):
    k, b = np.polyfit(np.asarray(px, float), np.asarray(val, float), 1)
    res = float(np.abs(np.asarray(val) - (k * np.asarray(px) + b)).max())
    print(f"{name}: value = {k:.5f} * px + {b:.3f}; max residual {res:.3g}")
    return k, b, res


def dots(g, box, excl=(), lo=0, hi=60, k=5, min_area=25):
    x0, y0, x1, y1 = box
    m = (g[y0:y1, x0:x1] >= lo) & (g[y0:y1, x0:x1] <= hi)
    for ex0, ey0, ex1, ey1 in excl:
        m[max(ey0 - y0, 0):max(ey1 - y0, 0), max(ex0 - x0, 0):max(ex1 - x0, 0)] = False
    m = ndimage.binary_opening(m, structure=np.ones((k, k)))
    lab, n = ndimage.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if ys.size >= min_area and xs.ptp() < 16 and ys.ptp() < 16:
            out.append((xs.mean() + x0, ys.mean() + y0))
    return sorted(out)


def trace(g, box, lo, hi, excl=()):
    x0, y0, x1, y1 = box
    m = (g >= lo) & (g <= hi)
    for ex0, ey0, ex1, ey1 in excl:
        m[ey0:ey1, ex0:ex1] = False
    xs, ys = [], []
    for x in range(x0, x1):
        r = np.nonzero(m[y0:y1, x])[0]
        if r.size >= 2:
            xs.append(x); ys.append(r.mean() + y0)
    return np.array(xs, float), np.array(ys, float)


def main():
    pdf = sys.argv[1]
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    g = load(pdf)
    # Fig. 3a frame x 95.5-498.5, y 61-423; ticks inside the frame
    ay = fit(refine(g, [62, 107, 152, 197, 243, 288, 333, 378], "y", (98, 104)), [800, 700, 600, 500, 400, 300, 200, 100], "3a length (um)")
    ax = fit(refine(g, [163, 230, 298, 365, 432], "x", (415, 421)), [10, 20, 30, 40, 50], "3a time (min)")
    # Fig. 3b frame x 640.5-1047, y 60-424
    by = fit(refine(g, [60, 133, 206, 279, 352], "y", (643, 649)), [1000, 800, 600, 400, 200], "3b length (um)")
    bx = fit(refine(g, [722, 804, 885, 966], "x", (416, 422)), [20, 40, 60, 80], "3b time (min)")

    a_pts = dots(g, (97, 63, 497, 421))
    labels = ((805, 110, 845, 160), (885, 130, 925, 175), (940, 170, 975, 212), (855, 235, 1046, 422))
    c3 = dots(g, (642, 62, 1046, 423), excl=labels)
    c1x, c1y = trace(g, (642, 62, 1046, 423), 85, 125, excl=labels)
    c2x, c2y = trace(g, (642, 62, 1046, 423), 170, 192, excl=labels)

    rows = [("3a", "single run", round(ax[0] * x + ax[1], 2), round(ay[0] * y + ay[1], 1), "marker") for x, y in a_pts]
    rows += [("3b", "run 3", round(bx[0] * x + bx[1], 2), round(by[0] * y + by[1], 1), "marker") for x, y in c3]
    for name, xs, ys in (("run 1", c1x, c1y), ("run 2", c2x, c2y)):
        t = bx[0] * xs + bx[1]
        L = by[0] * ys + by[1]
        grid = np.arange(0, 100.01, 1.0)
        Lg = np.interp(grid, t, L, left=np.nan, right=np.nan)
        # drop grid points that fall in gaps longer than 2 min of the trace (occluded by other curves)
        for tt, ll in zip(grid, Lg):
            if np.isfinite(ll) and np.min(np.abs(t - tt)) < 2.0:
                rows.append(("3b", name, round(float(tt), 2), round(float(max(ll, 0.0)), 1), "trace"))
    print("3a points:", len(a_pts), "run 3 points:", len(c3))
    print("3a last 5:", rows[len(a_pts) - 5:len(a_pts)])
    out = outdir / "puretzky2008_fig3.csv"
    with open(out, "w") as fh:
        fh.write("\n".join([
            "# dataset: puretzky2008_fig3",
            "# title: VA-CNT array length vs time from real-time video imaging (C2H2/H2/Ar, 730 C, 750 Torr, Al/Mo/Fe on Si): linear growth, pause or retraction, regrowth and sudden termination; one run (3a) and three repeat runs (3b)",
            "# serves: Run 9 (collective termination and run-to-run variability of height kinetics); Run 2 (in situ side-view height sensing)",
            "# source: A. A. Puretzky, G. Eres, C. M. Rouleau, I. N. Ivanov, D. B. Geohegan, Nanotechnology 19, 055605 (2008)",
            "# doi: 10.1088/0957-4484/19/05/055605",
            "# location: Fig. 3a and 3b, PDF p. 3; text p. 3",
            "# access: oa (authors' copy on the ORNL group web page, https://web.ornl.gov/~geohegandb/publications.html)",
            f"# extraction: digitized-raster (embedded 1071x492 px figure; axes fitted on 4-8 tick marks each, max residual {max(ay[2], ax[2], by[2], bx[2]):.2g} axis units; black circle centroids after a 5x5 opening (3a, run 3); runs 1 and 2 traced by gray level per pixel column and resampled every 1 min; script digitize_puretzky2008.py)",
            "# uncertainty: +/-5 um and +/-0.2 min for markers; +/-8 um for traced runs 1 and 2 (curve 1 is a dense band of squares); traced points are absent where another curve covers them",
            "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; the text gives linear growth from 0 to 0.7 mm in the first 20 min at 0.5 um/s, a pause at 28 min, slight retraction to 41 min, regrowth 41-49 min and sudden termination (p. 3); the digitized 3a curve shows the same stages",
            "# conditions: horizontal quartz tube CVD reactor, Ar 2000 + H2 400 + C2H2 2.4 sccm at 750 Torr total, 730 C; catalyst 10 nm Al, 0.2 nm Mo, 1 nm Fe e-beam evaporated on Si(100), pretreated 10 min at 730 C in Ar/H2; height from side-view camcorder frames (Methods, p. 2); C2H2 partial pressure about 0.75 Torr (agent-derived from flows)",
            "# use: acetylene, not the instrument's C2H4 chemistry, but the same 1 atm hot-wall geometry; run-to-run spread of the termination time and height under identical conditions (3b) is the main value",
            "# units: panel=-; curve=-; time_min=min; length_um=um; kind=-",
            "panel,curve,time_min,length_um,kind",
        ] + [f"{p},{c},{t},{L},{k}" for p, c, t, L, k in rows]) + "\n")
    print("wrote", out, len(rows), "rows")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        (outdir / "out").mkdir(exist_ok=True)
        fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
        a = [(t, L) for p, c, t, L, k in rows if p == "3a"]
        axs[0].plot(*zip(*a), "o-", ms=3, color="#222222")
        for cname, col in (("run 1", "#555555"), ("run 2", "#aaaaaa"), ("run 3", "#000000")):
            pts = [(t, L) for p, c, t, L, k in rows if p == "3b" and c == cname]
            if pts:
                axs[1].plot(*zip(*pts), "o", ms=2.5, color=col, label=cname)
        axs[0].set_xlabel("time (min)"); axs[0].set_ylabel("array length (um)")
        axs[1].set_xlabel("time (min)"); axs[1].set_ylabel("array length (um)"); axs[1].legend(frameon=False, fontsize=7)
        fig.suptitle("Digitized from Puretzky et al., Nanotechnology 19, 055605 (2008), Fig. 3a and 3b (ORNL authors' copy)", fontsize=9)
        fig.tight_layout(); fig.savefig(outdir / "out" / "puretzky2008_fig3_digitized.png", dpi=150)
    except Exception as e:
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
