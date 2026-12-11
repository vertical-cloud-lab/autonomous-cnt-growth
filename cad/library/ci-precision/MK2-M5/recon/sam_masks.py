"""SAM 2.1 (hiera-large) silhouettes of the head in the reference photos, for validate_views.py.

    python sam_masks.py SRC_ROOT annotations/sam_prompts.json OUT_DIR

Each view is segmented part by part (hand-drawn boxes and points in annotations/sam_prompts.json, picked on the
photo, not from the model); the part masks are joined and their interior holes filled. The photos stay in SRC_ROOT
(fetch_sources.py puts them in /tmp/src); the masks are written to OUT_DIR, outside the repo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import Sam2Model, Sam2Processor

MODEL = "facebook/sam2.1-hiera-large"


def fill_holes(m: np.ndarray) -> np.ndarray:
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(m)
    cv2.drawContours(out, cs, -1, 1, thickness=-1)
    return out


def main(src_root: str, prompts: str, out_dir: str, only: str = "") -> None:
    """only: comma-separated views to (re)run, keeping the others' masks and log entries."""
    proc, model = Sam2Processor.from_pretrained(MODEL), Sam2Model.from_pretrained(MODEL).eval()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    P = json.loads(Path(prompts).read_text())
    keep = {v for v in only.split(",") if v}
    log = json.loads((out / "sam_log.json").read_text()) if keep and (out / "sam_log.json").exists() else {}
    for view, v in P.items():
        if keep and view not in keep:
            continue
        img = Image.open(Path(src_root) / v["image"]).convert("RGB")
        full = np.zeros((v["H"], v["W"]), np.uint8)
        log[view] = {}
        for part, q in v["parts"].items():
            pts = q["pos"] + q["neg"]
            inputs = proc(images=img, input_boxes=[[q["box"]]], input_points=[[pts]],
                          input_labels=[[[1] * len(q["pos"]) + [0] * len(q["neg"])]], return_tensors="pt")
            with torch.no_grad():
                o = model(**inputs, multimask_output=True)
            masks = proc.post_process_masks(o.pred_masks.cpu(), inputs["original_sizes"])[0][0].numpy()
            sc = o.iou_scores[0, 0].numpy()
            i = int(np.argmax(sc))
            m = fill_holes(masks[i].astype(np.uint8))
            x0, y0, x1, y1 = q["box"]
            box = np.zeros_like(m)
            box[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4] = 1       # keep each part inside its own box
            full |= m & box
            np.save(out / f"{view}_{part}_mask.npy", m & box)
            log[view][part] = {"score": round(float(sc[i]), 3), "px": int((m & box).sum())}
            print(view, part, log[view][part])
        full = fill_holes(full)
        np.save(out / f"{view}_mask.npy", full)
    (out / "sam_log.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
