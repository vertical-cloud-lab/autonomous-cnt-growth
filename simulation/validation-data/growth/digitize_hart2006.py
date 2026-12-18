#!/usr/bin/env python3
"""Digitize the in-situ growth curves (film thickness vs growth time) in A. J. Hart's 2006 MIT PhD
thesis, "Chemical, mechanical, and thermal control of substrate-bound carbon nanotube growth"
(hdl 1721.1/38257), Figs. 7-10, 7-11, 7-12 and 7-13 (thesis pp. 275-279). The thesis PDF is a
200 dpi color scan, so this is raster digitization by color mask:

  1. take the embedded page image (no resampling);
  2. find the axes and the dotted grid lines from dark, unsaturated pixels inside the plot box,
     and fit pixel -> data maps on them (axis line + every grid line; residual reported);
  3. sample each curve's color on its legend line, classify plot pixels by nearest legend color
     (RGB distance below a threshold), and take the median row per pixel column;
  4. resample every curve on a fixed time step and write one CSV row per point.

    python digitize_hart2006.py /path/to/hart2006_thesis.pdf --outdir <dir>

Writes hart2006_fig7-<n>.csv-ready points to stdout-free CSV files in --outdir (the dataset
headers are added by write_datasets() below) and re-plots to <outdir>/out/.
Run with numpy, pymupdf, matplotlib.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz

# Per-figure settings. Page = 0-based page index in the DSpace PDF. Boxes are pixel boxes in the
# embedded 200 dpi page image (x0, y0, x1, y1). xgrid/ygrid: the tick values at the axis line and
# at every dotted grid line, left to right and bottom to top. legend: curve id -> pixel box of
# its legend line segment (colors are sampled there). exclude: boxes to blank (legend, arrows).
FIGS = {
    # xgrid/ygrid: (approximate pixel, value) for the axis line and each dotted grid line; the
    # pixel is refined to the dark-pixel centroid within +/-6 px before the fit.
    "7-10": dict(page=274, plot=(369, 300, 1405, 1130),
                 xgrid=[(372, 0), (543, 5), (714, 10), (885, 15), (1054, 20), (1227, 25), (1399, 30)],
                 ygrid=[(1126, 0), (941, 0.5), (751, 1.0), (564, 1.5), (377, 2.0)],
                 legend_box=(384, 316, 600, 550), legend_lines=(408, 318, 494, 548),
                 curves=["bx111", "bx125", "bx101", "bx124", "bx122", "bx126"],
                 classes=["black", "darkblue", "red", "green", "crimson", "lightblue"],
                 exclude=[(1124, 500, 1154, 541), (1225, 343, 1251, 380)],
                 end=["signal lost", "stopped", "stopped", "stopped", "signal lost", "stopped"]),
    "7-11": dict(page=276, plot=(374, 430, 1410, 1269),
                 xgrid=[(377, 0), (479, 2), (582, 4), (685, 6), (787, 8), (889, 10), (991, 12),
                        (1094, 14), (1197, 16), (1300, 18), (1403, 20)],
                 ygrid=[(1266, 0), (990, 0.5), (713, 1.0), (439, 1.5)],
                 legend_box=(390, 452, 604, 680), legend_lines=(413, 455, 498, 677),
                 curves=["bx106", "bx107", "bx108", "bx109", "bx114", "bx116"],
                 classes=["darkblue", "red", "crimson", "green", "lightblue", "black"],
                 exclude=[(1307, 548, 1337, 587), (1250, 516, 1280, 554), (1361, 719, 1385, 758),
                          (945, 1057, 971, 1095)],
                 end=["stopped", "signal lost", "signal lost", "stopped", "signal lost", "signal lost"]),
    "7-12": dict(page=277, plot=(388, 275, 1425, 1111),
                 xgrid=[(391, 0), (598, 5), (805, 10), (1010, 15), (1215, 20), (1420, 25)],
                 ygrid=[(1108, 0), (1017, 0.2), (925, 0.4), (833, 0.6), (741, 0.8), (649, 1.0),
                        (557, 1.2), (466, 1.4), (375, 1.6), (282, 1.8)],
                 legend_box=(402, 290, 775, 482), legend_lines=(425, 300, 515, 470),
                 curves=["bx111", "bx097", "bx100"],
                 classes=["green", "darkblue", "red"],
                 exclude=[(1284, 354, 1309, 393), (993, 702, 1019, 740)],
                 end=["signal lost", "signal lost", "stopped"]),
    "7-13": dict(page=278, plot=(368, 288, 1405, 1125),
                 xgrid=[(371, 0), (576, 5), (781, 10), (986, 15), (1191, 20), (1398, 25)],
                 ygrid=[(1122, 0), (1030, 0.2), (938, 0.4), (846, 0.6), (754, 0.8), (661, 1.0),
                        (570, 1.2), (478, 1.4), (386, 1.6), (295, 1.8)],
                 legend_box=(382, 305, 755, 622), legend_lines=(406, 315, 494, 612),
                 curves=["bx102", "bx110", "bx111", "bx112", "bx115"],
                 classes=["red", "darkblue", "green", "crimson", "lightblue"],
                 end=["signal lost"] * 5),
}


def page_image(pdf: str, page: int) -> np.ndarray:
    doc = fitz.open(pdf)
    p = doc[page]
    xref = p.get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return a[:, :, :3].astype(float)


def dark_gray(img: np.ndarray) -> np.ndarray:
    mx, mn = img.max(axis=2), img.min(axis=2)
    return (mx < 140) & ((mx - mn) < 45)


def colored(img: np.ndarray) -> np.ndarray:
    mx, mn = img.max(axis=2), img.min(axis=2)
    return (mx - mn) > 60


def find_lines(mask: np.ndarray, axis: int, min_frac: float) -> list[int]:
    """Pixel positions (columns if axis=0, rows if axis=1) whose dark-pixel count exceeds min_frac
    of the span; adjacent hits are merged to their weighted center."""
    prof = mask.sum(axis=axis).astype(float)
    span = mask.shape[axis]
    hits = np.where(prof > min_frac * span)[0]
    out, grp = [], []
    for h in hits:
        if grp and h - grp[-1] > 2:
            w = prof[grp]
            out.append(float(np.average(grp, weights=w)))
            grp = []
        grp.append(h)
    if grp:
        out.append(float(np.average(grp, weights=prof[grp])))
    return out


def calibrate(positions: list[float], values: list[float]) -> tuple[float, float, float]:
    """Least-squares value = a + b*pixel over matched (pixel, value) pairs; returns a, b, max residual."""
    p, v = np.array(positions), np.array(values)
    b, a = np.polyfit(p, v, 1)
    res = np.abs(a + b * p - v).max()
    return a, b, res


def grid_positions(img: np.ndarray, plot: tuple, legend_box: tuple | None, xgrid, ygrid, win=6):
    """Refine the approximate axis/grid pixel positions to the centroid of the dark, unsaturated
    pixel profile within +/-win px (legend box blanked)."""
    x0, y0, x1, y1 = plot
    sub = img[y0:y1, x0:x1]
    mx, mn = sub.max(axis=2), sub.min(axis=2)
    m = (mx < 200) & ((mx - mn) < 50)
    if legend_box:
        lx0, ly0, lx1, ly1 = legend_box
        m[max(ly0 - y0, 0):ly1 - y0, max(lx0 - x0, 0):lx1 - x0] = False
    pc, pr = m.sum(axis=0).astype(float), m.sum(axis=1).astype(float)

    def refine(prof, off, approx):
        i0, i1 = max(int(approx) - off - win, 0), min(int(approx) - off + win + 1, len(prof))
        w = prof[i0:i1]
        if w.sum() == 0:
            return float(approx)
        return float(np.average(np.arange(i0, i1), weights=w)) + off
    cols = [refine(pc, x0, px) for px, _ in xgrid]
    rows = [refine(pr, y0, py) for py, _ in ygrid]
    return cols, rows


def legend_colors(img: np.ndarray, legend_lines: tuple) -> list[np.ndarray]:
    """Median RGB of each colored (or black) horizontal line segment inside legend_lines
    (x0, y0, x1, y1: the strip holding the legend's line samples, not the text), top to bottom."""
    lx0, ly0, lx1, ly1 = legend_lines
    sub = img[ly0:ly1, lx0:lx1]
    c = colored(sub) | (dark_gray(sub) & (sub.max(axis=2) < 90))
    rows = np.where(c.sum(axis=1) > 0.6 * (lx1 - lx0))[0]
    groups, g = [], []
    for r in rows:
        if g and r - g[-1] > 3:
            groups.append(g)
            g = []
        g.append(r)
    if g:
        groups.append(g)
    cols = []
    for g in groups:
        px = sub[g[0]:g[-1] + 1][c[g[0]:g[-1] + 1]]
        cols.append(np.median(px, axis=0))
    return cols


def hsv(img: np.ndarray):
    r, g, b = img[..., 0] / 255, img[..., 1] / 255, img[..., 2] / 255
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0)
    return h, s, mx


