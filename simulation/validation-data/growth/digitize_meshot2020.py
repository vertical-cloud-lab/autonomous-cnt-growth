#!/usr/bin/env python3
"""Digitize Meshot et al. 2020 (Carbon 159, 236), Fig. 6b: SWCNT forest height and growth rate
(inset) vs growth time, Fe and Fe/Mo catalysts, from the OSTI accepted manuscript (OSTI 1642502).

    python3 -I digitize_meshot2020.py /tmp/.../meshot2020.pdf [out_dir]

The figure is one raster image (1032 x 1084 px with a soft mask) on PDF page 22 of the manuscript.
The script composites it on white, calibrates each axis on its tick marks (least squares, residual
printed), masks the blue (Fe) and orange (Fe/Mo) line pixels, takes the mean row of the line in each
pixel column, and resamples every 5 min (height) or 10 min (inset rate). Writes
meshot2020_fig6b.csv and meshot2020_fig6b_inset.csv into out_dir (default: this folder), and a
check plot into out_dir/out/.
"""
import sys
from pathlib import Path

import numpy as np
import pymupdf

PAGE = 22  # 1-based page of Fig. 6 in the OSTI manuscript


def composite(pdf):
    doc = pymupdf.open(pdf)
    page = doc[PAGE - 1]
    xref, smask = page.get_images(full=True)[0][:2]
    pix = pymupdf.Pixmap(doc, xref)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(float)
    rgb = arr[..., :3]
    if smask:
        m = pymupdf.Pixmap(doc, smask)
        a = np.frombuffer(m.samples, dtype=np.uint8).reshape(m.height, m.width).astype(float) / 255.0
    elif pix.alpha:
        a = arr[..., 3] / 255.0
    else:
        a = np.ones(rgb.shape[:2])
    return rgb * a[..., None] + 255.0 * (1 - a[..., None])


def tick_rows(dark, x0, x1, y0, y1):
    seg = dark[y0:y1, x0:x1].sum(axis=1)
    idx = [i + y0 for i, v in enumerate(seg) if v >= 2]
    return _groups(idx)


def tick_cols(dark, x0, x1, y0, y1):
    seg = dark[y0:y1, x0:x1].sum(axis=0)
    idx = [i + x0 for i, v in enumerate(seg) if v >= 2]
    return _groups(idx)


def _groups(idx):
    g = []
    for i in idx:
        if g and i - g[-1][-1] <= 1:
            g[-1].append(i)
        else:
            g.append([i])
    return [float(np.mean(x)) for x in g]


def fit(pix, val, name):
    A = np.vstack([pix, np.ones(len(pix))]).T
    k, b = np.linalg.lstsq(A, np.asarray(val, float), rcond=None)[0]
    res = np.asarray(val) - (k * np.asarray(pix) + b)
    print(f"{name}: value = {k:.5f} * px + {b:.3f}; max residual {np.abs(res).max():.3g}")
    return k, b, float(np.abs(res).max())


def line_trace(img, mask_fn, xr, yr, exclude=()):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    m = mask_fn(r, g, b)
    for (ex0, ex1, ey0, ey1) in exclude:
        m[ey0:ey1, ex0:ex1] = False
    xs, ys = [], []
    for x in range(xr[0], xr[1] + 1):
        rows = np.nonzero(m[yr[0]:yr[1] + 1, x])[0]
        if rows.size:
            xs.append(x)
            ys.append(rows.mean() + yr[0])
    return np.array(xs, float), np.array(ys, float)


BLUE = lambda r, g, b: (b > 150) & (r < 130) & (b - r > 60)
ORANGE = lambda r, g, b: (r > 190) & (g > 90) & (g < 165) & (b < 110) & (r - b > 100)


