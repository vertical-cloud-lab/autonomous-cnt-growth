"""Silhouette IoU of the E5CC reconstruction against Omron's three drawing views (E5CC-800 datasheet, p. 14).

The datasheet is fetched to /tmp (never committed); each view's scale is the one its own dimension arrows give
(front 48 -> 0.99396 pt/mm, side 44.8/48.8/58/60 -> 0.9965, rear 44.8 -> 0.97589), and the view is registered
by a shift of at most 1 mm. Writes recon/fit_drawing.json. Overlays (which contain Omron's drawing) go to /tmp.

    /tmp/cadvenv/bin/python cad/library/omron/E5CC-QX2ASM-800/recon/check_drawing.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import libcad  # noqa: E402
import recon_tools as R  # noqa: E402  (cad/library/omron/recon_tools.py; same file in tdk-lambda/ and idec/)

URL = "https://baa.vn/document/e5cc-800-series-omron-bo-dieu-khien-nhiet-do-267-datasheet.pdf"
SHA = "64e0dfb17ccd167f10ff1122aa3cdff1268f7eb302b9c7c1f6e711b6358b1114"
PDF = Path("/tmp/r15/src/e5_baa/e5.pdf")


def main():
    if not PDF.exists():
        PDF.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sL", "-o", str(PDF), URL], check=True)
    assert libcad.sha256(PDF) == SHA, "datasheet copy changed; re-read the views"
    m = libcad.load_module("omron/E5CC-QX2ASM-800")
    out = {}
    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    # side view: the drawing shows the E53-COV17 cover and a panel drawn 2.4 thick behind an exaggerated packing,
    # so check the cover variant with the adapter where the drawing puts it (panel_t 2.9) and erase the panel.
    # Erase only the panel's hatching (u 1.85 to 3.45) and its front line beyond the packing (|v| > 23.5): the
    # panel's front line closes the packing's outline and its back line is the adapter arms' front face, so
    # erasing them (the earlier box, u 1.1 to 3.85, kept below for comparison) left both regions unfilled.
    V, T = R.tess(m.drawing(panel_t=2.9, cover=True))
    cv_ = R.Canvas(-7, 76, -31, 31, ppm=12)
    side = lambda P: np.c_[m.PACKING_T - P[:, 2], P[:, 1]]
    out["side (cover on)"] = R.drawing_check(V, T, side, str(PDF), 14, 201.64, 161.5, 0.9965, cv_,
                                            (-4.6, 73.6, -29.4, 29.4),
                                            erase_mm=[(1.85, 3.45, 22.3, 31), (1.85, 3.45, -31, -22.3),
                                                      (1.55, 1.85, 23.5, 31), (1.55, 1.85, -31, -23.5)],
                                            overlay_path=ov / "e5_side.png")
    out["side (cover on), earlier panel erase u 1.1 to 3.85"] = R.drawing_check(
        V, T, side, str(PDF), 14, 201.64, 161.5, 0.9965, cv_, (-4.6, 73.6, -29.4, 29.4),
        erase_mm=[(1.1, 3.85, 22.3, 31), (1.1, 3.85, -31, -22.3)])
    V, T = R.tess(m.drawing(panel_t=2.9))
    cv_ = R.Canvas(-28, 28, -31, 31, ppm=12)
    out["front"] = R.drawing_check(V, T, lambda P: P[:, [0, 1]], str(PDF), 14, 153.695, 161.5, 0.99396, cv_,
                                   (-24.6, 24.6, -29.6, 29.6), overlay_path=ov / "e5_front.png")
    out["rear"] = R.drawing_check(V, T, lambda P: np.c_[-P[:, 0], P[:, 1]], str(PDF), 14, 358.30, 161.5, 0.97589, cv_,
                                  (-24.6, 24.6, -29.6, 29.6), overlay_path=ov / "e5_rear.png")
    (HERE / "fit_drawing.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


import numpy as np  # noqa: E402

if __name__ == "__main__":
    main()
