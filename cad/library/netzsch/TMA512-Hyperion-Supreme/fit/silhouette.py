#!/usr/bin/env python3
"""Silhouette check: project the CAD through each view's fitted camera and compare it with that view's outline.

    python fit/silhouette.py --refs /tmp/refs                 # writes fit/silhouette.json
    python fit/silhouette.py --refs /tmp/refs --overlays /tmp/work/sil   # also overlay PNGs (never commit them)

The reference images are third-party (NETZSCH's brochure renders and video frames) and are never committed:
landmarks.yaml names each one by URL and timestamp, or brochure page and image xref, with its sha256, so the
same image can be fetched again and checked. The brochure renders carry their own alpha mask (the maker's
exact outline). The video frames are segmented with SAM 2.1 (hiera-small) from fixed box and point prompts
picked by hand on the image (landmarks.yaml, silhouette.sam2); the outline comes from the image, not the model.

Region of interest: everything except (a) other devices in the frame (roi_x) and (b) the floor zone below the
plinth, where the feet, the renders' soft floor shadow and the animation's floor reflection are. The floor zone
is the projection of a box under the body footprint (80 mm wider all round, from z = -700 mm, the mirror image,
up to the plinth's underside), minus the model above the feet. Reported per view: IoU, and the outline distance
(mean and 95th percentile, both ways), in pixels and in millimeters at the sample axis's depth.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
PART = HERE.parent


def _load(name, file):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


B = _load("netzsch_tma512_build", PART / "build.py")
F = _load("netzsch_tma512_fit", HERE / "fit.py")
geom = B.geom


def camera(cj) -> "F.Cam":
    return F.Cam(cj["f_exact"], F.rodrigues(np.array(cj["rvec"])), np.array(cj["C_exact"]), cj["cx_exact"],
                 cj["cy_exact"], cj["k1_exact"])


def tess(shape, tol=0.3, ang=0.2):
    vs, ts = shape.tessellate(tol, ang)
    return np.array([(v.x, v.y, v.z) for v in vs], float), np.array(ts, int)


def raster(cam, meshes, size, shift=3):
    """Union of all projected triangles, filled at 1/8 px precision."""
    w, h = size
    m = np.zeros((h, w), np.uint8)
    polys = []
    for V, T in meshes:
        if len(T) == 0:
            continue
        uv = cam.project(V)
        q = np.round(uv * (1 << shift)).astype(np.int64)
        tri = q[T]                                           # (n, 3, 2)
        keep = np.all(np.isfinite(uv[T]).reshape(len(T), -1), axis=1)
        tri = tri[keep]
        lim = (1 << shift) * 20000
        tri = np.clip(tri, -lim, lim).astype(np.int32)
        polys += [t.reshape(3, 1, 2) for t in tri]
    for t in polys:   # one at a time: fillPoly on a list XORs overlapping triangles
        cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=shift)
    return m.astype(bool)


def box_mesh(x0, x1, y0, y1, z0, z1):
    V = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    T = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                  [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return V, T


def boundary(mask):
    k = np.ones((3, 3), np.uint8)
    m8 = mask.astype(np.uint8)
    return (m8 - cv2.erode(m8, k)).astype(bool)


def outline_dist(a, b, roi):
    """Distances (px) from a's outline to b's outline and back, inside the region of interest. Outline pixels
    where a mask is cut by the region's own edge are left out (they are not outlines of the object)."""
    edge = cv2.dilate(boundary(roi).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)   # 15 px band
    edge |= ~roi
    edge[:6, :] = edge[-6:, :] = True     # frame edges cut the object: not outlines either
    edge[:, :6] = edge[:, -6:] = True
    ba, bb = boundary(a & roi) & ~edge, boundary(b & roi) & ~edge
    if not ba.any() or not bb.any():
        return np.array([np.nan]), np.array([np.nan])
    dt_b = cv2.distanceTransform((~bb).astype(np.uint8), cv2.DIST_L2, 5)
    dt_a = cv2.distanceTransform((~ba).astype(np.uint8), cv2.DIST_L2, 5)
    return dt_b[ba], dt_a[bb]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


_SAM = {}


def sam2_mask(img_rgb, spec):
    import torch
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor
    if "pred" not in _SAM:
        torch.set_num_threads(4)
        model = build_sam2(spec.get("config", "configs/sam2.1/sam2.1_hiera_s.yaml"),
                           spec.get("checkpoint", "/tmp/models/sam2/sam2.1_hiera_small.pt"), device="cpu")
        _SAM["pred"] = SAM2ImagePredictor(model)
    pred = _SAM["pred"]
    with torch.inference_mode():
        pred.set_image(img_rgb)
        pts = np.array([q for q in spec["pos"]] + [q for q in spec.get("neg", [])], float)
        lab = np.array([1] * len(spec["pos"]) + [0] * len(spec.get("neg", [])))
        masks, scores, _ = pred.predict(point_coords=pts, point_labels=lab, box=np.array(spec["box"], float),
                                        multimask_output=True)
    i = int(np.argmax(scores))
    m = masks[i].astype(bool)
    k = int(spec.get("close_px", 0))
    if k:   # close small gaps (reflections on the stainless parts, edges of the dark plinth)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8)).astype(bool)
    if spec.get("fill_holes"):   # background regions enclosed by the instrument belong to it (screen, bezel)
        inv = (~m).astype(np.uint8)
        n, lab = cv2.connectedComponents(inv, connectivity=4)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
        for j in range(1, n):
            if j not in border:
                m[lab == j] = True
    return m, float(scores[i])


