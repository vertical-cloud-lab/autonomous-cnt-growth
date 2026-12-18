#!/usr/bin/env python3
"""Digitize Figs. 3 and 7 of Zheng, Sano and Uchiyama 2013 (Carbon 57, 267) from the authors' accepted manuscript.

Both figures are raster images (mean CNT diameter against PyC deposition temperature, open circles joined by a
thick line). Fig. 3: 20 ml/min H2 (p. 9 of the manuscript); Fig. 7: no H2 (p. 13).

Method: the image is read from the PDF unchanged. The frame is found as the rows and columns that are more than
half dark; tick marks are the short dark runs just inside the bottom and left frame lines. Axis limits are the
frame edges (Fig. 3: 750-1050 C, 15-45 nm; Fig. 7: 780-960 C, 14-28 nm), and the tick positions are printed as a
check against the labeled values. Circle centers come from a Hough transform over dark pixels for radii 9-13 px
(the Fig. 3 outlines are 1 px with gaps, so a flood fill of the interiors does not work there; for Fig. 7 the
flood-fill centroids are printed as an independent check).
Usage: python digitize_zheng2013.py <path to the manuscript PDF>
"""
import sys

import fitz  # PyMuPDF
import numpy as np
from scipy import ndimage as ndi

FIGS = {  # name: (0-based page, x limits, y limits, x tick values, y tick values, number of points)
    "fig3_h2_20": (8, (750, 1050), (15, 45), range(800, 1050, 50), range(20, 45, 5), 6),
    "fig7_no_h2": (12, (780, 960), (14, 28), range(800, 960, 40), range(16, 28, 2), 6),
}


def load(doc, page):
    xref = doc[page].get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha != 1:
        pix = fitz.Pixmap(fitz.csGRAY, pix)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width).astype(float)


def frame(img):
    dark = img < 128
    h, w = dark.shape
    rows = [i for i in range(h) if dark[i].sum() > 0.5 * w]
    cols = [j for j in range(w) if dark[:, j].sum() > 0.5 * h]
    top = [r for r in rows if r < h / 2]; bot = [r for r in rows if r > h / 2]
    lef = [c for c in cols if c < w / 2]; rig = [c for c in cols if c > w / 2]
    return float(np.mean(lef)), float(np.mean(rig)), float(np.mean(top)), float(np.mean(bot)), max(lef), min(rig), max(top), min(bot)


def ticks(img, inner_left, inner_bottom, x0, x1, y0, y1):
    dark = img < 128
    row = int(inner_bottom) - 4
    xs = [j for j in range(int(x0) + 6, int(x1) - 6) if dark[row, j]]
    col = int(inner_left) + 4
    ys = [i for i in range(int(y0) + 6, int(y1) - 6) if dark[i, col]]
    group = lambda v: [float(np.mean(g)) for g in np.split(np.array(v), np.where(np.diff(v) > 2)[0] + 1)] if v else []
    return group(xs), group(ys)


def hough(img, box, n):
    x0, x1, y0, y1 = box
    edge = img < 200
    edge[: int(y0) + 4] = False; edge[int(y1) - 4:] = False
    edge[:, : int(x0) + 4] = False; edge[:, int(x1) - 4:] = False
    ys, xs = np.nonzero(edge)
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    best = None
    for r in range(9, 14):
        acc = np.zeros(img.shape)
        cx = np.rint(xs[:, None] - r * np.cos(th)[None, :]).astype(int).ravel()
        cy = np.rint(ys[:, None] - r * np.sin(th)[None, :]).astype(int).ravel()
        ok = (cx >= 0) & (cx < img.shape[1]) & (cy >= 0) & (cy < img.shape[0])
        np.add.at(acc, (cy[ok], cx[ok]), 1)
        acc = ndi.gaussian_filter(acc, 1.0) / r
        if best is None or acc.max() > best[1].max():
            best = (r, acc)
    r, acc = best
    peaks = []
    a = acc.copy()
    for _ in range(n):
        i, j = np.unravel_index(np.argmax(a), a.shape)
        w = a[max(i - 2, 0): i + 3, max(j - 2, 0): j + 3]
        yy, xx = np.mgrid[max(i - 2, 0): i + 3, max(j - 2, 0): j + 3]
        peaks.append((float((xx * w).sum() / w.sum()), float((yy * w).sum() / w.sum()), float(a[i, j])))
        a[max(i - 2 * r, 0): i + 2 * r, max(j - 2 * r, 0): j + 2 * r] = 0
    return r, peaks


def main():
    doc = fitz.open(sys.argv[1])
    print("figure,temperature,diameter")
    for name, (page, (xa, xb), (ya, yb), xt, yt, n) in FIGS.items():
        img = load(doc, page)
        x0, x1, y0, y1, il, ir, it, ib = frame(img)
        fx = lambda x: xa + (x - x0) / (x1 - x0) * (xb - xa)
        fy = lambda y: yb - (y - y0) / (y1 - y0) * (yb - ya)
        tx, ty = ticks(img, il, ib, x0, x1, y0, y1)
        print(f"# {name}: frame x {x0:.1f}-{x1:.1f} px, y {y0:.1f}-{y1:.1f} px", file=sys.stderr)
        print(f"#   x ticks -> {[round(fx(v), 1) for v in tx]} (labels {list(xt)})", file=sys.stderr)
        print(f"#   y ticks -> {[round(fy(v), 2) for v in ty]} (labels {list(yt)[::-1]})", file=sys.stderr)
        r, peaks = hough(img, (x0, x1, y0, y1), n)
        print(f"#   Hough radius {r} px; peak scores {[round(p[2], 1) for p in peaks]}", file=sys.stderr)
        lab, m = ndi.label(~(img < 128))
        fills = []
        for k in range(1, m + 1):
            yy, xx = np.nonzero(lab == k)
            if 300 < len(yy) < 600 and x0 < xx.mean() < x1 and y0 < yy.mean() < y1:
                fills.append((float(xx.mean()), float(yy.mean())))
        if fills:
            print(f"#   flood-fill centers -> {sorted((round(fx(a), 1), round(fy(b), 2)) for a, b in fills)}", file=sys.stderr)
        for px, py, _ in sorted(peaks):
            print(f"{name},{fx(px):.1f},{fy(py):.2f}")


if __name__ == "__main__":
    main()
