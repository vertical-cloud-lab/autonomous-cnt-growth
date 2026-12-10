"""Silhouette and landmark validation of the OTF-1200X-S CAD against reference views.
usage: fitsil.py <view> ; writes /tmp/val/res_<view>.json and overlays (third-party images stay in /tmp)."""
import sys, json, math, time
import importlib.util
import numpy as np, cv2
from scipy.optimize import minimize, least_squares

REPO = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth"
spec = importlib.util.spec_from_file_location("otf_b", REPO + "/cad/library/mti/OTF-1200X-S/build.py")
B = importlib.util.module_from_spec(spec); sys.modules["otf_b"] = B; spec.loader.exec_module(B)
P0 = B.P()
G = B.geometry(P0)

INTERNAL = ("liner", "coils", "split_plates", "label_", "plate_mti", "logo_", "capscrews", "controller", "display_",
            "db9", "button_", "lamp_", "legend_", "rocker", "main_switch", "panel_trim", "base_panel", "standoffs",
            "thermal_block", "hinge_L_pin", "hinge_R_pin")
EXTRAS_141 = ("terminal_box", "conduit", "conduit_glands", "estop", "estop_collar")


def tess(shape, tol=0.6):
    v, t = shape.tessellate(tol, 0.25)
    return np.array([[p.x, p.y, p.z] for p in v], float), np.array(t, np.int64)


def model(exclude=(), tol=0.6):
    parts = B.build_parts(0.0, P0)
    body, lid = [], []
    for k, v in parts.items():
        if k.startswith(INTERNAL) or k.startswith(tuple(exclude)):
            continue
        V, F = tess(v["shape"].val(), tol)
        (lid if v["group"] == "lid" else body).append((V, F))

    def cat(L):
        Vs, Fs, o = [], [], 0
        for V, F in L:
            Vs.append(V); Fs.append(F + o); o += len(V)
        return np.vstack(Vs), np.vstack(Fs)
    return cat(body), cat(lid)


def rot_lid(V, deg):
    if not deg:
        return V
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    y, z = V[:, 1] - G["hinge_y"], V[:, 2] - G["hinge_z"]
    out = V.copy()
    out[:, 1] = c * y + s * z + G["hinge_y"]
    out[:, 2] = -s * y + c * z + G["hinge_z"]
    return out


def Kmat(f, cx, cy, s=1.0):
    return np.array([[f * s, 0, cx * s], [0, f * s, cy * s], [0, 0, 1.0]])


def raster(Vb, Fb, Vl, Fl, rvec, tvec, f, k1, cx, cy, W, H, s, open_deg=0.0):
    V = np.vstack([Vb, rot_lid(Vl, open_deg)])
    F = np.vstack([Fb, Fl + len(Vb)])
    Pp, _ = cv2.projectPoints(V, np.asarray(rvec, float), np.asarray(tvec, float), Kmat(f, cx, cy, s), np.array([k1, 0, 0, 0.0]))
    Pp = Pp[:, 0, :]
    img = np.zeros((int(round(H * s)), int(round(W * s))), np.uint8)
    T = np.round(Pp[F] * 4).astype(np.int32)
    for t in T:
        cv2.fillConvexPoly(img, t, 1, cv2.LINE_8, 2)
    return img


def iou(a, b):
    a = a > 0; b = b > 0
    return float((a & b).sum() / max(1, (a | b).sum()))


def lookat(az, el, dist, roll, target=(0.0, 0.0, -80.0)):
    a, e = math.radians(az), math.radians(el)
    T = np.array(target)
    C = T + dist * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = (T - C) / np.linalg.norm(T - C)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    R = np.vstack([right, -up, fwd])
    r = math.radians(roll)
    Rr = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    R = Rr @ R
    rvec, _ = cv2.Rodrigues(R)
    return rvec.ravel(), (-R @ C).ravel()


