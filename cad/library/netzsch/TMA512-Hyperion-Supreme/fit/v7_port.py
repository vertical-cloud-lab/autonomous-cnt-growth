"""Left-side port in V7 (S5 13:43.6, https://youtu.be/vyrlophdTXE?t=823; frame not committed): its clamp ring's size.

On NETZSCH's video unit the port is closed by a KF blank flange in a wing-nut clamp ring. The ring's vertical
extent, read with fit/measure.py on three columns (+/- 1 px edges), is converted to mm with V7's fitted camera
(fit_result.json) at the port's position (geom kf_y, kf_z; the ring face about 14 mm outboard of the port's
body). The vertical diameter is not foreshortened by the oblique view. The sd adds 2 % for V7's camera-model
systematic at the port (kf_z's sys_camera is 5.3 mm of 261, fit/sfm_check.py). A KF25 clamp ring is about
55 mm across; a KF40 one is 70 mm or more.

Run:  python fit/v7_port.py      (writes fit/v7_port.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import geom  # noqa: E402
from fit import rodrigues  # noqa: E402

RING_V = {200: (292.5, 417.5), 205: (291.5, 418.5), 210: (291.5, 419.5)}   # column u -> (top, bottom) edge v, px


def main():
    p = geom.P()
    c = json.loads((HERE / "fit_result.json").read_text())["cameras"]["V7"]
    R, C = rodrigues(np.array(c["rvec"])), np.array(c["C_exact"])
    f, cx, cy, k1 = c["f_exact"], c["cx_exact"], c["cy_exact"], c.get("k1_exact", 0.0)

    def proj(X):
        Xc = R @ (np.asarray(X, float) - C)
        x, y = Xc[0] / Xc[2], Xc[1] / Xc[2]
        d = 1 + k1 * (x * x + y * y)
        return np.array([f * x * d + cx, f * y * d + cy])

    xf = -p.W / 2 - 30.0
    px_per_mm = float(np.linalg.norm(proj([xf, p.kf_y, p.kf_z + 25]) - proj([xf, p.kf_y, p.kf_z - 25]))) / 50.0
    ext = [b - a for a, b in RING_V.values()]
    d = float(np.mean(ext)) / px_per_mm
    sd_px = math.sqrt(2) * 1.0 / px_per_mm
    sd = math.hypot(sd_px, 0.02 * d)
    centre_v = float(np.mean([(a + b) / 2 for a, b in RING_V.values()]))
    out = {"source": {"id": "V7", "url": "https://youtu.be/vyrlophdTXE?t=823", "time_s": 823.45},
           "what": "clamp ring around the KF blank on the left-side port",
           "ring_px": RING_V, "px_per_mm_at_port": round(px_per_mm, 3),
           "clamp_ring_d": {"value": round(d, 1), "sd": round(sd, 1), "sd_pixel": round(sd_px, 1)},
           "centre_v_px": round(centre_v, 1), "model_centre_v_px": round(float(proj([xf, p.kf_y, p.kf_z])[1]), 1),
           "reading": "about 55 mm across: a KF25 clamp (a KF40 clamp is 70 mm or more); blanked on the video unit"}
    (HERE / "v7_port.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("px_per_mm_at_port", "clamp_ring_d", "centre_v_px", "model_centre_v_px")}))


if __name__ == "__main__":
    main()
