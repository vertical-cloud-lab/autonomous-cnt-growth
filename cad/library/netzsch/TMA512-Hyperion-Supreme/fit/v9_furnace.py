"""Size of the furnace raised over the sample in V9 (the real unit's second furnace: black hose, finned cap).

V9 is S5 = https://youtu.be/vyrlophdTXE at 0:09 (not committed; cite by URL and time). The camera pose is
fit/v9_hoist.py's (body landmarks, cv2.solvePnP, f = 1500..3000 px). Edges are fit/measure.py scanlines,
+/- 1 px. Diameters: a circle at the edge row's height, axis on y = ys, whose projected outline matches the
two limbs. Heights: the front generator (y = ys - r) at the profile column's edges.

The S1 render's second furnace is a shorter steel furnace (rings 61/65 mm, band 106 mm, see geom.f2_*). The
furnace in V9 matches the SiC housing's heights and, within the pose spread, its diameters, so the real
unit's second furnace is a housing of the SiC type. build.py models that unit as config 'video' (a second
SiC-type housing mounted like the first; fit/v9_silhouette.py compares both layouts); the default 'supreme'
keeps the render's steel furnace (BOM M92 asks for the SiC furnace; the second furnace is NETZSCH's option).

Run:  python fit/v9_furnace.py      (writes fit/v9_furnace.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import geom  # noqa: E402
import v9_hoist as V  # noqa: E402

LIMBS = {  # part -> rows (v, u_left, u_right), px
    "band": [(300.0, 1187.5, 1246.5), (315.0, 1187.5, 1246.5)],
    "ring_top": [(255.0, 1185.5, 1248.5)],
}
PROFILE_U = 1215.0
PROFILE = {"ring_top_top": 246.5, "ring_top_band": 276.5, "band_ring_bot": 327.5, "bottom": 359.5}


def main():
    p = geom.P()
    rows = {}
    for f in V.F_RANGE:
        K, R, rv, tv, C, rms = V.pose(p, f)
        proj = lambda P3: cv2.projectPoints(np.array(P3, float).reshape(-1, 3), rv, tv, K, None)[0][:, 0]

        def hit(u, v, y):
            d = R.T @ np.linalg.solve(K, [u, v, 1.0])
            return C + (y - C[1]) / d[1] * d

        rec = {"pose_rms_px": round(rms, 2)}
        for part, meas in LIMBS.items():
            for du in (0.0, -1.0, 1.0):
                d_all, x_all = [], []
                for (v, uL, uR) in meas:
                    z = hit(0.5 * (uL + uR), v, p.ys)[2]

                    def res(q):
                        ax, r = q
                        a = np.linspace(0, 2 * math.pi, 721)
                        pts = proj(np.stack([ax + r * np.cos(a), p.ys + r * np.sin(a), np.full_like(a, z)], 1))
                        return [pts[:, 0].min() - (uL - du), pts[:, 0].max() - (uR + du)]

                    s = least_squares(res, [p.xs + p.mh_dx, 75.0])
                    d_all.append(2 * s.x[1]); x_all.append(s.x[0])
                key = part + ("" if du == 0 else "_wide" if du > 0 else "_narrow")
                rec[key + "_d"] = round(float(np.mean(d_all)), 1)
                if du == 0:
                    rec[part + "_axis_x"] = round(float(np.mean(x_all)), 1)
        r_front = rec["ring_top_d"] / 2
        z = {k: hit(PROFILE_U, v, p.ys - r_front)[2] for k, v in PROFILE.items()}
        rec["h_ring_bot"] = round(float(z["band_ring_bot"] - z["bottom"]), 1)
        rec["h_band"] = round(float(z["ring_top_band"] - z["band_ring_bot"]), 1)
        rec["h_ring_top"] = round(float(z["ring_top_top"] - z["ring_top_band"]), 1)
        rec["px_per_mm"] = round(float(np.linalg.norm(proj((p.xs, p.ys - r_front, z["bottom"]))[0]
                                                      - proj((p.xs + 100.0, p.ys - r_front, z["bottom"]))[0]) / 100.0), 3)
        rows[str(int(f))] = rec

    def summary(key, px_sd=1.0):
        vals = [rows[k][key] for k in rows]
        mid = rows["2000"][key]
        sys_f = (max(vals) - min(vals)) / 2
        if key.endswith("_d"):
            pix = abs(rows["2000"][key.replace("_d", "_wide_d")] - rows["2000"][key.replace("_d", "_narrow_d")]) / 2
        else:  # two edges of +/- 1 px each
            pix = math.sqrt(2) * px_sd / rows["2000"]["px_per_mm"]
        return {"value": mid, "sd": round(math.sqrt(sys_f ** 2 + pix ** 2), 1), "sd_focal_length": round(sys_f, 1),
                "sd_pixel": round(pix, 1)}

    out = {"source": V.SOURCE, "what": "the furnace raised over the sample in V9 (black hose, finned cap)",
           "per_focal_length": rows,
           "band_d": summary("band_d"), "ring_d": summary("ring_top_d"), "axis_x": summary("band_axis_x"),
           "h_ring_bot": summary("h_ring_bot"), "h_band": summary("h_band"), "h_ring_top": summary("h_ring_top"),
           "compare": {
               "sic_housing_model": {"ring_d": p.f_d_ring, "band_d": p.f_d_band, "h_ring_bot": p.f_h_ring_bot,
                                     "h_band": p.f_h_band, "h_ring_top": p.f_h_ring_top},
               "render_steel_furnace_model": {"ring_d": p.f2_d_ring, "band_d": p.f2_d_band, "h_ring_bot": p.f2_h_ring_bot,
                                              "h_band": p.f2_h_band, "h_ring_top": p.f2_h_ring_top},
               "model_axis_x_swapped": round(p.xs + p.mh_dx, 1),
               "video_model_axis_x_swapped": round(p.xs, 1),
               "note": "after the swap the render layout's concentric steel furnace has its axis on the sample axis "
                       "(xs + mh_dx); the 'video' layout's SiC-type housing has the first housing's eccentric bore, so "
                       "its axis lands where the first one's sits closed (xs)"}}
    (HERE / "v9_furnace.json").write_text(json.dumps(out, indent=1) + "\n")
    for k in ("band_d", "ring_d", "axis_x", "h_ring_bot", "h_band", "h_ring_top"):
        print(k, out[k])
    print(json.dumps(out["compare"]))


if __name__ == "__main__":
    main()
