import sys, json, math, importlib.util, numpy as np, cv2
from dataclasses import replace
from scipy.optimize import minimize
spec = importlib.util.spec_from_file_location("fs", "/tmp/val/fitsil.py"); fs = importlib.util.module_from_spec(spec); sys.modules["fs"] = fs; spec.loader.exec_module(fs)
B = fs.B
def model_P(P, exclude):
    parts = B.build_parts(0.0, P)
    body, lid = [], []
    for k, v in parts.items():
        if k.startswith(fs.INTERNAL) or k.startswith(tuple(exclude)): continue
        V, F = fs.tess(v["shape"].val(), 0.8)
        (lid if v["group"] == "lid" else body).append((V, F))
    def cat(L):
        Vs, Fs, o = [], [], 0
        for V, F in L: Vs.append(V); Fs.append(F + o); o += len(V)
        return np.vstack(Vs), np.vstack(Fs)
    return cat(body), cat(lid)
out = {}
for view in sys.argv[1:]:
    cfg = fs.VIEWS[view]; r = json.load(open(f"/tmp/val/res_{view}.json"))
    W, H, s = cfg["W"], cfg["H"], cfg["s"]
    mask = cv2.resize(np.load(f"/tmp/val/sam_{view}_masks.npz")["all"], (int(round(W * s)), int(round(H * s))), interpolation=cv2.INTER_NEAREST)
    out[view] = {}
    for bw in (334.0, 340.0, 346.0, 350.0, 354.0, 360.0):
        P = replace(fs.P0, base_W=bw)
        (Vb, Fb), (Vl, Fl) = model_P(P, cfg["exclude"])
        def cost(v):
            m = fs.raster(Vb, Fb, Vl, Fl, v[:3], v[3:6], r["f"] * math.exp(v[6]), r["k1"], r["cx"], r["cy"], W, H, s, r["open_deg"])
            return 1 - fs.iou(m, mask)
        v0 = np.r_[r["rvec"], r["tvec"], 0.0]
        steps = np.array([0.01, 0.01, 0.01, 5, 5, 0.01 * np.linalg.norm(r["tvec"]), 0.03])
        best = (cost(v0), v0)
        for rnd in range(2):
            sim = np.array([best[1]] + [best[1] + np.eye(7)[i] * steps[i] * 0.5 ** rnd for i in range(7)])
            res = minimize(cost, best[1], method="Nelder-Mead", options=dict(initial_simplex=sim, maxfev=700, xatol=1e-4, fatol=1e-5))
            if res.fun < best[0]: best = (res.fun, res.x)
        out[view][bw] = round(1 - best[0], 4)
        print(view, bw, out[view][bw], flush=True)
json.dump(out, open("/tmp/val/scan_basew.json", "w"), indent=1)
