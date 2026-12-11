"""Vector extraction of Meshot et al. 2020, Fig. 2c-e (five consecutive 4 in. wafer growths).

    python -I digitize_meshot2020_fig2.py <osti1642502.pdf> <out.csv>

<osti1642502.pdf> is the accepted manuscript, https://www.osti.gov/servlets/purl/1642502
(LLNL-JRNL-778865, 44 pages); Fig. 2 is on PDF page 9. The panels are vector paths: each series is
a polyline whose vertices are the data points, and each error bar is a vertical line with two caps.
Each axis is calibrated by least squares on its major tick marks (the labeled ones). The PDF's
coordinates sit on a grid of about 0.706 pt, so a vertex is good to +/-0.35 pt (+/-0.2 % of an
80 pt axis). The script checks its read-back against the values the text states (PDF p. 10).
"""
import csv
import sys

import numpy as np
import pymupdf

PDF, OUT = sys.argv[1], sys.argv[2]
RED = (1.0, 0.0, 0.0)
NAVY = (0.0, 0.125, 0.376)
GRAY = (0.349, 0.349, 0.349)
BLACK = (0.0, 0.0, 0.0)

# Panel frames (x range, pt), the x of each axis's tick column, and the labeled values of the major
# ticks from bottom to top (read from the text layer next to each tick).
PANELS = {
    "c": dict(x=(106.0, 186.0), left=(106.94, [1, 2, 3, 4, 5]), right=(185.30, [90, 92, 94, 96, 98, 100])),
    "d": dict(x=(267.0, 344.0), left=(267.19, [0, 1, 2, 3, 4, 5]), right=(343.42, [0.00, 0.01, 0.02, 0.03])),
    "e": dict(x=(429.0, 508.0), left=(429.54, [0.5, 1.0, 1.5, 2.0]), right=(507.19, [0, 5, 10, 15, 20, 25])),
}
# Series: panel, polyline color, axis, column name; error-bar color (None if the series has none).
SERIES = [
    ("c", RED, "left", "diameter_nm", GRAY),
    ("c", NAVY, "right", "sw_purity_pct", None),
    ("d", RED, "left", "height_rate_um_min", GRAY),
    ("d", NAVY, "right", "mass_rate_mg_cm2_min", None),
    ("e", RED, "left", "density_1e12_cm2", None),
    ("e", NAVY, "right", "g_d", BLACK),
]


def close(c, ref, tol=0.01):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))


page = pymupdf.open(PDF)[8]
drawings = page.get_drawings()


def major_ticks(x_axis, n):
    """y of the long (major) ticks on the axis at x_axis, bottom to top."""
    ys = set()
    for dr in drawings:
        for it in dr["items"]:
            if it[0] != "l":
                continue
            p, q = it[1], it[2]
            if abs(p.y - q.y) < 0.01 and min(abs(p.x - x_axis), abs(q.x - x_axis)) < 0.05 and 2.0 < abs(p.x - q.x) < 2.3:
                ys.add(round(p.y, 3))
    ys = sorted(ys, reverse=True)
    if len(ys) != n:
        raise SystemExit(f"expected {n} major ticks at x={x_axis}, found {len(ys)}: {ys}")
    return ys


def calib(panel, side):
    x_axis, values = PANELS[panel][side]
    ys = major_ticks(x_axis, len(values))
    b, a = np.polyfit(ys, values, 1)
    resid = max(abs(a + b * y - v) for y, v in zip(ys, values))
    return (lambda y: a + b * y), abs(b), resid


def polyline(panel, color):
    x0, x1 = PANELS[panel]["x"]
    for dr in drawings:
        items = dr["items"]
        if close(dr.get("color"), color) and dr.get("fill") is None and len(items) == 4 and all(i[0] == "l" for i in items):
            pts = [items[0][1]] + [i[2] for i in items]
            if all(x0 <= p.x <= x1 for p in pts) and all(abs(items[k][2].x - items[k + 1][1].x) < 0.01 for k in range(3)):
                return pts
    raise SystemExit(f"no polyline of color {color} in panel {panel}")


