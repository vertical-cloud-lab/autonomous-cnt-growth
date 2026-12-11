"""Measure Ocean Optics' ORP customer drawings (vector SolidWorks PDFs) edge by edge.

Ocean publishes dimensioned drawings of the ORP probe (CD_ORP-XXX) and the ORP-LWD-47 lens barrel
(CD_ORP-LWD-47) on its sampling-accessories resources page. The PDFs are vector exports, so every model
edge is a line whose position can be read to about 0.02 mm once the view's scale is fixed from a
printed dimension. The PDFs are third-party documents and are not committed: this script downloads them
into a scratch folder, checks the sha256 recorded below, and writes the derived numbers to
drawing_measurements.json next to it (our measurements, committed).

    python recon/measure_drawings.py [--pdf-dir /tmp/orp-drawings]

Needs PyMuPDF (pip install pymupdf). Units: mm. View axes are described in drawing_measurements.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import urllib.request
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
DRAWINGS = {
    "CD_ORP-XXX": {"url": "https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-XXX.pdf",
                   "sha256": "ba4c59dd72b099bcc7eba09f3e8be2641fb72e21baf9b92319bf05249d93cd5c"},
    "CD_ORP-LWD-47": {"url": "https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-LWD-47.pdf",
                      "sha256": "4a082d080e6598ac581f38c85cf887516308db3c3f8932b05b69c87259e21a85"},
}


def fetch(name: str, pdf_dir: Path) -> Path:
    pdf_dir.mkdir(parents=True, exist_ok=True)
    f = pdf_dir / f"{name}.pdf"
    if not f.exists():
        req = urllib.request.Request(DRAWINGS[name]["url"], headers={"User-Agent": UA})
        f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    if h != DRAWINGS[name]["sha256"]:
        raise SystemExit(f"{f}: sha256 {h} differs from the recorded {DRAWINGS[name]['sha256']} (drawing revised?)")
    return f


def segments(pdf: Path, group: int, pt_per_mm: float, x0_pt: float, y0_pt: float):
    """Line segments of one drawing group in mm (x right, y up), origin at (x0_pt, y0_pt)."""
    import pymupdf
    page = pymupdf.open(str(pdf))[0]
    d = page.get_drawings()[group]
    out = []
    for it in d["items"]:
        if it[0] == "l":
            a, b = it[1], it[2]
            out.append(((a.x - x0_pt) / pt_per_mm, (y0_pt - a.y) / pt_per_mm,
                        (b.x - x0_pt) / pt_per_mm, (y0_pt - b.y) / pt_per_mm))
    return out


def edges(segs, min_len=0.8):
    """Total length of horizontal and vertical lines at each position, and the long diagonals."""
    H, V, D = defaultdict(float), defaultdict(float), []
    for (a, b, c, d) in segs:
        L = math.hypot(c - a, d - b)
        if L < 1e-6:
            continue
        if abs(d - b) < 1e-3:
            H[round(b, 2)] += L
        elif abs(c - a) < 1e-3:
            V[round(a, 2)] += L
        elif L > 1.0:
            D.append([round(a, 2), round(b, 2), round(c, 2), round(d, 2), round(L, 2)])
    keep = lambda m: {f"{k:.2f}": round(v, 2) for k, v in sorted(m.items()) if v > min_len}
    return {"horizontal_y_to_length": keep(H), "vertical_x_to_length": keep(V), "diagonals": D}


def circle_radii(segs, cx, cy, rmax, step=0.03):
    """Histogram peaks of point distances from (cx, cy): the circles of a turned feature in an end view."""
    import numpy as np
    P = np.array([(s[0], s[1]) for s in segs] + [(s[2], s[3]) for s in segs])
    r = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
    h, e = np.histogram(r[r < rmax], bins=np.arange(0, rmax, step))
    peaks = [i for i in range(1, len(h) - 1) if h[i] >= h[i - 1] and h[i] >= h[i + 1] and h[i] > 30]
    return [round(float(e[i] + step / 2), 2) for i in peaks]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", default="/tmp/orp-drawings")
    args = ap.parse_args()
    pdf_dir = Path(args.pdf_dir)
    xxx, lwd = fetch("CD_ORP-XXX", pdf_dir), fetch("CD_ORP-LWD-47", pdf_dir)

    # CD_ORP-XXX at 1.5:1 (4.25206 pt/mm; checked against 117.331, 66.530, 50.801, 23.238, 14.738).
    S = (727.3 - 228.4) / 117.331
    top = segments(xxx, 2, S, 228.4, 301.2)    # top view: x along the probe from the rear end of the FC threads, y across (+ = straight side)
    side = segments(xxx, 1, S, 228.4, 522.1)   # front view: x as above, y up (+ = top face, the one with the screws)
    end = segments(xxx, 0, S, 116.4, 522.1)    # left (rear) view: x = -Y (chamfered side at +x), y up
    # CD_ORP-LWD-47 at 1:1 (2.83465 pt/mm; checked against 98.370, 6, 25.400, 28.575, 10.168, 11.113).
    S1 = 72 / 25.4
    lwd_side = segments(lwd, 0, S1, 343.5, 383.0)   # x from the barrel's front face toward the probe, y radial
    lwd_end = segments(lwd, 1, S1, 139.3, 383.0)

    out = {
        "source": {k: v for k, v in DRAWINGS.items()},
        "scale_pt_per_mm": {"CD_ORP-XXX": round(S, 5), "CD_ORP-LWD-47": round(S1, 5)},
        "CD_ORP-XXX": {"top_view": edges(top), "front_view": edges(side), "rear_view": edges(end),
                       "fc_receptacle_radii": {"chamfered_side": circle_radii(end, 5.50, 0.74, 4.7),
                                               "straight_side": circle_radii(end, -5.50, 0.74, 4.7)}},
        "CD_ORP-LWD-47": {"side_view": edges(lwd_side), "front_view_radii": circle_radii(lwd_end, 0.0, 0.0, 14.6)},
    }
    dst = HERE / "drawing_measurements.json"
    dst.write_text(json.dumps(out, indent=1))
    print("wrote", dst)


if __name__ == "__main__":
    main()
