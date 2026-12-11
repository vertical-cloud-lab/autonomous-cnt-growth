"""Connector standoff from P1's silhouette (CadQuery env with OpenCV).

measure_p1.py back-projects the two connectors' centers and rims onto a plane X = -W/2 - L, with the standoff L
first estimated at 12 mm (now 10.4, from the plate thickness). Here L is scanned: for each L the picks are re-projected onto that plane, the connectors are
rebuilt with build.py's connectors() at those positions, the covered model is projected through P1's camera and
compared with SAM 2.1's union mask inside the connectors' box. Writes results/connector_standoff.json.

    python fit_connector_standoff.py /tmp/work/mesh /tmp/work/sam"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_p1 as M  # noqa: E402

spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def tess(wp):
    V, F, off = [], [], 0
    for shp in wp.vals():
        v, f = shp.tessellate(0.05, 0.2)
        V += [(p.x, p.y, p.z) for p in v]
        F += [(a + off, b + off, c + off) for a, b, c in f]
        off += len(v)
    return np.array(V), np.array(F)


def main(mesh_dir: str, sam_dir: str) -> None:
    cam = M.CAM
    sam = np.load(Path(sam_dir) / "P1_mask.npy").astype(np.uint8)
    H, W = sam.shape
    box = json.loads((HERE / "annotations/sam_prompts.json").read_text())["P1"]["parts"]["connectors"]["box"]
    x0, y0, x1, y1 = box
    z = np.load(Path(mesh_dir) / "mk2m5_covered.npz")
    base = np.zeros((H, W), np.uint8)

    def raster(V, F, m):
        uv = cam.project(np.asarray(V))                  # measure_p1.CAM is already at the final scale
        for t in np.round(uv[F] * 8).astype(np.int32):
            cv2.fillConvexPoly(m, t, 1, shift=3)
    for n in sorted({kk.split("__")[0] for kk in z.files} - {"connectors"}):
        raster(z[f"{n}__v"], z[f"{n}__f"], base)
    rows = []
    for L in np.arange(6.0, 20.01, 1.0):
        xface = -B.W / 2 - L
        yz, dias = [], []
        for name in ("connector_back", "connector_front"):
            pk = M.PICKS[name]
            c = M.on_plane(pk["center"], [1.0, 0, 0], xface)
            tp, bp = M.on_plane(pk["top"], [1.0, 0, 0], xface), M.on_plane(pk["bottom"], [1.0, 0, 0], xface)
            yz.append((float(c[1]), float(c[2])))
            dias.append(float(np.linalg.norm(tp - bp)))
        B.CONN_STANDOFF, B.CONN_YZ, B.CONN_FACE_D = float(L), yz, float(np.mean(dias))
        m = base.copy()
        raster(*tess(B.connectors()), m)
        a, b = m[y0:y1, x0:x1], sam[y0:y1, x0:x1]
        iou = float((a & b).sum() / max(1, (a | b).sum()))
        rows.append({"standoff": round(float(L), 1), "iou": round(iou, 4), "yz": [[round(v, 2) for v in p] for p in yz],
                     "face_d": round(float(np.mean(dias)), 2)})
        print(rows[-1])
    best = max(rows, key=lambda r: r["iou"])
    near = [r["standoff"] for r in rows if r["iou"] > best["iou"] - 0.01]
    out = {"best": best, "standoff_range_within_0.01_iou": [min(near), max(near)], "scan": rows}
    (HERE / "results/connector_standoff.json").write_text(json.dumps(out, indent=1))
    print("best", best, out["standoff_range_within_0.01_iou"])


if __name__ == "__main__":
    main(*sys.argv[1:])
