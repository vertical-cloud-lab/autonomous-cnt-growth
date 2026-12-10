"""Project the CAD into the bench SfM views and compare with SAM 2.1 masks: IoU and contour error per view."""
import sys, json, time
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2, pycolmap
from PIL import Image
import val_pose as P
from sam2_seg import segment

MESH = np.load("/tmp/val/model_mesh.npz")
GROUPS = {"unit": ["cover", "window_panel", "plate", "base", "plug_4way", "plug_5way", "device_screws", "cover_screw"],
          "housing": ["cover", "window_panel", "cover_screw"], "window": ["window_panel"]}
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
IMG = "/tmp/sfm/front_on/images"
by_name = {im.name: im for im in rec.images.values()}


def project(im, Vw):
    cam = rec.cameras[im.camera_id]; T = im.cam_from_world(); R = T.rotation.matrix(); t = T.translation
    Xc = Vw @ R.T + t
    uv = np.array(cam.img_from_cam(Xc)).reshape(-1, 2)
    return uv, Xc[:, 2]


def raster(im, parts, shape, kw):
    m = np.zeros(shape, np.uint8)
    for p in parts:
        V, F = MESH[p + "_V"], MESH[p + "_F"]
        uv, z = project(im, P.to_world(V, **kw))
        tri = np.round(uv[F] * 16 - 8).astype(np.int32)       # pixel centers at integer coords (colmap: +0.5)
        ok = (z[F] > 0).all(1)
        for t in tri[ok]:
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool)


def contour_err(a, b):
    """Mean and RMS symmetric distance (px) between the outer contours of two masks."""
    def edge(m):
        cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cnt, key=cv2.contourArea)[:, 0, :]
        return c
    ea, eb = edge(a), edge(b)
    def dt_of(m):
        img = np.ones(m.shape, np.uint8)
        cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, [max(cnt, key=cv2.contourArea)], -1, 0, 1)
        return cv2.distanceTransform(img, cv2.DIST_L2, 5)
    da, db = dt_of(a), dt_of(b)
    d = np.concatenate([db[ea[:, 1], ea[:, 0]], da[eb[:, 1], eb[:, 0]]])
    return float(d.mean()), float(np.sqrt((d ** 2).mean())), float(np.percentile(d, 95))


def run(names, kw=None, save_masks=True, tag="v0"):
    kw = kw or {}
    rows = []
    for nm in names:
        im = by_name[nm]
        img = Image.open(f"{IMG}/{nm}").convert("RGB"); H, W = img.size[1], img.size[0]
        row = {"view": nm}
        for g, parts in GROUPS.items():
            mm = raster(im, parts, (H, W), kw)
            ys, xs = np.where(mm)
            if len(xs) == 0:
                continue
            pad = 0.04 * max(np.ptp(xs), np.ptp(ys))
            box = [max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, W - 1), min(ys.max() + pad, H - 1)]
            ctr = [float(xs.mean()), float(ys.mean())]
            cache = f"/tmp/val/sam_{g}_{nm}.npy"
            try:
                sm = np.load(cache)
            except FileNotFoundError:
                sm, sc = segment(img, box, [ctr])
                np.save(cache, sm)
            inter = (mm & sm).sum(); uni = (mm | sm).sum()
            iou = inter / uni
            mean, rms, p95 = contour_err(mm, sm)
            row[g] = dict(iou=round(float(iou), 4), contour_mean_px=round(mean, 2), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1),
                          model_px=int(mm.sum()), sam_px=int(sm.sum()))
            if save_masks:
                np.save(f"/tmp/val/model_{tag}_{g}_{nm}.npy", mm)
        rows.append(row)
        print(nm, {g: (row[g]["iou"], row[g]["contour_rms_px"]) for g in GROUPS if g in row}, flush=True)
    return rows


if __name__ == "__main__":
    names = sys.argv[1:] or ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg",
                             "t007.233.jpg", "t008.533.jpg", "t009.600.jpg", "t010.067.jpg"]
    t = time.time()
    rows = run(names)
    json.dump(rows, open("/tmp/val/val_v0.json", "w"), indent=1)
    print("time", round(time.time() - t, 1))
