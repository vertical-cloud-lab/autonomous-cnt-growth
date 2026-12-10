"""SAM 2.1 (small, CPU) masks from box and point prompts.

Usage: sam_mask.py IMAGE OUTDIR PROMPTS_JSON
PROMPTS_JSON: [{"name": "valve", "box": [x0, y0, x1, y1], "pos": [[x, y]], "neg": [[x, y]]}, ...]
Writes OUTDIR/<name>.png (0/255) and prints the area and the SAM score of each mask.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

img_path, outdir, prompts = sys.argv[1], Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text())
outdir.mkdir(parents=True, exist_ok=True)
torch.set_num_threads(4)
model = build_sam2("configs/sam2.1/sam2.1_hiera_s.yaml", "/tmp/r13/sam/sam2.1_hiera_small.pt", device="cpu")
pred = SAM2ImagePredictor(model)
img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
with torch.inference_mode():
    pred.set_image(img)
    for p in prompts:
        pts, lab = [], []
        for q in p.get("pos", []):
            pts.append(q); lab.append(1)
        for q in p.get("neg", []):
            pts.append(q); lab.append(0)
        kw = {}
        if pts:
            kw["point_coords"] = np.array(pts, float)
            kw["point_labels"] = np.array(lab, int)
        if "box" in p:
            kw["box"] = np.array(p["box"], float)
        masks, scores, _ = pred.predict(multimask_output=p.get("multi", False), **kw)
        k = int(np.argmax(scores))
        m = (masks[k] > 0).astype(np.uint8) * 255
        cv2.imwrite(str(outdir / f"{p['name']}.png"), m)
        print(p["name"], "area", int((m > 0).sum()), "score", round(float(scores[k]), 3))