def view_masks(name, view, cam, p, refs: Path):
    s = view["silhouette"]
    w, h = view["size"]
    parts = B.build_parts(p, "closed", h2=s.get("h2", False), config=s.get("config", "supreme"))
    feet = {k for k in parts if k.startswith("foot_")}
    meshes = [tess(v.shape) for k, v in parts.items() if k not in feet]
    model = raster(cam, meshes, (w, h))
    # floor zone: below the plinth's underside, around the footprint (feet, soft shadow, floor reflection)
    pad = 80.0
    floor = raster(cam, [box_mesh(-p.W / 2 - pad, p.W / 2 + pad, -pad, p.D + pad, -700.0, p.h_foot)], (w, h))
    roi = ~(floor & ~model)
    if "roi_x" in s:
        x0, x1 = s["roi_x"]
        cols = np.zeros(w, bool)
        cols[int(x0):int(x1)] = True
        roi &= cols[None, :]
    f = refs / s["file"]
    img = Image.open(f)
    if s["kind"] == "alpha":
        ref = np.array(img)[..., 3] > s.get("alpha_threshold", 160)
        score = None
    elif s["kind"] == "sam2":
        ref, score = sam2_mask(np.array(img.convert("RGB")), s["sam2"])
    else:
        raise ValueError(s["kind"])
    return model, ref, roi, f, score, np.array(img.convert("RGB"))


def overlay(rgb, model, ref, roi, path: Path, title: str):
    g = cv2.cvtColor(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
    g = (0.55 * g + 0.45 * 255).astype(np.uint8)
    g[~roi] = (g[~roi] * 0.6).astype(np.uint8)
    only_m, only_r = model & ~ref & roi, ref & ~model & roi
    g[only_m] = (0.5 * g[only_m] + 0.5 * np.array([230, 60, 60])).astype(np.uint8)
    g[only_r] = (0.5 * g[only_r] + 0.5 * np.array([40, 110, 230])).astype(np.uint8)
    k = np.ones((2, 2), np.uint8)
    g[cv2.dilate(boundary(model).astype(np.uint8), k).astype(bool)] = (200, 0, 0)
    g[cv2.dilate(boundary(ref).astype(np.uint8), k).astype(bool)] = (0, 70, 200)
    im = Image.fromarray(g)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 22], fill=(255, 255, 255))
    d.text((6, 5), title + "   red: model only   blue: reference only", fill=(0, 0, 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--refs", type=Path, required=True, help="folder with the reference images (never committed)")
    ap.add_argument("--landmarks", type=Path, default=HERE / "landmarks.yaml")
    ap.add_argument("--fit", type=Path, default=HERE / "fit_result.json")
    ap.add_argument("--out", type=Path, default=HERE / "silhouette.json")
    ap.add_argument("--overlays", type=Path, default=None)
    ap.add_argument("--views", nargs="*", default=None)
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(a.landmarks.read_text())
    fit = json.loads(a.fit.read_text())
    p = geom.P()
    out = {}
    for name in (a.views or [n for n in fit["cameras"] if "silhouette" in cfg["views"][n]]):
        view = cfg["views"][name]
        cam = camera(fit["cameras"][name])
        model, ref, roi, f, score, rgb = view_masks(name, view, cam, p, a.refs)
        inter, union = (model & ref & roi).sum(), ((model | ref) & roi).sum()
        iou = inter / union
        d1, d2 = outline_dist(model, ref, roi)
        Xc = cam.R @ (np.array([p.xs, p.ys, p.Hb]) - cam.C)
        px_per_mm = cam.f / Xc[2]
        both = np.concatenate([d1, d2])
        sha = sha256(f)
        want = view["silhouette"].get("sha256")
        out[name] = {
            "source": view["source"], "reference": view["silhouette"]["kind"],
            "config": view["silhouette"].get("config", "supreme"), "h2": view["silhouette"].get("h2", False),
            "iou": round(float(iou), 4),
            "outline_mean_px": round(float(np.mean(both)), 2), "outline_p95_px": round(float(np.percentile(both, 95)), 2),
            "model_to_ref_p95_px": round(float(np.percentile(d1, 95)), 2),
            "ref_to_model_p95_px": round(float(np.percentile(d2, 95)), 2),
            "px_per_mm_at_sample_axis": round(float(px_per_mm), 3),
            "outline_mean_mm": round(float(np.mean(both) / px_per_mm), 2),
            "outline_p95_mm": round(float(np.percentile(both, 95) / px_per_mm), 2),
            "roi_px": int(roi.sum()), "model_px": int((model & roi).sum()), "ref_px": int((ref & roi).sum()),
            "sam2_score": None if score is None else round(score, 3),
            "reference_sha256": sha, "sha256_matches_landmarks": (want == sha) if want else None,
        }
        r = out[name]
        print(f"{name}: IoU {r['iou']:.4f}  outline mean {r['outline_mean_px']} px p95 {r['outline_p95_px']} px "
              f"({r['outline_mean_mm']} / {r['outline_p95_mm']} mm)  sam2 {r['sam2_score']}")
        if a.overlays:
            overlay(rgb, model, ref, roi, a.overlays / f"{name}_overlay.png", f"{name}  IoU {iou:.3f}")
            Image.fromarray((ref * 255).astype(np.uint8)).save(a.overlays / f"{name}_refmask.png")
    a.out.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
