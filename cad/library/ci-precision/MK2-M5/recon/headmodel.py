"""Parametric MK2-M5 head as fitting geometry: named parameters -> 3D edges, circles and solids of revolution.

Frame (same as build.py and part.yaml): origin at the center of the base plate's bottom face, +Z up, X along
the plate's long side (the balance beam's direction; the two hang-downs sit at X = xb -+ S/2), Y along the
plate's short side (the side with the two connectors is X = -W/2), +Y away from the kit photo's camera.

Published values are fixed, not fitted: S = 80 mm (datasheet arm radius 40 mm) and the NW10 flange's
outer radius 15 mm (ISO 2861 / Edwards NW10, 30 mm OD).
"""
from __future__ import annotations

import numpy as np

from fitlib import circle_pts, curve_dist, hull_dist, line_res

S_HANGDOWN = 80.0
R_NW10 = 15.0

DEFAULTS = {  # provisional values (mm); the fits replace them
    "W": 176.5, "D": 136.0, "T": 21.4,
    "Rc": 60.0, "Hc": 110.0, "xc": 0.0, "yc": 0.0, "R_ring": 68.0, "h_ring": 5.5,
    "xb": 0.0, "yb": -20.0, "R_cyl": 17.0, "z_j": -45.0, "R_or": 18.0, "z_ot": -58.0, "z_ob": -66.0,
    "R_neck": 8.0, "z_neck": -28.0,
    "xv": 10.0, "yv": 20.0, "zv_top": -45.0, "tf": 6.0, "R_tube": 7.0,
}


def plate_lines(p):
    W, D, T = p["W"], p["D"], p["T"]
    a, b, c, d = -W / 2, W / 2, -D / 2, D / 2
    return {
        "plate_top_front": ((a, c, T), (b, c, T)),
        "plate_bottom_front": ((a, c, 0), (b, c, 0)),
        "plate_front_left_vertical": ((a, c, 0), (a, c, T)),
        "plate_front_right_vertical": ((b, c, 0), (b, c, T)),
        "plate_top_left": ((a, c, T), (a, d, T)),
        "plate_bottom_left": ((a, c, 0), (a, d, 0)),
        "plate_back_left_vertical": ((a, d, 0), (a, d, T)),
        "plate_top_back": ((a, d, T), (b, d, T)),
        "plate_top_right": ((b, c, T), (b, d, T)),
        "plate_bottom_right": ((b, c, 0), (b, d, 0)),
    }


def _cyl(x, y, r, z0, z1, n=120):
    return np.vstack([circle_pts((x, y, z0), r, n), circle_pts((x, y, z1), r, n)])


def solids(p):
    xL, xR = p["xb"] - S_HANGDOWN / 2, p["xb"] + S_HANGDOWN / 2
    yb = p["yb"]
    out = {"cover": _cyl(p["xc"], p["yc"], p["Rc"], p["T"] + 1.0, p["Hc"])}
    for tag, x in (("fitL", xL), ("fitR", xR)):
        out[f"{tag}_cyl"] = _cyl(x, yb, p["R_cyl"], p["z_ot"], p["z_j"])
        out[f"{tag}_neck"] = _cyl(x, yb, p["R_neck"], p["z_neck"], 0.0)
        out[f"{tag}_cone"] = np.vstack([circle_pts((x, yb, p["z_neck"]), p["R_neck"], 120),
                                        circle_pts((x, yb, p["z_j"]), p["R_cyl"], 120)])
        out[f"{tag}_oring"] = _cyl(x, yb, p["R_or"], p["z_ob"], p["z_ot"])
    out["nw10_tube"] = _cyl(p["xv"], p["yv"], p["R_tube"], p["zv_top"], -1.0)
    return out


