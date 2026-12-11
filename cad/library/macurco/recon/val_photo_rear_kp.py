"""Rear photo: joint fit on the silhouette + the plate opening's corners; plugs and keyhole held out."""
import sys, json
sys.path.insert(0, "/tmp/photo"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from PIL import Image
import val_photo_fit as F, val_photo_joint as F2
from sam2_seg import segment
n = "2019_03_rear-view.jpg"; g = "unit"
fits = json.load(open("/tmp/photo/fits.json")); th0 = np.array(fits[n]["theta"])
img = cv2.imread("/tmp/src/img/" + n); H, W = img.shape[:2]; obs = F.fill(np.load(f"/tmp/photo/unit_{n}.npy"))
ZB = 15.875
op = np.array([[-26.0, 47.5, ZB], [26.0, 47.5, ZB], [26.0, -47.5, ZB], [-26.0, -47.5, ZB]])   # opening corners (model order tl,tr,br,bl as seen from the front)
uv0, _ = F.project(op, th0, (H, W))
x0, y0 = uv0.min(0) - 8; x1, y1 = uv0.max(0) + 8
pos = [tuple(uv0.mean(0)), tuple(uv0.mean(0) + [0, -40])]
sm, sc = segment(Image.open("/tmp/src/img/" + n).convert("RGB"), [max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)], pos)
np.save("/tmp/photo/opening_rear.npy", sm)
det = F2.corners_from_mask(sm, uv0)
print("opening mask bbox", np.where(sm)[1].min(), np.where(sm)[1].max(), np.where(sm)[0].min(), np.where(sm)[0].max(), "score", round(sc, 3))
print("model opening uv", uv0.round(1).tolist()); print("detected", det.round(1).tolist())
# plugs: green blobs
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
gm = ((hsv[:, :, 0] > 45) & (hsv[:, :, 0] < 90) & (hsv[:, :, 1] > 60) & (hsv[:, :, 2] > 60)).astype(np.uint8)
gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
nl, lab, st, ce = cv2.connectedComponentsWithStats(gm)
blobs = sorted([(st[i, 4], i) for i in range(1, nl)], reverse=True)[:2]
plug_det = {}
for a, i in blobs:
    x, y, w, h = st[i, :4]; ctr = np.array([x + w / 2, y + h / 2])
    plug_det[i] = dict(bbox=[int(x), int(y), int(x + w), int(y + h)], center=ctr.tolist(), area=int(a))
print("green blobs", plug_det)
PL = {"plug_4way": ((2.2, 18.4), (-33.0, -9.5)), "plug_5way": ((-19.0, -2.8), (-33.8, -5.4))}
zb = ZB - 14.0
def plug_uv(th, k):
    (xa, xb), (ya, yb) = PL[k]
    Q = np.array([[xa, ya, zb], [xb, ya, zb], [xb, yb, zb], [xa, yb, zb]]); q, _ = F.project(Q, th, (H, W))
    return q
# keyhole head: dark blob near the projected keyhole head center
def kh_uv(th):
    q, _ = F.project(np.array([[0.0, 17.2, ZB - 3.0 + 0.0]]), th, (H, W)); return q[0]
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# joint fit: silhouette + opening corners
th = F2.joint_fit(obs, g, th0, op, det, [1.0, 1.0, 0.5, 0.2, 0.01, 1.5, 1.5])
full = F.full_mask(th, g, (H, W)); iou = F.iou(full, obs); rms, p95 = F.contour_rms(full, obs)
uv, _ = F.project(op, th, (H, W)); e_op = np.linalg.norm(uv - det, axis=1)
k_mm = float(np.exp(th[4]))
held = {}
for (a, i) in blobs:
    c = np.array(plug_det[i]["center"])
    best = min(PL, key=lambda k: np.linalg.norm(plug_uv(th, k).mean(0) - c))
    q = plug_uv(th, best); bb = plug_det[i]["bbox"]
    held[best + "_center"] = float(np.linalg.norm(q.mean(0) - c))
    held[best + "_size_px"] = [round(float(q[:, 0].max() - q[:, 0].min()), 1), round(float(q[:, 1].max() - q[:, 1].min()), 1), bb[2] - bb[0], bb[3] - bb[1]]
# keyhole: darkest compact blob near the projection
kc = kh_uv(th); r = 25; xa, ya = int(kc[0]) - r, int(kc[1]) - r
crop = gray[ya:ya + 2 * r, xa:xa + 2 * r]
_, dk = cv2.threshold(crop, 45, 255, cv2.THRESH_BINARY_INV)
nl2, lab2, st2, ce2 = cv2.connectedComponentsWithStats(dk)
if nl2 > 1:
    j = 1 + int(np.argmax(st2[1:, 4])); comp = (lab2 == j)
    ys, xs = np.where(comp)
    # head = the round lower part: centroid of the lower 60 % of the blob rows
    ylim = ys.min() + 0.45 * (ys.max() - ys.min()); sel = ys >= ylim
    head = np.array([xs[sel].mean() + xa + 0.5, ys[sel].mean() + ya + 0.5])
    held["keyhole_head"] = float(np.linalg.norm(head - kc)); print("keyhole blob rows", ys.min() + ya, ys.max() + ya, "head", head.round(1), "model", kc.round(1))
out = dict(theta=[round(float(v), 5) for v in th], f_px=round(float(np.exp(th[3])), 1), az_el_roll_deg=[round(float(v), 2) for v in th[:3]], px_per_mm_at_target=round(k_mm, 4),
           iou=round(iou, 4), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1), kp_fit_px={k: round(float(e), 2) for k, e in zip(("op_tl", "op_tr", "op_br", "op_bl"), e_op)},
           kp_heldout_px={k: (round(v, 2) if not isinstance(v, list) else v) for k, v in held.items()})
cen = [v for k, v in held.items() if not isinstance(v, list)]
allp = np.concatenate([e_op, cen])
out["kp_rms_px"] = round(float(np.sqrt((allp ** 2).mean())), 2); out["kp_rms_mm"] = round(out["kp_rms_px"] / k_mm, 2)
out["heldout_rms_mm"] = round(float(np.sqrt(np.mean(np.square(cen)))) / k_mm, 2)
print(json.dumps(out, indent=None))
json.dump(out, open("/tmp/photo/rear_fit.json", "w"), indent=1)
np.save(f"/tmp/photo/full2_{g}_{n}.npy", full)
