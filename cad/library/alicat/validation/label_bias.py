#!/usr/bin/env python3
"""Correct the FLOW label readings on the front face (y = 0) for each photo's back-projection bias, then average.

    python label_bias.py [label_check.json] [label_bias.json]

label_check.py back-projects points read on S4, S5 and S7 with each photo's validated camera. Its 'check' points
sit on edges whose position is known: the block seam (x 30.84) and outlet edge (x 91.1) for x, and the seam at
z 17.66 and the bottom edge (z 0) for z. Per photo, the x error is fitted as a + b x, and the z error as
a + b x + c z (least squares), and subtracted from the label points. The edge breaks (0.25) and the bright
chamfer S4 shows at the block seam leave about +-0.15 in each check, which is the floor of the result.
S7 shows an older label 4 mm lower, so it counts for the x values only. The housing's bottom edge (the black
housing over the main block, z 27.16 in the model) is read the same way; its z bias is extrapolated from z 0 and
17.66, so it carries about +-0.2. The flow body's end-face screws are corrected the same way on the end faces
(end_screws below).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def fit(rows, cols):
    A = np.array([[1.0] + [r[c] for c in cols] for r in rows])
    e = np.array([r["e"] for r in rows])
    coef, *_ = np.linalg.lstsq(A, e, rcond=None)
    resid = e - A @ coef
    return coef, float(np.sqrt(np.mean(resid ** 2))) if len(rows) > len(cols) + 1 else None


def end_screws(res):
    """The flow body's end-face screws (planes x = 0 and 91.1): z error fitted as a + b y + c z to the face's own
    checks (its bottom edge at z 0 and the port center at y 13.35, z 8.9), or a constant with one check."""
    out = {}
    for r in res:
        if not r["plane"].startswith("x"):
            continue
        pts = {k: v for k, v in r["points"].items() if "flow-body end screw" in k or k.startswith("inlet end screw")}
        if not pts:
            continue
        chk = []
        for name, p in r["check"].items():
            if name.startswith("flow-body bottom edge z 0"):
                chk.append({"y": p["y"], "z": p["z"], "e": p["z"]})
            elif "port center" in name:
                chk.append({"y": p["y"], "z": p["z"], "e": p["z"] - 8.9})
        cols = ["y", "z"] if len(chk) >= 3 else []
        coef, _ = fit(chk, cols)
        bias = lambda y, z: coef[0] + (coef[1] * y + coef[2] * z if cols else 0.0)
        lower = [k for k in pts if "lower" in k][0]
        upper = [k for k in pts if "upper" in k][0]
        out[f"{r['id']} {r['plane']}"] = {
            "lower_z": round(float(pts[lower]["z"] - bias(pts[lower]["y"], pts[lower]["z"])), 2),
            "upper_z": round(float(pts[upper]["z"] - bias(pts[upper]["y"], pts[upper]["z"])), 2),
            "raw": [pts[lower]["z"], pts[upper]["z"]], "checks": len(chk),
            "bias_at_screws": [round(float(bias(pts[k]["y"], pts[k]["z"])), 2) for k in (lower, upper)]}
    lo = [v["lower_z"] for v in out.values()]
    up = [v["upper_z"] for v in out.values()]
    out["mean"] = {"lower_z": round(float(np.mean(lo)), 2), "upper_z": round(float(np.mean(up)), 2),
                   "spread": [round(float(np.ptp(lo)), 2), round(float(np.ptp(up)), 2)],
                   "midpoint": round(float((np.mean(lo) + np.mean(up)) / 2), 2)}
    return out


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "label_check.json"
    res = json.loads(src.read_text())["results"]
    out = {"about": __doc__.strip().splitlines()[0], "views": {}}
    for r in res:
        if r["plane"] != "y = 0.0":
            continue
        ex, ez = [], []
        for name, p in r["check"].items():
            m = re.match(r"(?:outlet edge|block seam) x ([\d.]+)", name)
            if m:
                ex.append({"x": p["x"], "z": p["z"], "e": p["x"] - float(m.group(1))})
            m = re.match(r"(?:seam|bottom edge) z ([\d.]+)", name)
            if m:
                ez.append({"x": p["x"], "z": p["z"], "e": p["z"] - float(m.group(1))})
        cx, sx = fit(ex, ["x"])
        cz, sz = fit(ez, ["x", "z"])
        corr = {}
        for name, p in r["points"].items():
            x = p["x"] - (cx[0] + cx[1] * p["x"])
            z = p["z"] - (cz[0] + cz[1] * p["x"] + cz[2] * p["z"])
            corr[name] = {"x": round(float(x), 2), "z": round(float(z), 2)}
        P = corr
        v = {"x_bias": {"at x 30.84": round(float(cx[0] + cx[1] * 30.84), 2), "at x 91.1": round(float(cx[0] + cx[1] * 91.1), 2),
                        "checks": len(ex)},
             "z_bias": {"at (60, 0)": round(float(cz[0] + cz[1] * 60), 2), "at (60, 17.66)": round(float(cz[0] + cz[1] * 60 + cz[2] * 17.66), 2),
                        "checks": len(ez), "rms_after_fit": None if sz is None else round(sz, 3)},
             "corrected": corr,
             "recess": {"x0": P["recess left end"]["x"], "x1": P["recess right end"]["x"],
                        "z0": round(np.mean([P[k]["z"] for k in P if k.startswith("recess bottom")]), 2),
                        "z1": round(np.mean([P[k]["z"] for k in P if k.startswith("recess top")]), 2)},
             "arrow": {"x0": P["arrow shaft start"]["x"], "x_tip": P["arrow tip"]["x"],
                       "z": round((P["arrow shaft start"]["z"] + P["arrow tip"]["z"]) / 2, 2)}}
        hb = [P[k]["z"] for k in P if k.startswith("housing bottom edge")]
        if hb:
            v["housing_bottom"] = {"z": round(float(np.mean(hb)), 2), "raw": round(float(np.mean(
                [r["points"][k]["z"] for k in r["points"] if k.startswith("housing bottom edge")])), 2), "n": len(hb)}
        if "text top-left" in P:
            v["text"] = {"x_c": round((P["text top-left"]["x"] + P["text bottom-right"]["x"]) / 2, 2),
                         "z0": P["text bottom-right"]["z"], "cap": round(P["text top-left"]["z"] - P["text bottom-right"]["z"], 2)}
        out["views"][r["id"]] = v
    V = out["views"]
    xs = list(V)                      # all three photos for x
    zs = [k for k in V if k != "S7"]  # S7's older label sits 4 mm lower
    mean = lambda ks, g, k: round(float(np.mean([V[i][g][k] for i in ks])), 2)
    spread = lambda ks, g, k: round(float(np.ptp([V[i][g][k] for i in ks])), 2)
    out["mean"] = {"recess": {"x0": mean(xs, "recess", "x0"), "x1": mean(xs, "recess", "x1"),
                              "z0": mean(zs, "recess", "z0"), "z1": mean(zs, "recess", "z1")},
                   "arrow": {"x0": mean(xs, "arrow", "x0"), "x_tip": mean(xs, "arrow", "x_tip"), "z": mean(zs, "arrow", "z")},
                   "text": V["S4"].get("text"),
                   "housing_bottom": round(float(np.mean([V[i]["housing_bottom"]["z"] for i in xs if "housing_bottom" in V[i]])), 2)}
    out["spread"] = {"recess": {"x0": spread(xs, "recess", "x0"), "x1": spread(xs, "recess", "x1"),
                                "z0": spread(zs, "recess", "z0"), "z1": spread(zs, "recess", "z1")},
                     "arrow": {"x0": spread(xs, "arrow", "x0"), "x_tip": spread(xs, "arrow", "x_tip"), "z": spread(zs, "arrow", "z")}}
    out["end_screws"] = end_screws(res)
    txt = json.dumps(out, indent=1)
    print(json.dumps({k: out[k] for k in ("mean", "spread", "end_screws")}, indent=1))
    for k, v in V.items():
        print(k, "x bias", v["x_bias"], "z bias", v["z_bias"], "recess", v["recess"], "arrow", v["arrow"])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(txt + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
