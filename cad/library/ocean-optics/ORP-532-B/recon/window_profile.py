"""The shaft window's diameter (shaft_window_d), from a radial intensity profile on the tip plane in P1.
    python recon/window_profile.py          # writes recon/window_profile.json
The tip face (z = Z_SHAFT_TIP) is sampled on a polar grid (r 0.2 to 5.2 mm, 0.05 mm steps, 720 angles),
each point projected through P1's stored camera and read bilinearly; the mean over angle gives I(r). From
the center out: the dark window, a brighter annulus, a dark ring, then the steep rise to the bright tip
face and its chamfer. The dark ring is the bore's edge: its minimum, refined by a parabola through the
three lowest samples, gives the window's radius (the model's shaft_window_d / 2). The outer rise, taken
at its steepest point, is checked against the drawn chamfer (shaft_d / 2 - shaft_chamfer to shaft_d / 2).
"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C  # noqa: E402
from mesh import load_build  # noqa: E402

RING_SEARCH = (2.5, 3.6)      # mm: where the dark ring is looked for


def main():
    b = load_build()
    r = json.load(open(HERE / "fit_report.json"))["P1"]
    img_path = yaml.safe_load(open(HERE / "views.yaml"))["views"]["P1"]["image"]
    p = np.r_[r["rvec"], r["t"], r["f"]]; cx, cy = r["pp"]
    img = np.array(Image.open(img_path).convert("L")).astype(float)
    rs = np.arange(0.2, 5.2, 0.05); th = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    R, T = np.meshgrid(rs, th)
    P = np.stack([R.ravel() * np.cos(T.ravel()), R.ravel() * np.sin(T.ravel()), np.full(R.size, b.Z_SHAFT_TIP)], 1)
    u, _ = C.project(P, p[:3], p[3:6], p[6], cx, cy)
    prof = map_coordinates(img, [u[:, 1], u[:, 0]], order=1).reshape(R.shape).mean(0)
    sel = np.where((rs >= RING_SEARCH[0]) & (rs <= RING_SEARCH[1]))[0]
    i = int(sel[np.argmin(prof[sel])])
    y0, y1, y2 = prof[i - 1], prof[i], prof[i + 1]
    r_ring = float(rs[i] + 0.05 * 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2))
    g = np.gradient(prof, rs); j = int(np.argmax(np.where(rs > RING_SEARCH[1], g, -np.inf)))
    rc0, rc1 = b.v("shaft_d") / 2 - b.v("shaft_chamfer"), b.v("shaft_d") / 2
    out = {"view": "P1", "plane_z": round(float(b.Z_SHAFT_TIP), 3),
           "profile_every_0p2mm": [[round(float(a), 2), round(float(v), 1)] for a, v in zip(rs[::4], prof[::4])],
           "dark_ring_r_mm": round(r_ring, 3), "window_d_from_ring_mm": round(2 * r_ring, 2),
           "model_shaft_window_d": b.v("shaft_window_d"),
           "outer_rise_steepest_r_mm": round(float(rs[j]), 2), "drawn_chamfer_r_mm": [round(rc0, 3), round(rc1, 3)]}
    json.dump(out, open(HERE / "window_profile.json", "w"), indent=1)
    print({k: v for k, v in out.items() if k != "profile_every_0p2mm"})


if __name__ == "__main__":
    main()
