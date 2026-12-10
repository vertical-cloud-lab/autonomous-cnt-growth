"""Validate the model against the reference views it was measured from: silhouette IoU against SAM 2.1 masks of
the photos, the contour distance between the two silhouettes, and the reprojection error of the fitted features.

    python export_mesh.py /tmp/work/mesh                      (CadQuery env)
    python sam_masks.py SRC_ROOT annotations/sam_prompts.json /tmp/work/sam   (vision env; photos are not committed)
    python validate_views.py /tmp/work/mesh /tmp/work/sam [/tmp/work/overlays]

The model is projected through each view's fitted camera (results/joint_disbal.json, rescaled by k from
results/scale.json). P1 shows the whole covered head; in P2 the head stands on the table without its fittings, so
the underside parts are left out. P8 is the cover-off photo from P1's tripod: the open-state model without the cover
and ring, through P1's camera and the P1 -> P8 similarity (measure_p8.py). Overlays with the photos go to /tmp only.
Writes results/validation.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_fit as jf  # noqa: E402
from fitlib import Cam  # noqa: E402

PROMPTS = json.loads((HERE / "annotations/sam_prompts.json").read_text())
UNDERSIDE = {"fittings", "orings_black", "oring_green", "dogs", "nw10", "wires"}
VIEWS = {"P1": {"W": 1881, "H": 1127, "roi": (1001, 0, 1881, 1127), "drop": set(), "mesh": "covered"},
         "P2": {"W": 744, "H": 388, "roi": (0, 0, 744, 388), "drop": UNDERSIDE, "mesh": "covered"},
         # P8: cover and base ring off, shot from P1's tripod; P1's camera then the P1 -> P8 similarity (measure_p8.py)
         "P8": {"W": 432, "H": 320, "roi": (0, 0, 318, 300), "drop": {"cover", "ring", "gasket"}, "mesh": "open"}}


class SimCam:
    """A camera followed by a 2D similarity from its image to another (P1 -> P8)."""

    def __init__(self, cam, S):
        self.cam, self.S = cam, np.asarray(S, float)
        self.Ai = np.linalg.inv(self.S[:, :2])

    def project(self, X):
        return (self.cam.project(X) - self.S[:, 2]) @ self.Ai.T


def load_mesh(path):
    z = np.load(path)
    names = sorted({k.split("__")[0] for k in z.files})
    return {n: (z[f"{n}__v"], z[f"{n}__f"], z[f"{n}__c"]) for n in names}


def raster(cam, mesh, W, H, transform, drop=()):
    m = np.zeros((H, W), np.uint8)
    for n, (V, F, _) in mesh.items():
        if n in drop or len(F) == 0:
            continue
        uv = cam.project(transform(V))
        tri = np.round(uv[F] * 8).astype(np.int32)       # 3 bits of sub-pixel precision
        for t in tri:                                    # one at a time: fillPoly would XOR overlapping triangles
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=3)
    return m


def contour_dist(a, b):
    """Mean and 95th-percentile distance (px) from each mask's boundary to the other's."""
    def edge(m):
        return cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    ea, eb = edge(a), edge(b)
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)[ea]
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)[eb]
    d = np.concatenate([da, db])
    return float(d.mean()), float(np.percentile(d, 95))


def reprojection_by_view(J):
    """Rebuild the joint fit's parameter vector from results/joint_disbal.json and split its residuals by view."""
    import calib_p1 as c1
    import headmodel as hm
    jf.MODE.update({k: v for k, v in J["mode"].items() if k in ("scale", "pp_sigma")})
    C1, C2 = J["P1_camera"], J["P2_camera"]
    p = dict(hm.DEFAULTS, **J["params"])
    x = ([C1["f"], C1["cx"], C1["cy"], *C1["rvec"], *C1["tvec"]] + [C2["f"], *C2["rvec"], *C2["tvec"]]
         + [J["disbal"][k] for k in ("h1", "s", "zf")] + [J["P2_head_pose"][k] for k in jf.P2_HEAD]
         + [p[n] for n in jf.SHARED])
    keep = jf.UPPER if J["mode"].get("ring_arcs") else ("plate", "cover")
    ann1 = {k: v for k, v in c1.ANN.items() if k.startswith(keep)}
    r, tags = jf.residuals(np.array(x, float), ann1, jf.p2_ann(), True, detail=True)
    tags = np.array(tags)
    out = {"all": {"rms_px": round(float(np.sqrt(np.mean(r ** 2))), 3), "n": int(len(r))}}
    for v in ("P1", "P2"):
        sel = np.char.startswith(tags.astype(str), v + ":")
        out[v] = {"rms_px": round(float(np.sqrt(np.mean(r[sel] ** 2))), 3), "n": int(sel.sum()),
                  "max_px": round(float(np.abs(r[sel]).max()), 2)}
    return out


