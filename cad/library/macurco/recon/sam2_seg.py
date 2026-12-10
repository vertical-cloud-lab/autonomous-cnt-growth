"""SAM 2.1 (hiera-small, CPU, transformers) masks from a box (+ optional positive points).
Library use: masks = segment(pil_image, box, points)"""
import numpy as np, torch
from transformers import Sam2Model, Sam2Processor
torch.set_num_threads(4)
_P = _M = None
def _load():
    global _P, _M
    if _M is None:
        _P = Sam2Processor.from_pretrained("facebook/sam2.1-hiera-small"); _M = Sam2Model.from_pretrained("facebook/sam2.1-hiera-small").eval()
    return _P, _M
def segment(img, box, points=None, neg=None):
    P, M = _load()
    kw = dict(images=img, input_boxes=[[list(map(float, box))]], return_tensors="pt")
    if points:
        pts = list(points) + list(neg or []); lab = [1] * len(points) + [0] * len(neg or [])
        kw.update(input_points=[[[list(map(float, p)) for p in pts]]], input_labels=[[lab]])
    inp = P(**kw)
    with torch.no_grad():
        out = M(**inp, multimask_output=False)
    m = P.post_process_masks(out.pred_masks, inp["original_sizes"])[0]
    return m[0, 0].numpy().astype(bool), float(out.iou_scores[0, 0, 0])
