"""Project the CadQuery reconstruction (build.py plug + pins + a stub of sheath) through each photo's
camera, refine the pose (and f) on the hard silhouette, report IoU, boundary error and keypoint
reprojection error. Overlays stay in /tmp (third-party photos)."""
import sys, json, math, importlib.util
import numpy as np, cv2
from scipy.optimize import minimize
import cadquery as cq

spec = importlib.util.spec_from_file_location('b', sys.argv[1]); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
OUT = sys.argv[2]
VIEWS = json.loads(sys.argv[3])     # [{"cfg":..., "res":..., "ds":...}, ...]

def tess(wp, tol=0.03):
    vs, fs = [], []
    for s in (wp.vals() if hasattr(wp, 'vals') else [wp]):
        v, f = s.tessellate(tol, 0.2)
        off = sum(len(x) for x in vs)
        vs.append(np.array([[p.x, p.y, p.z] for p in v])); fs.append(np.array(f) + off)
    return np.vstack(vs), np.vstack(fs)

body, pins = B.plug()
Vb, Fb = tess(body); Vp, Fp = tess(pins)
FACE = B.PLUG_FACE_Z

def sheath_mesh(ds, length=15.0, n=24):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.stack([ds / 2 * np.cos(a), ds / 2 * np.sin(a)], 1)
    V = np.vstack([np.c_[ring, np.full(n, -length)], np.c_[ring, np.full(n, 0.5)]])
    F = [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return V, np.array(F)

def rodrigues(rv):
    R, _ = cv2.Rodrigues(np.asarray(rv, float)); return R

def render(meshes, R, t, f, cx, cy, shape):
    m = np.zeros(shape, np.uint8)
    for V, F in meshes:
        Xc = V @ R.T + t
        uv = np.stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy], 1)
        tri = np.round(uv[F] * 16).astype(np.int32)
        for tr in tri:
            cv2.fillConvexPoly(m, tr, 1, lineType=cv2.LINE_8, shift=4)
    return m

def bdt(mask):
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    return cv2.distanceTransform((1 - (e > 0)).astype(np.uint8), cv2.DIST_L2, 5), e > 0

