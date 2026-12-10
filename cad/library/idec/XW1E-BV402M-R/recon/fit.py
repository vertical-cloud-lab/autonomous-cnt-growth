"""Check the XW1E-BV402M-R reconstruction against IDEC's drawing views; writes recon/fit.json.

    python recon/fit.py --pdf /tmp/xw.pdf [--out recon/fit.json] [--overlays /tmp/xw-overlays] [--model-dir DIR]

The PDF is IDEC's "22mm XW E-Stops" datasheet (distributor copy):
https://cdn.shopify.com/s/files/1/1381/0993/files/IDC-XW1E-BV402M-R.pdf, page 4 (Dimensions (mm), XW Non-Illuminated
(with terminal cover)). Third-party material: read it from /tmp, never commit it or the overlays.
Scale 1.1827 pt/mm from the extension lines of 48.7, 47.2, 32 (side) and 18.5 + 20.1 (rear); origin: the panel front
face (193.725 pt, shared by the side and top views) and the head's center line.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import numpy as np  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402
import measure as M  # noqa: E402

S = 1.1827
VIEWS = {   # name: (page, x0, y0, projection (u, v) from model XYZ, canvas (umin, umax, vmin, vmax), box, erase)
    "side": (4, 193.725, 181.45, lambda P: P[:, [2, 1]], (-51, 34, -22, 22), (-48.95, 32.2, -20.2, 20.2),
             [(-1.6, -0.15, 11.4, 21.0)]),          # leader lines of "Gasket" and "Locking Ring"
    "rear": (4, 65.555, 181.45, lambda P: np.stack([-P[:, 0], P[:, 1]], 1), (-22, 22, -22, 22), (-20.4, 20.4, -20.2, 20.2), []),
    "top": (4, 193.725, 110.675, lambda P: P[:, [2, 0]], (-51, 34, -22, 22), (-48.95, 32.2, -20.2, 20.2),
            [(-1.6, 0.0, 11.5, 22.0)]),
}


def published(wp) -> list[dict]:
    """Every dimension printed on IDEC's drawing, measured on the built solid."""
    rows = []
    y0, y1 = M.extent(wp, 22.0, 28.0, "z", "y")
    rows.append(M.row("button (head) diameter", 40.0, y1 - y0, 0.05))
    bb = M.bbox(wp)
    rows.append(M.row("panel front face to the button front (side view)", 32.0, bb.zmax, 0.05))
    rows.append(M.row("panel front face to the rear of the terminal cover (side view)", 48.7, -bb.zmin, 0.05))
    d = M.first_change(wp, (13.2, 5.2, -49.0), (0.0, 0.0, 1.0), 4.0)    # off the cross recess
    rows.append(M.row("panel front face to the rear of the contact block (terminal screw heads, side view)", 47.2,
                      None if d is None else 49.0 - d, 0.05))
    y0, y1 = M.extent(wp, -48.0, -22.0, "z", "y")
    rows.append(M.row("contact block height (side view)", 37.0, y1 - y0, 0.05))
    x0, x1 = M.extent(wp, -48.0, -11.5, "z", "x")
    rows.append(M.row("rear view, axis to the -X side (the release latch of the operator base)", 20.1, -x0, 0.05))
    rows.append(M.row("rear view, axis to the +X side (the cover tab)", 18.5, x1, 0.05))
    d = M.first_change(wp, (0.0, 14.7, -0.5), (0.0, 0.0, 1.0), 3.0)  # just outside the gasket, inside the bezel
    rows.append(M.row("gasket thickness (side view)", 0.5, None if d is None else d - 0.5, 0.05,
                      "measured as the bezel's rear face, z = 0.5"))
    x0, x1 = M.extent(wp, -1.3, -0.3, "z", "x")                       # between the ring (drawn at 1.4) and the gasket
    rows.append(M.row("panel cutout (ø22.3 +0.4/0) and the barrel that passes through it", "cutout ø22.3",
                      f"barrel ø{x1 - x0:.2f}", 0.05, f"clearance {(22.3 - (x1 - x0)) / 2:.2f} mm a side; not a matched pair"))
    return rows


RING_PANEL_T = 1.4   # the side and top views draw the locking ring from 1.4 to 6.77 mm behind the panel-face line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", default=str(HERE / "fit.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART), help="part folder to check (default: this one)")
    a = ap.parse_args()
    m = L.load_module(a.model_dir)
    if Path(a.model_dir).resolve() == PART and hasattr(m, "PANEL_T"):
        m.PANEL_T = RING_PANEL_T          # place the locking ring where the drawing shows it
    wp, _ = m.build("drawing")
    V, T = R.tess(wp, 0.03)
    ov = Path(a.overlays) if a.overlays else None
    if ov:
        ov.mkdir(parents=True, exist_ok=True)
    res = {"part": "idec/XW1E-BV402M-R", "model_dir": Path(a.model_dir).name,
           "source_pdf": "IDEC 22mm XW E-Stops datasheet (distributor copy), page 4", "scale_pt_per_mm": S, "views": {}}
    res["published"] = published(wp)
    for name, (pg, x0, y0, proj, cvb, box, erase) in VIEWS.items():
        c = R.Canvas(*cvb, ppm=20)
        res["views"][name] = R.drawing_check(V, T, proj, a.pdf, pg, x0, y0, S, c, box, erase_mm=erase, search=0.4, step=0.1,
                                             overlay_path=ov / f"xw_{name}{'' if Path(a.model_dir).resolve() == PART else '_before'}.png" if ov else None)
    # third-angle projection puts +X up in the top view (the release latch is on -X in both rear and top views);
    # the other sign is checked too
    pg, x0, y0, _, cvb, box, erase = VIEWS["top"]
    alt = R.drawing_check(V, T, lambda P: np.stack([P[:, 2], -P[:, 0]], 1), a.pdf, pg, x0, y0, S, R.Canvas(*cvb, ppm=20),
                          box, erase_mm=erase, search=0.4, step=0.1)
    res["views"]["top"]["iou_with_-X_up"] = alt["iou"]
    res["ring_panel_t_mm"] = RING_PANEL_T if Path(a.model_dir).resolve() == PART else None
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (v["iou"], v["boundary_mean_mm"], v["boundary_p95_mm"], v["shift_mm"]) for k, v in res["views"].items()}))
    print("top -X up:", alt["iou"])


if __name__ == "__main__":
    main()
