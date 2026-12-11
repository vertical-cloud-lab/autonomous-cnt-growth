"""SAM 2.1 silhouettes of the clamp, with prompt correction.
1. Rough mask: pixels that differ from the white backdrop (BGR 255,253,255) by > 20 and are not
   part of the static John Morris overlays (pixels that never change over the 32 views).
2. SAM on a square crop around the part (box + 4 interior points), best of 3 multimask outputs.
3. Correction: every rough-mask blob that SAM left out (> 300 px) gets a positive point, every
   SAM blob far outside the rough mask that is backdrop-colored gets a negative point; re-run
   (up to 2 rounds).
4. Clean-up: union with rough blobs touching the mask (3 px close), fill holes that are small
   (< 400 px) or not backdrop-colored, drop islands < 400 px.
Usage: python segment_sam2.py <pn_dir> <small|large> [views...]"""
import sys, os, json, glob
import numpy as np, cv2, torch
torch.set_num_threads(2)
from transformers import Sam2Model, Sam2Processor

d, size = sys.argv[1], sys.argv[2]
NONEG = os.environ.get("NONEG") == "1"
only = [int(v) for v in sys.argv[3:]]
name = {'small': 'facebook/sam2.1-hiera-small', 'large': 'facebook/sam2.1-hiera-large'}[size]
model = Sam2Model.from_pretrained(name).eval()
proc = Sam2Processor.from_pretrained(name)
files = sorted(glob.glob(os.path.join(d, 'views', 'v*.png')))
outd = os.path.join(d, f'masks2_{size}' + ('_noneg' if NONEG else '')); os.makedirs(outd, exist_ok=True)
G = np.array([cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY) for f in files]).astype(np.float32)
overlay = ((G.std(0) < 4) & (G.mean(0) < 240)).astype(np.uint8)
overlay = cv2.dilate(overlay, np.ones((9, 9), np.uint8))
cv2.imwrite(os.path.join(d, 'overlay_mask.png'), overlay * 255)
del G
BG = np.array([255, 253, 255], np.float32)


def sam(crop, box, pos, neg, multi):
    pts = pos + neg
    lab = [1] * len(pos) + [0] * len(neg)
    inputs = proc(images=crop, input_boxes=[[box]], input_points=[[pts]], input_labels=[[lab]], return_tensors='pt')
    with torch.no_grad():
        out = model(**inputs, multimask_output=multi)
    masks = proc.post_process_masks(out.pred_masks, inputs['original_sizes'])[0][0].numpy()
    return masks, out.iou_scores[0, 0].numpy()


def interior_point(blob):
    dt = cv2.distanceTransform(blob.astype(np.uint8), cv2.DIST_L2, 5)
    yx = np.unravel_index(np.argmax(dt), dt.shape)
    return [float(yx[1]), float(yx[0])], float(dt[yx])