def landmarks_cad():
    """Landmarks in the furnace frame from the CAD's own parameters (fit_cam.py's names)."""
    xe, xi = P0.ch_L / 2, P0.ch_L / 2 - P0.endcap_t
    yf, yr = G["ch_front"], G["ch_rear"]
    T, S, c = G["ch_top"], P0.ch_split, P0.ch_chamfer
    out = {}
    for side, sg in (("L", -1), ("R", 1)):
        for tag, xx in (("o", xe), ("i", xi)):
            X = sg * xx
            out[f"{side}_tr_{tag}"] = (X, yr, T); out[f"{side}_tf_{tag}"] = (X, yf + c, T)
            out[f"{side}_bb_{tag}"] = (X, yf, T - c); out[f"{side}_sp_{tag}"] = (X, yf, 0.0)
            out[f"{side}_bo_{tag}"] = (X, yf, -S)
    bw = P0.base_W / 2
    zb0 = G["floor"] + P0.foot_h
    zft = G["plate_top"] - P0.plate_lip
    out["B_ft_L"] = (-bw, G["base_front"] + P0.front_incline_top, zft); out["B_ft_R"] = (bw, G["base_front"] + P0.front_incline_top, zft)
    out["B_fb_L"] = (-bw, G["base_front"], zb0); out["B_fb_R"] = (bw, G["base_front"], zb0)
    # WSU end-cap corners (-X cap outer face; virtual sharp corners from edge-line intersections)
    out["cap_top_rear"] = (-xe, yr, T); out["cap_top_front"] = (-xe, yf, T)
    out["cap_split_rear"] = (-xe, yr, 0.0); out["cap_split_front"] = (-xe, yf, 0.0)
    out["cap_bot_rear"] = (-xe, yr, -S); out["cap_bot_front"] = (-xe, yf, -S)
    return out


VIEWS = {
    "front": dict(img="/tmp/mti-src/img/OTF1200XS25_5135aca2-2dc2-4628-8dbf-d09ee8130483.png", W=5712, H=3808, s=0.25,
                  exclude=(), free_f=True, k1=0.0, lm="/tmp/work/front_landmarks.json", lm_drop=(), f0=4957.0),
    "close": dict(img="/tmp/mti-src/img/OTF-1200X-S_dim_close_1.jpg", W=2400, H=1600, s=0.5, exclude=EXTRAS_141,
                  free_f=True, k1=0.0, f0=4800.0, grid=True),
    "open": dict(img="/tmp/mti-src/img/OTF-1200X-S_dim_open_1_ee6c4d02-588d-4c59-acbb-fad0e1677126.jpg", W=2400, H=1600,
                 s=0.5, exclude=EXTRAS_141, free_f=True, k1=0.0, f0=4800.0, grid=True, open0=95.0),
    "wsu": dict(img="/tmp/val/wsu_f0461.jpg", W=1920, H=1080, s=1.0, exclude=EXTRAS_141, free_f=False, k1=0.0432,
                f0=1917.1, lm="/tmp/work/cap230.json", lm_prefix="cap_"),
}


