#!/usr/bin/env python3
"""Vector-extract Fig. 7 of Li and Deutschmann 2007 (Chem. Eng. Sci. 62, 4976), p. 4980.

Bulk density against distance from the felt center after 120 h of methane CVI at 1368 K (20 kPa CH4 with 0, 4
or 10 kPa added H2; initial fiber volume fraction 7.1 %). Legend: circles = 10 kPa H2, triangles = 4 kPa,
diamonds = 0 kPa; open markers = "Exp" (measured, Zhang and Huettinger 2002), filled markers = "Sim" (the
paper's model). The red and black lines are not extracted.

The open markers are drawn as subpaths of shared stroke paths, and a filled marker drawn as a fill-only path
gets its outline from the same shared stroke paths. So per shape, every stroke outline that sits on a fill-only
marker is assigned to that marker once; the outlines left over are the open (measured) markers. One measured
diamond (0 kPa, 15 mm) lies exactly under the simulated one: two identical outlines at that spot, one fill.

Calibration: frame rectangle and tick marks of the axis path (x: 0, 10, 20 mm; y: 1.3, 1.6, 1.9 g/cm3).
Marker position = bounding-box center (the legend markers sit at the same offset from their text for every
shape). Usage: python digitize_li2007_fig7.py <path to the PDF>
"""
import sys

import fitz  # PyMuPDF

PAGE = 4  # 0-based index of p. 4980
REGION = fitz.Rect(60, 525, 285, 712)
LEGEND_X = 90  # legend markers sit at x < 90 pt
X_TICKS = (0, 10, 20)
Y_TICKS = (1.9, 1.6, 1.3)  # top to bottom


def shape(kinds):
    if kinds in ("cccc",):
        return "circle"
    if kinds == "lll":
        return "triangle"
    if kinds in ("llll", "qu"):
        return "diamond"
    return None


def subpaths(g):
    """Split a drawing into markers: consecutive 'l' items closing on their start, single 'qu' or 'c' groups."""
    out, cur = [], []
    for it in g["items"]:
        if it[0] == "qu":
            q = it[1]
            out.append(("qu", fitz.Rect(q.rect)))
            continue
        cur.append(it)
        start = cur[0][1]
        end = it[2] if it[0] == "l" else it[-1]
        if len(cur) >= 3 and abs(end.x - start.x) < 1e-3 and abs(end.y - start.y) < 1e-3:
            r = fitz.Rect(cur[0][1], cur[0][1])
            for c in cur:
                for p in c[1:]:
                    if isinstance(p, fitz.Point):
                        r |= p
            out.append(("".join(c[0] for c in cur), r))
            cur = []
    return out


def main():
    page = fitz.open(sys.argv[1])[PAGE]
    draws = [g for g in page.get_drawings() if g["rect"].intersects(REGION)]
    frame = next(g for g in draws if g["items"][0][0] == "re" and g.get("color") == (0.0, 0.0, 0.0))
    fr = frame["items"][0][1]
    xt = sorted({round(it[1].x, 2) for it in frame["items"] if it[0] == "l" and abs(it[1].x - it[2].x) < 1e-3
                 and abs(it[1].y - fr.y1) < 0.1})
    yt = sorted({round(it[1].y, 2) for it in frame["items"] if it[0] == "l" and abs(it[1].y - it[2].y) < 1e-3
                 and abs(it[1].x - fr.x0) < 0.1})
    xs = sorted(set([round(fr.x0, 2), round(fr.x1, 2)] + xt))
    ys = sorted(set([round(fr.y0, 2), round(fr.y1, 2)] + yt))
    print(f"# frame {fr}; x ticks {xs}; y ticks {ys}", file=sys.stderr)
    # major ticks: x at 0, 10, 20 mm are the frame edges and the middle tick; y likewise
    x0, x1 = fr.x0, fr.x1
    y_top, y_bot = fr.y0, fr.y1
    xm = min(xs, key=lambda v: abs(v - (x0 + x1) / 2))
    ym = min(ys, key=lambda v: abs(v - (y_top + y_bot) / 2))
    print(f"# middle ticks x {xm} (10 mm), y {ym} (1.6 g/cm3); mid-frame {(x0 + x1) / 2:.2f}, {(y_top + y_bot) / 2:.2f}",
          file=sys.stderr)
    fx = lambda x: (x - x0) / (x1 - x0) * 20.0
    fy = lambda y: 1.9 - (y - y_top) / (y_bot - y_top) * 0.6
    print(f"# calibration check: middle x tick -> {fx(xm):.3f} mm, middle y tick -> {fy(ym):.4f} g/cm3", file=sys.stderr)
    filled, filled_needs_outline, outlines = [], [], []
    for g in draws:
        r = g["rect"]
        if g is frame or r.x1 < LEGEND_X:
            continue
        for kinds, sr in subpaths(g):
            s = shape(kinds)
            if s is None or not (3 < sr.width < 8 and 3 < sr.height < 8):
                continue
            c = ((sr.x0 + sr.x1) / 2, (sr.y0 + sr.y1) / 2)
            fill = g.get("fill")
            if g["type"] in ("f", "fs") and fill == (0.0, 0.0, 0.0):
                filled.append((s, c))
                if g["type"] == "f":
                    filled_needs_outline.append((s, c))
            elif g["type"] == "s" or (g["type"] == "fs" and fill == (1.0, 1.0, 1.0)):
                outlines.append((s, c))
    for s, c in filled_needs_outline:  # remove one outline per fill-only marker
        k = next(i for i, (s2, c2) in enumerate(outlines) if s2 == s and abs(c2[0] - c[0]) < 0.3 and abs(c2[1] - c[1]) < 0.3)
        outlines.pop(k)
    h2 = {"circle": 10, "triangle": 4, "diamond": 0}
    rows = [("exp", h2[s], fx(c[0]), fy(c[1])) for s, c in outlines] + [("sim", h2[s], fx(c[0]), fy(c[1])) for s, c in filled]
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    print("curve,h2_added,distance_from_center,bulk_density")
    for cv, h, x, y in rows:
        print(f"{cv},{h},{x:.2f},{y:.3f}")


if __name__ == "__main__":
    main()
