"""iou.py for the GSO-1K listing photo (i53) at the camera from fit_i53.py refine; writes /tmp/recon/i53b/iou.json."""
"""Silhouette IoU per view: SAM 2.1 mask of the cell body vs the fitted model's projected silhouette.

SAM 2 is prompted with the model silhouette's bounding box (+4 %), two positive points inside the body
and negative points where attachments would be (cable, lock-up pins, load stem); the highest-scoring of
SAM's three masks is used. Tape (saturated yellow) is ignored in both masks. Also reports the median and
90th-percentile distance between the two outlines."""
import sys, json, numpy as np, cv2, torch
sys.path.insert(0, '/tmp/recon/scripts')
import camfit, tapemask
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(4)
pred = SAM2ImagePredictor.from_pretrained("facebook/sam2.1-hiera-small", device="cpu")
T = np.load('/tmp/recon/work/gso_tris.npz'); V, F = T['V'], T['F']
cams = {'i53': json.load(open('/tmp/recon/i53b/cam_refine.json'))}
views = sys.argv[1].split(',') if len(sys.argv) > 1 else list(cams)
res = {}
L, W, H = 34.29, 22.86, 16.002
def proj(P, c):
    pr, z = camfit.project(np.atleast_2d(np.asarray(P, float)), c['f'], c['cx'], c['cy'], np.array(c['rvec']), np.array(c['tvec']), c.get('k1', 0.0))
    return pr
for v in views:
    c = cams[v]; img = cv2.imread(f'/tmp/recon/src/img/{v}.jpg'); h, w = img.shape[:2]
    pr = proj(V, c)
    M = np.zeros((h, w), np.uint8)
    tri = np.int32(np.round(pr[F] * 8))
    for t in tri:
        cv2.fillConvexPoly(M, t, 1, lineType=cv2.LINE_8, shift=3)
    ys, xs = np.nonzero(M)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); dx, dy = 0.04 * (x1 - x0), 0.04 * (y1 - y0)
    box = np.array([max(0, x0 - dx), max(0, y0 - dy), min(w - 1, x1 + dx), min(h - 1, y1 + dy)])
    pos = proj([[0.3 * L, 0, H], [0.6 * L, 0, H], [0.5 * L, -W / 2, H / 2], [0.5 * L, W / 2, H / 2]], c)
    pos = [p for p in pos if 0 <= p[0] < w and 0 <= p[1] < h and M[int(p[1]), int(p[0])]]
    neg = proj([[-8, -4.1, 3.7], [-15, -4.1, 3.7], [L + 9, -6.35, 8], [L + 9, 6.35, 8], [31.1, 0, H + 7], [31.1, 0, -7]], c)
    neg = [p for p in neg if 0 <= p[0] < w and 0 <= p[1] < h and not M[int(p[1]), int(p[0])]]
    pts = np.array(list(pos) + list(neg), float); lab = np.array([1] * len(pos) + [0] * len(neg))
    with torch.inference_mode():
        pred.set_image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        masks, scores, _ = pred.predict(point_coords=pts, point_labels=lab, box=box, multimask_output=True)
    k = int(np.argmax(scores)); S = masks[k].astype(np.uint8)
    def fill(m):
        cs_, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if not cs_: return m
        big = max(cs_, key=cv2.contourArea)
        f = np.zeros_like(m); cv2.drawContours(f, [big], -1, 1, -1); return f
    S = fill(S); M = fill(M)
    ign = tapemask.tape_mask(f'/tmp/recon/src/img/{v}.jpg') if v in ('i02', 'i04') else np.zeros_like(S)
    keep = ign == 0
    inter = np.sum((S > 0) & (M > 0) & keep); uni = np.sum(((S > 0) | (M > 0)) & keep)
    iou = inter / uni
    # outline distances (SAM outline to model outline), excluding ignored pixels
    cm, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cs, _ = cv2.findContours(S, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    em = np.zeros_like(M); cv2.drawContours(em, cm, -1, 1, 1)
    dtm = cv2.distanceTransform((em == 0).astype(np.uint8), cv2.DIST_L2, 5)
    ps = np.concatenate([q.reshape(-1, 2) for q in cs]) if cs else np.zeros((0, 2), int)
    ps = ps[keep[ps[:, 1], ps[:, 0]]]
    dd = dtm[ps[:, 1], ps[:, 0]]
    scale = c['f'] / float(np.linalg.norm(c['tvec']))  # px per mm at the object
    res[v] = dict(iou=float(iou), sam_score=float(scores[k]), outline_med_px=float(np.median(dd)), outline_p90_px=float(np.percentile(dd, 90)),
                  px_per_mm=float(scale), body_px=int(M.sum()))
    print(f"{v}: IoU {iou:.4f} (SAM score {scores[k]:.3f}), outline median {np.median(dd):.2f} px, p90 {np.percentile(dd, 90):.2f} px, {scale:.1f} px/mm, body {M.sum()} px")
    ov = img.copy()
    ov[(S > 0) & (M == 0)] = (0.5 * ov[(S > 0) & (M == 0)] + [0, 0, 127]).astype(np.uint8)
    ov[(M > 0) & (S == 0)] = (0.5 * ov[(M > 0) & (S == 0)] + [127, 0, 0]).astype(np.uint8)
    cv2.drawContours(ov, cm, -1, (0, 255, 0), 1); cv2.drawContours(ov, cs, -1, (255, 0, 255), 1)
    for p in pos: cv2.circle(ov, tuple(np.int32(p)), 5, (0, 255, 0), -1)
    for p in neg: cv2.circle(ov, tuple(np.int32(p)), 5, (0, 0, 255), -1)
    cv2.imwrite(f'/tmp/recon/i53b/iou_{v}.png', ov)
try:
    old = json.load(open('/tmp/recon/views/iou.json'))
except Exception:
    old = {}
old.update(res); json.dump(res, open('/tmp/recon/i53b/iou.json', 'w'), indent=1)
