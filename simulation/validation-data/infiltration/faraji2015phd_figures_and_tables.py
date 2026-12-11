#!/usr/bin/env python3
"""Extract and check the Faraji 2015 PhD dissertation numbers used in the faraji2015phd_*.csv sets.

Source: S. Faraji, "Pyrolytic Carbon Coatings on Aligned Carbon Nanotube Assemblies and Fabrication of Advanced
Carbon Nanotube/Carbon Composites", PhD dissertation, North Carolina State University (2015),
http://www.lib.ncsu.edu/resolver/1840.16/10928 (etd.pdf, 208 PDF pages; printed page = PDF page - 15 in the body).

The charts are Excel vector graphics, so every point is read from the PDF itself, not from a raster:
  Fig. 4.3 (PDF p. 92)  density against PyC time: the polyline vertices of the two series (stroke color);
  Fig. 5.3 (PDF p. 118) density against deposition cycle, and Fig. 5.5 (PDF p. 123) diameter against cycle:
                        the markers are small images, so each point is the center of the opaque part of the
                        image's soft mask, mapped through its placement rectangle (the 16 x 16 black images are
                        drop shadows and are skipped);
  Fig. 6.3 (PDF p. 144) compression curves: the end points of each curve's Bezier segments (cycles 1, 10, 50, 100
                        by legend color); stress at 80 % strain and loop energies are computed from them;
  Fig. 6.4A (PDF p. 145) absorbed energy against compression cycle: the centers of the filled marker paths;
  Fig. 6.5 (PDF p. 148) thermal diffusivity bars: transverse bars are filled rectangles; axial bars are
                        gradient fills, so their extent is the clipping rectangle that bounds the shading.
Each value axis is calibrated by a least-squares line through its tick marks (drawing paths) paired with the
nearest numeric tick label; the largest residual of the tick fit is printed in data units.
The script also checks the table and text numbers transcribed into the CSVs against the text layer, and, when
the CSVs sit next to it, compares every vector-extracted value in them with a fresh extraction.

Usage: python -I faraji2015phd_figures_and_tables.py <path to etd.pdf> [--plot out.png]
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz

HERE = Path(__file__).resolve().parent


def spans(page, clip):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for s in ln["spans"]:
                r = fitz.Rect(s["bbox"])
                if r.intersects(clip) and s["text"].strip():
                    out.append((s["text"].strip(), r))
    return out


def numeric_labels(page, clip):
    """Numeric tick labels as words (some charts put several labels in one text span)."""
    out = []
    for w in page.get_text("words"):
        r = fitz.Rect(w[:4])
        if not r.intersects(clip):
            continue
        try:
            out.append((float(w[4]), (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        except ValueError:
            pass
    return out


def tick_coords(page, clip, axis):
    """Short tick segments inside clip: axis 'y' -> horizontal ticks (return y), 'x' -> vertical ticks (return x)."""
    vals = []
    for d in page.get_drawings():
        if d.get("type") != "s":
            continue
        for it in d["items"]:
            if it[0] != "l":
                continue
            p, q = it[1], it[2]
            if not (clip.contains(p) and clip.contains(q)):
                continue
            if axis == "y" and abs(p.y - q.y) < 0.01 and 1.0 < abs(p.x - q.x) < 5:
                vals.append(p.y)
            if axis == "x" and abs(p.x - q.x) < 0.01 and 1.0 < abs(p.y - q.y) < 5:
                vals.append(p.x)
    return sorted(set(round(v, 3) for v in vals))


def calibrate(page, tick_clip, label_clip, axis):
    """Least-squares map coordinate -> value through (tick, nearest label) pairs; returns (f, max residual)."""
    ticks = tick_coords(page, tick_clip, axis)
    labs = numeric_labels(page, label_clip)
    pairs = []
    for v, cx, cy in labs:
        c = cy if axis == "y" else cx
        t = min(ticks, key=lambda u: abs(u - c))
        if abs(t - c) < 4:
            pairs.append((t, v))
    t = np.array([p[0] for p in pairs]); v = np.array([p[1] for p in pairs])
    b, a = np.polyfit(t, v, 1)
    res = float(np.max(np.abs(a + b * t - v)))
    return (lambda c: a + b * c), res, len(pairs)


def color_close(c1, c2, tol=0.03):
    return c1 is not None and all(abs(x - y) < tol for x, y in zip(c1, c2))


def fig4_3(doc):
    page = doc[91]
    fy, res, n = calibrate(page, fitz.Rect(170, 100, 185, 310), fitz.Rect(140, 95, 176, 310), "y")
    fx, resx, nx = calibrate(page, fitz.Rect(175, 300, 485, 306), fitz.Rect(170, 305, 490, 320), "x")
    series = {"before heat treatment": (0.29, 0.494, 0.733), "after heat treatment": (0.745, 0.294, 0.282)}
    out = []
    for name, col in series.items():
        for d in page.get_drawings():
            if (d.get("type") == "s" and color_close(d.get("color"), col) and len(d["items"]) >= 2
                    and d.get("width", 0) > 1.0 and d["rect"].width > 50):  # series line, not marker outlines
                pts = [d["items"][0][1]] + [it[2] for it in d["items"]]
                for p in pts:
                    out.append((name, round(float(fx(p.x)), 2), float(fy(p.y)) * 1000.0))  # g/cm3 -> mg/cm3
    print(f"Fig. 4.3: y fit through {n} ticks, max residual {res*1000:.4f} mg/cm3; x fit {nx} ticks, residual {resx:.3f} min")
    return out


def image_points(doc, page):
    """(xref, rgb mean of opaque pixels, opaque fraction, center x, center y) for each placed marker image."""
    pts = []
    for im in page.get_images(full=True):
        xref, smask = im[0], im[1]
        if not smask:
            continue
        pix = fitz.Pixmap(doc, xref)
        a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        mp = fitz.Pixmap(doc, smask)
        m = np.frombuffer(mp.samples, dtype=np.uint8).reshape(mp.height, mp.width)
        if m.max() < 128:  # drop shadow
            continue
        rows = np.where(m.max(1) >= 128)[0]; cols = np.where(m.max(0) >= 128)[0]
        cy_px = (rows.min() + rows.max() + 1) / 2.0; cx_px = (cols.min() + cols.max() + 1) / 2.0
        rgb = a[m >= 128][:, :3].mean(0) / 255.0
        box = m[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
        fill = float((box >= 128).mean())
        for r in page.get_image_rects(xref):
            x = r.x0 + cx_px / m.shape[1] * r.width
            y = r.y0 + cy_px / m.shape[0] * r.height
            pts.append((xref, tuple(rgb), fill, x, y))
    return pts


def classify(rgb, fill):
    r, g, b = rgb
    if b > r and b > g:
        return "blue triangle"
    if g > r and g > b:
        return "green square"
    if r > g and r > b:
        return "red X"
    return "other"


def fig5_3(doc):
    page = doc[117]
    fy, res, n = calibrate(page, fitz.Rect(190, 370, 198, 556), fitz.Rect(175, 365, 192, 560), "y")
    fx, resx, nx = calibrate(page, fitz.Rect(190, 550, 490, 556), fitz.Rect(190, 558, 492, 576), "x")
    names = {"blue triangle": "cyclic graphitization", "green square": "one-step graphitization"}
    out = []
    for xref, rgb, fill, x, y in image_points(doc, page):
        k = classify(rgb, fill)
        out.append((names.get(k, k), int(round(float(fx(x)))), float(fy(y))))
    print(f"Fig. 5.3: y fit through {n} ticks, max residual {res:.4f} mg/cm3; x fit {nx} ticks, residual {resx:.4f}")
    lines = [d for d in page.get_drawings() if d.get("type") == "s" and len(d["items"]) == 1
             and d["items"][0][0] == "l" and d["items"][0][1].x < 200 and d["items"][0][2].x > 400
             and abs(d["items"][0][1].y - d["items"][0][2].y) > 1]
    for d in lines:
        p, q = d["items"][0][1], d["items"][0][2]
        x0, x1, y0, y1 = fx(p.x), fx(q.x), fy(p.y), fy(q.y)
        print(f"   Fig. 5.3 best-fit line ({'steeper' if abs(q.y - p.y) > 72 else 'shallower'}): intercept {y0 - (y1 - y0) / (x1 - x0) * x0:.3f} mg/cm3, slope {(y1 - y0) / (x1 - x0):.4f} mg/cm3 per cycle")
    return sorted(out)


def fig5_5(doc):
    page = doc[122]
    fy, res, n = calibrate(page, fitz.Rect(205, 410, 212, 596), fitz.Rect(180, 405, 206, 600), "y")
    fx, resx, nx = calibrate(page, fitz.Rect(205, 589, 460, 596), fitz.Rect(200, 596, 465, 612), "x")
    names = {"blue triangle": "cyclic graphitization", "green square": "one-step graphitization",
             "red X": "pristine, graphitized"}
    out = []
    for xref, rgb, fill, x, y in image_points(doc, page):
        k = classify(rgb, fill)
        out.append((names.get(k, k), int(round(float(fx(x)))), float(fy(y))))
    print(f"Fig. 5.5: y fit through {n} ticks, max residual {res:.3f} nm; x fit {nx} ticks, residual {resx:.4f}")
    lines = [d for d in page.get_drawings() if d.get("type") == "s" and len(d["items"]) == 1
             and d["items"][0][0] == "l" and d["items"][0][1].x < 310 and d["items"][0][2].x > 400
             and abs(d["items"][0][1].y - d["items"][0][2].y) > 1]
    for d in lines:
        p, q = d["items"][0][1], d["items"][0][2]
        x0, x1, y0, y1 = fx(p.x), fx(q.x), fy(p.y), fy(q.y)
        print(f"   Fig. 5.5 best-fit line ({'steeper' if abs(q.y - p.y) > 40 else 'shallower'}): intercept {y0 - (y1 - y0) / (x1 - x0) * x0:.2f} nm, slope {(y1 - y0) / (x1 - x0):.3f} nm per cycle")
    return sorted(out)


def fig6_4a(doc):
    page = doc[144]
    fy, res, n = calibrate(page, fitz.Rect(134, 420, 139, 540), fitz.Rect(110, 415, 132, 545), "y")
    cats = {}  # x center of category label -> cycle number
    for v, cx, cy in numeric_labels(page, fitz.Rect(150, 540, 290, 551)):
        cats[cx] = int(v)
    fills = {"60-C longitudinal": (0.31, 0.506, 0.741), "60-C transverse": (0.753, 0.314, 0.302),
             "120-C longitudinal": (0.608, 0.733, 0.349), "120-C transverse": (0.502, 0.392, 0.635)}
    out = []
    for d in page.get_drawings():
        if d.get("type") != "f" or d["rect"].width > 5:
            continue
        r = d["rect"]; cx = (r.x0 + r.x1) / 2; cy = (r.y0 + r.y1) / 2
        near = [c for c in cats if abs(c - cx) < 2.0]
        if not near:
            continue  # legend markers
        if d["items"][0][0] == "l" and len(d["items"]) == 2:
            continue  # the X drawn over the purple squares
        for name, col in fills.items():
            if color_close(d.get("fill"), col, 0.02):
                out.append((name, cats[near[0]], float(fy(cy))))
    print(f"Fig. 6.4A: y fit through {n} ticks, max residual {res:.3f} kJ/m3")
    return sorted(out)


FIG63_PANELS = {  # panel: (sample, direction, clip); C, E longitudinal and D, F transverse (headings and caption, p. 129)
    "C": ("60-C", "longitudinal", fitz.Rect(95, 205, 300, 395)), "D": ("60-C", "transverse", fitz.Rect(310, 205, 510, 395)),
    "E": ("120-C", "longitudinal", fitz.Rect(95, 395, 300, 585)), "F": ("120-C", "transverse", fitz.Rect(310, 395, 510, 585))}
FIG63_CYCLES = {1: (0.29, 0.49, 0.73), 10: (0.0, 0.0, 0.56), 50: (0.5, 0.0, 0.0), 100: (0.0, 0.69, 0.31)}  # legend order


def fig6_3(doc):
    """Loading-unloading curves: stress at 80 % strain, peak stress, loop energies (stress in kPa, strain in %)."""
    page = doc[143]
    out = []
    for panel, (sample, direction, R) in FIG63_PANELS.items():
        groups = [d for d in page.get_drawings() if d.get("type") == "s" and len(d["items"]) > 3 and R.contains(d["rect"])]
        yr = [d["rect"] for d in groups if d["rect"].width < 4][0]
        xr = [d["rect"] for d in groups if d["rect"].height < 4][0]
        fy, ry, ny = calibrate(page, fitz.Rect(yr.x0 - .5, yr.y0 - .5, yr.x1 + .5, yr.y1 + .5), fitz.Rect(R.x0, yr.y0 - 8, yr.x0, yr.y1 + 8), "y")
        fx, rx, nx = calibrate(page, fitz.Rect(xr.x0 - .5, xr.y0 - .5, xr.x1 + .5, xr.y1 + .5), fitz.Rect(xr.x0 - 8, xr.y1, xr.x1 + 8, xr.y1 + 14), "x")
        print(f"Fig. 6.3{panel}: stress fit {ny} ticks, residual {ry:.4f} kPa; strain fit {nx} ticks, residual {rx:.4f} %")
        for cyc, col in FIG63_CYCLES.items():
            for d in page.get_drawings():
                if not (d.get("type") == "s" and len(d["items"]) > 20 and R.contains(d["rect"]) and color_close(d.get("color"), col, 0.02)):
                    continue
                pts = [d["items"][0][1]] + [it[-1] if it[0] == "c" else it[2] for it in d["items"]]
                e = np.array([fx(q.x) for q in pts]); sig = np.array([fy(q.y) for q in pts])
                k = int(np.argmax(e))
                le, ls = np.maximum.accumulate(e[:k + 1]), sig[:k + 1]
                s80 = float(np.interp(80.0, le, ls))
                w_load = float(np.trapezoid(ls, le / 100.0))          # kPa x strain (fraction) = kJ/m3
                w_unload = float(-np.trapezoid(sig[k:], e[k:] / 100.0))
                out.append((sample, direction, cyc, s80, float(ls.max()), float(e[k]), w_load, w_load - w_unload,
                            (w_load - w_unload) / w_load))
    return out


def fig6_5(doc):
    page = doc[147]
    out = []
    for panel, tclip, lclip, area, state in (
            ("A", fitz.Rect(139, 325, 144, 452), fitz.Rect(120, 320, 137, 456), fitz.Rect(144, 320, 305, 449.5), "before heat treatment"),
            ("B", fitz.Rect(371, 322, 376, 454), fitz.Rect(350, 318, 369, 458), fitz.Rect(376, 320, 536, 451.6), "after heat treatment")):
        fy, res, n = calibrate(page, tclip, lclip, "y")
        print(f"Fig. 6.5{panel}: y fit through {n} ticks, max residual {res:.3f} mm2/s")
        bars = []
        for d in page.get_drawings(extended=True):
            if d.get("type") == "clip":
                r = d.get("scissor")
                if r is not None and area.contains(r) and 15 < r.width < 30 and r.height > 5:
                    bars.append(("axial", r))
            elif d.get("type") == "f" and color_close(d.get("fill"), (0.851, 0.588, 0.58)):
                for it in d["items"]:
                    if it[0] == "re" and area.contains(it[1]) and it[1].width > 15:
                        bars.append(("transverse", it[1]))
        for direction in ("axial", "transverse"):
            rs = sorted([r for k, r in bars if k == direction], key=lambda r: r.x0)
            for t, r in zip((60, 120), rs):
                out.append((state, direction, t, float(fy(r.y0) - fy(r.y1))))  # bar top minus bar base
    return out


TEXT_CHECKS = [  # (PDF page, regex) for the table and text numbers transcribed into the CSVs
    (90, r"0\s+29±8\s+10\s+35±7\s+20\s+37±7\s+30\s+44±10\s+40\s+50±12\s+80\s+97±16"),  # Table 4.1
    (90, r"increased from 3 nm after 10 minute PyC deposition to 34 nm after 80 minute"),
    (90, r"apparent density of ~ 0\.002 g/cm³"), (90, r"increased to 0\.004 and 0\.007 g/cm³"),
    (85, r"thickness of approximately 20 µm with a very low density \(0\.002 g/cm3\)"),
    (85, r"flow rate of 600 sccm while\s+pressure was\s+maintained at 30 Torr"),
    (84, r"average diameter ~ 29±8 nm"), (87, r"~ 3 mm thick"),
    (102, r"Pristine\s+2\.03\s+32%\s+Pristine-G\s+2\.67\s+30-C\s+2\.47\s+60%\s+30-G\s+3\.98\s+80-C\s+2\.98\s+37%\s+80-G\s+4\.10"),  # Table 4.3
    (111, r"average\s+diameter ~ 40 nm"), (115, r"~ 5 mm thick"), (123, r"~ 18 nm, after two\s+cycles"),
    (123, r"to ~ 33 nm after 4 cycles"),
    (136, r"Density of as-drawn stacked CNT sheets was 1\.6 mg/cm3, but\s+increased to 3\.8 and 9\.2 mg/cm3"),
    (136, r"0\.0008 to 0\.0019 and\s+0\.0046"),
    (138, r"from 31 nm to 78 nm and 148 nm after 60 and 120 minutes"),
    (141, r"stress of 2\.4 kPa at 80% strain"), (141, r"4\.4% and 5\.4% residual strain"),
    (142, r"about 1150 kJ/m3"), (142, r"626 kJ/m3"), (142, r"0\.47 and\s+0\.54"),
    (146, r"~ 40\s+mm2/s"), (146, r"~ 4 and 9 mm2/s for 60-C\s+and 120-C samples, respectively"),
    (146, r"710 J kg-1K-1"), (146, r"0\.107 and 0\.133 Wm-1K-1"), (147, r"0\.026 and 0\.027 Wm-1K-1"),
    (147, r"increased to 105 and 60 mm2/s"),
    (149, r"60-C foam for transverse\s+configuration with no load was 10\.7 Ω"), (149, r"8\.2 Ω"),
    (161, r"increasing their diameter\s+to ~ 70 nm"), (162, r"low density \(5\s+mg/cm3\)"),
    (165, r"5\.01"),
]


def check_text(doc):
    bad = 0
    for pno, pat in TEXT_CHECKS:
        txt = re.sub(r"[ \t]+", " ", doc[pno - 1].get_text())
        ok = re.search(pat, txt) is not None
        bad += not ok
        print(f"   text p.{pno} {'ok ' if ok else 'MISSING'} {pat[:70]}")
    print(f"text checks: {len(TEXT_CHECKS) - bad} of {len(TEXT_CHECKS)} found")
    return bad


STATE = {"before heat treatment": "as deposited", "after heat treatment": "heat treated 2150 C 5 h"}


def rows_of(name):
    path = HERE / f"{name}.csv"
    if not path.exists():
        return None
    return list(csv.DictReader(l for l in open(path) if not l.startswith("#")))


def compare(name, ref, key):
    """Largest difference between the vector-extracted values in a committed CSV and this extraction."""
    rows = rows_of(name)
    if rows is None:
        print(f"CSV check {name}: file not found next to the script, skipped")
        return
    worst, n = 0.0, 0
    for r in rows:
        if not r.get("extraction", "vector").startswith("vector"):
            continue
        k, col = key(r)
        if k in ref:
            d = abs(float(r[col]) - ref[k]); n += 1
            if d >= worst:
                worst, where = d, f"{k}: CSV {r[col]}, extracted {ref[k]:.4f}"
    print(f"CSV check {name}: {n} vector-extracted values compared, largest difference {worst:.4g}"
          + (f" ({where})" if n else ""))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    doc = fitz.open(sys.argv[1])
    f43 = fig4_3(doc)
    for s, t, v in f43:
        print(f"   {s:24s} t={t:5.1f} min  density={v:.3f} mg/cm3")
    f53 = fig5_3(doc)
    for s, c, v in f53:
        print(f"   {s:24s} cycle={c:4.2f}  density={v:.3f} mg/cm3")
    f55 = fig5_5(doc)
    for s, c, v in f55:
        print(f"   {s:24s} cycle={c:4.2f}  diameter={v:.2f} nm")
    f64 = fig6_4a(doc)
    for s, c, v in f64:
        print(f"   {s:20s} cycle={c:3d}  absorbed energy={v:.1f} kJ/m3")
    f63 = fig6_3(doc)
    print("   sample,direction,compression_cycle,stress_at_80pct_strain,peak_stress,peak_strain,absorbed_energy,dissipated_energy,energy_loss_coefficient")
    for r in f63:
        print(f"   {r[0]},{r[1]},{r[2]},{r[3]:.3f},{r[4]:.2f},{r[5]:.1f},{r[6]:.3f},{r[7]:.3f},{r[8]:.3f}")
    f65 = fig6_5(doc)
    for s, d, t, v in f65:
        print(f"   {s:22s} {d:10s} {t:3d} min  diffusivity={v:.2f} mm2/s")
    check_text(doc)
    ref = {("ch4_thick_sheet", STATE[sname], str(int(round(t)))): v for sname, t, v in f43}
    compare("faraji2015phd_cnt_diameter_density_vs_cvi_time", ref,
            lambda r: ((r["series"], r["state"], r["time"]), "bulk_density"))
    ref = {(m, str(c), "bulk_density"): v for m, c, v in f53}
    ref.update({(m, str(c), "mean_cnt_diameter"): v for m, c, v in f55})
    compare("faraji2015phd_cyclic_cvi_density_diameter", ref,
            lambda r: ((r["method"], r["cycles"], r["quantity"]), "value"))
    ref = {(name.split()[0], name.split()[1], "as deposited", str(c), "absorbed_energy"): v for name, c, v in f64}
    ref.update({(f"{t}-C", d, STATE[sname], "", "thermal_diffusivity"): v for sname, d, t, v in f65})
    compare("faraji2015phd_foam_properties", ref,
            lambda r: ((r["sample"], r["direction"], r["state"], r["compression_cycle"], r["quantity"]), "value"))
    ref = {(smp, d, str(c)): r for smp, d, c, *r in f63}
    rows = rows_of("faraji2015phd_compression_cycles")
    if rows is not None:
        cols = ["stress_at_80pct_strain", "peak_stress", "peak_strain", "absorbed_energy", "dissipated_energy",
                "energy_loss_coefficient"]
        worst = max(abs(float(r[c]) / ref[(r["sample"], r["direction"], r["compression_cycle"])][i] - 1)
                    for r in rows for i, c in enumerate(cols))
        print(f"CSV check faraji2015phd_compression_cycles: {len(rows) * len(cols)} values compared, largest relative difference {worst:.2e}")
    if "--plot" in sys.argv:
        plot(sys.argv[sys.argv.index("--plot") + 1])


def plot(out):
    """Re-plot of the extracted and transcribed points read back from the CSVs (not the source figures)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    t = pd.read_csv(HERE / "faraji2015phd_cnt_diameter_density_vs_cvi_time.csv", comment="#")
    c = pd.read_csv(HERE / "faraji2015phd_cyclic_cvi_density_diameter.csv", comment="#")
    t = t[t.state == "as deposited"]
    # categorical slots in fixed order (dataviz reference palette, validated: CVD and normal-vision checks pass);
    # every series also has its own marker, so identity is never color alone
    series = [("ch4_single_sheet", "ch. 4 single 20 um sheet (Table 4.1)", "#257de0", "o"),
              ("ch4_thick_sheet", "ch. 4 3 mm sheet (Fig. 4.3)", "#f47230", "s"),
              ("ch6_stacked_foam", "ch. 6 foam (text)", "#00b894", "D"),
              ("ch7_stacked_foam", "ch. 7 foam (text, Table 7.1)", "#f2a600", "^"),
              ("one-step graphitization", "ch. 5 one-step (Figs. 5.3, 5.5)", "#ee7fac", "v"),
              ("cyclic graphitization", "ch. 5 cyclic (Figs. 5.3, 5.5)", "#008a17", "P")]
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.4))
    for key, label, col, mk in series:
        if key in set(t.series):
            g = t[t.series == key]
            gd = g.dropna(subset=["mean_cnt_diameter"])
            if len(gd):
                ax[0].errorbar(gd.time, gd.mean_cnt_diameter, yerr=gd.cnt_diameter_sd.fillna(0), color=col,
                               marker=mk, ms=6, lw=2, capsize=3, label=label)
            gr = g.dropna(subset=["bulk_density"])
            if len(gr) > 1:
                ax[1].plot(gr.time, gr.bulk_density, color=col, marker=mk, ms=6, lw=2, label=label)
        else:
            gd = c[(c.method == key) & (c.quantity == "mean_cnt_diameter")]
            ax[0].plot(gd.cvi_time, gd.value, color=col, marker=mk, ms=6, lw=2, ls="--", label=label + ", after 2150 C")
            gr = c[(c.method == key) & (c.quantity == "bulk_density")]
            ax[1].plot(gr.cvi_time, gr.value, color=col, marker=mk, ms=6, lw=2, ls="--", label=label)
    ax[0].set(xlabel="PyC CVI time at 800 C (min)", ylabel="mean CNT diameter, TEM (nm)",
              title="Coating envelope (TEM diameter)")
    ax[1].set(xlabel="PyC CVI time at 800 C (min; ch. 5: 20 min cycles)", ylabel="bulk density (mg/cm3)",
              title="Deposited mass (bulk density)")
    # the mismatch: density ratio against the solid-cylinder diameter ratio
    pts = []
    d4 = t[t.series == "ch4_single_sheet"].set_index("time").mean_cnt_diameter
    r4 = t[t.series == "ch4_thick_sheet"].set_index("time").bulk_density
    for tt in (30, 80):
        pts.append(("ch4_single_sheet", f"{tt} min", (d4[tt] / d4[0]) ** 2, r4[tt] / r4[0]))
    g6 = t[t.series == "ch6_stacked_foam"].set_index("time")
    for tt in (60, 120):
        pts.append(("ch6_stacked_foam", f"{tt} min", (g6.mean_cnt_diameter[tt] / g6.mean_cnt_diameter[0]) ** 2,
                    g6.bulk_density[tt] / g6.bulk_density[0]))
    d0 = float(c[(c.method == "pristine, graphitized")].value.iloc[0])
    for m in ("one-step graphitization", "cyclic graphitization"):
        rd = c[(c.method == m) & (c.quantity == "bulk_density")].set_index("cycles").value
        dd = c[(c.method == m) & (c.quantity == "mean_cnt_diameter")].set_index("cycles").value
        for n in (2, 3, 4):
            pts.append((m, f"{n} cyc", (dd[n] / d0) ** 2, rd[n] / rd[0]))
    style = {k: (col, mk, lab) for k, lab, col, mk in series}
    seen = set()
    for key, lab, x, y in pts:
        col, mk, name = style[key]
        name = "ch. 4 (20 um sheet D, 3 mm sheet rho)" if key == "ch4_single_sheet" else name.split(" (")[0]
        ax[2].plot(x, y, marker=mk, color=col, ms=7, ls="none", label=None if key in seen else name)
        seen.add(key)
        dy = 6 if key == "cyclic graphitization" else -9
        ax[2].annotate(lab, (x, y), textcoords="offset points", xytext=(5, dy), fontsize=7, color="#444444")
    xs = np.linspace(1, 24, 50)
    ax[2].plot(xs, xs, color="#888888", lw=1.5, label="coating as dense as the tube (f = 1)")
    ax[2].plot(xs, 1 + 0.25 * (xs - 1), color="#888888", lw=1.5, ls=":", label="f = 0.25 (coating about 0.5 g/cm3)")
    ax[2].set(xlabel="(D/D0)^2 from TEM diameters", ylabel="rho/rho0 from bulk density", xlim=(0, 24), ylim=(0, 10.5),
              title="Mass gain against TEM diameter (agent-derived)")
    for i, a in enumerate(ax):
        a.legend(fontsize=7, frameon=False, loc="upper right" if i == 2 else "best")
        a.grid(alpha=0.25, lw=0.6)
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
    fig.suptitle("Faraji 2015 PhD dissertation (NC State): re-plot of extracted points; acetylene, 30 Torr, 800 C",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    main()
