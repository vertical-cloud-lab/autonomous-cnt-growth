"""Vector-extract Supplementary Fig. 1 of Lenert et al. 2014 (Nature Nanotechnology 9, 126; MIT Open Access author
manuscript with SI, PDF page 18): (a) total (diffuse + specular) reflectance of the MWCNT absorber array, 250-1750 nm;
(b) specular reflectance at 30 deg incidence, 2.8-10 um. Both in percent.

    /tmp/vd/bin/python -I digitize_lenert2014_si_fig1.py <path to the MIT DSpace PDF>

Calibration from the PDF's own tick-mark paths (PDF points): panel a x ticks 500/1000/1500 nm at x = 143.7/199.7/255.1,
panel b x ticks 4/6/8/10 um at x = 364.2/410.6/457.0/503.9, both panels y ticks 0..5 % at y = 516.9 ... 373.5. The
script finds those tick segments itself and fits straight lines; the curve is every vertex of the blue (0, 0, 1)
stroked paths inside each frame. Prints bin means (with min, max and point count) and band statistics.
"""
import sys
import numpy as np
import pymupdf

doc = pymupdf.open(sys.argv[1])
pg = doc[17]
dr = pg.get_drawings()


def is_col(d, rgb):
    c = d.get("color")
    return c is not None and all(abs(a - b) < 0.02 for a, b in zip(c, rgb))


black_lines = []
for d in dr:
    if is_col(d, (0, 0, 0)) and d.get("width") and d["width"] > 1.0:
        for it in d["items"]:
            if it[0] == "l":
                black_lines.append((it[1].x, it[1].y, it[2].x, it[2].y))


def ticks(frame_x0, frame_x1, bottom=516.9):
    xs = sorted({round(x0, 2) for x0, y0, x1, y1 in black_lines
                 if abs(x0 - x1) < 0.01 and abs(max(y0, y1) - bottom) < 0.3 and 1.5 < abs(y1 - y0) < 3
                 and frame_x0 - 0.5 <= x0 <= frame_x1 + 0.5})
    ys = sorted({round(y0, 2) for x0, y0, x1, y1 in black_lines
                 if abs(y0 - y1) < 0.01 and abs(min(x0, x1) - frame_x0) < 0.3 and 1.5 < abs(x1 - x0) < 3})
    return xs, ys


panels = {"a": dict(x0=116.0, x1=283.4, xvals=[500, 1000, 1500], unit="nm"),
          "b": dict(x0=336.0, x1=503.9, xvals=[4, 6, 8, 10], unit="um")}
for name, p in panels.items():
    xs, ys = ticks(p["x0"], p["x1"])
    # y ticks: 0..5 % from bottom (largest y) to top
    ys_sorted = sorted(ys, reverse=True)
    yv = list(range(len(ys_sorted)))
    fy = np.polyfit(ys_sorted, yv, 1)
    # x ticks: the interior ticks that match the labels (drop the frame-corner ticks that are not labels)
    cand = [x for x in xs if x > p["x0"] + 1]
    if name == "b":
        cand = [x for x in xs if x > p["x0"] + 1]
    cand = cand[:len(p["xvals"])]
    fx = np.polyfit(cand, p["xvals"], 1)
    rx = np.abs(np.polyval(fx, cand) - np.array(p["xvals"])).max()
    ry = np.abs(np.polyval(fy, ys_sorted) - np.array(yv)).max()
    print(f"panel {name}: x ticks {cand} -> {p['xvals']} (max residual {rx:.3g} {p['unit']}); y ticks {ys_sorted} -> 0..{len(yv)-1} % (max residual {ry:.3g} %)")
    print(f"   frame left reads {np.polyval(fx, p['x0']):.1f} {p['unit']}, right reads {np.polyval(fx, p['x1']):.2f} {p['unit']}")
    pts = []
    for d in dr:
        if not is_col(d, (0, 0, 1)):
            continue
        r = d["rect"]
        if r.x0 < p["x0"] - 1 or r.x1 > p["x1"] + 1:
            continue
        for it in d["items"]:
            for q in it[1:]:
                if hasattr(q, "x"):
                    pts.append((q.x, q.y))
    pts = np.array(sorted(set(pts)))
    lam = np.polyval(fx, pts[:, 0]); R = np.polyval(fy, pts[:, 1])
    p["lam"], p["R"] = lam, R
    print(f"   {len(pts)} curve vertices; lambda {lam.min():.2f}-{lam.max():.2f} {p['unit']}; reflectance mean {R.mean():.3f} %, "
          f"median {np.median(R):.3f} %, min {R.min():.3f} %, max {R.max():.3f} %")

a = panels["a"]
for lo, hi in ((250, 850), (1150, 1750)):
    s = (a["lam"] >= lo) & (a["lam"] <= hi)
    print(f"panel a {lo}-{hi} nm: n {s.sum()}, mean {a['R'][s].mean():.3f} %, min {a['R'][s].min():.3f} %, max {a['R'][s].max():.3f} %")
for c in (300, 400, 500, 600, 700, 800, 1250, 1350, 1450, 1550, 1650, 1725):
    s = np.abs(a["lam"] - c) <= 25
    if s.sum():
        print(f"   a bin {c}+/-25 nm: mean {a['R'][s].mean():.3f} %, min {a['R'][s].min():.3f}, max {a['R'][s].max():.3f}, n {s.sum()}")
b = panels["b"]
for c in (3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 9.85):
    s = np.abs(b["lam"] - c) <= 0.25
    if s.sum():
        print(f"   b bin {c}+/-0.25 um: mean {b['R'][s].mean():.3f} %, min {b['R'][s].min():.3f}, max {b['R'][s].max():.3f}, n {s.sum()}")
