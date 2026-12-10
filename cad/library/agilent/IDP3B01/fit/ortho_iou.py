"""Silhouette IoU of the model's orthographic projections against drawing S5215's views (both in mm).
python ortho_iou.py model.stl ../s5215_profiles.json [out.json]"""
import json, sys, numpy as np, cv2, trimesh
stl, prof = sys.argv[1], sys.argv[2]
P = json.load(open(prof))['silhouettes']
m = trimesh.load(stl)
V, F = m.vertices, m.faces
PX = 10.0
views = {  # name: (model axes -> 2D (a, b)), drawing polygon (a, b)
    'side (from +X)': ((1, 2), P['side_yz']),
    'top (from +Z)': ((1, 0), P['top_yx']),
    'exhaust end (from -Y)': ((0, 2), P['exhaust_end_xz']),
    'power end (from +Y)': ((0, 2), P['power_end_xz']),
}
res = {}
for name, ((i, j), poly) in views.items():
    poly = np.array(poly)
    pts2 = V[:, [i, j]]
    lo = np.minimum(pts2.min(0), poly.min(0)) - 2; hi = np.maximum(pts2.max(0), poly.max(0)) + 2
    Wd, Ht = np.ceil((hi - lo) * PX).astype(int)
    def raster_tris():
        img = np.zeros((Ht, Wd), np.uint8)
        q = np.round((pts2 - lo) * PX).astype(np.int32); q[:, 1] = Ht - 1 - q[:, 1]
        for t in q[F]:
            cv2.fillConvexPoly(img, t, 255)
        return img
    a = raster_tris()
    ff = a.copy(); cv2.floodFill(ff, np.zeros((Ht + 2, Wd + 2), np.uint8), (0, 0), 128); a = np.where(ff == 128, 0, 255).astype(np.uint8)   # outer contour, holes filled like the drawing's
    b = np.zeros((Ht, Wd), np.uint8)
    q = np.round((poly - lo) * PX).astype(np.int32); q[:, 1] = Ht - 1 - q[:, 1]
    cv2.fillPoly(b, [q], 255)
    inter = np.logical_and(a > 0, b > 0).sum(); uni = np.logical_or(a > 0, b > 0).sum()
    # boundary distance: model silhouette contour vs drawing contour (mm)
    ca = max(cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
    db = cv2.distanceTransform((255 - cv2.Canny(b, 50, 150)), cv2.DIST_L2, 5) / PX
    d = db[ca[:, 1], ca[:, 0]]
    res[name] = dict(iou=round(inter / uni, 4), contour_mean_mm=round(float(d.mean()), 3), contour_p95_mm=round(float(np.percentile(d, 95)), 3), contour_max_mm=round(float(d.max()), 2))
    over = np.zeros((Ht, Wd, 3), np.uint8); over[..., 1] = a; over[..., 2] = b
    cv2.imwrite(f'/tmp/work/iou_{name.split()[0]}.png', over)
    print(f"{name:24s} IoU {inter / uni:.4f}  contour distance mean {d.mean():.3f} mm, p95 {np.percentile(d, 95):.3f}, max {d.max():.2f}")
json.dump(res, open(sys.argv[3] if len(sys.argv) > 3 else 'ortho_iou.json', 'w'), indent=1)