def main(mesh_dir: str, sam_dir: str, overlay_dir: str | None = None) -> None:
    J = json.loads((HERE / "results/joint_disbal.json").read_text())
    S = json.loads((HERE / "results/scale.json").read_text())
    k = S["k"]
    C1, C2 = J["P1_camera"], J["P2_camera"]
    cams = {"P1": Cam(C1["f"], C1["cx"], C1["cy"], C1["rvec"], C1["tvec"]),
            "P2": Cam(C2["f"], C2["cx"], C2["cy"], C2["rvec"], C2["tvec"])}
    reg = json.loads((HERE / "results/p8_interior.json").read_text())["registration_p8_to_p1"]
    cams["P8"] = SimCam(cams["P1"], reg["S"])
    tw2 = jf.p2_world(J["P2_head_pose"])
    transforms = {"P1": lambda P: np.asarray(P) / k, "P2": lambda P: tw2(np.asarray(P) / k), "P8": lambda P: np.asarray(P) / k}
    meshes = {m: load_mesh(Path(mesh_dir) / f"mk2m5_{m}.npz") for m in ("covered", "open")}
    # reprojection error of the fitted features, per view (the joint fit's residuals at its optimum)
    x = np.array(J["_x"]) if "_x" in J else None
    out = {"k": k, "views": {}, "reprojection": reprojection_by_view(J)}
    print("reprojection", out["reprojection"])
    rb = J["rms_by_feature_px"]
    for v, cfg in VIEWS.items():
        cam = cams[v]
        mm = raster(cam, meshes[cfg["mesh"]], cfg["W"], cfg["H"], transforms[v], cfg["drop"])
        sm = np.load(Path(sam_dir) / f"{v}_mask.npy").astype(np.uint8)
        x0, y0, x1, y1 = cfg["roi"]
        a, b = mm[y0:y1, x0:x1], sm[y0:y1, x0:x1]
        inter, union = int((a & b).sum()), int((a | b).sum())
        md, p95 = contour_dist(a, b)
        # px per mm at the cover's axis (for converting the contour distance)
        cen = transforms[v](np.array([[0.0, 0.0, 40.0], [10.0, 0.0, 40.0]]))
        uv = cam.project(cen)
        px_mm = float(np.linalg.norm(uv[1] - uv[0]) / 10.0)
        feats = {kk.split(":", 1)[1]: round(vv, 3) for kk, vv in rb.items() if kk.startswith(v + ":")}
        regions = {}
        for part, q in PROMPTS[v]["parts"].items():           # IoU inside each hand-drawn part box
            bx0, by0, bx1, by1 = q["box"]
            ra, rb_ = mm[by0:by1, bx0:bx1], sm[by0:by1, bx0:bx1]
            regions[part] = round(float((ra & rb_).sum() / max(1, (ra | rb_).sum())), 4)
        out["views"][v] = {"iou": round(inter / union, 4), "model_px": int(a.sum()), "photo_mask_px": int(b.sum()),
                           "contour_mean_px": round(md, 2), "contour_p95_px": round(p95, 2),
                           "px_per_mm_at_cover": round(px_mm, 3), "contour_mean_mm": round(md / px_mm, 2),
                           "reprojection_rms_px": out["reprojection"].get(v, {}).get("rms_px"),
                           "reprojection_n": out["reprojection"].get(v, {}).get("n"),
                           "state": cfg["mesh"],
                           "reprojection_by_feature_px": feats,
                           "iou_by_region": regions,
                           "parts_left_out": sorted(cfg["drop"])}
        if v == "P8":
            out["views"][v]["registration_to_p1"] = {kk: reg[kk] for kk in ("scale", "rotation_deg", "inliers",
                                                                             "median_residual_p1_px", "p90_residual_p1_px")}
        print(v, out["views"][v]["iou"], md, p95, px_mm)
        if overlay_dir:
            Path(overlay_dir).mkdir(parents=True, exist_ok=True)
            np.save(Path(overlay_dir) / f"{v}_model_mask.npy", mm)
    (HERE / "results/validation.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
