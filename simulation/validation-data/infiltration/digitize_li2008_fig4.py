#!/usr/bin/env python3
"""Vector-extract the experimental points of Li et al. 2008 (Compos. Sci. Technol. 68, 1097), Fig. 4.

Fig. 4 (p. 1100): bulk density of carbon-fiber felts against infiltration time (methane CVI, 1368 K,
22.5 kPa), symbols = experiments (red open circles: initial fiber volume fraction 0.071; blue open
squares: 0.142), lines = the paper's simulations (not extracted).

Calibration: x on the bottom-axis tick marks (0-120 h), y on the left-axis tick marks (0-2 g/cm3),
each a least-squares line through the tick positions; the residual of each fit is printed.
Usage: python digitize_li2008_fig4.py <path to the PDF> [--csv]
"""
import sys

import fitz  # PyMuPDF

PAGE = 3                      # 0-based page index of p. 1100
BOX = (340, 355, 545, 490)    # plot area in PDF points (x0, y0, x1, y1)
LEGEND = (460, 440, 520, 480)  # legend markers to skip


def inside(r, box):
    return r.x0 >= box[0] and r.x1 <= box[2] and r.y0 >= box[1] and r.y1 <= box[3]


def fit(pairs):
    n = len(pairs)
    mx = sum(p for p, _ in pairs) / n
    my = sum(v for _, v in pairs) / n
    s = sum((p - mx) * (v - my) for p, v in pairs) / sum((p - mx) ** 2 for p, _ in pairs)
    b = my - s * mx
    res = max(abs(s * p + b - v) for p, v in pairs)
    return s, b, res


def main():
    doc = fitz.open(sys.argv[1])
    page = doc[PAGE]
    drs = [g for g in page.get_drawings() if inside(g["rect"], BOX)]
    # tick marks: short black strokes
    xt = sorted({round((g["rect"].x0 + g["rect"].x1) / 2, 2) for g in drs
                 if g.get("color") == (0.0, 0.0, 0.0) and g["rect"].width < 0.1 and 1.5 < g["rect"].height < 2.0})
    yt = sorted({round((g["rect"].y0 + g["rect"].y1) / 2, 2) for g in drs
                 if g.get("color") == (0.0, 0.0, 0.0) and g["rect"].height < 0.1 and 1.5 < g["rect"].width < 2.0})
    # tick labels: x 0..120 step 20, y 0..2 step 0.4 (read from page.get_text('dict'))
    xlab = {}
    ylab = {}
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            s = "".join(sp["text"] for sp in l["spans"]).strip()
            x0, y0, x1, y1 = l["bbox"]
            if 480 < y0 < 490 and x0 > 340 and s.isdigit():
                xlab[(x0 + x1) / 2] = float(s)
            if 325 < x0 < 345 and 360 < y0 < 482:
                try:
                    ylab[(y0 + y1) / 2] = float(s)
                except ValueError:
                    pass
    # pair each tick with the nearest label
    xpairs = [(t, xlab[min(xlab, key=lambda c: abs(c - t))]) for t in xt]
    ypairs = [(t, ylab[min(ylab, key=lambda c: abs(c - t))]) for t in yt]
    sx, bx, rx = fit(xpairs)
    sy, by, ry = fit(ypairs)
    print(f"# x ticks {len(xpairs)}: {xpairs}; max residual {rx:.3f} h", file=sys.stderr)
    print(f"# y ticks {len(ypairs)}: {ypairs}; max residual {ry:.4f} g/cm3", file=sys.stderr)
    pts = []
    for g in drs:
        r = g["rect"]
        if inside(r, LEGEND):
            continue
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        kinds = "".join(i[0] for i in g["items"])
        if g.get("color") == (1.0, 0.0, 0.0) and kinds == "cccc" and 2.8 < r.width < 3.6:
            pts.append(("exp_vf0.071", sx * cx + bx, sy * cy + by))
        elif g.get("color") == (0.0, 0.0, 1.0) and kinds == "re" and 2.8 < r.width < 3.6:
            pts.append(("exp_vf0.142", sx * cx + bx, sy * cy + by))
    pts.sort()
    print("curve,time,bulk_density")
    for c, t, rho in pts:
        print(f"{c},{t:.1f},{rho:.3f}")


if __name__ == "__main__":
    main()
