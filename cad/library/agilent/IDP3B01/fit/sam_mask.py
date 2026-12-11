"""SAM 2.1 mask of the pump: python sam_mask.py image out.png x0 y0 x1 y1 [pos_x,pos_y ...] [--neg x,y ...]"""
import sys, numpy as np, cv2, torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(4)
img_p, out_p = sys.argv[1], sys.argv[2]
box = np.array([float(v) for v in sys.argv[3:7]])
pts, labs, neg = [], [], False
for a in sys.argv[7:]:
    if a == '--neg': neg = True; continue
    x, y = map(float, a.split(',')); pts.append((x, y)); labs.append(0 if neg else 1)
model = build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", "/tmp/tools/sam2/checkpoints/sam2.1_hiera_base_plus.pt", device="cpu")
pred = SAM2ImagePredictor(model)
im = cv2.cvtColor(cv2.imread(img_p), cv2.COLOR_BGR2RGB)
with torch.inference_mode():
    pred.set_image(im)
    kw = dict(box=box[None, :], multimask_output=True)
    if pts: kw.update(point_coords=np.array(pts)[None], point_labels=np.array(labs)[None])
    masks, scores, _ = pred.predict(**kw)
i = int(np.argmax(scores)); m = masks[i] > 0
# keep the largest component, fill holes
n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
if n > 1:
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = lab == k
ff = (m * 255).astype(np.uint8); h, w = ff.shape
tmp = ff.copy(); cv2.floodFill(tmp, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 128); m = tmp != 128
cv2.imwrite(out_p, (m * 255).astype(np.uint8))
print(out_p, 'score', round(float(scores[i]), 3), 'area', int(m.sum()))
