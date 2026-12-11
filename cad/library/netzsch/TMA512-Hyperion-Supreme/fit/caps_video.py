"""Furnace caps on the unit in NETZSCH's videos (config 'video' in build.py): size, and position on the housing.

The S1 renders show a finned cap with a dark rounded lid (Ø111.6 x 79.3 mm with the lid, fitted in V1, V2, V8).
The unit in the videos has slotted stainless caps without that lid:

  S5 7:50  youtu.be/vyrlophdTXE?t=470, 1920 x 1080: both furnaces raised, close up from the front left; the SiC
           furnace in front, its cap labeled "Silicon Carbide", a dark knob on top. Scale: the SiC housing's upper
           ring, Ø158.2 (joint fit). The camera sits between the ring's top and the cap's top (the ring's top face
           shows as an 11 px strip, the cap's does not), so the cap runs from its top rim down to its base on the
           ring's top face. The ring's front face is nearer than its limbs, which gives the camera distance and the
           scale at the cap's front.
  S10 27:07 youtu.be/vs441l8hyrs?t=1627, 640 x 360: the same pair close up; cross-check of the SiC cap's width.
  V9 = S5 0:09, 1920 x 1080: raised and swapped, front on, the second housing over the sample. Pose from
           fit/v9_hoist.py over f = 1500..3000 px; the second housing's cap is measured like fit/v9_furnace.py
           measures its rings (limbs: a circle on the housing axis whose projected outline matches them; heights:
           the front generator). The parked SiC furnace's cap is measured the same way at its parking spot.

Edges are picked on intensity scanlines (+/- 1 px unless noted). Frames are third-party and not committed; cite
them by URL and time.

Run:  python fit/caps_video.py      (writes fit/caps_video.json)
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

# S5 7:50, SiC furnace (front): u of the limbs, v down the cap's and the ring's front
S5 = {"cap_u": (830.0, 1018.5), "cap_u_sd": (2.0, 2.5), "ring_u": (786.5, 1095.0), "ring_u_sd": (1.5, 1.0),
      "knob_top_v": 126.0, "cap_top_v": 148.5, "cap_base_v": 259.0, "cap_base_sd": 2.0,
      "ring_top_front_v": 272.5, "ring_band_v": 416.5, "knob_u": (890.0, 945.0), "knob_u_sd": 3.0}
# S10 27:07 (640 x 360), SiC furnace (front)
S10 = {"cap_u": (276.5, 337.5), "ring_u": (261.5, 365.0), "sd": 1.0}
# V9: the second housing's cap (active, over the sample) and the parked SiC furnace's cap
V9 = {"f2": {"rows": [(230.0, 1202.0, 1233.0), (240.0, 1202.0, 1233.0)], "ring": [(255.0, 1185.5, 1248.5)],
             "profile_u": 1218.0, "cap_top_v": 226.5, "ring_top_v": 247.0},
      "f1": {"rows": [(258.0, 1141.0, 1176.5)], "profile_u": 1154.0, "cap_top_v": 247.5, "ring_top_v": 267.5}}


def s5():
    p = geom.P()
    (uL, uR), (rL, rR) = S5["cap_u"], S5["ring_u"]
    k_lim = (rR - rL) / p.f_d_ring                                     # px/mm at the limbs (axis depth)
    k_front = (S5["ring_band_v"] - S5["ring_top_front_v"]) / p.f_h_ring_top   # at the ring's front face
    dist = (p.f_d_ring / 2) * k_front / (k_front - k_lim)              # camera to the axis, mm
    d_cap = (uR - uL) / k_lim
    k_cap = k_lim * dist / (dist - d_cap / 2)                          # at the cap's front
    h_cap = (S5["cap_base_v"] - S5["cap_top_v"]) / k_cap
    h_knob = (S5["cap_top_v"] - S5["knob_top_v"]) / k_lim
    d_knob = (S5["knob_u"][1] - S5["knob_u"][0]) / k_lim
    off = (0.5 * (uL + uR) - 0.5 * (rL + rR)) / k_lim
    sd_d = math.hypot(*S5["cap_u_sd"]) / k_lim
    sd_scale = math.hypot(*S5["ring_u_sd"]) / (rR - rL)
    return {"px_per_mm_limbs": round(k_lim, 3), "px_per_mm_ring_front": round(k_front, 3),
            "camera_to_axis_mm": round(dist), "cap_d": round(d_cap, 1),
            "cap_d_sd": round(math.hypot(sd_d, d_cap * sd_scale), 1), "cap_h": round(h_cap, 1),
            "cap_h_sd": round(math.hypot(math.hypot(S5["cap_base_sd"], 1.0) / k_cap, 2.0), 1),
            "knob_d": round(d_knob, 1), "knob_h": round(h_knob, 1),
            "cap_center_in_image_mm": round(off, 1),
            "note": "cap_h_sd includes 2 mm for the base's reading on the ring's top face; the cap's center sits "
                    "%.1f mm left of the ring's in this front-left view (direction on the housing not resolved)" % -off}


def s10():
    p = geom.P()
    (uL, uR), (rL, rR) = S10["cap_u"], S10["ring_u"]
    r = (uR - uL) / (rR - rL)
    sd = r * math.hypot(math.sqrt(2) * S10["sd"] / (uR - uL), math.sqrt(2) * S10["sd"] / (rR - rL))
    return {"cap_to_ring": round(r, 3), "cap_d": round(r * p.f_d_ring, 1), "cap_d_sd": round(sd * p.f_d_ring, 1),
            "cap_center_in_image_mm": round((0.5 * (uL + uR) - 0.5 * (rL + rR)) * p.f_d_ring / (rR - rL), 1)}


def v9():
    p = geom.P()
    import build as B
    park = B.swivel_geometry(p, "video")["parked_left"]
    axes = {"f2": (p.xs, p.ys), "f1": park}
    rows = {}
    for f in V.F_RANGE:
        K, R, rv, tv, C, rms = V.pose(p, f)
        proj = lambda P3: cv2.projectPoints(np.array(P3, float).reshape(-1, 3), rv, tv, K, None)[0][:, 0]

        def hit(u, v, y):
            d = R.T @ np.linalg.solve(K, [u, v, 1.0])
            return C + (y - C[1]) / d[1] * d

        rec = {}
        for nm, m in V9.items():
            ax0, ay = axes[nm]

            def circle(meas, du=0.0):
                d_all, x_all = [], []
                for (v, uL, uR) in meas:
                    z = hit(0.5 * (uL + uR), v, ay)[2]

                    def res(q):
                        ax, r = q
                        a = np.linspace(0, 2 * math.pi, 721)
                        pts = proj(np.stack([ax + r * np.cos(a), ay + r * np.sin(a), np.full_like(a, z)], 1))
                        return [pts[:, 0].min() - (uL - du), pts[:, 0].max() - (uR + du)]

                    s = least_squares(res, [ax0, 45.0])
                    d_all.append(2 * s.x[1]); x_all.append(s.x[0])
                return float(np.mean(d_all)), float(np.mean(x_all))

            d, x = circle(m["rows"])
            dw, _ = circle(m["rows"], 1.0)
            r = {"cap_d": round(d, 1), "cap_d_pix_sd": round(abs(dw - d), 1), "cap_axis_x": round(x, 1)}
            if "ring" in m:
                dr, xr = circle(m["ring"])
                r.update({"ring_d": round(dr, 1), "ring_axis_x": round(xr, 1), "cap_off_x": round(x - xr, 1)})
            z_top = hit(m["profile_u"], m["cap_top_v"], ay - d / 2)[2]
            z_ring = hit(m["profile_u"], m["ring_top_v"], ay - p.f_d_ring / 2)[2]
            # seen from below, the ring's front rim hides the cap's base by (r_ring - r_cap) x tan(elevation)
            elev = math.atan2(z_ring - C[2], math.hypot(ax0 - C[0], ay - C[1]))
            hidden = (p.f_d_ring - d) / 2 * math.tan(elev)
            r.update({"cap_h_visible": round(float(z_top - z_ring), 1), "hidden_by_ring": round(hidden, 1),
                      "cap_h": round(float(z_top - z_ring + hidden), 1)})
            rec[nm] = r
        rows[str(int(f))] = rec

    def summ(nm, key, pix_sd):
        vals = [rows[k][nm][key] for k in rows]
        mid = rows["2000"][nm][key]
        sys_f = (max(vals) - min(vals)) / 2
        return {"value": mid, "sd": round(math.hypot(sys_f, pix_sd), 1), "sd_focal_length": round(sys_f, 1)}

    k = 0.417   # px/mm at the furnaces (fit/v9_furnace.json)
    out = {"per_focal_length": rows,
           "f2_cap_d": summ("f2", "cap_d", rows["2000"]["f2"]["cap_d_pix_sd"]),
           "f2_cap_h": summ("f2", "cap_h", math.sqrt(2) / k),
           "f2_cap_off_x": summ("f2", "cap_off_x", 1.0 / k),
           "f1_cap_d": summ("f1", "cap_d", math.hypot(1.5, 2.0) / 0.406),
           "f1_cap_h": summ("f1", "cap_h", math.sqrt(2) / 0.406),
           "parked_axis_used": [round(v, 1) for v in park]}
    return out


def wmean(pairs):
    w = [1 / s ** 2 for _, s in pairs]
    return {"value": round(sum(v * wi for (v, _), wi in zip(pairs, w)) / sum(w), 1), "sd": round(1 / math.sqrt(sum(w)), 1)}


def main():
    p = geom.P()
    a, b, c = s5(), s10(), v9()
    combined = {
        "sic_cap_d": dict(wmean([(a["cap_d"], a["cap_d_sd"]), (b["cap_d"], b["cap_d_sd"]),
                                 (c["f1_cap_d"]["value"], c["f1_cap_d"]["sd"])]), sources="S5 7:50, S10 27:07, V9 (parked)"),
        "sic_cap_h": dict(wmean([(a["cap_h"], a["cap_h_sd"]), (c["f1_cap_h"]["value"], c["f1_cap_h"]["sd"])]),
                          sources="S5 7:50, V9 (parked); without the knob"),
        "sic_knob": {"d": a["knob_d"], "h": a["knob_h"], "sd": 3.0, "sources": "S5 7:50"},
        "second_cap_d": dict(c["f2_cap_d"], sources="V9"), "second_cap_h": dict(c["f2_cap_h"], sources="V9"),
        "second_cap_off_x": dict(c["f2_cap_off_x"], sources="V9: centered on the housing in x")}
    out = {"sources": {"S5_7:50": "https://youtu.be/vyrlophdTXE?t=470", "S10_27:07": "https://youtu.be/vs441l8hyrs?t=1627",
                       "V9": "https://youtu.be/vyrlophdTXE?t=9"},
           "edges": {"S5_7:50": S5, "S10_27:07": S10, "V9": V9},
           "sic_cap_S5": a, "sic_cap_S10": b, "V9": c, "combined": combined,
           "render_cap": {"d": p.sic_cap_d, "h_with_lid": p.sic_cap_h, "dx": p.sic_cap_dx},
           "model": {"vid_cap1_d": p.vid_cap1_d, "vid_cap1_h": p.vid_cap1_h, "vid_knob_d": p.vid_knob_d,
                     "vid_knob_h": p.vid_knob_h, "vid_cap2_d": p.vid_cap2_d, "vid_cap2_h": p.vid_cap2_h},
           "reading": "The SiC furnace's cap (S5 7:50, S10 27:07, and the parked one in V9) and the second housing's "
                      "(V9) are slotted stainless cylinders without the render's dark lid, smaller than the render's "
                      "cap; the second housing's is the narrower and shows no knob. In V9, front on, the second "
                      "housing's cap is centered on its housing in x; S5 7:50 and S10 27:07 see the SiC cap's center "
                      "left of its ring's from the front left, so it is offset on the housing in a direction those "
                      "views do not resolve. The model centers both."}
    (HERE / "caps_video.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(combined, indent=1))


if __name__ == "__main__":
    main()
