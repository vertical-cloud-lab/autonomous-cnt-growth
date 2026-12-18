#!/usr/bin/env python3
"""Vector-extract the emissivity curves of Paloposki & Liedquist (2005), VTT Research Notes 2299,
Figures 33 (test material TM-1) and 34 (TM-2): hemispherical total emissivity of EN 1.4301 (ASTM 304)
stainless steel against temperature from VTT's 'new method' (transient cooling of a heated specimen),
200-600 C. (The SP comparison values in Tables 3-4 of the report are normal total emissivities.)

    python3 -I digitize_Paloposki2005.py /tmp/run10/dl/thermal/forkB/vtt_t2299.pdf [out_dir]

Reads the PDF's vector paths with PyMuPDF (no raster step). Each colored stroke in the plot area is one
test run (legend: specimen and date); orange filled markers in Fig. 33 are one more run drawn with
markers. Points inside the legend box (a second gray-filled rectangle in the plot) are dropped, and
consecutive points of a run more than 30 C apart are not joined in the re-plot. Axes are calibrated on the plot frame and grid lines (x: 0 and 800 C at the frame edges, grid at
200/400/600 C; y: 0.0 and 0.8 at the frame edges, grid every 0.2) and the residual of the grid lines is
printed. Output: one CSV row per material and 50 C bin with the mean, min and max over runs of each run's
bin mean, and the number of runs, written to stdout; with out_dir also a re-plot PNG.
"""
import sys
from collections import defaultdict

import fitz  # PyMuPDF

PAGES = {"TM-1": 62, "TM-2": 63}  # 0-based page index of Figures 33 and 34
X0_C, X1_C, Y0_E, Y1_E = 0.0, 800.0, 0.0, 0.8


def frame_and_grid(page):
    ds = page.get_drawings()
    frame = max((d for d in ds if d.get("fill") and abs(d["fill"][0] - 0.753) < 0.01),
                key=lambda d: d["rect"].width * d["rect"].height)["rect"]
    vgrid, hgrid = [], []
    for d in ds:
        if d.get("color") == (0.0, 0.0, 0.0) and d.get("width") and d["width"] < 0.1:
            for it in d["items"]:
                if it[0] == "l":
                    p, q = it[1], it[2]
                    if abs(p.x - q.x) < 0.01:
                        vgrid.append(p.x)
                    elif abs(p.y - q.y) < 0.01:
                        hgrid.append(p.y)
    return frame, sorted(set(round(v, 2) for v in vgrid)), sorted(set(round(h, 2) for h in hgrid))


def legend_boxes(page, frame):
    """Gray-filled rectangles other than the plot frame: the legend box inside the plot."""
    out = []
    for d in page.get_drawings():
        f = d.get("fill")
        if f and abs(f[0] - 0.753) < 0.01 and d["rect"] != frame:
            out.append(d["rect"])
    return out


def extract(page):
    frame, vgrid, hgrid = frame_and_grid(page)
    boxes = legend_boxes(page, frame)
    in_box = lambda x, y: any(b.x0 - 1 <= x <= b.x1 + 1 and b.y0 - 1 <= y <= b.y1 + 1 for b in boxes)
    fx = lambda x: X0_C + (x - frame.x0) / frame.width * (X1_C - X0_C)
    fy = lambda y: Y0_E + (frame.y1 - y) / frame.height * (Y1_E - Y0_E)
    resid_x = [min(abs(fx(v) - t) for t in (0, 200, 400, 600, 800)) for v in vgrid]
    resid_y = [min(abs(fy(h) - t) for t in (0, 0.2, 0.4, 0.6, 0.8)) for h in hgrid]
    runs = defaultdict(list)
    for d in page.get_drawings():
        r = d["rect"]
        inside = frame.x0 - 1 <= r.x0 and r.x1 <= frame.x1 + 1 and frame.y0 - 1 <= r.y0 and r.y1 <= frame.y1 + 1
        if not inside:
            continue
        col, fill = d.get("color"), d.get("fill")
        if col and col != (0.0, 0.0, 0.0) and d.get("width", 0) > 0.5:  # colored data stroke
            if r.width < 20 and r.height < 1:  # legend sample line
                continue
            key = "stroke " + ",".join(f"{c:.2f}" for c in col)
            for it in d["items"]:
                if it[0] == "l":
                    for p in (it[1], it[2]):
                        if not in_box(p.x, p.y):
                            runs[key].append((fx(p.x), fy(p.y)))
        elif fill and fill != (0.0, 0.0, 0.0) and abs(fill[0] - 0.753) > 0.01 and r.width < 3 and r.height < 3:
            key = "marker " + ",".join(f"{c:.2f}" for c in fill)
            if not in_box((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2):
                runs[key].append((fx((r.x0 + r.x1) / 2), fy((r.y0 + r.y1) / 2)))
    return runs, max(resid_x + [0]), max(resid_y + [0])


def main():
    pdf = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else None
    doc = fitz.open(pdf)
    print("material,temp_bin_low_c,temp_bin_high_c,emissivity_mean,emissivity_min,emissivity_max,n_runs")
    allruns = {}
    for mat, pno in PAGES.items():
        runs, rx, ry = extract(doc[pno])
        sys.stderr.write(f"{mat}: {len(runs)} runs; grid residual x {rx:.2f} C, y {ry:.4f}\n")
        allruns[mat] = runs
        for lo in range(200, 650, 50):
            hi = lo + 50
            means = []
            for pts in runs.values():
                v = [e for t, e in pts if lo <= t < hi and 200 <= t <= 650]
                if len(v) >= 2:
                    means.append(sum(v) / len(v))
            if means:
                print(f"{mat},{lo},{hi},{sum(means)/len(means):.3f},{min(means):.3f},{max(means):.3f},{len(means)}")
    if out_dir:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
        for ax, (mat, runs) in zip(axs, allruns.items()):
            for k, pts in runs.items():
                pts = sorted(pts)
                segs, cur = [], [pts[0]]
                for a, b in zip(pts, pts[1:]):
                    if b[0] - a[0] > 30:
                        segs.append(cur)
                        cur = []
                    cur.append(b)
                segs.append(cur)
                for i, sgm in enumerate(segs):
                    ax.plot([p[0] for p in sgm], [p[1] for p in sgm], lw=0.8,
                            color=f"C{list(runs).index(k) % 10}",
                            marker="." if k.startswith("marker") else None, ms=2)
            ax.set_title(f"{mat} (EN 1.4301 / 304)")
            ax.set_xlabel("Temperature (C)")
            ax.set_xlim(0, 800)
            ax.set_ylim(0, 0.8)
            ax.grid(alpha=0.3)
        axs[0].set_ylabel("Hemispherical total emissivity (-)")
        fig.suptitle("Vector-extracted from Paloposki & Liedquist 2005, VTT Research Notes 2299, Figs. 33-34",
                     fontsize=9)
        fig.tight_layout()
        fig.savefig(f"{out_dir}/paloposki2005_figs33_34_replot.png", dpi=150)


if __name__ == "__main__":
    main()
