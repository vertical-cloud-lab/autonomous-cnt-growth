#!/usr/bin/env python3
"""Digitize Meshot & Hart, Appl. Phys. Lett. 92, 113107 (2008), from the authors' complimentary
copy (raster figures embedded in the PDF):

  Fig. 2 (top panel, p. 113107-2): CNT forest height vs growth time at four heated-pipe (gas
      pre-treatment) temperatures Tp = 1010, 1040, 1070, 1120 C, substrate Ts = 825 C;
  Fig. 5 (p. 113107-3): Hermans orientation parameter vs distance above the substrate for a
      forest grown to abrupt termination (Tp = 1010 C).

Method: take the embedded images; calibrate on the axis line and the dotted grid lines (pixel
centroid of dark, unsaturated pixels within +/-5 px of the approximate position; least-squares
fit; residual reported); curves by hue mask with left-to-right tracking; markers by
morphological opening (keeps the filled squares, drops the connecting line).

    python digitize_meshot2008.py /path/to/meshot2008_apl.pdf --outdir <growth folder>
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from scipy import ndimage

FIG2 = dict(page=1, image=0, plot=(111, 30, 906, 609),
            xgrid=[(108.5, 0), (197, 50), (286, 100), (374, 150), (463, 200), (552, 250), (641, 300),
                   (731, 350), (819, 400), (908, 450)],
            ygrid=[(611, 0), (538, 0.2), (466, 0.4), (394, 0.6), (322, 0.8), (250, 1.0), (177, 1.2),
                   (105, 1.4), (34, 1.6)],
            legend=(548, 365, 915, 592),
            curves=[(1010, "blue"), (1040, "red"), (1070, "green"), (1120, "black")])
FULL_RUN, RUN_WIN, CONTACT = 0.75, 15, 3
FIG5 = dict(page=2, image=1,
            xgrid=[(99, 0), (199.5, 0.2), (300, 0.4), (402, 0.6), (503, 0.8), (605, 1.0), (707, 1.2),
                   (808, 1.4), (910, 1.6)],
            ygrid=[(376.5, 0.1), (286.5, 0.2), (196, 0.3), (105, 0.4), (15, 0.5)])


def image(pdf, page, idx):
    doc = fitz.open(pdf)
    xref = doc[page].get_images()[idx][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)


def refine_and_fit(img, grid, axis, win=5, exclude=None):
    mx, mn = img.max(2), img.min(2)
    m = (mx < 200) & ((mx - mn) < 50)
    if exclude:
        x0, y0, x1, y1 = exclude
        m[y0:y1, x0:x1] = False
    prof = m.sum(axis=0 if axis == "x" else 1).astype(float)
    px = []
    for p, _ in grid:
        i0, i1 = int(p) - win, int(p) + win + 1
        w = prof[i0:i1]
        px.append(float(np.average(np.arange(i0, i1), weights=w)) if w.sum() else float(p))
    vals = np.array([v for _, v in grid])
    b, a = np.polyfit(px, vals, 1)
    return a, b, float(np.abs(a + b * np.array(px) - vals).max()), px


def hue_mask(sub, name):
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    v, s = sub.max(2), sub.max(2) - sub.min(2)
    if name == "blue":
        return (b > r + 60) & (b > g + 30) & (s > 60)
    if name == "red":
        return (r > 170) & (g < 120) & (b < 120)
    if name == "green":
        return (g > r + 40) & (g > b + 20) & (s > 50)
    if name == "black":
        return (v < 80) & (s < 40)
    raise ValueError(name)


def track(mk, start_row, max_jump=14, max_gap=60):
    pts, last, gap = [], float(start_row), 0
    for j in range(mk.shape[1]):
        rr = np.where(mk[:, j])[0]
        if rr.size == 0:
            gap += 1
            if pts and gap > max_gap:
                break
            continue
        runs, cur = [], [rr[0]]
        for q in rr[1:]:
            if q - cur[-1] <= 2:
                cur.append(q)
            else:
                runs.append(cur)
                cur = [q]
        runs.append(cur)
        best = min(runs, key=lambda q: abs(np.mean(q) - last))
        if abs(np.mean(best) - last) <= max_jump + 3 * gap:
            last = float(np.mean(best))
            pts.append((j, last, len(best), best[0], best[-1]))
            gap = 0
        else:
            gap += 1
    return pts


def fig2(pdf, dt=2.0):
    img = image(pdf, FIG2["page"], FIG2["image"])
    ax_, bx_, rx, _ = refine_and_fit(img, FIG2["xgrid"], "x", exclude=FIG2["legend"])
    ay_, by_, ry, _ = refine_and_fit(img, FIG2["ygrid"], "y", exclude=FIG2["legend"])
    x0, y0, x1, y1 = FIG2["plot"]
    sub = img[y0:y1, x0:x1].copy()
    lx0, ly0, lx1, ly1 = FIG2["legend"]
    sub[ly0 - y0:ly1 - y0, lx0 - x0:lx1 - x0] = 255
    # blank dotted grid lines for the black curve (grid dots are dark gray)
    gridfree = np.ones(sub.shape[:2], bool)
    for p, _ in FIG2["xgrid"]:
        gridfree[:, max(int(p) - x0 - 3, 0):int(p) - x0 + 4] = False
    for p, _ in FIG2["ygrid"]:
        gridfree[max(int(p) - y0 - 3, 0):int(p) - y0 + 4, :] = False
    row0 = -ay_ / by_ - y0
    out, dropped = {}, {}
    masks = {col: hue_mask(sub, col) & (gridfree if col == "black" else True) for _, col in FIG2["curves"]}
    for Tp, col in FIG2["curves"]:
        mk = masks[col]
        others = np.zeros_like(mk)
        for c2, m2 in masks.items():
            if c2 != col:
                others |= m2
        pts = track(mk, row0)
        # A column where the line is partly hidden under another curve, or cut by the end of a dash,
        # shows only an edge or a corner: its run is shorter than the full line there and its center
        # is biased by up to half a line width (the overlaps found by the independent recheck, batch 4).
        # Keep a column only if its run is at least FULL_RUN of the median run over +/-RUN_WIN columns.
        # Also drop a column where another curve touches the run (within CONTACT px above or below).
        lens = np.array([p[2] for p in pts], float)
        keep = [n >= FULL_RUN * np.median(lens[max(i - RUN_WIN, 0):i + RUN_WIN + 1])
                and not others[max(r0 - CONTACT, 0):r1 + CONTACT + 1, c].any()
                for i, (n, (c, _, _, r0, r1)) in enumerate(zip(lens, pts))]
        dropped[Tp] = int(len(pts) - sum(keep))
        pts = [p for p, k in zip(pts, keep) if k]
        xy = np.array([(ax_ + bx_ * (p[0] + x0), ay_ + by_ * (p[1] + y0)) for p in pts])
        grid = np.arange(0, xy[-1, 0] + 1e-9, dt)
        res = [(t, float(np.median(xy[np.abs(xy[:, 0] - t) <= dt / 2, 1])))
               for t in grid if (np.abs(xy[:, 0] - t) <= dt / 2).any()]
        out[Tp] = np.array(res)
    print("columns dropped as partial runs:", dropped, file=sys.stderr)
    return out, (rx, ry, abs(bx_), abs(by_))


def fig5(pdf):
    img = image(pdf, FIG5["page"], FIG5["image"])
    ax_, bx_, rx, _ = refine_and_fit(img, FIG5["xgrid"], "x")
    ay_, by_, ry, _ = refine_and_fit(img, FIG5["ygrid"], "y")
    dark = img.max(2) < 90
    sq = ndimage.binary_opening(dark, structure=np.ones((15, 15)))
    lab, n = ndimage.label(sq)
    pts = []
    for i in range(1, n + 1):
        cy, cx = ndimage.center_of_mass(lab == i)
        pts.append((ax_ + bx_ * cx, ay_ + by_ * cy, int((lab == i).sum())))
    return sorted(pts), (rx, ry, abs(bx_), abs(by_))


HEAD = """# source: E. R. Meshot, A. J. Hart, "Abrupt self-termination of vertically aligned carbon nanotube growth", Appl. Phys. Lett. 92, 113107 (2008)
# doi: 10.1063/1.2889497
# access: oa (authors' complimentary copy posted on the Hart group website, mechanosynthesis.mit.edu/journals/020_emeshot_08_abruptterm.pdf, read from the Internet Archive snapshot of 2015-05-06 because the live link now returns 404)
# conditions: atmospheric-pressure thermal CVD in a SabreTube desktop reactor (substrate on a suspended resistive heater inside a quartz tube); gas passes through a heated pipe (Tp) before the chamber and cools before reaching the substrate; 1/10 nm Fe/Al2O3 (e-beam) on 100 nm SiO2 on Si(100), 1 x 1 cm; anneal at Ts = 825 C in H2/He 310/300 sccm, growth in C2H4/H2/He 120/310/180 sccm; height by Keyence LK-G152 laser displacement sensor on a Si3N4-coated cap resting on the forest; drift from thermal expansion < 2 um/min; CNT diameter typically 5.5-6.5 nm (SAXS) (all p. 113107-1 and -2)
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    out = Path(a.outdir)
    curves, (rx, ry, px, py) = fig2(a.pdf)
    print(f"Fig 2: residual {rx:.2f} s, {ry*1000:.1f} um; pixel {px:.3f} s x {py*1000:.2f} um", file=sys.stderr)
    with open(out / "meshot2008_fig2_insitu_height.csv", "w", newline="") as fh:
        fh.write("# dataset: meshot2008_fig2_insitu_height\n"
                 "# title: In-situ CNT forest height vs growth time with abrupt self-termination at four gas pre-treatment (heated-pipe) temperatures, C2H4/H2/He on Fe/Al2O3, substrate 825 C, 1 atm\n"
                 "# serves: Run 9 (collective growth-termination model fits); Run 3 and Run 2 (gas preheating effect on rate and lifetime)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 2 (top panel), p. 113107-2; average rates in the text, p. 113107-2\n"
                 "# extraction: digitized-raster (embedded figure image, 932 x 1395 px; axes calibrated on the axis lines and the dotted grid lines at 50 s and 0.2 mm steps; curves by hue mask and tracking; script digitize_meshot2008.py)\n"
                 f"# uncertainty: calibration residual {rx:.2f} s and {ry*1000:.1f} um; one pixel = {px:.2f} s x {py*1000:.1f} um; line width about 8 px (+/-4 px, about +/-0.01 mm); the 1040 and 1070 C curves are dashed, so points are missing in the gaps; the first 20-40 s of all curves overlap. A pixel column is used only if the curve's run there is at least 75 % of the local median run and no other curve comes within 3 px: where a line is cut by a dash end or runs under another curve, only an edge or a corner shows, and the independent recheck (batch 4) found the unfiltered trace off by up to 0.04 mm there (for example Tp 1010 C at 238-244 s under the dashed 1040 C plateau, and 1040 C at 82-86 s under the 1120 C plateau). Those stretches are now gaps; the remaining points agree with the recheck's line-center readings within 0.011 mm\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text read (3 pp.); conditions from p. 113107-1; the text gives average growth rates before termination of 4.7, 6.0, 7.2 and 8.5 um/s at Tp = 1010, 1040, 1070, 1120 C (p. 113107-2), compared with the digitized curves in README.md; independent recheck (batch 4, verification/independent_recheck_batch4.md) re-read 15 points in the overlap stretches, after which the overlap filter above was added\n"
                 "# units: preheat_T_C=C; substrate_T_C=C; time_s=s; height_mm=mm\n"
                 "# notes: the lower panel of Fig. 2 (growth rate from numerical differentiation) is not digitized; differentiate these points instead. Fig. 3 fits (Tp = 1040 C) predict 2.9 mm (exponential decay) and > 6 mm (diffusion-limited) versus the measured termination (p. 113107-2).\n"
                 "# use: the reference case for abrupt termination after a slow rate decay; terminal height falls and rate rises with preheat temperature (1.53, 1.19, 0.75, 0.55 mm at 1010-1120 C). A cap rests on the forest (sensor target).\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["preheat_T_C", "substrate_T_C", "time_s", "height_mm"])
        for Tp, xy in curves.items():
            for t, h in xy:
                w.writerow([Tp, 825, f"{t:.1f}", f"{h:.4f}"])
            print(Tp, len(xy), "pts; t_end", xy[-1, 0], "h_end", round(xy[-1, 1], 3), file=sys.stderr)
    pts, (rx, ry, px, py) = fig5(a.pdf)
    print(f"Fig 5: residual {rx:.4f} mm, {ry:.4f}; pixel {px:.4f} mm x {py:.5f}; {len(pts)} markers", file=sys.stderr)
    with open(out / "meshot2008_fig5_hermans_vs_height.csv", "w", newline="") as fh:
        fh.write("# dataset: meshot2008_fig5_hermans_vs_height\n"
                 "# title: Hermans orientation parameter (SAXS) vs distance above the substrate in a CNT forest grown to abrupt self-termination (Tp = 1010 C, Ts = 825 C)\n"
                 "# serves: Run 9 (alignment loss at termination; collective model); Run 7 (forest structure vs height)\n")
        fh.write(HEAD)
        fh.write("# location: Fig. 5, p. 113107-3\n"
                 "# extraction: digitized-raster (embedded figure image, 931 x 462 px; axes calibrated on the axis lines and dotted grid lines; filled square markers isolated by morphological opening, centroids; script digitize_meshot2008.py)\n"
                 f"# uncertainty: calibration residual {rx:.4f} mm and {ry:.4f}; marker centroid about +/-1 px = +/-0.002 mm and +/-0.001 in the parameter; the source gives no error bars; SAXS beam spot size not stated in the letter\n"
                 "# verified: Run 10 growth helper, 2026-12-11: full text read; the text says the parameter abruptly drops to near zero within the final 100 um of growth (p. 113107-2); digitized 0.11 at 0 mm vs 0.40 at 0.1 mm agrees\n"
                 "# units: distance_above_substrate_mm=mm; hermans_orientation=-\n"
                 "# notes: distance 0 = substrate (last-grown material, bottom of the forest); the top of the forest (first-grown crust) is at about 1.6 mm, consistent with the 1.53 mm terminal height of the Tp = 1010 C curve in Fig. 2. Hermans parameter 1 = perfect vertical alignment, 0 = random.\n"
                 "# use: alignment profile through a self-terminated forest: low at the top crust, about 0.45-0.50 in the bulk, abrupt drop in the bottom 0.1 mm.\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["distance_above_substrate_mm", "hermans_orientation"])
        for x, y, _ in pts:
            w.writerow([f"{x:.3f}", f"{y:.4f}"])
    print([(round(x, 3), round(y, 3), n) for x, y, n in pts], file=sys.stderr)


if __name__ == "__main__":
    main()
