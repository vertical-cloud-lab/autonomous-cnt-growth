#!/usr/bin/env python3
"""Digitize Bedewy, Meshot, Guo, Verploegen, Lu, Hart, J. Phys. Chem. C 113, 20576-20582 (2009),
"Collective mechanism for the evolution and self-termination of vertically aligned carbon
nanotube growth", from the authors' copy (raster figures embedded in the PDF):

  Fig. 2B  in situ forest height vs time, cold-wall reactor: self-terminated growth and growth
           stopped by removing the gas or by cooling (curves);
  Fig. 2C  Hermans orientation parameter vs distance from the top of those three forests (markers);
  Fig. 3A  ex situ forest mass per unit area and height vs growth time, hot-wall tube furnace;
  Fig. 3B  differential mass density and CNT number density vs growth time (markers);
  Fig. 4   Hermans parameter vs distance from the top for forests grown 2.5-30 min (curves).

Each axis is calibrated on detected grid lines or tick marks (pixel positions listed below and
refined to the local centroid); markers are located as colored blobs at the plotted times or
positions; curves by hue mask and tracking. Run:

    python digitize_bedewy2009.py /path/to/bedewy2009_jpcc.pdf --outdir <growth folder>
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from scipy import ndimage


def image(pdf, page, idx):
    doc = fitz.open(pdf)
    pix = fitz.Pixmap(doc, doc[page].get_images()[idx][0])
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)


def hsv(img):
    r, g, b = img[..., 0] / 255, img[..., 1] / 255, img[..., 2] / 255
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, (mx - mn) / (mx + 1e-9), mx


def mask(img, name):
    h, s, v = hsv(img)
    if name == "black":  # absolute (not relative) saturation, so near-black pixels with a tint count
        return (img.max(2) < 90) & ((img.max(2) - img.min(2)) < 40)
    if name == "red":
        return ((h >= 345) | (h <= 15)) & (s > 0.5) & (v > 0.45)
    if name == "blue":          # saturated mid blue (Fig. 2 gas-induced; Fig. 4 2.5 min)
        return (h >= 215) & (h <= 250) & (s > 0.45) & (v > 0.35)
    if name == "navy":          # dark blue x markers (Fig. 3)
        return (h >= 195) & (h <= 240) & (s > 0.45) & (v < 0.68)
    if name == "cyan":
        return (h >= 180) & (h <= 205) & (s > 0.35) & (v > 0.6)
    if name == "green":
        return (h >= 80) & (h <= 160) & (s > 0.4) & (v > 0.35)
    if name == "yellow":
        return (h >= 40) & (h <= 65) & (s > 0.5) & (v > 0.6)
    if name == "purple":
        return (h >= 265) & (h <= 320) & (s > 0.3) & (v > 0.3)
    raise ValueError(name)


def lin(p0, v0, p1, v1):
    return lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0)


def fit(pairs):
    p, v = np.array(pairs, float).T
    b, a = np.polyfit(p, v, 1)
    return (lambda q: a + b * q), float(np.abs(a + b * p - v).max()), abs(b)


def refine(img, pairs, axis, lo, hi, win=4, light=True):
    """Refine (pixel, value) grid/axis positions to the centroid of gray or dark pixels."""
    v, s = img.max(2), img.max(2) - img.min(2)
    m = ((v < 240) if light else (v < 150)) & (s < 30)
    out = []
    for p, val in pairs:
        p = int(round(p))
        if axis == "x":
            prof = m[lo:hi, p - win:p + win + 1].sum(0).astype(float)
        else:
            prof = m[p - win:p + win + 1, lo:hi].sum(1).astype(float)
        c = float(np.average(np.arange(p - win, p + win + 1), weights=prof)) if prof.sum() else float(p)
        out.append((c, val))
    return out


def runs_in(col):
    rr = np.where(col)[0]
    if rr.size == 0:
        return []
    out, cur = [], [rr[0]]
    for q in rr[1:]:
        if q - cur[-1] <= 2:
            cur.append(q)
        else:
            out.append(cur)
            cur = [q]
    out.append(cur)
    return out


def track(mk, c0, r0, step=1, max_jump=10, max_gap=25, prefer_low_after=None):
    pts, last, gap, j = [], float(r0), 0, c0
    while 0 <= j < mk.shape[1]:
        rs = runs_in(mk[:, j])
        ok = [q for q in rs if abs(np.mean(q) - last) <= max_jump + 2 * gap]
        if ok:
            if prefer_low_after is not None and j >= prefer_low_after:
                best = max(ok, key=lambda q: np.mean(q))
            else:
                best = min(ok, key=lambda q: abs(np.mean(q) - last))
            last = float(np.mean(best))
            pts.append((j, last))
            gap = 0
        else:
            gap += 1
            if pts and gap > max_gap:
                break
        j += step
    return pts


# ---------------------------------------------------------------- Fig. 3 (markers, page 3 image 0)
F3 = {
    "A": dict(x=[(106, 0), (280, 10), (454.5, 20), (628, 30)], yl=[(549.5, 0), (17, 25)], yr_scale=0.7 / 25,
              t=[0, 2.5, 7.5, 15, 20, 25, 30], ywin=(20, 560),
              exclude=[(110, 20, 460, 145), (125, 255, 318, 300), (380, 255, 520, 300), (535, 255, 700, 300),
                       (525, 455, 665, 490)]),
    "B": dict(x=[(109, 0), (281, 10), (455.5, 20), (628, 30)], yl=[(1263, 0), (672, 50)], yr_scale=2.5 / 50,
              t=[1.25, 5, 11.25, 17.5, 22.5], ywin=(675, 1270),
              exclude=[(380, 690, 690, 785), (120, 800, 700, 840), (525, 895, 665, 930)]),
}


def fig3(img):
    out = {}
    for pan, p in F3.items():
        fx, rx, sx = fit(p["x"])
        fy, ry, sy = fit(p["yl"])
        blk, nav = mask(img, "black"), mask(img, "navy")
        for (x0, y0, x1, y1) in p["exclude"]:
            blk[y0:y1, x0:x1] = False
            nav[y0:y1, x0:x1] = False
        rows = []
        inv = lambda t: p["x"][0][0] + (p["x"][-1][0] - p["x"][0][0]) * t / 30
        for t in p["t"]:
            xc = int(round(inv(t)))
            sl = (slice(p["ywin"][0], p["ywin"][1]), slice(xc - 16, xc + 17))
            res = {}
            for name, mk in (("plus", blk), ("x", nav)):
                lab, n = ndimage.label(mk[sl])
                blobs = []
                for i in range(1, n + 1):
                    cnt = int((lab == i).sum())
                    if cnt >= 25:
                        cy, cx = ndimage.center_of_mass(lab == i)
                        blobs.append((cx + xc - 16, cy + p["ywin"][0], cnt))
                if name == "plus":
                    blobs = [b for b in blobs if 150 <= b[2] <= 330]
                    res[name] = max(blobs, key=lambda b: b[2]) if blobs else None
                else:  # merge the pieces of an x marker cut by the dashed line
                    if blobs:
                        big = max(blobs, key=lambda b: b[2])
                        near = [b for b in blobs if abs(b[1] - big[1]) < 25]
                        w = sum(b[2] for b in near)
                        res[name] = (sum(b[0] * b[2] for b in near) / w, sum(b[1] * b[2] for b in near) / w, w)
                    else:
                        res[name] = None
            rows.append((t, res))
        out[pan] = (rows, fx, fy, rx, ry, sx, sy, p["yr_scale"])
    return out


# ---------------------------------------------------------------- Fig. 2B (curves) and 2C (markers)
F2B = dict(x=[(66, 0), (158, 1), (249, 2), (341.5, 3), (433.5, 4), (525.5, 5), (617.5, 6), (710, 7)],
           y=[(776, 0), (735, 0.2), (695, 0.4), (655, 0.6), (615, 0.8), (574.5, 1.0), (534, 1.2),
              (493.5, 1.4), (453, 1.6), (413.5, 1.8)],
           plot=(68, 372, 712, 775), legend=(68, 370, 400, 492),
           curves=[("self-termination", "black"), ("gas-induced termination", "blue"),
                   ("temperature-induced termination", "red")])
F2C = dict(x=[(66, 0), (137.5, 0.2), (209, 0.4), (280.5, 0.6), (351.5, 0.8), (423.5, 1.0), (494.5, 1.2),
              (566.5, 1.4), (637.5, 1.6), (709, 1.8)],
           y=[(1226.5, 0), (1170.5, 0.1), (1003.5, 0.4), (947, 0.5), (891.5, 0.6)],
           legend=(375, 835, 712, 915),
           series=[("self-termination", "black", 1.7), ("gas-induced termination", "blue", 0.7),
                   ("temperature-induced termination", "red", 0.6)])


def fig2b(img, dt=0.05):
    fx, rx, sx = fit(F2B["x"])
    fy, ry, sy = fit(F2B["y"])
    x0, y0, x1, y1 = F2B["plot"]
    sub = img[y0:y1, x0:x1].copy()
    lx0, ly0, lx1, ly1 = F2B["legend"]
    sub[ly0 - y0:ly1 - y0, lx0 - x0:lx1 - x0] = 255
    gx = lambda t: (t - fx(0)) / (fx(1) - fx(0))  # data -> pixel (x)
    out = {}
    for name, col in F2B["curves"]:
        mk = mask(sub, col)
        if col == "black":  # drop light-gray grid and the gray dash-dot fit
            mk &= sub.max(2) < 70
        c0 = int(round(gx(0.02) * 1)) if False else 2
        r0 = 776 - y0
        prefer = None
        if col == "black":
            # after the fits leave the data (about 5 min) keep the lowest run (the measured plateau)
            prefer = int(round((5.0 - fx(x0)) / (fx(x0 + 1) - fx(x0))))
        pts = track(mk, c0, r0, prefer_low_after=prefer)
        xy = np.array([(fx(c + x0), fy(r + y0)) for c, r in pts])
        grid = np.arange(0, xy[-1, 0] + 1e-9, dt)
        res = [(t, float(np.median(xy[np.abs(xy[:, 0] - t) <= dt / 2, 1])))
               for t in grid if (np.abs(xy[:, 0] - t) <= dt / 2).any()]
        out[name] = np.array(res)
    return out, rx, ry, sx, sy


def fig2c(img):
    fx, rx, sx = fit(F2C["x"])
    fy, ry, sy = fit(F2C["y"])
    inv = lambda z: 66 + z / 1.8 * (709 - 66)
    out = []
    for name, col, zend in F2C["series"]:
        mk = mask(img, col)
        if col == "black":
            mk &= img.max(2) < 80
        lx0, ly0, lx1, ly1 = F2C["legend"]
        mk[ly0:ly1, lx0:lx1] = False
        mk[:835, :] = False
        mk[1222:, :] = False
        for k in range(int(round(zend / 0.1)) + 1):
            z = round(0.1 * k, 1)
            xc = int(round(inv(z)))
            win = mk[:, max(xc - 6, 0):xc + 7]
            lab, n = ndimage.label(win)
            if n == 0:
                continue
            sizes = ndimage.sum(win, lab, range(1, n + 1))
            i = int(np.argmax(sizes)) + 1
            cy, cx = ndimage.center_of_mass(lab == i)
            out.append((name, z, fx(cx + max(xc - 6, 0)), fy(cy), int(sizes[i - 1]), "circle (forest base)" if abs(z - zend) < 1e-9 else "marker"))
    return out, rx, ry, sx, sy


# ---------------------------------------------------------------- Fig. 4 (curves, page 3 image 1)
F4 = dict(x=[(72.5, 0), (175.5, 0.1), (279, 0.2), (382.5, 0.3), (486, 0.4), (589, 0.5), (693, 0.6), (796.5, 0.7)],
          y=[(453, -0.1), (389.5, 0.0), (325.5, 0.1), (262, 0.2), (199, 0.3), (135.5, 0.4), (71.5, 0.5), (9, 0.6)],
          exclude=[(585, 0, 813, 170), (325, 270, 480, 455)],
          exclude_by_color={"red": [(640, 255, 760, 300), (78, 255, 340, 300), (440, 420, 700, 455), (583, 0, 597, 504)],
                            "blue": [(230, 195, 510, 235), (70, 300, 115, 455), (110, 0, 119, 504)],
                            "purple": [(230, 195, 510, 235)]},
          # (label, color, seed z, seed H, direction pairs) -- seeds sit on a clean part of each curve
          curves=[("30 min", "cyan", 0.30, 0.44), ("20 min", "green", 0.30, 0.48), ("15 min", "yellow", 0.30, 0.51),
                  ("10 min", "red", 0.17, 0.48), ("5 min", "purple", 0.07, 0.31), ("2.5 min", "blue", 0.03, 0.27)])


def fig4(img, dz=0.01):
    fx, rx, sx = fit(F4["x"])
    fy, ry, sy = fit(F4["y"])
    ix = lambda z: 72.5 + z * (796.5 - 72.5) / 0.7
    iy = lambda H: 389.5 - H * (389.5 - 9) / 0.6
    out = {}
    for name, col, zs, Hs in F4["curves"]:
        mk = mask(img, col)
        for (x0, y0, x1, y1) in F4["exclude"] + F4["exclude_by_color"].get(col, []):
            mk[y0:y1, x0:x1] = False
        c0 = int(round(ix(zs)))
        rs = runs_in(mk[:, c0])
        r0 = min((np.mean(q) for q in rs), key=lambda r: abs(r - iy(Hs))) if rs else iy(Hs)
        right = track(mk, c0, r0, step=1, max_jump=8, max_gap=12)
        left = track(mk, c0, r0, step=-1, max_jump=8, max_gap=12)
        pts = sorted(set(left + right))
        xy = np.array([(fx(c), fy(r)) for c, r in pts])
        grid = np.arange(np.ceil(xy[0, 0] / dz) * dz, xy[-1, 0] + 1e-9, dz)
        res = [(z, float(np.median(xy[np.abs(xy[:, 0] - z) <= dz / 2, 1])))
               for z in grid if (np.abs(xy[:, 0] - z) <= dz / 2).any()]
        out[name] = np.array(res)
    return out, rx, ry, sx, sy


HEAD = """# source: M. Bedewy, E. R. Meshot, H. Guo, E. A. Verploegen, W. Lu, A. J. Hart, "Collective mechanism for the evolution and self-termination of vertically aligned carbon nanotube growth", J. Phys. Chem. C 113, 20576-20582 (2009)
# doi: 10.1021/jp904152v
# access: oa (authors' copy with supporting information posted on the Hart group website, mechanosynthesis.mit.edu/journals/041_bedewy_09_densitydecay.pdf, read from the Internet Archive snapshot of 2015-09-23 because the live link now returns 404)
"""
COND_HOT = "# conditions: hot-wall horizontal quartz tube furnace (Thermo-Fisher Mini-Mite, 22 mm ID, 12 in. heated length), 775 C, 1 atm; 1/10 nm Fe/Al2O3 (e-beam) on thermally oxidized Si(100); anneal in H2/He 400/100 sccm, growth in C2H4/H2/He 100/400/100 sccm for t = 2.5-30 min (SI Fig. S1); mass by weighing the substrate before and after (0.01 mg balance), height by SEM/laser; each point an average of three 5 x 5 mm forests from the same furnace position (p. 20578)\n"
COND_COLD = "# conditions: cold-wall reactor (Absolute Nano SabreTube: substrate on a resistively heated Si platform in a quartz tube with Kapton windows, mounted in the CHESS synchrotron beamline), Ts = 825 C, gas preheated upstream at Tp = 1040 C, anneal in H2/He 310/300 sccm, growth in C2H4/H2/He 120/310/180 sccm (SI Fig. S2); 1/10 nm Fe/Al2O3 on oxidized Si; height by laser displacement sensor (Keyence LK-G152) on a cap; X-ray beam spot about 100 um high (p. 20578)\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    out = Path(a.outdir)

    # Fig. 3
    img3 = image(a.pdf, 3, 0)
    f3 = fig3(img3)
    rowsA, fxA, fyA, rxA, ryA, sxA, syA, scA = f3["A"]
    rowsB, fxB, fyB, rxB, ryB, sxB, syB, scB = f3["B"]
    with open(out / "bedewy2009_fig3_mass_density_kinetics.csv", "w", newline="") as fh:
        fh.write("# dataset: bedewy2009_fig3_mass_density_kinetics\n"
                 "# title: Forest mass per unit area, height, differential mass density and CNT number density vs growth time (ex situ, hot-wall tube furnace, C2H4/H2/He on Fe/Al2O3, 775 C)\n"
                 "# serves: Run 9 (population and collective growth-termination models: density decay before termination); Run 7 (forest density)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 3A and 3B, p. 20579; text p. 20579 (Eqs. 3-4; steady density about 24 ug/mm3 for about 15 min, then about 3 ug/mm3; termination at t = 25 min)\n"
                 "# extraction: digitized-raster (embedded figure image 815 x 1358 px; axes calibrated on the axis lines and grid lines; '+' and 'x' markers located as black and dark-blue blobs at the plotted times; script digitize_bedewy2009.py)\n"
                 f"# uncertainty: calibration from axis lines and grid lines (pixel = {sxA:.3f} min and {syA:.4f} ug/mm2 in A; {sxB:.3f} min and {syB:.4f} ug/mm3 in B); marker centers +/-1.5 px; the B '+' markers at 17.5 and 22.5 min are half hidden under the 'x' markers, so those two mass densities read about 0.3-0.5 ug/mm3 low; each point is an average of three forests but the figure has no error bars\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text and SI read; digitized stage I-II mass density 22.8-25.0 ug/mm3 vs text about 24; stage III 2.4 (partly hidden marker) vs text about 3; maximum height 0.64 mm vs text about 600 um; termination at 25 min as stated\n"
                 + COND_HOT +
                 "# units: panel=-; time_min=min; mass_per_area_ug_per_mm2=ug/mm2; height_mm=mm; mass_density_ug_per_mm3=ug/mm3; number_density_axis_1e9_per_cm2=1e9/cm2; number_density_eq4_per_cm2=1/cm2\n"
                 "# notes: A rows are cumulative values at each growth time; B rows are differential values between consecutive growth times, plotted at the interval midpoints. number_density_axis_1e9_per_cm2 is read on the right axis as labeled (x1e9 cm-2). number_density_eq4_per_cm2 (agent-derived) recomputes it from the digitized mass density with the paper's Eq. 4 (rho = 2.2 g/cm3, do = 11 nm, di = 6 nm): it is 10x the axis reading, and the text's 'about 1.7 x 10^9 CNTs/cm2' at the stage III-IV transition matches the Eq. 4 value (1.8e9), not the axis (0.18e9), so the axis label is probably off by 10x. Use the Eq. 4 column. 1 ug/mm3 = 0.001 g/cm3.\n"
                 "# use: the decay of the growing-CNT density by about 10x (stage III) about 10 min before abrupt termination, while the height keeps rising nearly linearly; validates population models that predict mass (Gompertz-like) vs height kinetics.\n")
        w = csv.writer(fh)
        w.writerow(["panel", "time_min", "mass_per_area_ug_per_mm2", "height_mm", "mass_density_ug_per_mm3",
                    "number_density_axis_1e9_per_cm2", "number_density_eq4_per_cm2"])
        area = np.pi / 4 * ((11e-7) ** 2 - (6e-7) ** 2)  # cm2 of wall per CNT
        for t, res in rowsA:
            m = fyA(res["plus"][1]) if res["plus"] else (0.0 if t == 0 else None)
            h = fyA(res["x"][1]) * scA if res["x"] else None
            w.writerow(["A", f"{t:g}", "" if m is None else f"{max(m, 0):.3f}", "" if h is None else f"{max(h, 0):.4f}", "", "", ""])
        for t, res in rowsB:
            md = fyB(res["plus"][1]) if res["plus"] else None
            nd = fyB(res["x"][1]) * scB if res["x"] else None
            eq4 = (md * 1e-3 / 2.2) / area if md is not None else None
            w.writerow(["B", f"{t:g}", "", "", "" if md is None else f"{md:.2f}", "" if nd is None else f"{nd:.4f}",
                        "" if eq4 is None else f"{eq4:.3e}"])
    print("Fig 3 written", file=sys.stderr)

    # Fig. 2B and 2C
    img2 = image(a.pdf, 2, 0)
    cur, rx, ry, sx, sy = fig2b(img2)
    with open(out / "bedewy2009_fig2b_insitu_height.csv", "w", newline="") as fh:
        fh.write("# dataset: bedewy2009_fig2b_insitu_height\n"
                 "# title: In-situ forest height vs time in a cold-wall reactor: self-terminated growth vs growth stopped by removing C2H4/H2 or by cooling (C2H4/H2/He, Fe/Al2O3, Ts 825 C, Tp 1040 C)\n"
                 "# serves: Run 9 (growth-termination models; self- vs induced termination); Run 3 (decoupled preheat)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 2B, p. 20578\n"
                 "# extraction: digitized-raster (embedded figure image 730 x 1521 px; axes calibrated on the grid lines, 1 min and 0.2 mm steps; curves by hue mask and tracking; for the self-termination curve the overlapping quadratic and exponential fit lines were removed by keeping the darkest pixels and, after 5 min, the lowest run; script digitize_bedewy2009.py)\n"
                 f"# uncertainty: calibration residual {rx:.3f} min and {ry*1000:.1f} um; pixel = {sx:.4f} min x {sy*1000:.1f} um; line width about 3 px (+/-0.007 mm); before 5 min the self-termination data and its two fits coincide within a line width\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text and SI read; the self-terminated forest plateaus near 1.47 mm, consistent with the 1.7 mm base position of its Hermans map (Fig. 2C, same forest, measured from the top including the crust; see README)\n"
                 + COND_COLD +
                 "# units: curve=-; time_min=min; height_mm=mm\n"
                 "# notes: gas-induced = C2H4/H2 flow stopped at constant substrate temperature; temperature-induced = substrate cooled rapidly (p. 20578). The figure's quadratic and exponential decay fits to the self-terminated curve are not digitized (they continue upward past 1.8 mm at 7 min).\n"
                 "# use: terminal behavior under the instrument's architecture (cold wall + preheater): rate, the slow decay, and the abrupt stop at about 1.45 mm; the induced-termination runs show what a deliberate stop looks like in a height trace.\n")
        w = csv.writer(fh)
        w.writerow(["curve", "time_min", "height_mm"])
        for name, xy in cur.items():
            for t, hh in xy:
                w.writerow([name, f"{t:.2f}", f"{hh:.4f}"])
            print("2B", name, len(xy), xy[-1], file=sys.stderr)
    pts, rx, ry, sx, sy = fig2c(img2)
    with open(out / "bedewy2009_fig2c_hermans_vs_depth.csv", "w", newline="") as fh:
        fh.write("# dataset: bedewy2009_fig2c_hermans_vs_depth\n"
                 "# title: Hermans orientation parameter (SAXS) vs distance from the top of the forest, for self-terminated and induced-termination forests (cold wall, Ts 825 C, Tp 1040 C)\n"
                 "# serves: Run 9 (alignment loss at self-termination); Run 7 (forest structure vs height)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 2C, p. 20578\n"
                 "# extraction: digitized-raster (embedded image 730 x 1521 px; axes calibrated on the tick marks, 0.2 mm and 0.1 steps; markers located as the largest blob of the series color within +/-6 px of each plotted position; script digitize_bedewy2009.py)\n"
                 f"# uncertainty: calibration residual {rx:.4f} mm and {ry:.4f}; pixel = {sx:.4f} mm x {sy:.4f}; marker centers +/-1.5 px (+/-0.003); the X-ray beam is about 100 um high, which smooths the profile (p. 20578)\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text read; the text says H rises sharply at the top, stays about constant, then decays steeply before termination, and that the induced-termination forests stay aligned at the base (p. 20578); the digitized profiles follow that\n"
                 + COND_COLD +
                 "# units: curve=-; z_nominal_mm=mm; z_mm=mm; hermans_H=-; marker=-\n"
                 "# notes: z is measured from the top of the forest (first-grown crust); the large filled circle at the end of each series marks the forest base where the SEM images were taken. z_nominal_mm is the plotted 0.1 mm step; z_mm is the digitized marker center.\n"
                 "# use: alignment profile through self-terminated vs deliberately stopped forests (loss of alignment only at a self-terminated base).\n")
        w = csv.writer(fh)
        w.writerow(["curve", "z_nominal_mm", "z_mm", "hermans_H", "marker"])
        for name, z, zx, H, n, kind in pts:
            w.writerow([name, f"{z:.1f}", f"{zx:.3f}", f"{H:.4f}", kind])
    print("2C", len(pts), "markers", file=sys.stderr)

    # Fig. 4
    img4 = image(a.pdf, 3, 1)
    cur, rx, ry, sx, sy = fig4(img4)
    with open(out / "bedewy2009_fig4_hermans_vs_depth_time.csv", "w", newline="") as fh:
        fh.write("# dataset: bedewy2009_fig4_hermans_vs_depth_time\n"
                 "# title: Hermans orientation parameter vs distance from the top of forests grown for 2.5-30 min (hot-wall tube furnace, C2H4/H2/He on Fe/Al2O3, 775 C)\n"
                 "# serves: Run 9 (time evolution of alignment; collective model); Run 7 (forest structure)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 4, p. 20579\n"
                 "# extraction: digitized-raster (embedded image 813 x 504 px; axes calibrated on the grid lines, 0.1 mm and 0.1 steps; curves by hue mask, tracked both ways from a seed on a clean stretch of each curve; legend, inset and annotation arrows masked; script digitize_bedewy2009.py)\n"
                 f"# uncertainty: calibration residual {rx:.4f} mm and {ry:.4f}; pixel = {sx:.5f} mm x {sy:.5f}; line width about 4 px (+/-0.004 in H); below z = 0.1 mm the six curves overlap and the 5 and 2.5 min curves are short, so their points there are the least reliable; X-ray beam about 100 um high\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text read; the 30 min forest (terminated at 25 min) drops to about 0 at its base near 0.6 mm, matching the text (gradual decay, then sudden transition to random orientation at termination, p. 20579) and the 0.62-0.64 mm heights of Fig. 3A\n"
                 + COND_HOT +
                 "# units: growth_time=-; z_mm=mm; hermans_H=-\n"
                 "# notes: z from the top of the forest; each curve is one forest grown for the stated time, mapped after growth.\n"
                 "# use: alignment vs depth and growth time; test that a model reproduces the rise in the crust, the plateau (H about 0.45-0.53) and the drop only in the self-terminated (30 min) forest.\n")
        w = csv.writer(fh)
        w.writerow(["growth_time", "z_mm", "hermans_H"])
        for name, xy in cur.items():
            for z, H in xy:
                w.writerow([name, f"{z:.3f}", f"{H:.4f}"])
            print("4", name, len(xy), xy[0], xy[-1], file=sys.stderr)


if __name__ == "__main__":
    main()
