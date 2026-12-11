import sys, os, numpy as np, cv2, torch, pycolmap
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
ckpt, labdir, imgdir, outdir = sys.argv[1:5]; recs = sys.argv[5:]
torch.set_num_threads(3); os.makedirs(outdir, exist_ok=True)
names = set()
for rd in recs:
    r = pycolmap.Reconstruction(rd); names |= {im.name for im in r.images.values() if im.has_pose}
pred = SAM2ImagePredictor(build_sam2('configs/sam2.1/sam2.1_hiera_t.yaml', ckpt, device='cpu'))
ious = []
with torch.inference_mode():
    for n in sorted(names):
        L = cv2.imread(os.path.join(labdir, n + '.png'), 0); old = (L == 1)
        if old.sum() < 2000: continue
        ys, xs = np.nonzero(old); box = np.array([xs.min() - 12, ys.min() - 12, xs.max() + 12, ys.max() + 12], np.float32)
        # interior positive point: deepest point of the old mask
        dt = cv2.distanceTransform(old.astype(np.uint8), cv2.DIST_L2, 5); py, px = np.unravel_index(dt.argmax(), dt.shape)
        rest = (L == 2); negs = []
        if rest.sum() > 500:
            dt2 = cv2.distanceTransform(rest.astype(np.uint8), cv2.DIST_L2, 5); qy, qx = np.unravel_index(dt2.argmax(), dt2.shape); negs = [[qx, qy]]
        rgb = cv2.cvtColor(cv2.imread(os.path.join(imgdir, n)), cv2.COLOR_BGR2RGB)
        pred.set_image(rgb)
        pc = np.array([[px, py]] + negs, np.float32); pl = np.array([1] + [0] * len(negs), np.int32)
        m, s, _ = pred.predict(point_coords=pc, point_labels=pl, box=box, multimask_output=False)
        new = m[0] > 0.5
        iou = (new & old).sum() / max((new | old).sum(), 1); ious.append(iou)
        keep = new
        cv2.imwrite(os.path.join(outdir, n + '.new.png'), keep.astype(np.uint8))
        print(n, 'iou', round(float(iou), 3), 'score', round(float(s[0]), 3), flush=True)
print('median iou', np.median(ious), 'n<0.85', int((np.array(ious) <= 0.85).sum()))
