"""Corner landmarks on MTI's dimension photos: CAD edges projected through the silhouette-fitted camera, refined to
the image's gradient maxima (edgefit.refine, +/-hw px), intersected into corners; reprojection error of the CAD's
corners under the silhouette camera and after a landmark-only refit. usage: lm_dim.py close|open"""
import sys, json, math
import numpy as np, cv2
sys.path.insert(0, "/tmp/work")
import edgefit as ef
import importlib.util
from scipy.optimize import least_squares
spec = importlib.util.spec_from_file_location("fs", "/tmp/val/fitsil.py"); fs = importlib.util.module_from_spec(spec); sys.modules["fs"] = fs; spec.loader.exec_module(fs)

view = sys.argv[1]
cfg = fs.VIEWS[view]; r = json.load(open(f"/tmp/val/res_{view}.json"))
P0, G = fs.P0, fs.G
xe, xi = P0.ch_L / 2, P0.ch_L / 2 - P0.endcap_t
yf, yr = G["ch_front"], G["ch_rear"]
T, S, c = G["ch_top"], P0.ch_split, P0.ch_chamfer
bw = P0.base_W / 2
zb0 = G["floor"] + P0.foot_h
zft = G["plate_top"] - P0.plate_lip
ybf = G["base_front"]; ybt = ybf + P0.front_incline_top
# edges: name -> (A, B, group)
E = {
    "topRear": ((-xe, yr, T), (xe, yr, T), "lid"),
    "capL_oT": ((-xe, yr, T), (-xe, yf + c, T), "lid"),
    "capR_oT": ((xe, yr, T), (xe, yf + c, T), "lid"),
    "bevTop": ((-xe, yf + c, T), (xe, yf + c, T), "lid"),
    "bevBot": ((-xe, yf, T - c), (xe, yf, T - c), "lid"),
    "capL_oFu": ((-xe, yf, T - c), (-xe, yf, 0.0), "lid"),
    "capR_oFu": ((xe, yf, T - c), (xe, yf, 0.0), "lid"),
    "capL_iFu": ((-xi, yf, T - c), (-xi, yf, 0.0), "lid"),
    "capR_iFu": ((xi, yf, T - c), (xi, yf, 0.0), "lid"),
    "splitLid": ((-xe, yf, 0.0), (xe, yf, 0.0), "lid"),
    "split": ((-xe, yf, 0.0), (xe, yf, 0.0), "body"),
    "capL_oFl": ((-xe, yf, 0.0), (-xe, yf, -S), "body"),
    "capR_oFl": ((xe, yf, 0.0), (xe, yf, -S), "body"),
    "capL_iFl": ((-xi, yf, 0.0), (-xi, yf, -S), "body"),
    "capR_iFl": ((xi, yf, 0.0), (xi, yf, -S), "body"),
    "bottom": ((-xe, yf, -S), (xe, yf, -S), "body"),
    "baseTop": ((-bw, ybt, zft), (bw, ybt, zft), "body"),
    "baseBot": ((-bw, ybf, zb0), (bw, ybf, zb0), "body"),
    "baseL": ((-bw, ybt, zft), (-bw, ybf, zb0), "body"),
    "baseR": ((bw, ybt, zft), (bw, ybf, zb0), "body"),
}
C = {  # corner: (edge, edge, 3D point, group)
    "L_tr_o": ("capL_oT", "topRear", (-xe, yr, T), "lid"), "R_tr_o": ("capR_oT", "topRear", (xe, yr, T), "lid"),
    "L_tf_o": ("capL_oT", "bevTop", (-xe, yf + c, T), "lid"), "R_tf_o": ("capR_oT", "bevTop", (xe, yf + c, T), "lid"),
    "L_bb_o": ("capL_oFu", "bevBot", (-xe, yf, T - c), "lid"), "R_bb_o": ("capR_oFu", "bevBot", (xe, yf, T - c), "lid"),
    "L_bb_i": ("capL_iFu", "bevBot", (-xi, yf, T - c), "lid"), "R_bb_i": ("capR_iFu", "bevBot", (xi, yf, T - c), "lid"),
    "L_sp_o": ("capL_oFl", "split", (-xe, yf, 0.0), "body"), "R_sp_o": ("capR_oFl", "split", (xe, yf, 0.0), "body"),
    "L_sp_i": ("capL_iFl", "split", (-xi, yf, 0.0), "body"), "R_sp_i": ("capR_iFl", "split", (xi, yf, 0.0), "body"),
    "L_bo_o": ("capL_oFl", "bottom", (-xe, yf, -S), "body"), "R_bo_o": ("capR_oFl", "bottom", (xe, yf, -S), "body"),
    "L_bo_i": ("capL_iFl", "bottom", (-xi, yf, -S), "body"), "R_bo_i": ("capR_iFl", "bottom", (xi, yf, -S), "body"),
    "B_ft_L": ("baseL", "baseTop", (-bw, ybt, zft), "body"), "B_ft_R": ("baseR", "baseTop", (bw, ybt, zft), "body"),
    "B_fb_L": ("baseL", "baseBot", (-bw, ybf, zb0), "body"), "B_fb_R": ("baseR", "baseBot", (bw, ybf, zb0), "body"),
}
od = r["open_deg"]