def class_mask(img: np.ndarray, name: str) -> np.ndarray:
    """Pixel classes by hue window (degrees), saturation and value; set from the legend colors
    sampled on each figure (red ~2 deg, crimson ~350 deg, green 70-113 deg, dark blue ~234 deg
    with value < 0.75, light blue ~212 deg, black = value < 0.35)."""
    h, s, v = hsv(img)
    if name == "black":
        return (v < 0.35) & (s < 0.4)
    if name == "red":
        return ((h >= 355) | (h <= 15)) & (s > 0.55) & (v > 0.5)
    if name == "crimson":
        return (h >= 330) & (h < 355) & (s > 0.55) & (v > 0.5)
    if name == "green":
        return (h >= 60) & (h <= 160) & (s > 0.2) & (v > 0.3)
    if name == "darkblue":
        return (h >= 222) & (h <= 255) & (s > 0.4) & (v > 0.3) & (v < 0.78)
    if name == "lightblue":
        return (h >= 195) & (h < 222) & (s > 0.3) & (v > 0.6)
    raise ValueError(name)


def cal_row0(cal_y) -> float:
    """Pixel row of value 0 on the y axis."""
    ay, by_, _ = cal_y
    return -ay / by_


def track(mk: np.ndarray, x0: int, y0: int, start_row: float, max_jump: int = 22, min_run: int = 2,
          max_gap_cols: int = 40) -> np.ndarray:
    """Follow one curve left to right: in each pixel column split the class pixels into runs of
    consecutive rows, keep the run nearest the last accepted row (within max_jump px), and record
    its center. Starts at the axis origin (row of value 0). Stops after max_gap_cols empty columns."""
    pts, last, gap = [], start_row, 0
    for j in range(mk.shape[1]):
        rr = np.where(mk[:, j])[0]
        if rr.size == 0:
            gap += 1
            if pts and gap > max_gap_cols:
                break
            continue
        runs, cur = [], [rr[0]]
        for r in rr[1:]:
            if r - cur[-1] <= 2:
                cur.append(r)
            else:
                runs.append(cur)
                cur = [r]
        runs.append(cur)
        runs = [r for r in runs if len(r) >= min_run]
        if not runs:
            gap += 1
            continue
        best = min(runs, key=lambda r: abs(np.mean(r) - last))
        if abs(np.mean(best) - last) > max_jump + 2 * gap:
            gap += 1
            continue
        last = float(np.mean(best))
        pts.append((j + x0, last + y0))
        gap = 0
    return np.array(pts) if pts else np.zeros((0, 2))