report = []
for v in VIEWS:
    cfg = json.load(open(v["cfg"])); res = json.load(open(v["res"]))
    img = cv2.imread(cfg["image"]); x0, y0, x1, y1 = cfg["roi"]
    obs = (img.min(2) < cfg.get("white_thr", 245)).astype(np.uint8)
    obs = cv2.morphologyEx(obs, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))[y0:y1, x0:x1]
    Vs, Fs = sheath_mesh(v["ds"])
    shift = np.array([0, 0, -FACE])
    meshes = [(Vb + shift, Fb), (Vp + shift, Fp), (Vs + np.array([0, 0, -FACE]), Fs)]
    kp3 = {"sheath_boss": (0, 0, -FACE), "pin_pos_tip": (-B.PIN_PITCH / 2, B.PIN_Y, B.PIN_L),
           "pin_neg_tip": (B.PIN_PITCH / 2, B.PIN_Y, B.PIN_L), "pin_pos_base": (-B.PIN_PITCH / 2, B.PIN_Y, 0.0),
           "pin_neg_base": (B.PIN_PITCH / 2, B.PIN_Y, 0.0)}
    kp = {k: np.array([a, b]) for k, a, b in cfg["keypoints"]}
    cx, cy = res["cx"] - x0, res["cy"] - y0
    odt, oe = bdt(obs)
    def metrics(p):
        R = rodrigues(p[:3]); t = p[3:6]; f = math.exp(p[6])
        m = render(meshes, R, t, f, cx, cy, obs.shape)
        inter = (m & obs).sum(); uni = (m | obs).sum(); iou = inter / uni
        mdt, me = bdt(m)
        d1 = float(odt[me].mean()); d2 = float(mdt[oe].mean())
        errs = {}
        for k, X in kp3.items():
            if k in kp:
                Xc = R @ np.array(X) + t; u = np.array([f * Xc[0] / Xc[2] + cx + x0, f * Xc[1] / Xc[2] + cy + y0])
                errs[k] = float(np.linalg.norm(u - kp[k]))
        return iou, d1, d2, errs, m
    p0 = np.r_[res["rvec"], res["tvec"], math.log(res["f_px"])]
    def loss(p):
        iou, d1, d2, _, _ = metrics(p); return (1 - iou) + 0.01 * (d1 + d2)
    i0 = metrics(p0)
    # refine pose and f on the CAD silhouette (Powell, bounded steps)
    sc = np.r_[0.01, 0.01, 0.01, 0.3, 0.3, 3.0, 0.05]
    r = minimize(lambda q: loss(p0 + q * sc), np.zeros(7), method="Powell", options=dict(maxiter=4000, xtol=1e-3, ftol=1e-5))
    p1 = p0 + r.x * sc
    i1 = metrics(p1)
    for tag, (iou, d1, d2, errs, m) in (("soft-fit pose", i0), ("refined on CAD", i1)):
        print(cfg["label"], tag, f"IoU {iou:.4f} boundary model->obs {d1:.2f} px obs->model {d2:.2f} px f {math.exp((p0 if tag[0]=='s' else p1)[6]):.0f}",
              {k: round(e, 2) for k, e in errs.items()})
    iou, d1, d2, errs, m = i1
    # objective reprojection check: the pin-tip apexes, found in the observed silhouette as the extreme
    # point along each pin's projected axis near the CAD's prediction
    R1 = rodrigues(p1[:3]); t1 = p1[3:6]; f1 = math.exp(p1[6])
    def prj(X):
        Xc = R1 @ np.array(X, float) + t1; return np.array([f1 * Xc[0] / Xc[2] + cx, f1 * Xc[1] / Xc[2] + cy])
    tips = {}
    ys_, xs_ = np.nonzero(obs)
    pts = np.c_[xs_ + 0.5, ys_ + 0.5]
    for nm, x in (("pin_pos_tip", -B.PIN_PITCH / 2), ("pin_neg_tip", B.PIN_PITCH / 2)):
        ub, ut = prj((x, B.PIN_Y, 0.0)), prj((x, B.PIN_Y, B.PIN_L))
        d = (ut - ub) / np.linalg.norm(ut - ub)
        near = pts[np.linalg.norm(pts - ut, axis=1) < 20]
        if len(near):
            s_ = near @ d; top = near[s_ >= s_.max() - 0.75]
            uo = top.mean(0) + 0.5 * d
            tips[nm] = dict(cad_px=(ut + [x0, y0]).tolist(), obs_px=(uo + [x0, y0]).tolist(), err_px=float(np.linalg.norm(uo - ut)),
                            along_axis_px=float((uo - ut) @ d))
    print(cfg["label"], "pin-tip apex reprojection", {k: (round(v["err_px"], 2), round(v["along_axis_px"], 2)) for k, v in tips.items()})
    ov = img[y0:y1, x0:x1].copy()
    c1, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c2, _ = cv2.findContours(obs, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, c2, -1, (0, 170, 0), 1); cv2.drawContours(ov, c1, -1, (255, 0, 255), 1)
    name = v.get("name") or v["res"].split("/")[-1].replace("_res.json", "")
    cv2.imwrite(f"{OUT}/{name}_cad_overlay.png", cv2.resize(ov, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
    report.append(dict(view=cfg["label"], image_url=v.get("url"), roi=cfg["roi"], f_px=math.exp(p1[6]),
                       cx=res["cx"], cy=res["cy"], rvec=p1[:3].tolist(), tvec=p1[3:6].tolist(),
                       iou_softpose=i0[0], iou=iou, boundary_px_model_to_obs=d1, boundary_px_obs_to_model=d2,
                       clicked_keypoint_err_px=errs, pin_tip_apex=tips,
                       pin_tip_rms_px=float(np.sqrt(np.mean([v["err_px"] ** 2 for v in tips.values()]))) if tips else None,
                       px_per_mm=math.exp(p1[6]) / p1[5]))
json.dump(report, open(f"{OUT}/cad_validation.json", "w"), indent=1)
