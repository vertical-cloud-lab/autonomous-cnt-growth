"""Silhouettes of the probe in video frames with SAM 2.1 (Hiera-L, transformers, CPU).

    python recon/segment_sam2.py frame.png out_mask.png --box x0 y0 x1 y1 --pos x,y ... --neg x,y ...

Prompts (a box plus positive and negative points) are recorded per view in recon/views.yaml. Frames
and masks stay in /tmp (third-party video).
"""
from __future__ import annotations

import argparse

import numpy as np
import torch
from PIL import Image
from transformers import Sam2Model, Sam2Processor

MODEL = "facebook/sam2.1-hiera-large"


def segment(img, box, pos, neg, cache_dir=None):
    proc = Sam2Processor.from_pretrained(MODEL, cache_dir=cache_dir)
    model = Sam2Model.from_pretrained(MODEL, cache_dir=cache_dir).eval()
    pts = [list(p) for p in pos] + [list(p) for p in neg]
    lab = [1] * len(pos) + [0] * len(neg)
    inputs = proc(images=img, input_boxes=[[list(box)]], input_points=[[pts]], input_labels=[[lab]], return_tensors="pt")
    with torch.inference_mode():
        out = model(**inputs, multimask_output=True)
    masks = proc.post_process_masks(out.pred_masks, inputs["original_sizes"])[0]   # (1, 3, H, W)
    scores = out.iou_scores[0, 0].numpy()
    k = int(np.argmax(scores))
    return masks[0, k].numpy().astype(bool), scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--box", nargs=4, type=float, required=True)
    ap.add_argument("--pos", nargs="*", default=[])
    ap.add_argument("--neg", nargs="*", default=[])
    ap.add_argument("--cache-dir", default="/tmp/hf")
    a = ap.parse_args()
    img = Image.open(a.image).convert("RGB")
    pos = [tuple(float(c) for c in p.split(",")) for p in a.pos]
    neg = [tuple(float(c) for c in p.split(",")) for p in a.neg]
    m, s = segment(img, a.box, pos, neg, a.cache_dir)
    Image.fromarray((m * 255).astype(np.uint8)).save(a.out)
    print(a.out, "scores", np.round(s, 3), "area frac", round(float(m.mean()), 4))


if __name__ == "__main__":
    main()