def extract(img, f, cal_x, cal_y, grid_px):
    x0, y0, x1, y1 = f["plot"]
    sub = img[y0:y1, x0:x1]
    ok = np.ones(sub.shape[:2], bool)
    for bx in [f["legend_box"]] + list(f.get("exclude", ())):
        bx0, by0, bx1, by1 = bx
        ok[max(by0 - y0, 0):max(by1 - y0, 0), max(bx0 - x0, 0):max(bx1 - x0, 0)] = False
    cols, rows = grid_px
    gridfree = np.ones_like(ok)
    for c in cols:
        gridfree[:, max(int(round(c)) - x0 - 4, 0):int(round(c)) - x0 + 5] = False
    for r in rows:
        gridfree[max(int(round(r)) - y0 - 4, 0):int(round(r)) - y0 + 5, :] = False
    ax, bx_, _ = cal_x
    ay, by_, _ = cal_y
    res = {}
    for name, cls in zip(f["curves"], f["classes"]):
        mk = class_mask(sub, cls) & ok
        if cls == "black":
            mk &= gridfree
        p = track(mk, x0, y0, start_row=cal_row0(cal_y) - y0)
        res[name] = np.column_stack([ax + bx_ * p[:, 0], ay + by_ * p[:, 1]]) if len(p) else p
    return res


