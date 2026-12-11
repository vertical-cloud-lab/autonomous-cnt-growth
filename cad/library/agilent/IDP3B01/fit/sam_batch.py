"""Batch SAM 2.1 masks: python sam_batch.py prompts.json outdir ; prompts: {frame: {"pos": [[x,y],...], "neg": [[x,y],...], "box": [x0,y0,x1,y1] or null}}"""
import sys, json, numpy as np, cv2, torch, os
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(4)
P = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
model = build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", "/tmp/tools/sam2/checkpoints/sam2.1_hiera_base_plus.pt", device="cpu")
pred = SAM2ImagePredictor(model)
for f, pr in P.items():
    im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]
    pts = pr.get('pos', []) + pr.get('neg', []); labs = [1] * len(pr.get('pos', [])) + [0] * len(pr.get('neg', []))
    kw = dict(multimask_output=True, point_coords=np.array(pts, float)[None], point_labels=np.array(labs)[None])
    if pr.get('box'): kw['box'] = np.array(pr['box'], float)[None]
    with torch.inference_mode():
        pred.set_image(im); masks, scores, _ = pred.predict(**kw)
    best = None
    for m, s in zip(masks, scores):
        a = (m > 0).mean()
        if 0.05 < a < 0.65 and (best is None or s > best[1]): best = (m > 0, s, a)
    if best is None: best = (masks[int(np.argmax(scores))] > 0, float(scores.max()), 0)
    m = best[0]
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n > 1: m = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    ff = (m * 255).astype(np.uint8); tmp = ff.copy(); cv2.floodFill(tmp, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 128); m = tmp != 128
    name = os.path.basename(f).rsplit('.', 1)[0]
    cv2.imwrite(f'{out}/{name}_mask.png', (m * 255).astype(np.uint8))
    print(name, 'score %.3f area %.3f' % (best[1], m.mean()))
