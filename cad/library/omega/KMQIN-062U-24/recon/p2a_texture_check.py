"""P2a: which focal length and body length fit both the CAD silhouette and the groove and rib texture?

Grid of focal length (the profile's 2400 to 3700 px) x body length (19.2, 19.6, 20.0 mm). For each cell the
CAD is rebuilt with that length (boss from that focal length's soft fit, edge radius 0.7), the pose is
refined on the CAD silhouette with f fixed, and the photo is sampled along the visible narrow face as a
function of distance behind the mating face: the groove (darkest band, half-depth edges) and the rib crests
are compared with the box-photo positions (P5a, P5b: groove 7.95 to 9.1, crests 10.40 + 1.21 i).

    python recon/p2a_texture_check.py /path/to/b022.jpg   [the P2a photo, downloaded from its URL]
writes recon/fits/p2a_texture_grid.json.
"""
import json, math, re, sys
from pathlib import Path
import numpy as np, cv2
from scipy.optimize import minimize
from scipy.signal import find_peaks
import cadquery as cq

HERE = Path(__file__).resolve().parent
BUILD = str(HERE.parent / "build.py")
SRC = open(BUILD).read()
CFG = json.load(open(HERE / "fits" / "b022.cfg.json"))
FITS = json.load(open(HERE / "fits" / "silhouette_fits.json"))
IMG = cv2.imread(sys.argv[1])
GRAY = cv2.cvtColor(IMG, cv2.COLOR_BGR2GRAY).astype(np.float32)


def load(L, Db, Lb, rc):
    s = re.sub(r"^BODY_L = [0-9.]+", f"BODY_L = {L}", SRC, flags=re.M)
    s = re.sub(r"^BOSS_D, BOSS_L = [0-9.]+, [0-9.]+", f"BOSS_D, BOSS_L = {Db}, {Lb}", s, flags=re.M)
    s = re.sub(r"^EDGE_R = [0-9.]+", f"EDGE_R = {max(rc, 0.3)}", s, flags=re.M)
    ns = {"__name__": "bL", "__file__": BUILD}
    exec(compile(s, "build_L.py", "exec"), ns)
    return ns


def tess(wp, tol=0.03):
    vs, fs = [], []
    for sh in wp.vals():
        v, f = sh.tessellate(tol, 0.2)
        off = sum(len(x) for x in vs)
        vs.append(np.array([[p.x, p.y, p.z] for p in v])); fs.append(np.array(f) + off)
    return np.vstack(vs), np.vstack(fs)


def sheath_mesh(ds, face, length=15.0, n=24):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.stack([ds / 2 * np.cos(a), ds / 2 * np.sin(a)], 1)
    V = np.vstack([np.c_[ring, np.full(n, -length)], np.c_[ring, np.full(n, 0.5)]]) + np.array([0, 0, -face])
    F = [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return V, np.array(F)


def render(meshes, R, t, f, cx, cy, shape):
    m = np.zeros(shape, np.uint8)
    for V, F in meshes:
        Xc = V @ R.T + t
        uv = np.stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy], 1)
        for tr in np.round(uv[F] * 16).astype(np.int32):
            cv2.fillConvexPoly(m, tr, 1, lineType=cv2.LINE_8, shift=4)
    return m


def bdt(mask):
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    return cv2.distanceTransform((1 - (e > 0)).astype(np.uint8), cv2.DIST_L2, 5), e > 0


x0, y0, x1, y1 = CFG["roi"]
obs = (IMG.min(2) < CFG.get("white_thr", 245)).astype(np.uint8)
obs = cv2.morphologyEx(obs, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))[y0:y1, x0:x1]
odt, oe = bdt(obs)

