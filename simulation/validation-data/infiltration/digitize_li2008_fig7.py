#!/usr/bin/env python3
"""Vector-extract the experimental density profiles of Li et al. 2008 (Compos. Sci. Technol. 68, 1097), Fig. 7.

Fig. 7 (p. 1102), left column: measured bulk density against depth in a carbon-fiber felt (initial fiber
volume fraction 0.071) after 30 h and 90 h of methane CVI, the sample cut into four layers from bottom
(1st) to top (4th). Legend (90 h panel): square = 1st, circle = 2nd, triangle = 3rd, diamond = 4th layer.
The 30 h panel shows only squares, triangles and diamonds. The right column (computed) is not extracted.

Calibration per panel: least-squares lines through the tick marks (x: -20..20 mm; y: 0.75/0.85/0.95 or
1.72/1.76/1.80/1.84 g/cm3); residuals are printed. Marker center = center of the marker's bounding box.
Usage: python digitize_li2008_fig7.py <path to the PDF>
"""
import sys

import fitz  # PyMuPDF

PAGE = 5  # 0-based index of p. 1102
PANELS = {  # name: (y0, y1, x ticks (pdf x, mm), y ticks (pdf y, g/cm3))
    "30h": (85, 173, [(170.99, -20), (201.9, -10), (232.38, 0), (263.27, 10), (293.75, 20)],
            [(171.46, 0.75), (138.05, 0.85), (104.22, 0.95)]),
    "90h": (186, 276, [(171.47, -20), (201.67, -10), (232.36, 0), (262.58, 10), (292.78, 20)],
            [(274.70, 1.72), (245.95, 1.76), (217.18, 1.80), (188.43, 1.84)]),
}
LEGEND = (195, 193, 247, 206)  # x0, y0, x1, y1 of the legend markers in the 90 h panel


def fit(pairs):
    n = len(pairs)
    mx = sum(a for a, _ in pairs) / n
    my = sum(b for _, b in pairs) / n
    s = sum((a - mx) * (b - my) for a, b in pairs) / sum((a - mx) ** 2 for a, _ in pairs)
    c = my - s * mx
    return s, c, max(abs(s * a + c - b) for a, b in pairs)


def classify(g):
    kinds = "".join(i[0] for i in g["items"])
    w, h = g["rect"].width, g["rect"].height
    if g.get("type") == "f":
        return None  # white fills behind open diamonds
    if kinds == "re":
        return "1st"
    if kinds == "qu" and w < 2.6:
        return "1st"  # one square is drawn as a quad
    if kinds == "cccc":
        return "2nd"
    if kinds == "lll":
        return "3rd"
    if kinds == "qu":
        return "4th"
    return None


def main():
    page = fitz.open(sys.argv[1])[PAGE]
    rows = []
    for name, (y0, y1, xt, yt) in PANELS.items():
        sx, cx, rx = fit(xt)
        sy, cy, ry = fit(yt)
        print(f"# {name}: x residual {rx / abs(sx) if sx else 0:.3f} pt ({rx:.3f} mm); y residual {ry:.4f} g/cm3", file=sys.stderr)
        for g in page.get_drawings():
            r = g["rect"]
            if not (160 <= r.x0 and r.x1 <= 305 and y0 <= r.y0 and r.y1 <= y1):
                continue
            if not (1.5 < r.width < 3.5 and 1.5 < r.height < 3.5):
                continue
            xc, yc = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            if LEGEND[0] <= xc <= LEGEND[2] and LEGEND[1] <= yc <= LEGEND[3]:
                continue
            layer = classify(g)
            if layer:
                rows.append((name, layer, sx * xc + cx, sy * yc + cy))
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    print("time_h,layer,depth,bulk_density")
    for name, layer, x, y in rows:
        print(f"{name[:-1]},{layer},{x:.1f},{y:.3f}")


if __name__ == "__main__":
    main()
