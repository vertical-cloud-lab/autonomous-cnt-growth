"""SAM 2.1 masks of the blue SMPW plug (body and pins) in the turntable frames, prompted by a box and a point
from a color threshold. Writes COLMAP masks (<name>.png, white = keep) and overlays for checking."""
import glob, os, sys, time
import cv2, numpy as np, torch
from transformers import Sam2Model, Sam2Processor
torch.set_num_threads(4)
frames = sorted(glob.glob('/tmp/frames/smpw/f_*.png'))
sel = [f for f in frames if 41 <= int(os.path.basename(f)[2:5]) <= 95]
out = '/tmp/sfm/smpw/plugmasks'; os.makedirs(out, exist_ok=True)
mid = "facebook/sam2.1-hiera-large"
proc = Sam2Processor.from_pretrained(mid); model = Sam2Model.from_pretrained(mid).eval()
t0 = time.time()
for f in sel:
    bgr = cv2.imread(f); rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    blue = ((hsv[..., 0] > 100) & (hsv[..., 0] < 135) & (hsv[..., 1] > 120) & (hsv[..., 2] > 60)).astype(np.uint8)
    blue[:150] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(blue)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    x, y, w, h = st[k, :4]; cx, cy = cen[k]
    e = int(0.75 * max(w, h))                      # pins stick out up to ~0.7 body length
    box = [max(0, x - e), max(0, y - e), min(bgr.shape[1] - 1, x + w + e), min(bgr.shape[0] - 1, y + h + e)]
    inputs = proc(images=rgb, input_points=[[[[float(cx), float(cy)]]]], input_labels=[[[1]]], return_tensors="pt")
    with torch.no_grad():
        o = model(**inputs, multimask_output=True)
    masks = proc.post_process_masks(o.pred_masks, inputs["original_sizes"])[0][0]   # (3, H, W)
    scores = o.iou_scores[0, 0].numpy()
    # prefer the mask that covers the blue body and extends beyond it (pins), but stays local
    best, bs = None, -1
    for i in range(masks.shape[0]):
        m = masks[i].numpy().astype(bool)
        cover = (m & (lab == k)).sum() / max(1, (lab == k).sum())
        area = m.sum(); ratio = area / max(1, (lab == k).sum())
        s = scores[i] + (1.0 if cover > 0.9 else 0) + (0.5 if 1.15 < ratio < 2.6 else 0)
        if s > bs: best, bs = m, s
    m = (best.astype(np.uint8) * 255)
    cv2.imwrite(f"{out}/{os.path.basename(f)}.png", cv2.dilate(m, np.ones((9, 9), np.uint8)))
    ov = bgr.copy(); ov[m == 0] = (ov[m == 0] * 0.35).astype(np.uint8)
    cv2.imwrite(f"/tmp/sfm/smpw/ov_{os.path.basename(f)[:-4]}.jpg", cv2.resize(ov[max(0,y-e):y+h+e, max(0,x-e):x+w+e], None, fx=0.5, fy=0.5))
    print(os.path.basename(f), 'blue', int((lab == k).sum()), 'mask', int(best.sum()), 'score %.3f' % bs, '%.1fs' % (time.time() - t0), flush=True)