out = {}
GRID = [(f, L) for f in (2400, 2800, 3200, 3700) for L in (19.2, 19.6, 20.0)]
for fpx, Lg in GRID:
    res = FITS[f"b022_p{fpx}"]
    fit = dict(res["fitted"]); fit["L"] = Lg
    B = load(Lg, round(fit["Db"], 3), round(fit["Lb"], 3), 0.7)
    body, pins = B["plug"]()
    face = B["PLUG_FACE_Z"]
    Vb, Fb = tess(body); Vp, Fp = tess(pins)
    sh = np.array([0, 0, -face])
    meshes = [(Vb + sh, Fb), (Vp + sh, Fp), sheath_mesh(1.575, face)]
    cx, cy = res["cx"] - x0, res["cy"] - y0

    def metrics(p):
        R, _ = cv2.Rodrigues(np.asarray(p[:3], float)); t = p[3:6]
        m = render(meshes, R, t, fpx, cx, cy, obs.shape)
        iou = (m & obs).sum() / (m | obs).sum()
        mdt, me = bdt(m)
        return iou, float(odt[me].mean()), float(mdt[oe].mean())

    p0 = np.r_[res["rvec"], res["tvec"]]
    sc = np.r_[0.01, 0.01, 0.01, 0.3, 0.3, 3.0]
    loss = lambda q: (lambda r: (1 - r[0]) + 0.01 * (r[1] + r[2]))(metrics(p0 + q * sc))
    r = minimize(loss, np.zeros(6), method="Powell", options=dict(maxiter=3000, xtol=1e-3, ftol=1e-5))
    p1 = p0 + r.x * sc
    iou, d1, d2 = metrics(p1)
    R, _ = cv2.Rodrigues(p1[:3]); t = p1[3:6]
    W, T = B["BODY_W"], B["BODY_T"]
    # visible narrow face
    side = None
    for s in (-1, 1):
        n = R @ np.array([s, 0, 0.0]); P = R @ np.array([s * W / 2, 0, -12.0]) + t
        if n @ (-P) > 0:
            side = s
    ds = np.arange(5.0, 17.5, 0.02)
    prof = []
    for yy in np.linspace(-2.2, 2.2, 9):
        X = np.c_[np.full(len(ds), side * (W / 2 + 0.09)), np.full(len(ds), yy), -ds]
        Xc = X @ R.T + t
        u = fpx * Xc[:, 0] / Xc[:, 2] + res["cx"]; v = fpx * Xc[:, 1] / Xc[:, 2] + res["cy"]
        prof.append(cv2.remap(GRAY, u.astype(np.float32).reshape(1, -1), v.astype(np.float32).reshape(1, -1),
                              cv2.INTER_LINEAR)[0])
    prof = np.mean(prof, 0)
    # image length of 1 mm along the face near the ribs (px)
    Xa = R @ np.array([side * W / 2, 0, -10.0]) + t; Xb = R @ np.array([side * W / 2, 0, -15.0]) + t
    ua = np.array([fpx * Xa[0] / Xa[2], fpx * Xa[1] / Xa[2]]); ub = np.array([fpx * Xb[0] / Xb[2], fpx * Xb[1] / Xb[2]])
    pxmm = float(np.linalg.norm(ub - ua) / 5.0)
    sm = cv2.GaussianBlur(prof.reshape(1, -1), (1, 9), 0)[0]
    g = (ds > 6.5) & (ds < 10.0)
    gi = np.argmin(np.where(g, sm, 1e9))
    # groove edges: half-depth crossings around the minimum
    base = np.median(sm[(ds > 5.5) & (ds < 7.5)])
    half = (base + sm[gi]) / 2
    lo = gi
    while lo > 0 and sm[lo] < half: lo -= 1
    hi = gi
    while hi < len(sm) - 1 and sm[hi] < half: hi += 1
    rib = (ds > 9.6) & (ds < 16.2)
    pk, _ = find_peaks(np.where(rib, sm, sm.min()), distance=int(0.6 / 0.02), prominence=1.0)
    crests = [round(float(ds[i]), 2) for i in pk]
    out[f"{fpx}_{Lg}"] = dict(L=fit["L"], iou=round(float(iou), 4), edge=(round(d1, 2), round(d2, 2)), side=side,
                    px_per_mm_on_face=round(pxmm, 2), groove_min=round(float(ds[gi]), 2),
                    groove_halfdepth=(round(float(ds[lo]), 2), round(float(ds[hi]), 2)), crests=crests)
    print(fpx, Lg, out[f"{fpx}_{Lg}"], flush=True)
json.dump(out, open(HERE / "fits" / "p2a_texture_grid.json", "w"), indent=1)
