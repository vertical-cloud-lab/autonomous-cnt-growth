"""Shaded model + edges with a posefit2 camera, side by side with the reference.  python overlay2.py model.stl image.png fit2.json out.png [key]"""
import sys, json, numpy as np, cv2, trimesh
stl, image, fitj, out = sys.argv[1:5]; key = sys.argv[5] if len(sys.argv) > 5 else 'joint'
mesh = trimesh.load(stl); V, F, N = mesh.vertices.astype(np.float64), mesh.faces, mesh.face_normals
img = cv2.imread(image); H0, W0 = img.shape[:2]
x = np.array(json.load(open(fitj))[key]['params'])
SS = 3
R = cv2.Rodrigues(x[:3])[0]; t = x[3:6]; f = np.exp(x[6]) * SS
Xc = V @ R.T + t
uv = np.c_[f * Xc[:, 0] / Xc[:, 2] + W0 * SS / 2, f * Xc[:, 1] / Xc[:, 2] + H0 * SS / 2]
E = -R.T @ t; ctr = mesh.triangles_center
vis = ((ctr - E) * N).sum(1) < 0
depth = (ctr @ R.T + t)[:, 2]
order = np.argsort(-depth); order = order[vis[order]]
Lv = np.array([0.4, -0.5, 0.75]); Lv /= np.linalg.norm(Lv)
shade = np.clip(0.25 + 0.75 * np.abs(N @ Lv), 0, 1)
ren = np.zeros((H0 * SS, W0 * SS), np.uint8)
q = np.round(uv * 4).astype(np.int32)
for i in order:
    cv2.fillConvexPoly(ren, q[F[i]], int(40 + 200 * shade[i]), lineType=cv2.LINE_8, shift=2)
ren = cv2.resize(ren, (W0, H0), interpolation=cv2.INTER_AREA)
ed = cv2.Canny(cv2.GaussianBlur(ren, (3, 3), 0), 20, 60)
ov = img.copy(); ov[ed > 0] = (0, 200, 0)
cv2.imwrite(out, np.hstack([ov, cv2.cvtColor(ren, cv2.COLOR_GRAY2BGR)]))
print('wrote', out)
