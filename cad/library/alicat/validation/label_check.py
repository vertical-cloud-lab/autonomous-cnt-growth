#!/usr/bin/env python3
"""Back-project features read on the reference photos onto model planes with each photo's validated camera.

    python label_check.py label_points.json label_check.json

Used for the FLOW label (recess, arrow, lettering) on the main block's front face (y = 0), the housing's outlet end
(x = 91.1: Torx screws, plug, seam) and the flow-body end
screws on the inlet end face (x = 0). 'check' points sit on known edges, so their error is the back-projection's
bias at that spot. Cameras come from validation.json (written by ../_validate.py).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent


def main() -> int:
    spec = json.loads(Path(sys.argv[1]).read_text())
    cams = {v["id"]: v for v in json.loads((HERE / "validation.json").read_text())["views"]}
    out = []
    for v in spec["views"]:
        c = cams[v["id"]]
        f, (cx, cy) = c["f_px"], c["principal_point_px"]
        K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.0]])
        R, _ = cv2.Rodrigues(np.array(c["camera"]["rvec"], float))
        C = -R.T @ np.array(c["camera"]["tvec_mm"], float)
        axis, val = v["plane"]
        keep = [i for i in range(3) if i != axis]
        res = {"id": v["id"], "plane": "xyz"[axis] + f" = {val}", "points": {}, "check": {}}
        for group in ("points", "check"):
            for name, (u, w) in v.get(group, {}).items():
                ray = R.T @ np.linalg.solve(K, [u, w, 1.0])
                X = C + (val - C[axis]) / ray[axis] * ray
                res[group][name] = {"xyz"[i]: round(float(X[i]), 2) for i in keep}
        out.append(res)
        print(json.dumps(res))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps({"about": "output of label_check.py " + sys.argv[1], "results": out}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
