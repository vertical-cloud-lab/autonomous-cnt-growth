"""SAM 2.1 silhouettes of the clamp in each view.
Prompts come from a rough color mask: everything that is not the white backdrop and not the
static John Morris overlays (logo, captions, badges: pixels that never change over the 32 views).
SAM runs on a square crop around the part, so the 1024 px encoder sees it near native resolution.
Usage: python segment_sam.py <pn_dir> <model: small|large> [views...]"""
import sys, os, json, glob
import numpy as np, cv2, torch
torch.set_num_threads(2)
from transformers import Sam2Model, Sam2Processor

d, size = sys.argv[1], sys.argv[2]
only = [int(v) for v in sys.argv[3:]]
name = {'small': 'facebook/sam2.1-hiera-small', 'large': 'facebook/sam2.1-hiera-large'}[size]
model = Sam2Model.from_pretrained(name).eval()
proc = Sam2Processor.from_pretrained(name)
files = sorted(glob.glob(os.path.join(d, 'views', 'v*.png')))
outd = os.path.join(d, f'masks_{size}'); os.makedirs(outd, exist_ok=True)

# static overlay = low temporal std and darker than the backdrop
G = np.array([cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY) for f in files]).astype(np.float32)
std, mean = G.std(0), G.mean(0)
overlay = ((std < 4) & (mean < 240)).astype(np.uint8)
overlay = cv2.dilate(overlay, np.ones((9, 9), np.uint8))
cv2.imwrite(os.path.join(d, 'overlay_mask.png'), overlay * 255)
del G
BG = np.array([255, 253, 255], np.float32)   # backdrop BGR
report = {}
for f in files:
    v = int(os.path.basename(f)[1:3])
    if only and v not in only:
        continue
    im = cv2.imread(f)
    H, W = im.shape[:2]
    dist = np.abs(im.astype(np.float32) - BG).max(2)
    rough = ((dist > 20) & (overlay == 0)).astype(np.uint8)
    rough = cv2.morphologyEx(rough, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(cv2.morphologyEx(rough, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)))
    keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 3000]
    rough = (np.isin(lab, keep) & (rough > 0)).astype(np.uint8)
    ys, xs = np.nonzero(rough)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # square crop with margin
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max(x1 - x0, y1 - y0) / 2 + 80
    X0, Y0 = int(max(0, cx - half)), int(max(0, cy - half))
    X1, Y1 = int(min(W, cx + half)), int(min(H, cy + half))
    crop = cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_BGR2RGB)
    rc = rough[Y0:Y1, X0:X1]
    box = [float(x0 - X0 - 12), float(y0 - Y0 - 12), float(x1 - X0 + 12), float(y1 - Y0 + 12)]
    # positive points: interior maxima of the distance transform of the closed rough mask
    dt = cv2.distanceTransform(cv2.morphologyEx(rc, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), cv2.DIST_L2, 5)
    pts = []
    dtc = dt.copy()
    for _ in range(4):
        yx = np.unravel_index(np.argmax(dtc), dtc.shape)
        if dtc[yx] < 8: break
        pts.append([float(yx[1]), float(yx[0])])
        cv2.circle(dtc, (int(yx[1]), int(yx[0])), int(max(40, dtc[yx] * 2)), 0, -1)
    inputs = proc(images=crop, input_boxes=[[box]], input_points=[[pts]], input_labels=[[[1] * len(pts)]],
                  return_tensors='pt')
    with torch.no_grad():
        out = model(**inputs, multimask_output=True)
    masks = proc.post_process_masks(out.pred_masks, inputs['original_sizes'])[0][0].numpy()  # (3, h, w) bool
    scores = out.iou_scores[0, 0].numpy()
    best, bi = -1, 0
    for k in range(masks.shape[0]):
        m = masks[k]
        inter = (m & (rc > 0)).sum(); uni = (m | (rc > 0)).sum()
        agree = inter / max(uni, 1)
        s = 0.5 * agree + 0.5 * float(scores[k])
        if s > best: best, bi = s, k
    full = np.zeros((H, W), np.uint8)
    full[Y0:Y1, X0:X1] = masks[bi].astype(np.uint8) * 255
    cv2.imwrite(os.path.join(outd, f'v{v:02d}.png'), full)
    m = masks[bi]
    report[v] = {'crop': [X0, Y0, X1, Y1], 'box': box, 'points': pts, 'sam_scores': [round(float(s), 3) for s in scores],
                 'chosen': int(bi), 'iou_vs_rough': round(float((m & (rc > 0)).sum() / max((m | (rc > 0)).sum(), 1)), 3),
                 'area': int(m.sum())}
    print(v, report[v]['sam_scores'], 'chosen', bi, 'iou_vs_rough', report[v]['iou_vs_rough'], flush=True)
old = {}
rp = os.path.join(outd, 'report.json')
if os.path.exists(rp): old = json.load(open(rp))
old.update({str(k): v for k, v in report.items()})
json.dump(old, open(rp, 'w'), indent=1)
