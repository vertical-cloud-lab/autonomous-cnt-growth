"""Azimuth of the S35 fittings' clamp dogs from P1's silhouette (CadQuery env with OpenCV).

The dogs sit under the plate and only their lower parts show below its front edge, so they are fitted by the
silhouette alone: the two dogs of each fitting are 180 deg apart and mirrored between the fittings; for each trial
azimuth the whole covered model is projected and compared with SAM 2.1's union mask inside the two fitting boxes.

    python fit_dog_azimuth.py /tmp/work/sam      (writes results/dog_azimuth.json)"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fitlib import Cam  # noqa: E402

spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def tess(wp):
    V, F, off = [], [], 0
    for shp in wp.vals():
        v, f = shp.tessellate(0.1, 0.3)
        V += [(p.x, p.y, p.z) for p in v]
        F += [(a + off, b + off, c + off) for a, b, c in f]
        off += len(v)
    return np.array(V), np.array(F)


def main(sam_dir: str) -> None:
    J = json.loads((HERE / "results/joint_disbal.json").read_text())
    S = json.loads((HERE / "results/scale.json").read_text())
    P = json.loads((HERE / "annotations/sam_prompts.json").read_text())["P1"]["parts"]
    k, C = S["k"], J["P1_camera"]
    cam = Cam(C["f"], C["cx"], C["cy"], C["rvec"], C["tvec"])
    sam = np.load(Path(sam_dir) / "P1_mask.npy").astype(np.uint8)
    H, W = sam.shape

    def raster(V, F, m):
        uv = cam.project(V / k)
        for t in np.round(uv[F] * 8).astype(np.int32):
            cv2.fillConvexPoly(m, t, 1, shift=3)

    base = np.zeros((H, W), np.uint8)
    for name, (wp, _) in B.parts("covered").items():
        if name != "dogs":
            raster(*tess(wp), base)
    boxes = [P["fitting_left"]["box"], P["fitting_right"]["box"]]
    rows = []
    for az in range(-90, 91, 10):
        B.DOG_AZ = float(az)
        m = base.copy()
        dogs = None
        for x in (B.XB - B.S_HANG / 2, B.XB + B.S_HANG / 2):
            d = B.s35_fitting(x)["dogs"]
            dogs = d if dogs is None else dogs.union(d)
        raster(*tess(dogs), m)
        inter = union = 0
        for x0, y0, x1, y1 in boxes:
            a, b = m[y0:y1, x0:x1], sam[y0:y1, x0:x1]
            inter += int((a & b).sum())
            union += int((a | b).sum())
        rows.append((az, inter / union))
        print(az, round(inter / union, 4))
    best = max(rows, key=lambda r: r[1])
    out = {"dog_az_deg": best[0], "iou_fitting_boxes": round(best[1], 4),
           "scan": [[a, round(i, 4)] for a, i in rows]}
    (HERE / "results/dog_azimuth.json").write_text(json.dumps(out, indent=1))
    print(out["dog_az_deg"], out["iou_fitting_boxes"])


if __name__ == "__main__":
    main(*sys.argv[1:])
