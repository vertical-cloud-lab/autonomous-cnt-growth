"""SAM 2 masks for named parts from point/box prompts; saves masks (npz), polygon vertices and an overlay.
usage: samtool.py image.jpg out_prefix prompts.json [crop x0 y0 x1 y1]
prompts.json: {"part": {"pos": [[x,y],...], "neg": [[x,y],...], "box": [x0,y0,x1,y1]}} in full-image px."""
import sys, json, numpy as np, cv2, torch
torch.set_num_threads(4)
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
img_p, out, pr_p = sys.argv[1], sys.argv[2], sys.argv[3]
crop = [int(v) for v in sys.argv[4:8]] if len(sys.argv) >= 8 else None
img = cv2.cvtColor(cv2.imread(img_p), cv2.COLOR_BGR2RGB)
H, W = img.shape[:2]
x0, y0 = (crop[0], crop[1]) if crop else (0, 0)
sub = img[crop[1]:crop[3], crop[0]:crop[2]] if crop else img
model = build_sam2("configs/sam2.1/sam2.1_hiera_b+.yaml", "/tmp/models/sam2/sam2.1_hiera_base_plus.pt", device="cpu")
pred = SAM2ImagePredictor(model)
with torch.inference_mode():
    pred.set_image(sub)
    prompts = json.load(open(pr_p))
    masks, polys = {}, {}
    ov = sub.copy()
    rng = np.random.default_rng(0)
    for name, p in prompts.items():
        pts, lab = [], []
        for q in p.get("pos", []): pts.append([q[0] - x0, q[1] - y0]); lab.append(1)
        for q in p.get("neg", []): pts.append([q[0] - x0, q[1] - y0]); lab.append(0)
        box = np.array([p["box"][0] - x0, p["box"][1] - y0, p["box"][2] - x0, p["box"][3] - y0]) if "box" in p else None
        m, sc, _ = pred.predict(point_coords=np.array(pts, float) if pts else None, point_labels=np.array(lab) if lab else None,
                                box=box, multimask_output=p.get("multi", False))
        k = int(np.argmax(sc)) if p.get("multi", False) else 0
        mk = m[k].astype(np.uint8)
        full = np.zeros((H, W), np.uint8)
        full[y0:y0 + mk.shape[0], x0:x0 + mk.shape[1]] = mk
        masks[name] = full
        cs, _ = cv2.findContours(mk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        eps = p.get("eps", 0.006) * cv2.arcLength(c, True)
        ap = cv2.approxPolyDP(c, eps, True)[:, 0, :]
        polys[name] = (ap + [x0, y0]).tolist()
        col = tuple(int(v) for v in rng.integers(60, 255, 3))
        ov[mk > 0] = (0.55 * ov[mk > 0] + 0.45 * np.array(col)).astype(np.uint8)
        cv2.polylines(ov, [ap.reshape(-1, 1, 2)], True, col, 2)
        for i, (u, v) in enumerate(ap):
            cv2.circle(ov, (int(u), int(v)), 4, (255, 0, 0), -1)
            cv2.putText(ov, f"{name[:6]}{i}", (int(u) + 4, int(v) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 0), 1)
        print(name, "score %.3f" % float(sc[k]), "area", int(mk.sum()), "poly", polys[name])
np.savez_compressed(out + "_masks.npz", **masks)
json.dump(polys, open(out + "_polys.json", "w"))
cv2.imwrite(out + "_overlay.jpg", cv2.cvtColor(ov, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
