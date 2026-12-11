import sys, json
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
import val_validate as V
import val_pose as P
names = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg", "t007.233.jpg", "t008.533.jpg", "t009.600.jpg", "t010.067.jpg"]
ZF = 55.4
HOUSING = ["cover", "window_panel", "cover_screw"]
BACK = ["plate", "base", "plug_4way", "plug_5way", "device_screws"]
def verts(part, dh, pr):
    Vv = V.MESH[part + "_V"].copy()
    if part in HOUSING:
        Vv[:, 2] = ZF - (ZF - Vv[:, 2]) * dh / 39.5
    else:   # plate side: housing back moves to ZF - dh; plate depth scaled to pr
        zb = 15.9
        z = Vv[:, 2]
        z_new = np.where(z <= zb, (ZF - dh) - (zb - z) * pr / 15.9, (ZF - dh) + (z - zb))
        Vv[:, 2] = z_new
    return Vv
def raster(im, parts, shape, dh, pr):
    m = np.zeros(shape, np.uint8)
    for p in parts:
        uv, z = V.project(im, P.to_world(verts(p, dh, pr)))
        F = V.MESH[p + "_F"]; tri = np.round(uv[F] * 16 - 8).astype(np.int32); ok = (z[F] > 0).all(1)
        for t in tri[ok]:
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool)
sams = {(g, nm): np.load(f"/tmp/val/sam_{g}_{nm}.npy") for g in ("unit", "housing") for nm in names}
shape = sams[("unit", names[0])].shape
def score(g, dh, pr, nms):
    parts = HOUSING if g == "housing" else HOUSING + BACK
    ious = []
    for nm in nms:
        mm = raster(V.by_name[nm], parts, shape, dh, pr); sm = sams[(g, nm)]
        ious.append((mm & sm).sum() / (mm | sm).sum())
    return np.array(ious)
if __name__ == "__main__":
    nms = names[:8]
    print("housing depth sweep (housing IoU, mean over 8 views)")
    for dh in np.arange(34.0, 41.6, 1.0):
        s = score("housing", dh, 15.9, nms); print(f"  dh {dh:5.1f}: {s.mean():.4f}  min {s.min():.4f}", flush=True)