def circles(p):
    xL, xR = p["xb"] - S_HANGDOWN / 2, p["xb"] + S_HANGDOWN / 2
    yb = p["yb"]
    out = {
        "cover_top": ((p["xc"], p["yc"], p["Hc"]), p["Rc"]),
        "cover_bottom": ((p["xc"], p["yc"], p["T"] + p["h_ring"]), p["Rc"]),
        "ring_top": ((p["xc"], p["yc"], p["T"] + p["h_ring"]), p["R_ring"]),
        "ring_bottom": ((p["xc"], p["yc"], p["T"]), p["R_ring"]),
        "nw10_flange_top": ((p["xv"], p["yv"], p["zv_top"]), R_NW10),
        "nw10_flange_bottom": ((p["xv"], p["yv"], p["zv_top"] - p["tf"]), R_NW10),
    }
    for tag, x in (("fitL", xL), ("fitR", xR)):
        out[f"{tag}_junction"] = ((x, yb, p["z_j"]), p["R_cyl"])
        out[f"{tag}_oring_top"] = ((x, yb, p["z_ot"]), p["R_or"])
        out[f"{tag}_oring_bottom"] = ((x, yb, p["z_ob"]), p["R_or"])
    return out


LIMB_SOLID = {
    "cover_limb_left": "cover", "cover_limb_right": "cover",
    "fitL_cyl_limb_left": "fitL_cyl", "fitL_cyl_limb_right": "fitL_cyl",
    "fitR_cyl_limb_left": "fitR_cyl", "fitR_cyl_limb_right": "fitR_cyl",
    "fitL_cone_limb_left": "fitL_cone", "fitL_cone_limb_right": "fitL_cone",
    "fitR_cone_limb_left": "fitR_cone", "fitR_cone_limb_right": "fitR_cone",
    "fitL_neck_limb_left": "fitL_neck", "fitL_neck_limb_right": "fitL_neck",
    "fitR_neck_limb_left": "fitR_neck", "fitR_neck_limb_right": "fitR_neck",
    "fitL_oring_limb_left": "fitL_oring", "fitL_oring_limb_right": "fitL_oring",
    "fitR_oring_limb_left": "fitR_oring", "fitR_oring_limb_right": "fitR_oring",
    "nw10_tube_limb_left": "nw10_tube", "nw10_tube_limb_right": "nw10_tube",
}
ARC_CIRCLE = {
    "cover_top_front": "cover_top", "cover_top_back": "cover_top", "cover_bottom_front": "cover_bottom",
    "ring_top_front": "ring_top", "ring_bottom_front": "ring_bottom",
    "fitL_junction_front": "fitL_junction", "fitR_junction_front": "fitR_junction",
    "fitL_oring_top_front": "fitL_oring_top", "fitR_oring_top_front": "fitR_oring_top",
    "fitL_oring_bottom_front": "fitL_oring_bottom", "fitR_oring_bottom_front": "fitR_oring_bottom",
    "nw10_flange_top_front": "nw10_flange_top", "nw10_flange_bottom_front": "nw10_flange_bottom",
}


def residuals(cam, p, ann, to_world=None, skip=()):
    """Residuals (px) and their feature tags for one view's annotations. to_world maps head-frame points."""
    tw = to_world or (lambda P: np.atleast_2d(np.asarray(P, float)))
    L, Sd, C = plate_lines(p), None, None
    out, tags = [], []
    for k, segs in ann.items():
        if not isinstance(segs, list) or k in skip:
            continue
        if k in L:
            A, B = tw(L[k])
            for sg in segs:
                out.extend(line_res(cam, sg, A, B))
                tags += [k] * 2
        elif k in LIMB_SOLID:
            Sd = Sd or solids(p)
            body = tw(Sd[LIMB_SOLID[k]])
            for sg in segs:
                out.extend(hull_dist(cam, body, np.asarray(sg).reshape(2, 2)))
                tags += [k] * 2
        elif k in ARC_CIRCLE:
            C = C or circles(p)
            c, r = C[ARC_CIRCLE[k]]
            uv = cam.project(tw(circle_pts(c, r, 360)))
            for sg in segs:
                pts = np.asarray(sg).reshape(2, 2)
                pts = np.vstack([pts, pts.mean(0)])
                out.extend(curve_dist(uv, pts))
                tags += [k] * 3
    return np.array(out), tags