def main():
    pdf = sys.argv[1]
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    img = composite(pdf)
    dark = img.sum(axis=2) < 300

    # main panel (b): frame x 97.5..465.5, y 158.5..527.5 (native px); ticks drawn inside the frame
    yt = [y for y in tick_rows(dark, 100, 105, 150, 535) if abs(y - 499.5) > 3]  # drop dashed zoom box
    xt = [x for x in tick_cols(dark, 90, 475, 520, 525) if abs(x - 119.5) > 3]
    yv = [2000 - 250 * i for i in range(len(yt))]
    xv = [50 * i for i in range(len(xt))]
    ky, by, ry = fit(yt, yv, "height axis (um)")
    kx, bx, rx = fit(xt, xv, "time axis (min)")

    # inset: frame x 169.5..297.5, y 173.5..286.5; ticks inside; y ticks every 2.5 um/min from 0 at the bottom
    iyt = tick_rows(dark, 172, 176, 170, 290)
    iyt = [y for y in iyt if y > 175]                      # top frame line is not a tick
    iyv = [2.5 * (len(iyt) - 1 - i) for i in range(len(iyt))]
    ixt = tick_cols(dark, 165, 300, 281, 285)
    ixv = [50 * i for i in range(len(ixt))]
    iky, iby, iry = fit(iyt, iyv, "inset rate axis (um/min)")
    ikx, ibx, irx = fit(ixt, ixv, "inset time axis (min)")

    inset_box = (166, 301, 170, 292)
    legend_box = (325, 462, 455, 515)
    rows_h, rows_r = [], []
    plot = {}
    for name, fn in (("Fe", BLUE), ("Fe/Mo", ORANGE)):
        xs, ys = line_trace(img, fn, (99, 464), (160, 526), exclude=(inset_box, legend_box))
        t = kx * xs + bx
        h = ky * ys + by
        grid = np.arange(0, 250.1, 5.0)
        hg = np.interp(grid, t, h, left=np.nan, right=np.nan)
        for tt, hh in zip(grid, hg):
            if np.isfinite(hh):
                rows_h.append((name, tt, max(hh, 0.0)))
        xs2, ys2 = line_trace(img, fn, (171, 296), (175, 288))
        t2 = ikx * xs2 + ibx
        r2 = iky * ys2 + iby
        grid2 = np.arange(0, 250.1, 10.0)
        rg = np.interp(grid2, t2, r2, left=np.nan, right=np.nan)
        for tt, rr in zip(grid2, rg):
            if np.isfinite(rr):
                rows_r.append((name, tt, max(rr, 0.0)))
        plot[name] = (t, h, t2, r2)
        term = h[t > 215].mean() if np.any(t > 215) else float("nan")
        print(f"{name}: plateau height after 215 min = {term:.0f} um; first pixel t = {t.min():.1f} min")

    hdr_common = [
        "# source: E. R. Meshot, S. J. Park, S. F. Buchsbaum, M. L. Jue, T. R. Kuykendall, E. Schaible, L. B. B. Aji, S. O. Kucheyev, K. J. J. Wu, F. Fornasiero, Carbon 159, 236-246 (2020)",
        "# doi: 10.1016/j.carbon.2019.12.023",
        "# access: oa (accepted manuscript, OSTI 1642502, https://www.osti.gov/servlets/purl/1642502)",
        f"# extraction: digitized-raster (embedded 1032x1084 px figure image, PDF p. 22; axes calibrated by least squares on the tick marks, max residual {max(rx, ry):.2g} (main) and {max(irx, iry):.2g} (inset) in axis units; line pixels picked by color mask, column-mean row; resampled on a regular time grid by linear interpolation; script digitize_meshot2020.py)",
        "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; terminal heights 1.7 mm (Fe) and 0.8 mm (Fe/Mo) and abrupt self-termination at 210 min (PDF p. 21, page numbered 19) match the digitized plateaus (1674 and 768 um); growth recipe from Methods (PDF p. 30)",
        "# conditions: AIXTRON Black Magic Pro 6 in. cold-wall low-pressure CVD with wafer-scale local heater and showerhead; 4 in. Si wafer, center; catalyst Fe/Al2O3 (Fe only) or Fe/Mo/Al2O3 (5.5/0.5/400 Angstrom for the serial runs; Fe-only thickness not stated with the figure); anneal in H2/Ar 700/200 sccm at 80 mbar, ramp 200-300 C/min to 800 C, hold 2 min; growth C2H2/H2/Ar = 4/700/(400-x) sccm at 80 mbar, 800 C, with x = 80 sccm (Fe) or 20 sccm (Fe/Mo) Ar through a water bubbler giving about 170-1500 ppmv H2O; height from cross-sectional SEM of witness marks made by switching C2H2 on 10 min / off 1 min (Fig. 6 caption, p. 20); SWCNT forests (mean diameter about 2 nm)",
    ]
    out_h = outdir / "meshot2020_fig6b.csv"
    with open(out_h, "w") as fh:
        fh.write("\n".join([
            "# dataset: meshot2020_fig6b",
            "# title: SWCNT forest height vs growth time to abrupt self-termination (C2H2/H2/H2O, 800 C, 80 mbar, Fe and Fe/Mo on Al2O3, 4 in. wafer center)",
            "# serves: Run 9 (population and collective termination models: height curve with late acceleration and abrupt stop); Run 2 and Run 3 (gas-phase-limited supply regime, for contrast with C2H4 at 1 atm)",
        ] + hdr_common + [
            "# location: Fig. 6b (main panel), manuscript PDF p. 22 (figure page numbered 20); text on PDF p. 21 (page numbered 19)",
            "# uncertainty: reading +/-0.5 % of the axis span (about +/-10 um, +/-1.3 min); the plotted line joins witness-mark measurements roughly every 10 min, so values between marks are the source's straight-line interpolation; no error bars given",
            "# use: validation of height kinetics to termination; acetylene SWCNT system at low pressure, not the instrument's C2H4 MWCNT chemistry, so compare shapes (near-linear growth, late rate rise, abrupt stop) rather than absolute rates",
            "# units: curve=-; time_min=min; height_um=um",
            "curve,time_min,height_um",
        ] + [f"{c},{t:.1f},{h:.0f}" for c, t, h in rows_h]) + "\n")
    out_r = outdir / "meshot2020_fig6b_inset.csv"
    with open(out_r, "w") as fh:
        fh.write("\n".join([
            "# dataset: meshot2020_fig6b_inset",
            "# title: SWCNT forest growth rate vs growth time to abrupt self-termination (inset of Fig. 6b; C2H2/H2/H2O, 800 C, 80 mbar, Fe and Fe/Mo on Al2O3)",
            "# serves: Run 9 (population and collective termination models: rate decay, late acceleration, abrupt stop)",
        ] + hdr_common + [
            "# location: Fig. 6b inset, manuscript PDF p. 22 (figure page numbered 20)",
            "# uncertainty: reading +/-0.3 um/min and +/-3 min (small inset, about 2 min per pixel); values are the source's segment slopes between witness marks; the inset top frame (about 11 um/min) clips the Fe curve before 20 min, and the Fe curve after 210 min is hidden under the Fe/Mo curve at zero",
            "# use: shape of the rate history (initial decline, mid plateau, rise before termination, drop to zero at about 210-220 min)",
            "# units: curve=-; time_min=min; rate_um_per_min=um/min",
            "curve,time_min,rate_um_per_min",
        ] + [f"{c},{t:.1f},{r:.2f}" for c, t, r in rows_r]) + "\n")
    print("wrote", out_h, len(rows_h), "rows;", out_r, len(rows_r), "rows")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        (outdir / "out").mkdir(exist_ok=True)
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
        for name, col in (("Fe", "#2f5fa7"), ("Fe/Mo", "#d9731f")):
            t, h, t2, r2 = plot[name]
            pts = [(tt, hh) for c, tt, hh in rows_h if c == name]
            ax[0].plot(*zip(*pts), "o", ms=3, color=col, label=name)
            pr = [(tt, rr) for c, tt, rr in rows_r if c == name]
            ax[1].plot(*zip(*pr), "o-", ms=3, color=col, label=name)
        ax[0].set_xlabel("growth time (min)"); ax[0].set_ylabel("forest height (um)")
        ax[1].set_xlabel("growth time (min)"); ax[1].set_ylabel("growth rate (um/min)")
        for a in ax:
            a.legend(frameon=False)
        fig.suptitle("Digitized from Meshot et al., Carbon 159, 236 (2020), Fig. 6b and inset (OSTI manuscript)", fontsize=9)
        fig.tight_layout()
        fig.savefig(outdir / "out" / "meshot2020_fig6b_digitized.png", dpi=150)
    except Exception as e:  # plotting is optional
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
