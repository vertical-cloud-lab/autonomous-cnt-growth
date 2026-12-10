import sys, json; sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from PIL import Image
from sam2_seg import segment
res = {}
for nm, wpt, hpt, hbox in (("t007.233", (1240, 660), (1120, 1120), (380, 150, 1700, 1560)),):
    im = cv2.flip(cv2.imread(f"/tmp/work/front_ortho_{nm}.png"), 1); pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    wm, ws = segment(pil, (800, 250, 1650, 1050), points=[wpt])
    hm, hs = segment(pil, hbox, points=[hpt, wpt])
    np.save(f"/tmp/work/ortho_win_{nm}.npy", wm); np.save(f"/tmp/work/ortho_house_{nm}.npy", hm)
    cnt, _ = cv2.findContours(wm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)
    (cx, cy), (w, h), ang = cv2.minAreaRect(c)
    if w > h: w, h, ang = h, w, ang - 90
    print(nm, f"SAM scores win {ws:.3f} house {hs:.3f}; window rect {w*0.1:.2f} x {h*0.1:.2f} mm, angle {ang:.2f} deg, center ({cx:.0f},{cy:.0f})")
    M = cv2.getRotationMatrix2D((cx, cy), ang, 1.0); M[:, 2] += [937 - cx, 700 - cy]
    rim = cv2.warpAffine(im, M, (1874, 1874), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
    rh = cv2.warpAffine(hm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
    rw = cv2.warpAffine(wm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
    cv2.imwrite(f"/tmp/work/front_rect_{nm}.png", rim); np.save(f"/tmp/work/rect_house_{nm}.npy", rh); np.save(f"/tmp/work/rect_win_{nm}.npy", rw)
    ys, xs = np.where(rh); print("  housing mask extents (rotated frame): x %d..%d (%.1f mm), y %d..%d (%.1f mm)" % (xs.min(), xs.max(), (xs.max() - xs.min()) * 0.1, ys.min(), ys.max(), (ys.max() - ys.min()) * 0.1))
    # row-wise widths and column-wise heights through the middle (avoids corners)
    rows = [rh[y].nonzero()[0] for y in range(ys.min(), ys.max())]; widths = np.array([r.max() - r.min() if len(r) else 0 for r in rows])
    cols = [rh[:, x].nonzero()[0] for x in range(xs.min(), xs.max())]; heights = np.array([c.max() - c.min() if len(c) else 0 for c in cols])
    print("  width profile (mm) percentiles 50/90/99:", np.round(np.percentile(widths, [50, 90, 99]) * 0.1, 2), " height profile:", np.round(np.percentile(heights, [50, 90, 99]) * 0.1, 2))
    ov = rim.copy(); ov[rh & ~rw] = (0.6 * ov[rh & ~rw] + 0.4 * np.array([255, 0, 255])).astype(np.uint8); ov[rw] = (0.6 * ov[rw] + 0.4 * np.array([0, 255, 0])).astype(np.uint8)
    cv2.imwrite(f"/tmp/work/front_rect_ov_{nm}.jpg", cv2.resize(ov, (937, 937)))