report = {}
for f in files:
    v = int(os.path.basename(f)[1:3])
    if only and v not in only:
        continue
    im = cv2.imread(f); H, W = im.shape[:2]
    dist = np.abs(im.astype(np.float32) - BG).max(2)
    rough = ((dist > 20) & (overlay == 0)).astype(np.uint8)
    rough = cv2.morphologyEx(rough, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(rough, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)))
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 3000]
    rough = (np.isin(lab, keep) & (rough > 0)).astype(np.uint8)
    ys, xs = np.nonzero(rough)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max(x1 - x0, y1 - y0) / 2 + 80
    X0, Y0, X1, Y1 = int(max(0, cx - half)), int(max(0, cy - half)), int(min(W, cx + half)), int(min(H, cy + half))
    crop = cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_BGR2RGB)
    rc = rough[Y0:Y1, X0:X1] > 0
    dc = dist[Y0:Y1, X0:X1]
    box = [float(x0 - X0 - 12), float(y0 - Y0 - 12), float(x1 - X0 + 12), float(y1 - Y0 + 12)]
    dt = cv2.distanceTransform(cv2.morphologyEx(rc.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), cv2.DIST_L2, 5)
    pos, neg = [], []
    for _ in range(4):
        yx = np.unravel_index(np.argmax(dt), dt.shape)
        if dt[yx] < 8: break
        pos.append([float(yx[1]), float(yx[0])])
        cv2.circle(dt, (int(yx[1]), int(yx[0])), int(max(40, dt[yx] * 2)), 0, -1)
    masks, scores = sam(crop, box, pos, neg, True)
    agree = [(masks[k] & rc).sum() / max((masks[k] | rc).sum(), 1) for k in range(len(masks))]
    k = int(np.argmax([0.5 * a + 0.5 * s for a, s in zip(agree, scores)]))
    m = masks[k]; score = float(scores[k]); rounds = 0
    for rnd in range(2):
        added = 0
        miss = (rc & ~m).astype(np.uint8)
        miss = cv2.morphologyEx(miss, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        nb, lb, sb, _ = cv2.connectedComponentsWithStats(miss)
        for i in np.argsort(-sb[1:, cv2.CC_STAT_AREA])[:4] + 1:
            if sb[i, cv2.CC_STAT_AREA] > 300:
                p, r = interior_point(lb == i)
                if r >= 4: pos.append(p); added += 1
        extra = (m & ~cv2.dilate(rc.astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool) & (dc < 6)).astype(np.uint8)
        nb, lb, sb, _ = cv2.connectedComponentsWithStats(extra)
        for i in np.argsort(-sb[1:, cv2.CC_STAT_AREA])[:3] + 1:
            if sb[i, cv2.CC_STAT_AREA] > 800 and not NONEG:
                p, r = interior_point(lb == i)
                if r >= 6: neg.append(p); added += 1
        if not added: break
        masks, scores = sam(crop, box, pos, neg, False)
        m = masks[0]; score = float(scores[0]); rounds += 1
    sam_only = m.copy()
    # clean-up
    mm = m.astype(np.uint8)
    nr, lr, sr, _ = cv2.connectedComponentsWithStats(rc.astype(np.uint8))
    touch = np.unique(lr[cv2.dilate(mm, np.ones((5, 5), np.uint8)) > 0]); touch = touch[touch > 0]
    mm = (mm | np.isin(lr, touch).astype(np.uint8))
    mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    inv = (1 - mm).astype(np.uint8)
    nh, lh, sh, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    border = set(np.unique(np.concatenate([lh[0], lh[-1], lh[:, 0], lh[:, -1]])))
    filled_holes = 0
    for i in range(1, nh):
        if i in border: continue
        area = sh[i, cv2.CC_STAT_AREA]
        bgcol = float(np.median(dc[lh == i]))
        if area < 400 or bgcol > 12:
            mm[lh == i] = 1; filled_holes += 1
    ni, li, si, _ = cv2.connectedComponentsWithStats(mm)
    if ni > 2:
        big = 1 + int(np.argmax(si[1:, cv2.CC_STAT_AREA]))
        for i in range(1, ni):
            if i != big and si[i, cv2.CC_STAT_AREA] < 400: mm[li == i] = 0
    full = np.zeros((H, W), np.uint8); full[Y0:Y1, X0:X1] = mm * 255
    cv2.imwrite(os.path.join(outd, f'v{v:02d}.png'), full)
    fs = np.zeros((H, W), np.uint8); fs[Y0:Y1, X0:X1] = sam_only.astype(np.uint8) * 255
    cv2.imwrite(os.path.join(outd, f'sam_v{v:02d}.png'), fs)
    changed = int(((mm > 0) ^ sam_only).sum())
    report[v] = {'crop': [X0, Y0, X1, Y1], 'box': box, 'pos': pos, 'neg': neg, 'rounds': rounds,
                 'score': round(score, 3), 'iou_sam_vs_rough': round(float((sam_only & rc).sum() / max((sam_only | rc).sum(), 1)), 3),
                 'cleanup_changed_px': changed, 'filled_holes': filled_holes, 'area': int(mm.sum())}
    print(v, 'score', report[v]['score'], 'rounds', rounds, 'npos', len(pos), 'nneg', len(neg),
          'iou_vs_rough', report[v]['iou_sam_vs_rough'], 'cleanup_px', changed, flush=True)
old = {}
rp = os.path.join(outd, 'report.json')
if os.path.exists(rp): old = json.load(open(rp))
old.update({str(k): v for k, v in report.items()})
json.dump(old, open(rp, 'w'), indent=1)
