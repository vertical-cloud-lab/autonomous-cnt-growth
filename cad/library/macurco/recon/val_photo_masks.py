import sys, json
sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from PIL import Image
from sam2_seg import segment
P = {  # name: (unit box, housing box, housing positives, housing negatives (plate))
 "2019_03_gd-6.jpg": ([90, 0, 365, 338], [100, 0, 358, 338], [(228, 150), (238, 110), (230, 280)], [(100, 170), (356, 170)]),
 "2018_07_ox-6.jpg": ([90, 0, 365, 338], [100, 0, 358, 338], [(228, 150), (238, 110), (230, 280)], [(100, 170), (356, 170)]),
 "2019_03_h3-4-view-2.jpg": ([85, 0, 385, 338], [85, 0, 350, 338], [(200, 120), (200, 280), (320, 150)], [(368, 120), (368, 260)]),
 "2018_07_h3-4-view.jpg": ([85, 0, 385, 338], [85, 0, 350, 338], [(200, 120), (200, 280), (320, 150)], [(368, 120), (368, 260)]),
 "2018_07_GD-6-Side-View-UL-Listing-1.jpg": ([160, 10, 325, 338], [205, 15, 322, 330], [(260, 120), (280, 250)], [(175, 170), (190, 60)]),
 "2018_07_label-view.jpg": ([150, 5, 322, 338], [200, 10, 320, 335], [(250, 120), (260, 250)], [(165, 170), (180, 60)]),
 "2019_03_rear-view.jpg": ([75, 0, 400, 338], None, None, None),
 "2018_06_macurco-whitehousing.jpg": ([235, 35, 945, 820], [235, 35, 945, 820], [(500, 400), (850, 400)], []),
 "2018_05_face-view-10.jpg": ([90, 0, 365, 338], [100, 0, 358, 338], [(228, 150), (238, 110), (230, 280)], [(100, 170), (356, 170)]),
 "2018_05_h3-4-view-10.jpg": ([85, 0, 385, 338], [85, 0, 350, 338], [(200, 120), (200, 280), (320, 150)], [(368, 120), (368, 260)]),
}
out = {}
tiles = []
for n, (ub, hb, hp, hn) in P.items():
    im = Image.open("/tmp/src/img/" + n).convert("RGB")
    cx, cy = (ub[0] + ub[2]) / 2, (ub[1] + ub[3]) / 2
    mu, su = segment(im, ub, [(cx, cy)])
    np.save(f"/tmp/photo/unit_{n}.npy", mu)
    res = {"unit_score": round(su, 3)}
    if hb is not None:
        mh, sh = segment(im, hb, hp, hn)
        np.save(f"/tmp/photo/housing_{n}.npy", mh); res["housing_score"] = round(sh, 3)
    else:
        mh = None
    out[n] = res; print(n, res, flush=True)
    a = np.array(im)[:, :, ::-1].copy()
    ov = a.copy(); ov[mu] = (0.5 * ov[mu] + [0, 0, 120]).astype(np.uint8)
    if mh is not None:
        cnt, _ = cv2.findContours(mh.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, (0, 255, 0), 1)
    cnt, _ = cv2.findContours(mu.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, (255, 0, 0), 1)
    tiles.append(cv2.resize(ov, (474, 338)))
rows = [np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]
cv2.imwrite("/tmp/photo/mask_sheet.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
json.dump(out, open("/tmp/photo/mask_scores.json", "w"), indent=1)
