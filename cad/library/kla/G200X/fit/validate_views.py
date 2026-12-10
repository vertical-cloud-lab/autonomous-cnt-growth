#!/usr/bin/env python3
"""Silhouette IoU of the CAD model (../build.py) against each reference view, through the fitted cameras.

Model mask: every part tessellated and its triangles projected with the view's fitted camera (fit_views.project:
focal, pose, principal point, k1, aspect) and filled. Reference mask: KLA's open render (S1) sits on black, so a
threshold plus hole filling; KLA's closed render (white on white), NSYSU's photo and the video frames use SAM 2.1
(small, through transformers) prompted with a box: the model mask's bounding box grown by 4 %. The best-scoring of
SAM's three masks is taken (by SAM's own score, not by agreement with the model). In the video frames the operator
covers the side of the instrument and the model runs past the frame edges, so there SAM is prompted with points
(positive on the instrument, negative on the operator, monitor and wall; given per frame in validation_prompts.yaml) and the
operator, segmented with a box prompt around the operator (also given per frame), is left out of the IoU.

    python validate_views.py fit_result.yaml annotations.yaml validation_prompts.yaml validation.yaml [--side /tmp/dir]

validation_prompts.yaml maps view names to local image paths (third-party: never committed) and SAM prompts.
Side-by-sides (--side) show the third-party image: write them to /tmp only.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import fit_views as fv  # noqa: E402

_TRIS = {}


def model_tris(config, lid_deg):
    key = (config, round(lid_deg, 2))
    if key not in _TRIS:
        import build
        tris = []
        for name, p in build.build_parts(config, lid_deg).items():
            vs, ts = p.solid.val().tessellate(1.0, 0.3)
            V = np.array([[v.x, v.y, v.z] for v in vs]); T = np.array(ts)
            if len(T):
                tris.append(V[T])
        _TRIS[key] = np.concatenate(tris)
    return _TRIS[key]


def model_mask(view, res, shape):
    import cv2
    rv = res["views"][view]
    cam = dict(f=rv["f_px"][0], r=np.array(rv["r"]), t=np.array(rv["t"]), cx=rv["cx"], cy=rv["cy"], k1=rv["k1"],
               asp=(rv.get("asp") or [1.0])[0])
    lid = rv["lid_deg"][0]
    T = model_tris("open" if lid else "closed", lid)
    uv, z = fv.project(T.reshape(-1, 3), cam)
    uv = uv.reshape(-1, 3, 2)
    m = np.zeros(shape, np.uint8)
    good = (z.reshape(-1, 3) > 0).all(1)
    # one fill per triangle: fillPoly over a list uses the even-odd rule, which punches holes where triangles overlap
    for t in np.round(uv[good] * 4).astype(np.int32):
        cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=2)
    return m.astype(bool), cam


def fill_holes(m):
    """Fill enclosed holes only: flood the background from a zero border, so background regions cut off from the
    image corner by an object that touches the frame edges are not mistaken for holes."""
    import cv2
    m = np.pad(m.astype(np.uint8), 1)
    h, w = m.shape
    ff = m.copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 1)
    return (m | (1 - ff)).astype(bool)[1:-1, 1:-1]


def ref_threshold_black(img):
    import cv2
    g = img.max(2)
    m = (g > 12).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return fill_holes(lab == k)


_SAM = None


def ref_sam(img_rgb, box=None, pos=(), neg=()):
    """SAM 2.1 small mask from a box prompt, or from positive and negative points (single-mask output)."""
    global _SAM
    import torch
    from transformers import Sam2Model, Sam2Processor
    if _SAM is None:
        _SAM = (Sam2Model.from_pretrained("facebook/sam2.1-hiera-small").eval(),
                Sam2Processor.from_pretrained("facebook/sam2.1-hiera-small"))
    model, proc = _SAM
    if box is not None:
        inp = proc(images=img_rgb, input_boxes=[[[float(b) for b in box]]], return_tensors="pt")
        multi = True
    else:
        pts = [[float(x), float(y)] for x, y in list(pos) + list(neg)]
        lab = [1] * len(pos) + [0] * len(neg)
        inp = proc(images=img_rgb, input_points=[[pts]], input_labels=[[lab]], return_tensors="pt")
        multi = False
    with torch.no_grad():
        out = model(**inp, multimask_output=multi)
    masks = proc.post_process_masks(out.pred_masks, inp["original_sizes"])[0][0]   # (k, H, W)
    scores = out.iou_scores[0, 0].numpy()
    k = int(np.argmax(scores))
    return fill_holes(masks[k].numpy() > 0), float(scores[k])


def boundary_dist(a, b, valid=None):
    """Mean and 95th-percentile distance between the two outlines (both directions), counting only outline pixels
    inside `valid` (the region less a margin around what was masked out, whose border is not an object edge)."""
    import cv2
    def edge(m):
        m = m.astype(np.uint8); return (m - cv2.erode(m, np.ones((3, 3), np.uint8))).astype(bool)
    ea, eb = edge(a), edge(b)
    if not ea.any() or not eb.any():
        return (float("nan"),) * 5
    ca, cb = (ea & valid, eb & valid) if valid is not None else (ea, eb)
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)[ca]
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)[cb]
    d = np.concatenate([da, db])
    return (float(np.median(d)), float(d.mean()), float(np.percentile(d, 95)),
            float(np.median(da)) if len(da) else float("nan"), float(np.percentile(da, 95)) if len(da) else float("nan"))


def main():
    import cv2
    ap = argparse.ArgumentParser()
    ap.add_argument("result"); ap.add_argument("annotations"); ap.add_argument("images"); ap.add_argument("out")
    ap.add_argument("--side", default="")
    ap.add_argument("--cols", default="", help="view:xmax,... column limits (occluder on the right)")
    a = ap.parse_args()
    res = yaml.safe_load(open(a.result)); imgs = yaml.safe_load(open(a.images))
    cols = {kv.split(":")[0]: int(kv.split(":")[1]) for kv in a.cols.split(",") if kv}
    out = {}
    for view, spec in imgs.items():
        spec = spec if isinstance(spec, dict) else {"path": spec}
        img = cv2.imread(spec["path"]); h, w = img.shape[:2]
        mm, cam = model_mask(view, res, (h, w))
        occl = None
        if view == "S1":
            rm, how = ref_threshold_black(img), "threshold on black"
            score = None
        elif "pos" in spec:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            rm, score = ref_sam(rgb, pos=spec["pos"], neg=spec.get("neg", ()))
            how = f"SAM 2.1 small, {len(spec['pos'])} positive and {len(spec.get('neg', ()))} negative points"
            if "occluder" in spec:      # box prompt around the person (points alone pull in the wall behind the operator)
                occl, _ = ref_sam(rgb, box=spec["occluder"]["box"])
                occl = cv2.dilate(occl.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
        else:
            ys, xs = np.nonzero(mm)
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            gx, gy = 0.04 * (x1 - x0), 0.04 * (y1 - y0)
            box = [max(0, x0 - gx), max(0, y0 - gy), min(w - 1, x1 + gx), min(h - 1, y1 + gy)]
            rm, score = ref_sam(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box)
            how = "SAM 2.1 small, box prompt"
        region = np.ones((h, w), bool)
        if view in cols:
            region[:, cols[view]:] = False
        if occl is not None:
            region &= ~occl
        A, B = mm & region, rm & region
        iou = float((A & B).sum() / max((A | B).sum(), 1))
        valid = None
        if occl is not None or view in cols:
            valid = cv2.erode(region.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
        med, md, p95, mab, pab = boundary_dist(A, B, valid)
        rec = {"iou": round(iou, 4), "model_to_ref_median_px": round(mab, 2), "model_to_ref_p95_px": round(pab, 2),
               "boundary_median_px": round(med, 2), "boundary_mean_px": round(md, 2), "boundary_p95_px": round(p95, 2),
               "reference_mask": how,
               "region": (f"columns < {cols[view]}" if view in cols else
                          f"whole image less the operator ({100 * occl.mean():.0f} % of the frame: SAM box-prompt mask grown 7 px)"
                          if occl is not None else "whole image")}
        if score is not None:
            rec["sam_score"] = round(score, 3)
        rv = res["views"][view]
        rec["reprojection_rms_px"] = rv["rms_px"]; rec["reprojection_max_px"] = rv["max_px"]
        rec["line_rms_px"] = rv.get("line_rms_px")
        if view == "S1":
            # open-lid region: rows above the projected hinge axis (only the lid is up there)
            import build
            hy, hz = build.P["hinge_axis"]
            uvh, _ = fv.project(np.array([[-406.5, hy, hz], [406.5, hy, hz]]), cam)
            vmax = int(min(uvh[:, 1]))
            lr = np.zeros((h, w), bool); lr[:vmax] = True
            A2, B2 = mm & lr, rm & lr
            rec["open_lid_iou"] = round(float((A2 & B2).sum() / max((A2 | B2).sum(), 1)), 4)
            rec["open_lid_region"] = f"rows above v = {vmax} (the hinge axis)"
            rec["open_lid_height_px"] = {"model": int(np.nonzero(A2.any(1))[0].min()), "reference": int(np.nonzero(B2.any(1))[0].min())}
        out[view] = rec
        print(view, rec, flush=True)
        if a.side:
            vis = img.copy()
            vis[A & ~B] = (0.5 * vis[A & ~B] + [0, 0, 127]).astype(np.uint8)
            vis[B & ~A] = (0.5 * vis[B & ~A] + [127, 0, 0]).astype(np.uint8)
            cnt, _ = cv2.findContours(A.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(vis, cnt, -1, (0, 255, 0), max(1, w // 800))
            Path(a.side).mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(Path(a.side) / f"side_{view}.png"), vis)
    Path(a.out).write_text(yaml.safe_dump(out, sort_keys=False, width=140))


if __name__ == "__main__":
    main()