def resample(xy: np.ndarray, dt: float) -> np.ndarray:
    if len(xy) == 0:
        return xy
    edges = np.arange(0.0, xy[:, 0].max() + dt, dt)
    out = []
    for t in edges:
        sel = np.abs(xy[:, 0] - t) <= dt / 2
        if sel.sum() >= 2:
            out.append((t, float(np.median(xy[sel, 1]))))
    return np.array(out)


def run(pdf: str, fig: str, dt: float, thresh: float, verbose=True):
    f = FIGS[fig]
    img = page_image(pdf, f["page"])
    cols, rows = grid_positions(img, f["plot"], f["legend_box"], f["xgrid"], f["ygrid"])
    xv, yv = [v for _, v in f["xgrid"]], [v for _, v in f["ygrid"]]
    cal_x = calibrate(cols, xv)
    cal_y = calibrate(rows, yv)
    colors = []
    if verbose:
        print(f"Fig {fig}: x grid px {np.round(cols, 1).tolist()} -> {xv}, max residual "
              f"{cal_x[2]:.4f} min; y grid px {np.round(rows, 1).tolist()} -> {yv}, max residual "
              f"{cal_y[2]:.5f} mm; px size {abs(cal_x[1]):.4f} min, {abs(cal_y[1]):.5f} mm", file=sys.stderr)
    raw = extract(img, f, cal_x, cal_y, (cols, rows))
    return {k: resample(v, dt) for k, v in raw.items()}, cal_x, cal_y, colors


# Run conditions transcribed from the tables under each figure (thesis pp. 275, 277) and the
# captions (pp. 278, 279). Flows in sccm. "fresh" = straight from the tanks; "tube furnace" =
# through the 22 mm ID tube furnace at Tf; "heated pipe" = through the coil-heated pipe in the
# chamber inlet (about 1000 C in about 0.1 s at nominal 27.4 V, per p. 276).
RUNS = {
    ("7-10", "bx111"): (810, "tube furnace", 760, "", "heat 100/500 He/H2; 0-end 100/500 C2H4/H2 pre-treated"),
    ("7-10", "bx125"): (810, "tube furnace", 760, "", "heat 600 He; 0-end 100/500 C2H4/H2 pre-treated"),
    ("7-10", "bx101"): (810, "fresh", "", "", "heat 100/500 He/H2; 0-end 100/500 C2H4/H2 fresh"),
    ("7-10", "bx124"): (810, "fresh", "", "", "heat 100/500 He/H2; 0-6 min 100/500 C2H4/He fresh; 6-end 100/500 C2H4/H2 fresh"),
    ("7-10", "bx122"): (810, "tube furnace", 760, "", "heat 100/500 He/H2; 0-6 min 100/500 C2H4/He pre-treated; 6-end 100/500 C2H4/H2 pre-treated"),
    ("7-10", "bx126"): (810, "tube furnace", 760, "", "heat 100/500 He/H2; 0-3 min 100/500 C2H4/H2; 3-12 min 100/500 C2H4/He; 12-end 100/500 C2H4/H2; all pre-treated (text p. 274 says the switch was at 6 min)"),
    ("7-11", "bx106"): (810, "heated pipe", "", 27.4, "50/200 C2H4/H2 (nominal case)"),
    ("7-11", "bx107"): (810, "heated pipe", "", 27.4, "100/500 C2H4/H2 (higher total flow)"),
    ("7-11", "bx108"): (810, "heated pipe", "", 16.0, "50/200 C2H4/H2; low pipe power, raised to nominal at t = 5 min (text p. 276)"),
    ("7-11", "bx109"): (810, "heated pipe", "", 23.0, "50/200 C2H4/H2 (medium pipe power)"),
    ("7-11", "bx114"): (810, "heated pipe", "", 27.4, "50/200/50 C2H4/H2/CO"),
    ("7-11", "bx116"): (775, "heated pipe", "", 27.4, "50/200 C2H4/H2 (lower platform temperature)"),
    ("7-12", "bx111"): (810, "tube furnace", 760, "", "100/500 C2H4/H2 pre-treated"),
    ("7-12", "bx097"): (765, "tube furnace", 760, "", "100/500 C2H4/H2 pre-treated"),
    ("7-12", "bx100"): (695, "tube furnace", 760, "", "100/500 C2H4/H2 pre-treated"),
    ("7-13", "bx102"): (810, "tube furnace", 800, "", "100/500 C2H4/H2 pre-treated"),
    ("7-13", "bx110"): (810, "tube furnace", 780, "", "100/500 C2H4/H2 pre-treated"),
    ("7-13", "bx111"): (810, "tube furnace", 760, "", "100/500 C2H4/H2 pre-treated"),
    ("7-13", "bx112"): (810, "tube furnace", 740, "", "100/500 C2H4/H2 pre-treated"),
    ("7-13", "bx115"): (810, "tube furnace", 720, "", "100/500 C2H4/H2 pre-treated"),
}
PAGES = {"7-10": 275, "7-11": 277, "7-12": 278, "7-13": 279}