def main(view):
    cfg = VIEWS[view]
    W, H, s = cfg["W"], cfg["H"], cfg["s"]
    mask_full = np.load(f"/tmp/val/sam_{view}_masks.npz")["all"]
    mask = cv2.resize(mask_full, (int(round(W * s)), int(round(H * s))), interpolation=cv2.INTER_NEAREST)
    (Vb, Fb), (Vl, Fl) = model(cfg["exclude"])
    print(view, "triangles", len(Fb) + len(Fl), flush=True)
    cx, cy, k1 = W / 2, H / 2, cfg["k1"]
    f = cfg["f0"]
    LM = landmarks_cad()
    obs = None
    if "lm" in cfg:
        raw = json.load(open(cfg["lm"]))
        obs = {(cfg.get("lm_prefix", "") + k): v for k, v in raw.items()}
        names = [k for k in obs if k in LM]
        X = np.array([LM[k] for k in names], float); u = np.array([obs[k] for k in names], float)
        if view == "wsu":    # the WSU unit's seam is tilted; use the four outer corners for the initial pose
            sel = [i for i, k in enumerate(names) if "split" not in k]
            ok, rv, tv = cv2.solvePnP(X[sel], u[sel], Kmat(f, cx, cy), np.array([k1, 0, 0, 0.0]), flags=cv2.SOLVEPNP_IPPE)
        else:
            ok, rv, tv = cv2.solvePnP(X, u, Kmat(f, cx, cy), None, flags=cv2.SOLVEPNP_ITERATIVE)
        rvec, tvec = rv.ravel(), tv.ravel()
    open_deg = cfg.get("open0", 0.0)
    t0 = time.time()
    if cfg.get("grid"):
        # coarse look-at grid: camera direction and distance, f fixed; the silhouette centroid sets the shift
        best = (-1, None)
        ys, xs = np.nonzero(mask)
        mc = np.array([xs.mean(), ys.mean()]) / s
        for az in range(-60, 61, 6):
            for el in range(0, 46, 5):
                for dist in (2600.0, 3400.0, 4400.0):
                    rv, tv = lookat(az, el, dist, 0.0)
                    m = raster(Vb, Fb, Vl, Fl, rv, tv, f, k1, cx, cy, W, H, 0.125, open_deg)
                    yy, xx = np.nonzero(m)
                    if len(xx) < 50:
                        continue
                    # shift via principal point to align centroids, then IoU at 1/8 scale
                    sh = mc - np.array([xx.mean(), yy.mean()]) / 0.125
                    m2 = raster(Vb, Fb, Vl, Fl, rv, tv, f, k1, cx + sh[0], cy + sh[1], W, H, 0.125, open_deg)
                    sc = iou(m2, cv2.resize(mask_full, (m2.shape[1], m2.shape[0]), interpolation=cv2.INTER_NEAREST))
                    if sc > best[0]:
                        best = (sc, (az, el, dist, sh))
        sc, (az, el, dist, sh) = best
        print("grid best IoU %.3f az %d el %d dist %.0f shift %s (%.0f s)" % (sc, az, el, dist, np.round(sh), time.time() - t0), flush=True)
        rvec, tvec = lookat(az, el, dist, 0.0)
        # convert the principal-point shift into a pose: PnP on projected model points with the centered K
        Kc = Kmat(f, cx + sh[0], cy + sh[1])
        pts = Vb[:: max(1, len(Vb) // 3000)]
        uv, _ = cv2.projectPoints(pts, rvec, tvec, Kc, None)
        ok, rv, tv = cv2.solvePnP(pts, uv[:, 0, :], Kmat(f, cx, cy), None, flags=cv2.SOLVEPNP_ITERATIVE)
        rvec, tvec = rv.ravel(), tv.ravel()

    def unpack(v):
        rv, tv = v[:3], v[3:6]
        i = 6
        ff = f
        if cfg["free_f"]:
            ff = f * math.exp(v[i]); i += 1
        od = open_deg
        if "open0" in cfg:
            od = v[i]; i += 1
        return rv, tv, ff, od

    def cost(v):
        rv, tv, ff, od = unpack(v)
        # keep the distance consistent when f changes (dolly zoom off): scale tz with f
        m = raster(Vb, Fb, Vl, Fl, rv, tv, ff, k1, cx, cy, W, H, s, od)
        return 1.0 - iou(m, mask)

    v0 = list(rvec) + list(tvec)
    steps = [0.01, 0.01, 0.01, 5.0, 5.0, 0.01 * np.linalg.norm(tvec)]
    if cfg["free_f"]:
        v0.append(0.0); steps.append(0.03)
    if "open0" in cfg:
        v0.append(open_deg); steps.append(3.0)
    v0 = np.array(v0, float)
    print("initial IoU %.4f" % (1 - cost(v0)), flush=True)
    sim = [v0] + [v0 + np.eye(len(v0))[i] * steps[i] for i in range(len(v0))]
    best_v, best_c = v0, cost(v0)
    for rnd in range(3):
        r = minimize(cost, best_v, method="Nelder-Mead",
                     options=dict(initial_simplex=np.array([best_v] + [best_v + np.eye(len(v0))[i] * steps[i] * (0.5 ** rnd) for i in range(len(v0))]),
                                  maxfev=900, xatol=1e-4, fatol=1e-5))
        if r.fun < best_c:
            best_v, best_c = r.x, r.fun
        print("round", rnd, "IoU %.4f" % (1 - best_c), "nfev", r.nfev, "%.0f s" % (time.time() - t0), flush=True)
    rv, tv, ff, od = unpack(best_v)
    # final IoU at a finer scale
    sf = min(1.0, 2 * s)
    mask_f = cv2.resize(mask_full, (int(round(W * sf)), int(round(H * sf))), interpolation=cv2.INTER_NEAREST)
    m_f = raster(Vb, Fb, Vl, Fl, rv, tv, ff, k1, cx, cy, W, H, sf, od)
    res = dict(view=view, image=cfg["img"].split("/")[-1], W=W, H=H, f=ff, k1=k1, cx=cx, cy=cy, rvec=list(map(float, rv)),
               tvec=list(map(float, tv)), open_deg=float(od), iou=iou(m_f, mask_f), iou_scale=sf,
               camera_distance_mm=float(np.linalg.norm(-cv2.Rodrigues(rv)[0].T @ tv)))
    # reprojection error of the measured landmarks under the silhouette-fitted camera, and with a landmark-only refit
    if obs is not None:
        names = [k for k in obs if k in LM]
        X = np.array([LM[k] for k in names], float); u = np.array([obs[k] for k in names], float)
        uv, _ = cv2.projectPoints(X, rv, tv, Kmat(ff, cx, cy), np.array([k1, 0, 0, 0.0]))
        e = np.linalg.norm(uv[:, 0, :] - u, axis=1)
        res["landmark_err_px"] = dict(zip(names, map(float, np.round(e, 2))))
        res["landmark_rms_px"] = float(np.sqrt((e ** 2).mean()))

        def lres(v):
            uvv, _ = cv2.projectPoints(X, v[:3], v[3:6], Kmat(ff * math.exp(v[6]) if cfg["free_f"] else ff, cx, cy), np.array([k1, 0, 0, 0.0]))
            return (uvv[:, 0, :] - u).ravel()
        sol = least_squares(lres, np.r_[rv, tv, 0.0], method="lm")
        e2 = np.linalg.norm(sol.fun.reshape(-1, 2), axis=1)
        res["landmark_refit_rms_px"] = float(np.sqrt((e2 ** 2).mean()))
        res["landmark_refit_err_px"] = dict(zip(names, map(float, np.round(e2, 2))))
        res["landmark_refit_f"] = float(ff * math.exp(sol.x[6])) if cfg["free_f"] else ff
        m_l = raster(Vb, Fb, Vl, Fl, sol.x[:3], sol.x[3:6], res["landmark_refit_f"], k1, cx, cy, W, H, sf, od)
        res["iou_landmark_camera"] = iou(m_l, mask_f)
    # boundary distance: mean and 90th percentile distance from the CAD outline to the SAM outline (px, full res)
    dt = cv2.distanceTransform((1 - cv2.Canny(mask_f * 255, 50, 150) // 255).astype(np.uint8), cv2.DIST_L2, 5)
    ec = cv2.Canny(m_f * 255, 50, 150) > 0
    d = dt[ec] / sf
    res["outline_dist_px"] = dict(mean=float(d.mean()), p90=float(np.percentile(d, 90)))
    json.dump(res, open(f"/tmp/val/res_{view}.json", "w"), indent=1)
    # overlay (third-party image: /tmp only)
    im = cv2.imread(cfg["img"])
    im = cv2.resize(im, (mask_f.shape[1], mask_f.shape[0]), interpolation=cv2.INTER_AREA)
    ov = im.copy()
    cs, _ = cv2.findContours(mask_f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, cs, -1, (255, 0, 255), 2)
    m_all = m_f.copy()
    cs, _ = cv2.findContours(m_all, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, cs, -1, (0, 200, 0), 2)
    cv2.imwrite(f"/tmp/val/ov_{view}.jpg", ov)
    print(json.dumps({k: v for k, v in res.items() if k not in ("landmark_err_px", "landmark_refit_err_px")}, indent=0))


if __name__ == "__main__":
    main(sys.argv[1])
