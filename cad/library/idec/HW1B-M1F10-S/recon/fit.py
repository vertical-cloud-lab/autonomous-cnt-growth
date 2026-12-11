"""Check the HW1B-M1F10-S reconstruction against IDEC's drawing views; writes recon/fit.json.

    python recon/fit.py --pdf /tmp/hw-catalog.pdf [--out recon/fit.json] [--overlays /tmp/hw-overlays]

The PDF is IDEC's HW series catalog (2019), hosted by DigiKey:
https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7980/twda1fbcat.pdf (pages 685 and 686 of the catalog are
PDF pages 52 and 53). It is third-party material: read it from /tmp, never commit it or the overlays.
Each drawing view is scaled by its own arrow tips (see SCALES); the silhouette of the drawing inside the part's
envelope is compared with the CAD's orthographic silhouette after registering the view by a small shift.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))      # cad/library
sys.path.insert(0, str(PART.parent))          # cad/library/idec (recon_tools copy)
import cadquery as cq  # noqa: E402
import numpy as np  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402
import measure as M  # noqa: E402

# view: (pdf page, x0 pt, y0 pt, pt per mm) read from the drawing's arrow tips; x0, y0 = model origin in the view
SCALES = {
    "side": (52, 113.52, 501.22, 0.8891),     # panel front face, button axis; 13 / 49.4 / 69.4 / 41.4 / ø29 arrows
    "front": (52, 185.78, 501.22, 0.8973),    # 29.4 / □29.6 / 25 / 26.5 arrows
    "rear_1block": (53, 284.17, 97.70, 1.265),  # 1 contact block bottom view; scale from the 2-block view's 29.4 width
}


def two_block(m):
    """The drawing's front view shows two blocks; mirror the block for that view only."""
    wp, _ = m.build("drawing")
    blk = m._contact_block().mirror("YZ")
    return wp.union(blk)


def published(one, two) -> list[dict]:
    """Every dimension printed on IDEC's drawing, measured on the built solid (one block; two blocks where the
    drawing dimensions the two-block stack)."""
    rows = []
    x0, x1 = M.extent(one, 2.0, 4.0, "z", "x")
    rows.append(M.row("bezel diameter (side view)", 29.0, x1 - x0, 0.05))
    d = M.first_change(one, (10.6, 0.0, 12.0), (1.0, 0.0, 0.0), 3.0)   # outside the face's ring groove
    rows.append(M.row("button diameter (front view)", 23.6, None if d is None else 2 * (10.6 + d), 0.05))
    bb = M.bbox(one)
    rows.append(M.row("panel front face to bezel front (side view)", 13.0, bb.zmax, 0.05))
    rows.append(M.row("panel front face to the rear of one tier of contact blocks (side view)", 49.4, -bb.zmin, 0.05))
    y0, y1 = M.extent(one, -45.0, -22.0, "z", "y")
    rows.append(M.row("contact block height (side and front views)", 41.4, y1 - y0, 0.05))
    x0, x1 = M.extent(two, -45.0, -22.0, "z", "x")
    rows.append(M.row("width of two contact blocks side by side (front view)", 29.4, x1 - x0, 0.05))
    x0, x1 = M.extent(two, -16.9, -12.9, "z", "x")
    rows.append(M.row("square 29.6 (front view; the blocks' mounting frame, two blocks)", 29.6, x1 - x0, 0.05))
    rows.append(M.row("button axis to the top of the safety lever lock (front view)", 25.0, bb.ymax, 0.05))
    x0, x1 = M.extent(one, -2.9, -0.1, "z", "x")
    rows.append(M.row("panel cutout (IDEC) and the barrel that passes through it", "cutout ø22.3",
                      f"barrel ø{x1 - x0:.2f}", 0.05, f"clearance {(22.3 - (x1 - x0)) / 2:.2f} mm a side; not a matched pair"))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", default=str(HERE / "fit.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART), help="part folder to check (default: this one)")
    a = ap.parse_args()
    this = Path(a.model_dir).resolve() == PART
    m = L.load_module(str(Path(a.model_dir).resolve()))
    one, _ = m.build("drawing")
    two = two_block(m) if this else one     # an older model without _contact_block() is compared as it is
    res = {"part": "idec/HW1B-M1F10-S", "model_dir": Path(a.model_dir).name,
           "source_pdf": "IDEC HW series catalog 2019 (DigiKey copy), PDF pages 52-53", "views": {}}
    res["published"] = published(one, two)
    ov = Path(a.overlays) if a.overlays else None
    if ov:
        ov.mkdir(parents=True, exist_ok=True)
    # side view: u = Z, v = Y; the drawing shows a two-tier (69.4) stack, compare from -49.4 forward
    V, T = R.tess(one, 0.03)
    pg, x0, y0, s = SCALES["side"]
    c = R.Canvas(-51, 15, -23, 28, ppm=20)
    res["views"]["side"] = R.drawing_check(V, T, lambda P: P[:, [2, 1]], a.pdf, pg, x0, y0, s, c, (-49.6, 13.2, -20.95, 25.15),
                                           erase_mm=[(-49.6, -48.7, 12.9, 25.2), (-49.6, -48.7, -25.2, -12.9)],
                                           search=0.3, step=0.1, overlay_path=ov / f"hw_side{'' if this else '_before'}.png" if ov else None)
    res["views"]["side"]["model"] = "as built (one block; the side view is the same for one or two)" if this else "the earlier model, as it was"
    # front view: u = X, v = Y, two-block model; the rotated (LOCK position) lever is erased from the drawing
    V2, T2 = R.tess(two, 0.03)
    pg, x0, y0, s = SCALES["front"]
    c = R.Canvas(-17, 17, -23, 28, ppm=20)
    cadproj = lambda P: P[:, [0, 1]]  # noqa: E731
    res["views"]["front"] = R.drawing_check(V2, T2, cadproj, a.pdf, pg, x0, y0, s, c, (-14.95, 14.95, -20.95, 25.15),
                                            erase_mm=[(2.3, 12.5, 20.95, 27.0), (-6.0, -4.8, 20.95, 27.0), (0.0, 0.4, 20.95, 27.0)],
                                            search=0.3, step=0.1, overlay_path=ov / f"hw_front{'' if this else '_before'}.png" if ov else None)
    res["views"]["front"]["model"] = "two-block variant (the drawing's front view); the part itself has one block on -X" if this else "the earlier model, as it was"
    # rear view of one block (page 53): looking from the rear, u = -X, v = Y
    pg, x0, y0, s = SCALES["rear_1block"]
    c = R.Canvas(-17, 17, -23, 23, ppm=20)
    res["views"]["rear_1block"] = R.drawing_check(V, T, lambda P: np.stack([-P[:, 0], P[:, 1]], 1), a.pdf, pg, x0, y0, s, c,
                                                  (-15.0, 15.0, -21.0, 21.0), search=1.0, step=0.2,
                                                  overlay_path=ov / f"hw_rear{'' if this else '_before'}.png" if ov else None)
    res["views"]["rear_1block"]["model"] = "as built (one 1NO block)" if this else "the earlier model, as it was"
    bb = cq.Compound.makeCompound([v for v in one.vals()]).BoundingBox()
    res["envelope_mm"] = {"x": [round(bb.xmin, 2), round(bb.xmax, 2)], "y": [round(bb.ymin, 2), round(bb.ymax, 2)],
                          "z": [round(bb.zmin, 2), round(bb.zmax, 2)]}
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
