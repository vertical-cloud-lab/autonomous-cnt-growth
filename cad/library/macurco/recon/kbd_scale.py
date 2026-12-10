import json, sys; sys.path.insert(0, "/tmp/work")
import numpy as np, pycolmap, cv2
from ortho import ortho
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
pl = json.load(open("/tmp/work/planes.json"))
# keyboard points: all 3D points seen in t000.000 above image row 460
ref = [i for i in rec.images.values() if i.name == "t000.000.jpg"][0]
K = np.array([rec.points3D[p.point3D_id].xyz for p in ref.points2D if p.has_point3D() and p.xy[1] < 430])
n = np.array(pl["keyboard"]["n"]); d = pl["keyboard"]["d"]
res = np.abs(K @ n + d); keep = K[res < 0.3]; print("keyboard pts", len(K), "near plane", len(keep))
c0 = keep.mean(0); u_, s_, vt = np.linalg.svd(keep - c0); n = vt[2]; d = -n @ c0
e1 = vt[0]; e2 = np.cross(n, e1)
uu = (keep - c0) @ e1; vv = (keep - c0) @ e2; print("extent u", np.round(np.percentile(uu, [2, 98]), 2), "v", np.round(np.percentile(vv, [2, 98]), 2))
out, us, vs = ortho(rec, "/tmp/sfm/front_on/images", "t000.000.jpg", n, d, c0, e1, e2, (-30, 30), (-12, 12), 0.03)
cv2.imwrite("/tmp/work/kbd_ortho.jpg", out); print(out.shape)
json.dump(dict(n=n.tolist(), d=float(d), c0=c0.tolist(), e1=e1.tolist(), e2=e2.tolist(), res=0.03, u0=-30, v0=-12), open("/tmp/work/kbd_frame.json", "w"))
