#!/usr/bin/env python3
"""Vector extraction of scatter/line markers from a PDF figure panel (PyMuPDF).

    python3 -I vector_digitize.py <pdf> <page_index> <x0,y0,x1,y1 panel box in pt> <r,g,b stroke-or-fill color> [--out file.csv]

Finds the panel's axis frame (long black lines), its tick marks (short black lines on the
left and bottom axes) and the numeric tick labels (text spans), fits a linear map
pt -> data on each axis by least squares over the matched ticks, and prints the residual.
Markers of the requested color (stroke or fill, within 0.02 per channel) are reduced to their
bounding-box centers, kept in drawing order (the order the plotting program wrote them),
de-duplicated (fill and stroke of one marker), and written as x,y data with their order index.
Run 10 forest-mechanics helper, 2026-12-11. PDFs stay in /tmp; this file has no data in it.
"""
import argparse, csv, re, sys
import numpy as np
import pymupdf

NUM = re.compile(r"^[-−]?\d+(\.\d+)?$")


def axis_calibration(page, box):
    x0, y0, x1, y1 = box
    hl, vl, ticks_l, ticks_b = [], [], [], []
    for d in page.get_drawings():
        col = d.get("color")
        if not col or max(col) > 0.05:
            continue
        for it in d["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if not (x0 - 2 <= a.x <= x1 + 2 and y0 - 2 <= a.y <= y1 + 2):
                continue
            L = abs(a.x - b.x) + abs(a.y - b.y)
            if L > 60 and abs(a.y - b.y) < 0.01:
                hl.append((min(a.x, b.x), max(a.x, b.x), a.y))
            elif L > 60 and abs(a.x - b.x) < 0.01:
                vl.append((a.x, min(a.y, b.y), max(a.y, b.y)))
            elif 1.5 < L < 4:
                if abs(a.y - b.y) < 0.01:
                    ticks_l.append(((a.x, b.x), a.y))
                elif abs(a.x - b.x) < 0.01:
                    ticks_b.append((a.x, (a.y, b.y)))
    left = min(v[0] for v in vl); bottom = max(h[2] for h in hl)
    right = max(v[0] for v in vl); top = min(h[2] for h in hl)
    ty = sorted({round(t[1], 2) for t in ticks_l if min(abs(e - left) for e in t[0]) < 0.5})
    tx = sorted({round(t[0], 2) for t in ticks_b if min(abs(e - bottom) for e in t[1]) < 0.5})
    labels = []
    for b in page.get_text("dict", clip=pymupdf.Rect(x0 - 20, y0, x1 + 5, y1 + 15))["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip().replace("−", "-")
                if NUM.match(t):
                    bb = s["bbox"]
                    labels.append((float(t), (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2, bb))
    # y labels: right edge left of the axis; x labels: below the bottom axis
    ylab = [(v, cy) for v, cx, cy, bb in labels if bb[2] <= left + 1 and top - 5 <= cy <= bottom + 5]
    xlab = [(v, cx) for v, cx, cy, bb in labels if bb[1] >= bottom - 1 and left - 8 <= cx <= right + 8]
    def match(ticks, labs):
        pairs = []
        for v, c in labs:
            if not ticks:
                break
            t = min(ticks, key=lambda q: abs(q - c))
            if abs(t - c) < 6:
                pairs.append((t, v))
        return pairs
    py, px = match(ty, ylab), match(tx, xlab)
    def fit(pairs):
        if len(pairs) < 2:          # axis without its own labels (e.g. a shared x axis)
            return None, float("nan"), len(pairs)
        p = np.array(pairs)
        A = np.vstack([p[:, 0], np.ones(len(p))]).T
        coef, *_ = np.linalg.lstsq(A, p[:, 1], rcond=None)
        res = p[:, 1] - A @ coef
        return coef, float(np.max(np.abs(res))), len(p)
    cx, rx, nx = fit(px)
    cy, ry, ny = fit(py)
    return dict(frame=(left, top, right, bottom), cx=cx, cy=cy, resx=rx, resy=ry, nx=nx, ny=ny,
                xpairs=px, ypairs=py)


def markers(page, frame, color, tol=0.02, maxsize=7.0, kinds=None):
    left, top, right, bottom = frame
    pts = []
    for d in page.get_drawings():
        for key in ("color", "fill"):
            c = d.get(key)
            if c and len(c) == 3 and all(abs(c[i] - color[i]) <= tol for i in range(3)):
                if kinds and "".join(it[0] for it in d["items"]) != kinds:
                    break
                r = d["rect"]
                if r.width <= maxsize and r.height <= maxsize:
                    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
                    if left - 1 <= cx <= right + 1 and top - 1 <= cy <= bottom + 1:
                        pts.append((d.get("seqno", len(pts)), cx, cy))
                break
    pts.sort()
    out, seen = [], set()
    for s, cx, cy in pts:
        k = (round(cx, 2), round(cy, 2))
        if k in seen:
            continue
        seen.add(k)
        out.append((cx, cy))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("page", type=int); ap.add_argument("box")
    ap.add_argument("color"); ap.add_argument("--out")
    ap.add_argument("--kinds", help="only drawings whose item kinds join to this string, e.g. cccc for circles")
    a = ap.parse_args()
    page = pymupdf.open(a.pdf)[a.page]
    box = [float(v) for v in a.box.split(",")]
    col = [float(v) for v in a.color.split(",")]
    cal = axis_calibration(page, box)
    pts = markers(page, cal["frame"], col, kinds=a.kinds)
    xs = [cal["cx"][0] * x + cal["cx"][1] for x, _ in pts]
    ys = [cal["cy"][0] * y + cal["cy"][1] for _, y in pts]
    print(f"frame {cal['frame']}; x ticks {cal['nx']} (max residual {cal['resx']:.2e}), "
          f"y ticks {cal['ny']} (max residual {cal['resy']:.2e}); markers {len(pts)}", file=sys.stderr)
    print("x pairs", cal["xpairs"], file=sys.stderr); print("y pairs", cal["ypairs"], file=sys.stderr)
    w = csv.writer(open(a.out, "w", newline="") if a.out else sys.stdout)
    w.writerow(["order", "x", "y"])
    for i, (x, y) in enumerate(zip(xs, ys)):
        w.writerow([i, f"{x:.5f}", f"{y:.5f}"])


if __name__ == "__main__":
    main()