def error_bars(panel, color):
    """{x: (y_top, y_bottom)} for the bars of one color: two vertical segments and two caps."""
    x0, x1 = PANELS[panel]["x"]
    bars = {}
    for dr in drawings:
        items = dr["items"]
        if not close(dr.get("color"), color) or len(items) != 4 or not all(i[0] == "l" for i in items):
            continue
        vert = [i for i in items if abs(i[1].x - i[2].x) < 0.01]
        caps = [i for i in items if abs(i[1].y - i[2].y) < 0.01]
        if len(vert) == 2 and len(caps) == 2 and x0 <= vert[0][1].x <= x1:
            y = sorted(c[1].y for c in caps)
            bars[round(vert[0][1].x, 2)] = (y[0], y[1])
    return bars


cols, cal_notes = {}, []
for panel, color, side, name, bar_color in SERIES:
    f, scale, resid = calib(panel, side)
    pts = polyline(panel, color)
    cols[name] = [f(p.y) for p in pts]
    cal_notes.append(f"{panel}/{side}: {1 / scale:.3f} pt per unit, tick residual {resid:.4f}")
    if bar_color is not None:
        bars = error_bars(panel, bar_color)
        if len(bars) != 5:
            raise SystemExit(f"panel {panel}: expected 5 error bars, found {len(bars)}")
        sd = []
        for p in pts:
            x = min(bars, key=lambda k: abs(k - p.x))
            if abs(x - p.x) > 0.05:
                raise SystemExit(f"panel {panel}: no bar at x={p.x}")
            top, bottom = bars[x]
            sd.append(abs(f(bottom) - f(top)) / 2)
        cols[name.replace("_um_min", "") + "_sd" + ("_um_min" if "um_min" in name else "_nm" if name.endswith("_nm") else "")] = sd

order = ["diameter_nm", "diameter_sd_nm", "sw_purity_pct", "height_rate_um_min", "height_rate_sd_um_min",
         "mass_rate_mg_cm2_min", "density_1e12_cm2", "g_d", "g_d_sd"]
cols = {k.replace("diameter_nm_sd_nm", "diameter_sd_nm"): v for k, v in cols.items()}
missing = [k for k in order if k not in cols]
if missing:
    raise SystemExit(f"missing columns {missing}; have {list(cols)}")

# Read-back against the values stated in the text (PDF p. 10).
d, h, rho, gd, sw = cols["diameter_nm"], cols["height_rate_um_min"], cols["density_1e12_cm2"], cols["g_d"], cols["sw_purity_pct"]
checks = [
    ("diameter 2.19-2.43 nm", min(d), max(d), 2.19, 2.43, 0.03),
    ("height rate 2.4 -> 3.8 um/min", h[0], h[-1], 2.4, 3.8, 0.06),
    ("density 1.76 -> 1.29 e12 cm-2", rho[0], rho[-1], 1.76, 1.29, 0.01),
    ("G/D about 12 -> 20", gd[0], gd[-1], 12, 20, 0.6),
]
for label, got0, got1, want0, want1, tol in checks:
    ok = abs(got0 - want0) <= tol and abs(got1 - want1) <= tol
    print(f"{'ok ' if ok else 'BAD'} {label}: read {got0:.3f} and {got1:.3f}")
print(f"ok  SW purity >= 95.2 %: min {min(sw):.2f}" if min(sw) >= 95.2 - 0.1 else f"BAD SW purity min {min(sw):.2f}")
for n in cal_notes:
    print("   ", n)

with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["run"] + order + ["height_rate_cv_pct", "g_d_cv_pct"])
    for i in range(5):
        row = [cols[k][i] for k in order]
        cv_h = 100 * cols["height_rate_sd_um_min"][i] / cols["height_rate_um_min"][i]
        cv_g = 100 * cols["g_d_sd"][i] / cols["g_d"][i]
        fmt = ["%.3f", "%.3f", "%.2f", "%.3f", "%.3f", "%.5f", "%.3f", "%.2f", "%.2f"]
        w.writerow([i + 1] + [f % v for f, v in zip(fmt, row)] + ["%.1f" % cv_h, "%.1f" % cv_g])
print("wrote", OUT)