def place(X, grp):
    X = np.array(X, float)[None, :]
    return fs.rot_lid(X, od)[0] if grp == "lid" else X[0]


rv, tv = np.array(r["rvec"]), np.array(r["tvec"])
K = fs.Kmat(r["f"], r["cx"], r["cy"])
R, _ = cv2.Rodrigues(rv)


def proj(X):
    u, _ = cv2.projectPoints(np.array(X, float).reshape(-1, 3), rv, tv, K, None)
    return u[:, 0, :]


def visible(A, B):  # crude: both endpoints in front of the camera and inside the image
    u = proj([A, B])
    return all(0 <= p[0] < r["W"] and 0 <= p[1] < r["H"] for p in u)


hw = int(sys.argv[2]) if len(sys.argv) > 2 else 20
edges = {}
for k, (A, B, grp) in E.items():
    a, b = place(A, grp), place(B, grp)
    if not visible(a, b):
        continue
    ua, ub = proj([a, b])
    edges[k] = (tuple(ua), tuple(ub), hw)
img = cfg["img"]
L = {}
for k, (a, b, h) in edges.items():
    try:
        res = ef.refine(img, a, b, hw=h, n=60, trim=0.15, sigma=1.5)
        if res is not None and res["n"] >= 12 and res["rms"] < 2.5:
            L[k] = res
    except Exception as e:
        pass
obs, X3 = {}, {}
for k, (e1, e2, Xc, grp) in C.items():
    if e1 in L and e2 in L:
        p = ef.intersect(L[e1], L[e2])
        if p is not None and np.all(np.isfinite(p)):
            obs[k] = np.asarray(p, float); X3[k] = place(Xc, grp)
names = sorted(obs)
Xa = np.array([X3[k] for k in names]); ua = np.array([obs[k] for k in names])
e = np.linalg.norm(proj(Xa) - ua, axis=1)
# drop corners whose refined edges moved far from the prediction (mismatch guard)


def lres(v):   # pose only; f stays at the silhouette fit's value (few, nearly coplanar corners cannot fix f)
    u, _ = cv2.projectPoints(Xa, v[:3], v[3:6], K, None)
    return (u[:, 0, :] - ua).ravel()


sol = least_squares(lres, np.r_[rv, tv], method="lm")
e2 = np.linalg.norm(sol.fun.reshape(-1, 2), axis=1)
px_mm = r["f"] / r["camera_distance_mm"]
out = {"view": view, "hw_px": hw, "n_edges_fitted": len(L), "edges_rms_px": {k: round(float(v["rms"]), 2) for k, v in L.items()},
       "landmarks_px": {k: [round(float(x), 1) for x in obs[k]] for k in names},
       "err_silhouette_camera_px": dict(zip(names, np.round(e, 1).tolist())), "rms_silhouette_camera_px": float(np.sqrt((e ** 2).mean())),
       "err_refit_px": dict(zip(names, np.round(e2, 1).tolist())), "rms_refit_px": float(np.sqrt((e2 ** 2).mean())),
       "refit_f": float(r["f"]), "px_per_mm": px_mm}
json.dump(out, open(f"/tmp/val/lm_{view}.json", "w"), indent=1)
print(view, "edges", len(L), "of", len(edges), "corners", len(names), "rms silhouette cam %.1f px (%.1f mm), refit %.1f px (%.1f mm), refit f %.0f" % (
    out["rms_silhouette_camera_px"], out["rms_silhouette_camera_px"] / px_mm, out["rms_refit_px"], out["rms_refit_px"] / px_mm, out["refit_f"]))
print({k: v for k, v in sorted(out["err_silhouette_camera_px"].items(), key=lambda x: -x[1])})
# overlay (third-party image: /tmp only)
im = cv2.imread(img)
for k, v in L.items():
    p, d = np.array(v["p"]), np.array(v["d"])
    a, b = p - 400 * d, p + 400 * d
    cv2.line(im, tuple(int(x) for x in a), tuple(int(x) for x in b), (0, 200, 0), 1)
pp = proj(Xa)
for k, u, q in zip(names, ua, pp):
    cv2.circle(im, (int(u[0]), int(u[1])), 7, (0, 0, 255), 2)
    cv2.circle(im, (int(q[0]), int(q[1])), 4, (255, 0, 0), -1)
    cv2.putText(im, k, (int(u[0]) + 8, int(u[1]) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
cv2.imwrite(f"/tmp/val/lm_{view}_ov.jpg", im)
