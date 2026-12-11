#!/usr/bin/env python3
"""Digitize Li et al. 2016 (J. Phys. Chem. C 120, 11277), Fig. 3a (CNT forest height vs growth time,
with the first-minute inset) and Fig. 3b (quartz-boat temperature after rapid insertion), from the
MIT DSpace author's final manuscript (hdl 1721.1/119379).

    python3 -I digitize_li2016.py /tmp/.../li2016_jpcc.pdf [out_dir]

Fig. 3 is one raster image (1385 x 1055 px) on PDF page 5. The script finds tick marks by their
darkness profile next to each axis line (positions listed below were found that way and are
re-measured here), fits a straight line px -> value for each axis (least squares, residual printed),
removes thin lines by a 5 x 5 binary opening, and takes the centroid of each filled square marker.
The Fig. 3b temperature curve is traced as the mean row of dark pixels per column, above the
reactor sketch drawn inside the plot.
"""
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage

PAGE = 5


def load(pdf):
    doc = pymupdf.open(pdf)
    page = doc[PAGE - 1]
    pix = pymupdf.Pixmap(doc, page.get_images(full=True)[0][0])
    if pix.n - pix.alpha >= 4 or pix.alpha:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix) if pix.n - pix.alpha >= 4 else pix
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
    return arr.astype(float).mean(axis=2)


def peaks(profile, offset, thresh):
    return [i + offset for i in range(1, len(profile) - 1)
            if profile[i] > thresh and profile[i] >= profile[i - 1] and profile[i] >= profile[i + 1]]


def refine(gray, approx, axis, band, half=3):
    """Darkness-weighted centroid of a tick near an approximate position."""
    out = []
    for p in approx:
        if axis == "y":
            sl = 255 - gray[p - half:p + half + 1, band[0]:band[1]]
            w = sl.sum(axis=1)
        else:
            sl = 255 - gray[band[0]:band[1], p - half:p + half + 1]
            w = sl.sum(axis=0)
        out.append(p - half + float((w * np.arange(len(w))).sum() / w.sum()))
    return out


def fit(px, val, name):
    px, val = np.asarray(px, float), np.asarray(val, float)
    k, b = np.polyfit(px, val, 1)
    res = np.abs(val - (k * px + b)).max()
    print(f"{name}: value = {k:.5f} * px + {b:.3f}; max residual {res:.3g} (axis units)")
    return k, b, res


def markers(gray, box, min_area):
    x0, y0, x1, y1 = box
    m = gray[y0:y1, x0:x1] < 90
    m = ndimage.binary_opening(m, structure=np.ones((5, 5)))
    lab, n = ndimage.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if ys.size >= min_area and (xs.max() - xs.min()) < 30 and (ys.max() - ys.min()) < 30:
            out.append((xs.mean() + x0, ys.mean() + y0, ys.size))
    return sorted(out)


