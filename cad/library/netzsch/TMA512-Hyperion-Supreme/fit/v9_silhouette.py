"""Silhouette check of the raised and swapped state against V9 (S5 youtu.be/vyrlophdTXE at 0:09).

The model is built in the 'raised_swapped' state (lift p.hoist_travel, carrier turned by the fitted swap angle
about the fitted swivel axis), projected through the V9 pose from fit/v9_hoist.py at each focal length, and
compared with a SAM 2.1 mask of the frame (prompts below, full-resolution pixels). Two layouts: 'video' (the unit
in the frame: second furnace a SiC-type housing mounted like the first; the headline) and 'supreme' (the S1 p.1
render's concentric steel furnace, kept for comparison). This tests the whole raised
layout at once: lift, swivel axis and angle, tower, lift column and both furnaces. It is not independent of
fit/v9_hoist.py (same frame), but that fit used only six edge positions; the silhouette uses every outline pixel.

The frame stays in /tmp (third-party video, not committed); its sha256 is recorded.

Run:  python fit/v9_silhouette.py --frame /tmp/frames/v9/t0009.00.png [--overlay /tmp/work/V9_overlay.png]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import silhouette as S  # noqa: E402
import v9_hoist as V  # noqa: E402

B, F, geom = S.B, S.F, S.geom

SAM = {"box": [1080, 212, 1402, 606],
       "pos": [[1250, 530], [1150, 520], [1350, 520], [1247, 488], [1217, 300], [1217, 262], [1217, 345],
               [1213, 240], [1150, 320], [1140, 280], [1226, 420], [1300, 470]],
       "neg": [[1100, 240], [1290, 250], [1330, 380], [1095, 420], [1385, 300], [1290, 330]],
       "close_px": 5, "fill_holes": True}
ROI = (1075, 1405, 205, 612)   # u0, u1, v0, v1 around the instrument


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--frame", type=Path, default=Path("/tmp/frames/v9/t0009.00.png"))
    ap.add_argument("--overlay", type=Path, default=None)
    a = ap.parse_args(argv)
    p = geom.P()
    img = Image.open(a.frame).convert("RGB")
    rgb = np.array(img)
    h, w = rgb.shape[:2]
    ref, score = S.sam2_mask(rgb, SAM)
    by_config = {}
    for config in ("video", "supreme"):
        by_config[config] = score_config(p, config, rgb, ref, a.overlay if config == "video" else None)
    out = {"source": V.SOURCE, "frame_sha256": hashlib.sha256(a.frame.read_bytes()).hexdigest(),
           "state": "raised_swapped", "lift_mm": p.hoist_travel, "sam2": SAM, "sam2_score": round(score, 3), "roi_uv": ROI,
           "px_per_mm_at_sample_axis": 0.41, "config": "video", "per_focal_length": by_config["video"],
           "render_layout_per_focal_length": by_config["supreme"]}
    (HERE / "v9_silhouette.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


def score_config(p, config, rgb, ref, overlay=None):
    h, w = rgb.shape[:2]
    parts = B.build_parts(p, "raised_swapped", config=config)
    meshes = [S.tess(v.shape) for k, v in parts.items() if not k.startswith("foot_")]
    rows = {}
    for f in V.F_RANGE:
        K, R, rv, tv, C, rms = V.pose(p, f)
        cam = F.Cam(f, R, C, 960.0, 540.0, 0.0)
        model = S.raster(cam, meshes, (w, h))
        pad = 80.0
        floor = S.raster(cam, [S.box_mesh(-p.W / 2 - pad, p.W / 2 + pad, -pad, p.D + pad, -700.0, p.h_foot)], (w, h))
        roi = ~(floor & ~model)
        box = np.zeros((h, w), bool)
        box[ROI[2]:ROI[3], ROI[0]:ROI[1]] = True
        roi &= box
        inter, union = (model & ref & roi).sum(), ((model | ref) & roi).sum()
        d1, d2 = S.outline_dist(model, ref, roi)
        dd = np.concatenate([d1, d2])
        # carrier only (above the deck's top edge in the image): the part the hoist fit is about
        vdeck = int(cam.project(np.array([0.0, 0.0, p.Hb]))[1]) - 3
        top = roi.copy()
        top[vdeck:, :] = False
        ti, tu = (model & ref & top).sum(), ((model | ref) & top).sum()
        rows[int(f)] = {"pose_rms_px": round(rms, 2), "iou": round(float(inter / union), 4),
                        "iou_above_deck": round(float(ti / tu), 4),
                        "outline_mean_px": round(float(np.nanmean(dd)), 2), "outline_p95_px": round(float(np.nanpercentile(dd, 95)), 2),
                        "model_px": int((model & roi).sum()), "ref_px": int((ref & roi).sum())}
        if overlay and f == 2000.0:
            g = rgb.copy()
            g[~roi] = (g[~roi] * 0.5).astype(np.uint8)
            g[model & ~ref & roi] = (0.5 * g[model & ~ref & roi] + 0.5 * np.array([255, 60, 60])).astype(np.uint8)
            g[ref & ~model & roi] = (0.5 * g[ref & ~model & roi] + 0.5 * np.array([60, 120, 255])).astype(np.uint8)
            crop = g[ROI[2]:ROI[3], ROI[0]:ROI[1]]
            Image.fromarray(crop).resize((crop.shape[1] * 2, crop.shape[0] * 2)).save(overlay)
        print(f"{config} f {f:.0f}: IoU {rows[int(f)]['iou']:.3f} (above deck {rows[int(f)]['iou_above_deck']:.3f}), "
              f"outline mean {rows[int(f)]['outline_mean_px']} px, p95 {rows[int(f)]['outline_p95_px']} px")
    return rows


if __name__ == "__main__":
    sys.exit(main())
