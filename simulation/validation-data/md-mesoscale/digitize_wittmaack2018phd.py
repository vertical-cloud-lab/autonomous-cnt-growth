#!/usr/bin/env python3
"""Digitize the simulated stress-strain curves of Figs. 4.2a,b and 5.9 in Wittmaack's 2018 PhD dissertation.

    python3 -I digitize_wittmaack2018phd.py /path/to/Wittmaack_Bernard_2018_PHD.pdf > rows.csv

Source: B. K. Wittmaack, "Computer Modeling of the Mesoscale Structure and Mechanical Behavior of
Carbon Nanotube Materials", PhD dissertation, University of Virginia (2018), CC BY 4.0,
https://libraetd.lib.virginia.edu/public_view/qv33rx066 (doi:10.18130/V30G3H05M not used; Libra id).
Fig. 4.2 (PDF page 83, printed page 62): uniaxial compression of 200-nm-tall (10,10) SWCNT forests
FA (a) and FB (b), 0.02 g/cm3, indenter 10 m/s, 300 K. Panel (c) is an experimental curve adapted
from another paper and is not digitized. Fig. 5.9 (PDF page 131, printed page 110): the 2-um-tall forest
FA of Chapter 5 (2,498 CNTs, 0.02 g/cm3) compressed at 50 m/s (1200 x 1200 px image).

Method (raster): the embedded 1940 x 637 px image is read at native resolution. Axes are calibrated on
the tick marks found in the image (x: 0.0-0.8 every 0.2; y: 0-4 MPa every 1), each with a
least-squares line through five ticks; the residual is printed to stderr. The simulated curve is a
dense, noisy black trace, so for each strain bin of width 0.01 the script takes all dark pixels
(gray level < 110, not blue or red annotation) inside the frame and reports the median, 10th and
90th percentile stress. Pixels inside the annotation text boxes are masked.
"""
from __future__ import annotations

import sys

import numpy as np
import pymupdf

# figure: (1-based PDF page, expected image size, panels); panel: frame (x0, x1, y0, y1) in px,
# x ticks px -> values, y ticks px -> values, masks (x0, x1, y0, y1)
FIGURES = {
    "Fig. 4.2": (83, (1940, 637), {
        "FA 200 nm 10 m/s (Fig. 4.2a)": ((103, 532, 103, 532), [117.5, 201.5, 286.5, 370.5, 454.5],
                                         [0.0, 0.2, 0.4, 0.6, 0.8], [117.0, 217.5, 317.5, 417.5, 517.5],
                                         [4, 3, 2, 1, 0], [(104, 500, 103, 186)]),
        "FB 200 nm 10 m/s (Fig. 4.2b)": ((738, 1167, 103, 532), [753.0, 836.5, 921.0, 1005.5, 1089.5],
                                         [0.0, 0.2, 0.4, 0.6, 0.8], [117.5, 217.5, 317.5, 417.5, 517.5],
                                         [4, 3, 2, 1, 0], []),
    }),
    "Fig. 5.9": (131, (1200, 1200), {
        "FA 2 um 50 m/s (Fig. 5.9)": ((122, 1136, 123, 1046), [160.0, 369.0, 577.0, 786.0, 995.0],
                                      [0.0, 0.2, 0.4, 0.6, 0.8], [157.0, 371.0, 584.0, 798.0, 1012.0],
                                      [0.8, 0.6, 0.4, 0.2, 0.0], []),
    }),
}


def calib(px, val):
    a, b = np.polyfit(np.asarray(px, float), np.asarray(val, float), 1)
    return a, b, float(np.max(np.abs(np.asarray(val) - (a * np.asarray(px) + b))))


def main(pdf: str) -> None:
    doc = pymupdf.open(pdf)
    print("panel,strain,stress_median,stress_p10,stress_p90,n_pixels")
    for fig, (page_no, size, panels) in FIGURES.items():
        page = doc[page_no - 1]
        xref = page.get_images(full=True)[0][0]
        pix = pymupdf.Pixmap(doc, xref)
        if pix.n - pix.alpha >= 4:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        if (pix.width, pix.height) != size:
            raise SystemExit(f"{fig}: unexpected image size {pix.width}x{pix.height}")
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        img = img[:, :, :3].astype(int) if pix.n >= 3 else np.repeat(img[:, :, :1], 3, axis=2).astype(int)
        r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
        gray = img.mean(axis=2)
        dark = (gray < 110) & ~((b - r) > 60) & ~((r - g) > 90)  # curve pixels, not blue/red arrows
        for name, (fr, xpx, xval, ypx, yval, masks) in panels.items():
            ax, bx, rx = calib(xpx, xval)
            ay, by, ry = calib(ypx, yval)
            print(f"{name}: x residual {rx:.4f} strain, y residual {ry:.4f} MPa, "
                  f"{1/ax:.2f} px per unit strain, {-1/ay:.2f} px per MPa", file=sys.stderr)
            m = np.zeros_like(dark)
            x0, x1, y0, y1 = fr
            m[y0 + 2:y1 - 1, x0 + 2:x1 - 1] = True
            for (mx0, mx1, my0, my1) in masks:
                m[my0:my1, mx0:mx1] = False
            ys, xs = np.nonzero(dark & m)
            strain = ax * xs + bx
            stress = ay * ys + by
            edges = np.arange(0.0, 1.0001, 0.01)
            for lo, hi in zip(edges[:-1], edges[1:]):
                k = (strain >= lo) & (strain < hi)
                if k.sum() < 3:
                    continue
                s_ = stress[k]
                print(f"{name},{(lo + hi) / 2:.3f},{np.median(s_):.3f},{np.percentile(s_, 10):.3f},"
                      f"{np.percentile(s_, 90):.3f},{int(k.sum())}")
            k = strain < 0.05
            if k.any():
                print(f"{name}: max stress at strain < 0.05 = {stress[k].max():.3f} MPa "
                      f"at strain {strain[k][np.argmax(stress[k])]:.4f}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
