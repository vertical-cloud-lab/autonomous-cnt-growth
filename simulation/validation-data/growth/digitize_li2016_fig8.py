#!/usr/bin/env python3
"""Digitize Li et al. 2016 (J. Phys. Chem. C 120, 11277), Fig. 8b (forest height vs time), 8c (growth
rate vs moisture) and 8d (forest density vs time) for four moisture levels during growth, from the
MIT DSpace author's final manuscript (hdl 1721.1/119379).

    python3 -I digitize_li2016_fig8.py /tmp/.../li2016_jpcc.pdf [out_dir]

Fig. 8 is one raster image (1381 x 1048 px) on PDF page 9. Axis ticks were located by darkness
profiles next to each axis line and are refined here (darkness-weighted centroid); each axis is a
least-squares line through its labeled major ticks (residual printed). Markers are found by color
mask (black, red, green, blue), a 3 x 3 binary opening that removes the 1-2 px connecting lines, and
blob centroids; legend areas are excluded. Writes li2016_fig8.csv (b and d merged per sample) and
li2016_fig8c.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage

PAGE = 9


def load(pdf):
    doc = pymupdf.open(pdf)
    pix = pymupdf.Pixmap(doc, doc[PAGE - 1].get_images(full=True)[0][0])
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)


def refine(gray, approx, axis, band, half=4):
    out = []
    for p in approx:
        if axis == "y":
            w = (255 - gray[p - half:p + half + 1, band[0]:band[1]]).sum(axis=1)
        else:
            w = (255 - gray[band[0]:band[1], p - half:p + half + 1]).sum(axis=0)
        out.append(p - half + float((w * np.arange(len(w))).sum() / w.sum()))
    return out


def fit(px, val, name):
    k, b = np.polyfit(np.asarray(px, float), np.asarray(val, float), 1)
    res = float(np.abs(np.asarray(val) - (k * np.asarray(px) + b)).max())
    print(f"{name}: value = {k:.5f} * px + {b:.3f}; max residual {res:.3g}")
    return k, b, res


MASKS = {
    "<15": lambda r, g, b: (r + g + b) < 150,
    "40": lambda r, g, b: (r > 200) & (g < 80) & (b < 80),
    "120": lambda r, g, b: (g > 200) & (r < 80) & (b < 80),
    "450": lambda r, g, b: (b > 200) & (r < 80) & (g < 80),
}


def blobs(img, mask_fn, box, excl=(), min_area=20, k=3):
    x0, y0, x1, y1 = box
    r, g, b = (img[y0:y1, x0:x1, i] for i in range(3))
    m = mask_fn(r, g, b)
    for ex0, ey0, ex1, ey1 in excl:
        m[max(ey0 - y0, 0):max(ey1 - y0, 0), max(ex0 - x0, 0):max(ex1 - x0, 0)] = False
    m = ndimage.binary_opening(m, structure=np.ones((k, k)))
    lab, n = ndimage.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if ys.size >= min_area:
            out.append((xs.mean() + x0, ys.mean() + y0, int(ys.size)))
    return sorted(out)


def main():
    pdf = sys.argv[1]
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
    img = load(pdf)
    gray = img.mean(axis=2)

    # panel b: y axis x=119, x axis y=958; ticks outside the axes
    bk_y = fit(refine(gray, [559, 609, 658, 708, 758, 808, 858, 908, 958], "y", (110, 117)),
               [1600, 1400, 1200, 1000, 800, 600, 400, 200, 0], "8b height (um)")
    bk_x = fit(refine(gray, [119, 181, 242, 303, 364, 426, 487, 549, 610, 672], "x", (960, 967)),
               [0, 5, 10, 15, 20, 25, 30, 35, 40, 45], "8b time (min)")
    # panel c: y axis x=785, x axis y=444
    ck_y = fit(refine(gray, [33, 102, 170, 238, 307, 375, 444], "y", (776, 783)),
               [80, 75, 70, 65, 60, 55, 50], "8c rate (um/min)")
    ck_x = fit(refine(gray, [837, 941, 1045, 1148, 1252, 1356], "x", (445, 452)),
               [0, 100, 200, 300, 400, 500], "8c moisture (ppm)")
    # panel d: y axis x=791, x axis y=959
    dk_y = fit(refine(gray, [544, 599, 654, 710, 764, 820, 875, 931], "y", (782, 789)),
               [80, 70, 60, 50, 40, 30, 20, 10], "8d density (ug/mm3)")
    dk_x = fit(refine(gray, [791, 855, 919, 982, 1046, 1110, 1174, 1237, 1302, 1366], "x", (960, 967)),
               [0, 5, 10, 15, 20, 25, 30, 35, 40, 45], "8d time (min)")

    rows = {}
    for lvl, fn in MASKS.items():
        pb = blobs(img, fn, (122, 545, 690, 955), excl=((375, 785, 560, 905),))
        pdd = blobs(img, fn, (794, 530, 1381, 955), excl=((1025, 590, 1215, 710),))
        for x, y, a in pb:
            t = bk_x[0] * x + bk_x[1]
            rows.setdefault((lvl, round(t / 0.5) * 0.5), {})["b"] = (t, bk_y[0] * y + bk_y[1], a)
        for x, y, a in pdd:
            t = dk_x[0] * x + dk_x[1]
            rows.setdefault((lvl, round(t / 0.5) * 0.5), {})["d"] = (t, dk_y[0] * y + dk_y[1], a)
    # markers fully hidden under another series' marker: read by eye from a zoomed crop (the hidden
    # marker's visible rim sits at, or 1-3 px below, the covering marker); flagged as manual
    MANUAL = {("120", 3.0, "b"): 182.0, ("120", 5.0, "b"): 405.0, ("40", 10.0, "b"): 893.0,
              ("120", 5.0, "d"): 41.5, ("120", 20.0, "d"): 22.0}
    for (lvl, tk, panel), val in MANUAL.items():
        slot = rows.setdefault((lvl, tk), {})
        if panel not in slot:
            slot[panel] = (tk, val, -1)
    cpts = blobs(img, MASKS["<15"], (790, 20, 1381, 440), min_area=60, k=5)
    for k in sorted(rows, key=lambda k: (float(k[0].strip("<")), k[1])):
        print(k, {p: (round(v[0], 2), round(v[1], 1), v[2]) for p, v in rows[k].items()})
    print("8c points:", [(round(ck_x[0] * x + ck_x[1], 1), round(ck_y[0] * y + ck_y[1], 2), a) for x, y, a in cpts])

    nominal = {"<15": "15", "40": "40", "120": "120", "450": "450"}
    common = [
        "# source: J. Li, M. Bedewy, A. Orbaek White, E. S. Polsen, S. Tawfick, A. J. Hart, J. Phys. Chem. C 120, 11277-11287 (2016)",
        "# doi: 10.1021/acs.jpcc.6b02878",
        "# access: oa (author's final manuscript, MIT DSpace, http://hdl.handle.net/1721.1/119379)",
    ]
    cond = ("# conditions: decoupled recipe (rapid insertion) in a 22 mm ID quartz tube furnace (Lindberg/Blue M Mini-Mite), 775 C set point, 1 atm; "
            "1 nm Fe on 10 nm Al2O3 (sputtered) on thermally oxidized Si, 4 x 8 mm pieces, 7 cm downstream of the control thermocouple; "
            "anneal H2/He 400/100 sccm, 10 min at 775 C; growth C2H4/H2/He 100/100/400 sccm (C2H4 about 16.9 kPa, agent-derived from flows at 1 atm); "
            "case IV: moisture set by diverting part of the He through a water bubbler, levels <15 (baseline, no added water), 40, 120, 450 ppm during growth; "
            "one sample per time and moisture level (Methods, PDF pp. 4-5)")
    out = outdir / "li2016_fig8.csv"
    lines = []
    for (lvl, tk), v in sorted(rows.items(), key=lambda kv: (float(kv[0][0].strip("<")), kv[0][1])):
        tb = v.get("b"); td = v.get("d")
        t = tb[0] if tb else td[0]
        h = f"{tb[1]:.0f}" if tb else ""
        d = f"{td[1]:.1f}" if td else ""
        dg = f"{td[1] / 1000:.4f}" if td else ""
        manual = [p for p, v in (("height", tb), ("density", td)) if v and v[2] == -1]
        flag = "manual-occluded-" + "-".join(manual) if manual else "auto"
        lines.append(f"{nominal[lvl]},{'yes' if lvl == '<15' else 'no'},{t:.2f},{h},{d},{dg},{flag}")
    with open(out, "w") as fh:
        fh.write("\n".join([
            "# dataset: li2016_fig8",
            "# title: CNT forest height and volumetric density vs growth time at four moisture levels during growth (C2H4/H2/He, Fe/Al2O3, 775 C, 1 atm): growth to termination near 20 min and density decay",
            "# serves: Run 9 (population and collective termination models: height and density decay from the same samples; effect of water on rate but not lifetime); Run 7 (forest density vs time); Run 2 and Run 3 (water level as a growth input)",
        ] + common + [
            "# location: Fig. 8b (height) and Fig. 8d (density), PDF p. 9; text PDF pp. 9-10 of the author manuscript (the manuscript prints no journal page numbers; the article is pp. 11277-11287 per Crossref)",
            "# extraction: digitized-raster (embedded 1381x1048 px figure image; axes fitted through 6-10 labeled major ticks each, max residual 0.6 % of the axis span; marker centroids by color mask after a 3x3 binary opening; legend areas excluded; script digitize_li2016_fig8.py); panel b and d points of the same sample are merged on time",
            "# uncertainty: marker centroid +/-1 px = +/-4 um height, +/-0.2 ug/mm3 density, +/-0.1 min; partly overlapping markers (40/120/450 ppm at 3, 5, 10 and 15 min) can shift by up to +/-3 px (+/-12 um, +/-0.6 ug/mm3); no error bars; one sample per point",
            "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; the text states growth rates from a linear fit over the first 20 min, a 30 % rate gain from <15 to 40 ppm, then 8.6 % (40 to 120 ppm) and 5.6 % (120 to 450 ppm), and no change in lifetime or density with moisture; the digitized curves show the same ordering and termination near 20 min",
            cond,
            "# use: moisture_ppm=15 is the baseline marked <15 ppm in the source; density_ug_per_mm3 equals mg/cm3; the <15 ppm series stops at 25 min, the others have a 40 min point after termination",
            "# notes: reading=manual-occluded-* marks a value read by eye because that marker is hidden under another series' marker (120 ppm at 3 and 5 min and 40 ppm at 10 min in 8b; 120 ppm at 5 and 20 min in 8d); treat those as +/-15 um or +/-1.5 ug/mm3 The Fig. 8 caption calls panel d the average density of the forests, while the text calls it the differential volumetric density (noted by the batch 4 recheck).",
            "# units: moisture_ppm=ppm; moisture_upper_bound=-; time_min=min; height_um=um; density_ug_per_mm3=ug/mm3; density_g_per_cm3=g/cm3; reading=-",
            "moisture_ppm,moisture_upper_bound,time_min,height_um,density_ug_per_mm3,density_g_per_cm3,reading",
        ] + lines) + "\n")
    outc = outdir / "li2016_fig8c.csv"
    with open(outc, "w") as fh:
        fh.write("\n".join([
            "# dataset: li2016_fig8c",
            "# title: CNT forest growth rate (linear fit, first 20 min) vs moisture level during growth (C2H4/H2/He, Fe/Al2O3, 775 C, 1 atm)",
            "# serves: Run 9 (water dependence of growth rate); Run 2 and Run 3 (water as a growth input)",
        ] + common + [
            "# location: Fig. 8c, PDF p. 9; text PDF p. 9",
            "# extraction: digitized-raster (embedded 1381x1048 px figure image; axes fitted through labeled major ticks, max residual below 0.5 % of span; black square marker centroids; script digitize_li2016_fig8.py)",
            "# uncertainty: +/-0.1 um/min and +/-1.5 ppm reading; the <15 ppm point is plotted at about 15 ppm; source gives no error bars",
            "# verified: Run 10 growth helper (Fork B), 2026-12-11: full text read; relative gains computed from the digitized rates (29.6 %, 8.6 % and 5.6 %) match the stated 30 %, 8.6 % and 5.6 % (text PDF p. 9)",
            cond,
            "# units: moisture_ppm=ppm; growth_rate_um_per_min=um/min",
            "moisture_ppm,growth_rate_um_per_min",
        ] + [f"{ck_x[0] * x + ck_x[1]:.1f},{ck_y[0] * y + ck_y[1]:.2f}" for x, y, a in cpts]) + "\n")
    print("wrote", out, len(lines), "rows;", outc, len(cpts), "rows")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        (outdir / "out").mkdir(exist_ok=True)
        fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
        cols = {"15": "#222222", "40": "#c0392b", "120": "#2e8b57", "450": "#2c4fa3"}
        for lvl in cols:
            pts = [l.split(",") for l in lines if l.split(",")[0] == lvl]
            pts.sort(key=lambda p: float(p[2]))
            hb = [(float(p[2]), float(p[3])) for p in pts if p[3]]
            dd = [(float(p[2]), float(p[4])) for p in pts if p[4]]
            lab = "<15 ppm" if lvl == "15" else f"{lvl} ppm"
            ax[0].plot(*zip(*hb), "o-", ms=3, color=cols[lvl], label=lab)
            ax[2].plot(*zip(*dd), "o-", ms=3, color=cols[lvl], label=lab)
        cp = [(ck_x[0] * x + ck_x[1], ck_y[0] * y + ck_y[1]) for x, y, a in cpts]
        ax[1].plot(*zip(*cp), "s-", color="#222222")
        ax[0].set_xlabel("growth time (min)"); ax[0].set_ylabel("forest height (um)"); ax[0].legend(frameon=False, fontsize=7)
        ax[1].set_xlabel("moisture (ppm)"); ax[1].set_ylabel("growth rate (um/min)")
        ax[2].set_xlabel("growth time (min)"); ax[2].set_ylabel("forest density (ug/mm3)")
        fig.suptitle("Digitized from Li et al., J. Phys. Chem. C 120, 11277 (2016), Fig. 8b-d (MIT DSpace manuscript)", fontsize=9)
        fig.tight_layout(); fig.savefig(outdir / "out" / "li2016_fig8_digitized.png", dpi=150)
    except Exception as e:
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
