"""Silhouette IoU of the Z20-10-U reconstruction against TDK-Lambda's Z+ outline drawing (user manual IA710-04-01F,
section 2.6, page 35: the 200 W to 800 W, 70 mm body).

The manual is fetched to /tmp (never committed). The drawing lies on the page turned 90 degrees; its scale,
0.7206 pt/mm, comes from its own toleranced dimensions (70.0, 83.0, 89.5, 350.0), and each view is registered by
a shift of at most 1 mm. Writes recon/fit_drawing.json. Overlays (which contain TDK-Lambda's drawing) go to /tmp.

    /tmp/cadvenv/bin/python cad/library/tdk-lambda/Z20-10-U/recon/check_drawing.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import libcad  # noqa: E402
import recon_tools as R  # noqa: E402  (cad/library/tdk-lambda/recon_tools.py; same file in omron/ and idec/)

URL = "https://static.rapidonline.com/pdf/515763_an_ml_01.pdf"
SHA = "e3b9b30f860f7ee2c5f3414881b65e29b0864f45885859d08e89fe82c30dc6f2"
PDF = Path("/tmp/r15/src/zp_rapid2/z.pdf")
PAGE, S = 35, 0.7206
Y0 = 236.33                                   # body bottom (case underside), page x
VIEWS = {   # name: (page X of the view's u = 0 line, projection of model points, canvas, box, erase boxes)
    "front": (-607.47, lambda m: (lambda P: np.c_[P[:, 0] + m.W / 2, P[:, 2] - m.Z0]),
              (-5, 75, -9, 87, 12), (-1.2, 71.2, -7.0, 84.0), []),
    "side": (-508.95, lambda m: (lambda P: np.c_[P[:, 1], P[:, 2] - m.Z0]),
             (-16, 380, -9, 87, 8), (-13.5, 377.5, -7.0, 84.0), []),
    "rear": (-151.31, lambda m: (lambda P: np.c_[m.W / 2 - P[:, 0], P[:, 2] - m.Z0]),
             (-5, 75, -9, 87, 12), (-1.2, 71.2, -7.0, 84.0), []),
}


def main(only=None):
    if not PDF.exists():
        PDF.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sL", "-o", str(PDF), URL], check=True)
    assert libcad.sha256(PDF) == SHA, "manual copy changed; re-read the views"
    m = libcad.load_module("tdk-lambda/Z20-10-U")
    V, T = R.tess(m.drawing(), tol=0.1, ang=0.3)
    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, (X0, proj, c, box, erase) in VIEWS.items():
        if only and name not in only:
            continue
        cv_ = R.Canvas(*c[:4], ppm=c[4])
        img = R.drawing_raster_rot90(str(PDF), PAGE, X0, Y0, S, cv_)
        out[name] = R.drawing_check_img(V, T, proj(m), img, cv_, box, erase_mm=erase, overlay_path=ov / f"z_{name}.png")
        print(name, out[name], flush=True)
    if not only:
        (HERE / "fit_drawing.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
