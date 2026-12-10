"""Method check: the shaft's (or the LWD-47 barrel's) diameter read limb to limb in the calibrated views.
    python recon/shaft_check.py [P1 P2 P3 V2_6.5 V2_6.5_vggt_f]      # the default set; writes recon/shaft_check.json
The shaft (Ø9.525, 3/8 in.) and the barrel (Ø25.400) are printed on Ocean's drawings and were not fitted,
so reading them back from the photographs tests the whole chain (mask, camera, projection). For each z
along the axis (shaft z 8 to 45, barrel z 36 to 59, 1 mm apart) in each view's stored camera
(recon/fit_report.json):
  1. project the axis point and the unit image normal to the projected axis, on both sides;
  2. walk outward along each normal to the mask's 50 % crossing (bilinear, sub-pixel);
  3. convert that distance to a radius by interpolating the model's projected outer offset at 0.5 R, R
     and 1.5 R (recon/plug_profile.py's outer_offset, so perspective is handled exactly);
  4. D = r+ + r-.
Reported per view: the mean and standard deviation of D over z, each side's mean radius and the scale.
The masks live in /tmp (recon/views.yaml); this script only reads them.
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
from plug_profile import outer_offset  # noqa: E402

VIEWS = ["P1", "P2", "P3", "V2_6.5", "V2_6.5_vggt_f"]


def read_view(b, r, cfg):
    p = np.r_[r["rvec"], r["t"], r["f"]]; cx, cy = r["pp"]
    m = np.array(Image.open(cfg["mask"]).convert("L")).astype(np.float32) / 255
    barrel = cfg.get("barrel", "standard")
    zs = np.arange(8, 46, 1.0) if barrel == "standard" else np.arange(36, 60, 1.0)
    R0 = b.v("shaft_d") / 2 if barrel == "standard" else b.v("lwd_d") / 2
    out = []
    for z in zs:
        A = np.array([[0, 0, z], [0, 0, z - 1.0]])
        u, _ = C.project(A, p[:3], p[3:6], p[6], cx, cy)
        ua, ax = u[0], (u[1] - u[0]) / np.linalg.norm(u[1] - u[0])
        rs = []
        for sgn in (1, -1):
            nrm = sgn * np.array([-ax[1], ax[0]])
            s = np.arange(0, 200, 0.25)
            pts = ua + s[:, None] * nrm
            val = map_coordinates(m, [pts[:, 1], pts[:, 0]], order=1, mode="constant")
            k = np.argmax(val < 0.5)
            se = s[k - 1] + (val[k - 1] - 0.5) / max(val[k - 1] - val[k], 1e-6) * 0.25
            rr = np.array([0.5 * R0, R0, 1.5 * R0])
            oo = np.array([outer_offset(p, cx, cy, 0.0, z, q, nrm, ua) for q in rr])
            rs.append(np.interp(se, oo, rr)); scale = (oo[2] - oo[0]) / R0
        out.append((z, rs[0], rs[1], rs[0] + rs[1], scale))
    a = np.array(out)
    return {"part": "shaft" if barrel == "standard" else "LWD-47 barrel", "drawn_d": round(2 * R0, 3),
            "z_range": [float(zs[0]), float(zs[-1])], "n": int(len(a)),
            "d_mean": round(float(a[:, 3].mean()), 3), "d_sd": round(float(a[:, 3].std()), 3),
            "r_plus_mean": round(float(a[:, 1].mean()), 3), "r_minus_mean": round(float(a[:, 2].mean()), 3),
            "px_per_mm": round(float(a[:, 4].mean()), 2),
            "error_pct": round(float(100 * (a[:, 3].mean() / (2 * R0) - 1)), 2)}


def main(views):
    b = load_build()
    rep = json.load(open(HERE / "fit_report.json"))
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    res = {}
    for v in views:
        res[v] = read_view(b, rep[v], cfgs[v])
        print(v, json.dumps(res[v]), flush=True)
    json.dump(res, open(HERE / "shaft_check.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] or VIEWS)