def write_all(pdf: str, out_csv: Path, plot_png: Path | None, dt: float = 0.25) -> None:
    import csv
    rows, cal_notes, curves_all = [], [], {}
    for fig in ["7-10", "7-11", "7-12", "7-13"]:
        curves, cal_x, cal_y, _ = run(pdf, fig, dt, 0, verbose=False)
        cal_notes.append(f"Fig. {fig}: max calibration residual {cal_x[2]:.3f} min, {cal_y[2] * 1000:.1f} um; "
                         f"pixel = {abs(cal_x[1]):.4f} min x {abs(cal_y[1]) * 1000:.2f} um")
        f = FIGS[fig]
        for name, end in zip(f["curves"], f["end"]):
            Tp, mode, Tf, hp, seq = RUNS[(fig, name)]
            xy = curves[name]
            curves_all[(fig, name)] = xy
            for t, h in xy:
                rows.append([fig, PAGES[fig], name, Tp, mode, Tf, hp, seq, end, f"{t:.2f}", f"{h:.4f}"])
    with open(out_csv, "a", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["figure", "thesis_page", "run_id", "platform_T_C", "pretreatment", "pretreatment_T_C",
                    "heated_pipe_V", "gas_sequence", "curve_end", "time_min", "thickness_mm"])
        w.writerows(rows)
    print("\n".join(cal_notes), file=sys.stderr)
    print(f"{len(rows)} rows", file=sys.stderr)
    if plot_png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig_, axs = plt.subplots(2, 2, figsize=(11, 8.5))
        for ax, fig in zip(axs.flat, ["7-10", "7-11", "7-12", "7-13"]):
            for name in FIGS[fig]["curves"]:
                xy = curves_all[(fig, name)]
                Tp, mode, Tf, hp, _ = RUNS[(fig, name)]
                lab = f"{name}: Tp {Tp} C, {mode}" + (f" {Tf} C" if Tf else "") + (f" {hp} V" if hp else "")
                ax.plot(xy[:, 0], xy[:, 1], ".-", ms=3, lw=0.8, label=lab)
            ax.set_title(f"digitized from Hart 2006 PhD thesis, Fig. {fig}", fontsize=9)
            ax.set_xlabel("growth time (min)")
            ax.set_ylabel("film thickness (mm)")
            ax.legend(fontsize=6.5, loc="upper left")
            ax.grid(alpha=0.3)
        fig_.tight_layout()
        fig_.savefig(plot_png, dpi=130)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--fig", default="7-12")
    ap.add_argument("--dt", type=float, default=0.25)
    ap.add_argument("--thresh", type=float, default=70.0)
    ap.add_argument("--write", help="append all four figures' points (with a column row) to this CSV")
    ap.add_argument("--plot", help="re-plot PNG of the digitized points")
    a = ap.parse_args()
    if a.write:
        write_all(a.pdf, Path(a.write), Path(a.plot) if a.plot else None, a.dt)
        sys.exit(0)
    curves, *_ = run(a.pdf, a.fig, a.dt, a.thresh)
    for k, xy in curves.items():
        print(f"{k}: {len(xy)} pts; t {xy[:,0].min() if len(xy) else None}-{xy[:,0].max() if len(xy) else None}; "
              f"h_end {xy[-1,1] if len(xy) else None}")
