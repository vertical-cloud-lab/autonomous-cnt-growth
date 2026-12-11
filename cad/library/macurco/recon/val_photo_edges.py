"""Per-edge signed silhouette offsets (mm, + = model outside the photo's mask) for each fitted product photo; frame-edge
pixels (crops) are skipped. Adds edge_offsets_mm to /tmp/photo/photos.json."""
import sys, json
sys.path.insert(0, "/tmp/photo")
import numpy as np, cv2
import val_photo_fit as F
d = json.load(open("/tmp/photo/photos.json"))
for n, r in d.items():
    if "excluded" in r: continue
    g = "housing" if r["mask"].startswith("housing") else "unit"
    obs = F.fill(np.load(f"/tmp/photo/{g}_{n}.npy")); H, W = obs.shape
    full = np.load(f"/tmp/photo/final_{g}_{n}.npy") if r.get("joint_fit") else np.load(f"/tmp/photo/full_{g}_{n}.npy")
    k = (r.get("joint_fit") or r["silhouette_fit"])["px_per_mm_at_target"]
    cnt, _ = cv2.findContours(full.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :]
    s8 = obs.astype(np.uint8); inv = cv2.distanceTransform(1 - s8, cv2.DIST_L2, 5); ins = cv2.distanceTransform(s8, cv2.DIST_L2, 5)
    sd = np.array([inv[y, x] - ins[y, x] for x, y in c])
    keep = (c[:, 0] > 2) & (c[:, 0] < W - 3) & (c[:, 1] > 2) & (c[:, 1] < H - 3)
    ys, xs = np.where(full); cx, cy = xs.mean(), ys.mean(); hw, hh = np.ptp(xs) / 2, np.ptp(ys) / 2
    dx, dy = (c[:, 0] - cx) / hw, (c[:, 1] - cy) / hh
    side = np.where(np.abs(dx) > np.abs(dy), np.where(dx > 0, "right", "left"), np.where(dy > 0, "bottom", "top"))
    r["edge_offsets_mm"] = {s: round(float(np.median(sd[keep & (side == s)])) / k, 2) for s in ("left", "right", "top", "bottom") if (keep & (side == s)).sum() > 15}
    r["edge_offsets_note"] = "image-space sides; medians quantized to about 1 px (0.34-0.39 mm); sides cut by the photo's frame are omitted"
    print(r["photo"], r["edge_offsets_mm"])
json.dump(d, open("/tmp/photo/photos.json", "w"), indent=1)