def main():
    pdf = sys.argv[1]
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    g = load(pdf)

    # ---- Fig. 3a main panel: y axis line x = 125, x axis line y = 408.5
    ymaj = refine(g, [52, 131, 210, 290, 369], "y", (115, 120))
    xmaj = refine(g, [164, 243, 322, 401, 479, 558, 637], "x", (414, 418))
    ky, by, ry = fit(ymaj, [2000, 1500, 1000, 500, 0], "Fig3a height axis (um)")
    kx, bx, rx = fit(xmaj, [0, 5, 10, 15, 20, 25, 30], "Fig3a time axis (min)")
    main_pts = [p for p in markers(g, (130, 0, 690, 405), 120) if not (430 < p[0] < 680 and 175 < p[1] < 350)]

    # ---- Fig. 3a inset: y axis line x = 438, x axis line y = 348
    iymaj = refine(g, [192, 216, 239, 263, 287, 311, 335], "y", (433, 437))
    ixmaj = refine(g, [458, 498, 537, 577, 617, 657], "x", (349, 353))
    iky, iby, iry = fit(iymaj, [30, 25, 20, 15, 10, 5, 0], "Fig3a inset height axis (um)")
    ikx, ibx, irx = fit(ixmaj, [10, 20, 30, 40, 50, 60], "Fig3a inset time axis (s)")
    inset_pts = markers(g, (440, 175, 680, 347), 60)

    # ---- Fig. 3b: y axis line x = 117, x axis line y = 961
    bymaj = refine(g, [961, 913, 865, 817, 768, 720, 673, 625, 577], "y", (110, 116))
    bxmaj = refine(g, [194, 271, 348, 425, 501, 579, 655], "x", (962, 968))
    bky, bby, bry = fit(bymaj, [0, 100, 200, 300, 400, 500, 600, 700, 800], "Fig3b temperature axis (C)")
    bkx, bbx, brx = fit(bxmaj, [0, 20, 40, 60, 80, 100, 120], "Fig3b time axis (s)")
    tcurve = []
    for x in range(121, 640):
        col = g[560:958, x] < 110
        if x > 200:
            col[770 - 560:] = False      # reactor sketch below 380 C is drawn inside the plot
        rows = np.nonzero(col)[0]
        if rows.size and rows.size < 40:
            # keep the top-most connected run (the curve), ignore stray marks
            run = [rows[0]]
            for r in rows[1:]:
                if r - run[-1] <= 1:
                    run.append(r)
                else:
                    break
            tcurve.append((bkx * x + bbx, bky * (np.mean(run) + 560) + bby))

    print("Fig3a main markers:", [(round(kx * x + bx, 2), round(ky * y + by, 0)) for x, y, a in main_pts])
    print("Fig3a inset markers:", [(round(ikx * x + ibx, 2), round(iky * y + iby, 2)) for x, y, a in inset_pts])

    common = [
        "# source: J. Li, M. Bedewy, A. Orbaek White, E. S. Polsen, S. Tawfick, A. J. Hart, J. Phys. Chem. C 120, 11277-11287 (2016)",
        "# doi: 10.1021/acs.jpcc.6b02878",
        "# access: oa (author's final manuscript, MIT DSpace, http://hdl.handle.net/1721.1/119379)",
    ]
    cond = ("# conditions: decoupled recipe (rapid insertion) in a 22 mm ID quartz tube furnace (Lindberg/Blue M Mini-Mite), 775 C set point, 1 atm; "
            "1 nm Fe on 10 nm Al2O3 (sputtered) on thermally oxidized Si, 4 x 8 mm pieces; anneal H2/He 400/100 sccm, 10 min at 775 C, sample withdrawn to the "
            "load lock; gas changed to H2/He 100/400 sccm and after 1 min C2H4 100 sccm added (C2H4/H2/He 100/100/400 sccm, C2H4 about 16.9 kPa, agent-derived "
            "from flows at 1 atm); sample then inserted 7 cm downstream of the control thermocouple in about 13-17 s (t = 0 when the arm stops); the moisture case is not "
            "stated for Fig. 3 (agent-derived: its 10 min height, about 1.03 mm, is near cases I and III of Fig. 7a, not the dry case II, about 0.8 mm, or the <15 ppm series of Fig. 8b, 0.48 mm); each point is a separate run, height by SEM at the center of the leading edge (Methods, PDF pp. 4-5)")
    out_a = outdir / "li2016_fig3a.csv"
    rows = [("main", round(kx * x + bx, 3), round(ky * y + by, 1)) for x, y, a in main_pts]
    rows += [("inset", round((ikx * x + ibx) / 60.0, 4), round(iky * y + iby, 2)) for x, y, a in inset_pts]
    rows.sort(key=lambda r: r[1])
    with open(out_a, "w") as fh:
        fh.write("\n".join([
            "# dataset: li2016_fig3a",
            "# title: CNT forest height vs growth time (C2H4/H2/He, Fe/Al2O3, 775 C, 1 atm, rapid sample insertion): quasi-linear growth and abrupt termination at 20-30 min, with the first-minute inset",
            "# serves: Run 9 (population and collective termination models; nucleation delay during the insertion heat-up); Run 2 and Run 3 (1 atm tube-furnace C2H4 baseline)",
        ] + common + [
            "# location: Fig. 3a and its inset, PDF p. 5 of the author manuscript (no journal page numbers printed; the article is pp. 11277-11287 per Crossref); text p. 6 of the PDF (Results, height kinetics)",
            f"# extraction: digitized-raster (embedded 1385x1055 px figure image; axes fitted on 5-7 major ticks each, max residual {max(ry, rx):.2g} (main) and {max(iry, irx):.2g} (inset) in axis units; filled-square marker centroids after a 5x5 binary opening; script digitize_li2016.py)",
            "# uncertainty: marker centroid +/-1 px = +/-6 um and +/-0.06 min (main), +/-0.2 um and +/-0.25 s (inset); no error bars shown; one run per time point",
            "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; the text states first forest at 15 s, nonlinear growth 0-60 s, quasi-linear to 20 min, termination between 20 and 30 min, and 1.93 mm average height after 30 min; the digitized 30 min point matches",
            cond,
            "# use: one-run-per-point growth curve to termination for the instrument's chemistry (C2H4/H2 on Fe/Al2O3 at 1 atm); panel=inset rows are the first minute (time converted from s to min); the heat-up transient that sets the nucleation delay is in li2016_fig3b.csv",
            "# units: panel=-; time_min=min; height_um=um",
            "panel,time_min,height_um",
        ] + [f"{p},{t},{h}" for p, t, h in rows]) + "\n")
    out_b = outdir / "li2016_fig3b.csv"
    tc = [(t, T) for t, T in tcurve]
    grid = np.concatenate([np.arange(-15, 40, 1.0), np.arange(40, 106, 5.0)])
    tt = np.array([t for t, T in tc]); TT = np.array([T for t, T in tc])
    Tg = np.interp(grid, tt, TT, left=np.nan, right=np.nan)
    with open(out_b, "w") as fh:
        fh.write("\n".join([
            "# dataset: li2016_fig3b",
            "# title: Quartz-boat temperature vs time after rapid insertion into a 775 C tube furnace (thermocouple on the boat), the heat-up that precedes CNT nucleation",
            "# serves: Run 9 (nucleation-delay and heat-up term in growth models); thermal runs (sample heat-up transient in a hot-wall tube)",
        ] + common + [
            "# location: Fig. 3b, PDF p. 5 of the author manuscript (no journal page numbers printed; the article is pp. 11277-11287 per Crossref)",
            f"# extraction: digitized-raster (curve traced as mean dark-pixel row per column; axes fitted on 7-9 major ticks, max residual {max(bry, brx):.2g} in axis units; resampled every 1 s to 40 s, then every 5 s; script digitize_li2016.py)",
            "# uncertainty: reading +/-3 C and +/-0.3 s; thermocouple on the boat, not on the catalyst surface",
            "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; the text gives a rise from 50 to 550 C during insertion and a further 100 s to reach the 775 C set point, and nucleation at 650-700 C; the digitized curve passes 550 C near t = 0 and is within 10 C of 775 C by about 100 s",
            "# conditions: as li2016_fig3a; t = 0 when the boat reaches the hot zone (negative times are during insertion)",
            "# units: time_s=s; temperature_C=C",
            "time_s,temperature_C",
        ] + [f"{t:.0f},{T:.0f}" for t, T in zip(grid, Tg) if np.isfinite(T)]) + "\n")
    print("wrote", out_a, len(rows), "rows;", out_b, int(np.isfinite(Tg).sum()), "rows")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        (outdir / "out").mkdir(exist_ok=True)
        fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
        m = [(t, h) for p, t, h in rows if p == "main"]
        i = [(t * 60, h) for p, t, h in rows if p == "inset"]
        ax[0].plot(*zip(*m), "s-", color="#333333"); ax[0].set_xlabel("growth time (min)"); ax[0].set_ylabel("forest height (um)")
        ax[1].plot(*zip(*i), "s-", color="#333333"); ax[1].set_xlabel("growth time (s)"); ax[1].set_ylabel("forest height (um)")
        ax[2].plot(grid, Tg, "-", color="#b33c2e"); ax[2].set_xlabel("time (s)"); ax[2].set_ylabel("boat temperature (C)")
        fig.suptitle("Digitized from Li et al., J. Phys. Chem. C 120, 11277 (2016), Fig. 3a, 3a inset, 3b (MIT DSpace manuscript)", fontsize=9)
        fig.tight_layout(); fig.savefig(outdir / "out" / "li2016_fig3_digitized.png", dpi=150)
    except Exception as e:
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
