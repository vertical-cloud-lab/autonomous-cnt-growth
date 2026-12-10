#!/usr/bin/env python3
"""Independent checks of the P1 calibration with learned models: SAM 2.1 for the outline, Depth Anything V2 for depth.

SAM 2.1 (hiera-large, Hugging Face transformers) segments the heater from a box and a few points placed by the
calibrated model (button, stem, each lead), with no use of the classical mask. Its mask is compared with the classical
outline mask (p1_sil.outline) and with the calibrated model's silhouette: IoU and boundary distances, overall and per
part. Depth Anything V2 (large) gives relative inverse depth; it is fitted (scale and shift) to the calibrated
camera's true inverse depth on the rim top, then read on the field floor, as a weak independent estimate of the recess
depth and a check that the field is recessed at all.

    python recon/p1_segment.py

Writes recon/results/p1_segmentation.json. Masks and overlays go to /tmp/hw102746/p1 only (they show the photo).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p1_calib as K  # noqa: E402
import p1_rectify as RX  # noqa: E402
import p1_sil as S  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/hw102746/p1")
SAM = "facebook/sam2.1-hiera-large"
DEPTH = "depth-anything/Depth-Anything-V2-Large-hf"


def raster(geom, shape, up=1):
    m = np.zeros(shape, np.uint8)
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for g in polys:
        xy = (np.asarray(g.exterior.coords) + 0.5) * up - 0.5
        cv2.fillPoly(m, [np.round(xy * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool)


def iou(a, b):
    return float((a & b).sum() / max(1, (a | b).sum()))


def boundary_dist(a, b):
    """Distances (px) from a's boundary pixels to b's boundary: mean, 95th percentile, max."""
    ca, _ = cv2.findContours(a.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cb, _ = cv2.findContours(b.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pa = np.vstack([c.reshape(-1, 2) for c in ca]).astype(float)
    pb = np.vstack([c.reshape(-1, 2) for c in cb]).astype(float)
    from scipy.spatial import cKDTree
    d = cKDTree(pb).query(pa)[0]
    return dict(mean_px=round(float(d.mean()), 3), p95_px=round(float(np.percentile(d, 95)), 3), max_px=round(float(d.max()), 3))


def model_masks(cam, p, shape, up):
    _, polys = K.model_outline(cam, p)
    parts = {k: raster(g, shape, up) for k, g in polys.items()}
    union = np.zeros(shape, bool)
    for v in parts.values():
        union |= v
    return union, parts


def run_sam(color, cam, p):
    import torch
    from PIL import Image
    from transformers import Sam2Model, Sam2Processor
    t0 = time.time()
    proc = Sam2Processor.from_pretrained(SAM)
    model = Sam2Model.from_pretrained(SAM).eval()
    img = Image.fromarray(cv2.cvtColor(color, cv2.COLOR_BGR2RGB))
    # prompts from the calibrated model only: a box around its silhouette and a point inside each part
    poly, _ = K.model_outline(cam, p)
    x0, y0, x1, y1 = poly.bounds
    box = [x0 - 6, y0 - 6, x1 + 6, y1 + 6]
    t, ls = p["t"], p["ls"]
    P = np.array([[0, 0, -0.5 * t], [0, -6.0, -0.2 * t], [0, 0, -t - 0.6 * ls],
                  [p["xl"], p["yl"], -t - 0.75 * p["ll_px"]], [-p["xl"], p["yl"], -t - 0.75 * p["ll_nx"]],
                  [0, 0, -1.3]])
    uv, _ = cam.project(P)
    pts = [[[float(u), float(v)] for u, v in uv]]
    labels = [[1] * len(uv)]
    inputs = proc(images=img, input_boxes=[[box]], input_points=[pts], input_labels=[labels], return_tensors="pt")
    with torch.no_grad():
        out = model(**inputs, multimask_output=True)
    masks = proc.post_process_masks(out.pred_masks.cpu(), inputs["original_sizes"])[0]  # (objects, 3, H, W)
    scores = out.iou_scores[0, 0].cpu().numpy()
    k = int(np.argmax(scores))
    m = masks[0, k].numpy().astype(bool)
    return m, dict(model=SAM, seconds=round(time.time() - t0, 1), predicted_iou=[round(float(s), 4) for s in scores],
                   chosen=k, prompt_box_px=[round(v, 1) for v in box], prompt_points_px=[[round(a, 1) for a in q] for q in pts[0]])


def run_depth(color, cam, p, depth_mm):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    t0 = time.time()
    proc = AutoImageProcessor.from_pretrained(DEPTH)
    model = AutoModelForDepthEstimation.from_pretrained(DEPTH).eval()
    img = Image.fromarray(cv2.cvtColor(color, cv2.COLOR_BGR2RGB))
    inputs = proc(images=img, return_tensors="pt")
    with torch.no_grad():
        pred = model(**inputs).predicted_depth
    H, W = color.shape[:2]
    rel = torch.nn.functional.interpolate(pred.unsqueeze(1), size=(H, W), mode="bicubic", align_corners=False)[0, 0].numpy()
    # true inverse depth on two planes through the calibrated camera: rim top (z = 0) and field floor (z = -d)
    v, u = np.mgrid[0:H, 0:W]
    rays = np.c_[(u.ravel() - cam.cx) / cam.f, (v.ravel() - cam.cy) / cam.f, np.ones(u.size)]
    R = cam.R
    dirs = rays @ R  # camera rays in world coordinates (R^T d)
    C = cam.C

    def hit(z0):
        s = (z0 - C[2]) / dirs[:, 2]
        X = C + s[:, None] * dirs
        zc = s * 1.0  # depth along the optical axis equals s because rays have unit z in camera coordinates
        return X, zc

    Xt, zt = hit(0.0)
    Xf, zf = hit(-depth_mm)
    rt = np.hypot(Xt[:, 0], Xt[:, 1]).reshape(H, W)
    rfl = np.hypot(Xf[:, 0], Xf[:, 1]).reshape(H, W)
    # rim top pixels: on the annulus and not hidden; floor pixels: well inside the field, off the runs' darkest
    rim = (rt > p["rf"] + 0.8) & (rt < K.R_OD - 0.8)
    # keep only the visible part of the annulus: the camera sees the whole top face (elevation 43 deg)
    floor = rfl < p["rf"] - 2.0
    floor &= ~(np.hypot(Xf[:, 0], Xf[:, 1]).reshape(H, W) < 2.0)  # not the center hole
    inv_t = 1.0 / zt.reshape(H, W)
    A = np.c_[rel[rim], np.ones(rim.sum())]
    (a, b), *_ = np.linalg.lstsq(A, inv_t[rim], rcond=None)
    fit_rms = float(np.sqrt(np.mean((A @ [a, b] - inv_t[rim]) ** 2)))
    inv_floor_pred = a * rel[floor] + b
    z_floor_pred = 1.0 / inv_floor_pred
    z_rim_at_floor_px = zt.reshape(H, W)[floor]  # depth the floor pixels would have if the field were not recessed
    # convert the depth excess along each ray to a vertical drop: dz = excess * sin(elevation of the ray)
    el = np.radians(S.describe(cam)["elevation_deg"])
    drop = (z_floor_pred - z_rim_at_floor_px) * np.sin(el)
    corr = float(np.corrcoef(rel[rim], inv_t[rim])[0, 1])
    return dict(model=DEPTH, seconds=round(time.time() - t0, 1), rim_pixels=int(rim.sum()), floor_pixels=int(floor.sum()),
                rim_fit=dict(scale=float(a), shift=float(b), rms_inverse_mm=fit_rms, correlation=round(corr, 3)),
                rel_rim_median=round(float(np.median(rel[rim])), 4), rel_floor_median=round(float(np.median(rel[floor])), 4),
                implied_recess_depth_mm=dict(median=round(float(np.median(drop)), 3),
                                            p16=round(float(np.percentile(drop, 16)), 3),
                                            p84=round(float(np.percentile(drop, 84)), 3))), rel


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    color = S.load()
    H, W = color.shape[:2]
    cam, s = RX.load_cam(HERE / "results" / "p1_calibration.json")
    p = dict(s["shape_mm"])
    U = S.UP
    pts, obj_u4 = S.outline(color)
    classical = cv2.resize(obj_u4.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > 0.5
    model_u4, parts_u4 = model_masks(cam, p, obj_u4.shape, U)
    model = cv2.resize(model_u4.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > 0.5
    res = dict(image_px=[W, H], camera="recon/results/p1_calibration.json (reference solution)")
    res["classical_vs_model"] = dict(iou=round(iou(classical, model), 4), iou_4x=round(iou(obj_u4.astype(bool), model_u4), 4),
                                     boundary=boundary_dist(model, classical))
    sam, info = run_sam(color, cam, p)
    res["sam2"] = info
    res["sam2_vs_classical"] = dict(iou=round(iou(sam, classical), 4), boundary=boundary_dist(sam, classical))
    res["sam2_vs_model"] = dict(iou=round(iou(sam, model), 4), boundary=boundary_dist(model, sam))
    # per part, inside the part's own box (dilated 4 px): IoU of SAM 2 against the model, and of the classical mask
    per = {}
    for k, v in parts_u4.items():
        m = cv2.resize(v.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > 0.5
        ys, xs = np.nonzero(m)
        box = np.zeros_like(m)
        box[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5] = True
        if k != "button":  # the button's box holds parts of the others; for the stem and leads, drop the button's area
            box &= ~(cv2.resize(parts_u4["button"].astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) > 0.5)
        per[k] = dict(model_px=int((m & box).sum()), sam2_iou=round(iou(sam & box, m & box), 4),
                      classical_iou=round(iou(classical & box, m & box), 4),
                      sam2_covers=round(float((m & sam).sum() / max(1, m.sum())), 4))
    res["per_part"] = per
    depth_mm = RX.floor_depth(cv2.cvtColor(color, cv2.COLOR_BGR2GRAY).astype(np.float32), cam, p["rf"])
    dres, rel = run_depth(color, cam, p, depth_mm)
    dres["photometric_floor_depth_mm"] = round(depth_mm, 3)
    res["depth_anything_v2"] = dres
    vis = color.copy()
    for m, col in ((classical, (255, 0, 0)), (sam, (0, 200, 0)), (model, (0, 0, 255))):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(vis, cs, -1, col, 1)
    cv2.imwrite(str(OUT / "seg_overlay.png"), cv2.resize(vis, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    rv = (rel - rel.min()) / (np.ptp(rel) + 1e-9)
    cv2.imwrite(str(OUT / "depth_anything.png"), (255 * rv).astype(np.uint8))
    np.save(OUT / "sam2_mask.npy", sam)
    (HERE / "results" / "p1_segmentation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
