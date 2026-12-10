#!/usr/bin/env python3
# Usage: python overlay.py annotations.yaml fit_result.yaml VIEW IMAGE OUT.png [x0,y0,x1,y1] [scale]
# The output shows a third-party image: write it to /tmp only, never commit it.
"""Draw the fitted model wireframe and annotation residuals over a reference image (output stays in /tmp)."""
import sys, yaml, numpy as np, cv2
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import model_points as mp, fit_views as fv
ann_f, res_f, view, img_f, out_f = sys.argv[1:6]
crop = [int(v) for v in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
ann = yaml.safe_load(open(ann_f)); res = yaml.safe_load(open(res_f))
p = dict(mp.START); p.update(ann.get("fixed") or {}); p.update({k: v[0] for k, v in res["params"].items()})
s = ann["views"][view]; rv = res["views"][view]
cam = dict(f=rv["f_px"][0], r=np.array(rv["r"]), t=np.array(rv["t"]), cx=rv["cx"], cy=rv["cy"], k1=rv["k1"])
lid = rv["lid_deg"][0]
P = mp.points(p, lid)
E = []
for n in "LR":
    E += [(f"cF{n}b", f"cF{n}t"), (f"cR{n}b", f"cR{n}t"), (f"cF{n}b", f"cR{n}b"), (f"cR{n}t", f"eR{n}t")]
    E += [(f"L{i}{n}", f"L{i%6+1}{n}") for i in range(1, 7)]
    E += [(f"T{i}{n}", f"T{i%6+1}{n}") for i in range(1, 7)]
    fw = ["Fa", "F2", "F3", "F4", "F5", "Fb"]
    E += [(f"{fw[i]}{n}", f"{fw[(i+1)%6]}{n}") for i in range(6)]
    E += [(f"w{n}6", f"w{n}5"), (f"w{n}5", f"w{n}4")]
    E += [(f"iF{n}t", f"iF{n}b")]
E += [("cFLb", "cFRb"), ("cFLt", "cFRt"), ("eRLt", "eRRt"), ("cRLt", "cRRt"), ("cRLb", "cRRb")]
E += [("L1L", "L1R"), ("L2L", "L2R"), ("L3L", "L3R"), ("L4L", "L4R"), ("L6L", "L6R"), ("L5L", "L5R")]
E += [("winTL", "winTR"), ("winTR", "winBR"), ("winBR", "winBL"), ("winBL", "winTL"), ("iFLt", "iFRt"), ("iFLb", "iFRb")]
img = cv2.imread(img_f)
def pr(X):
    uv, z = fv.project(np.atleast_2d(X), cam); return uv[0], z[0]
for a, b in E:
    if a in P and b in P:
        (ua, za), (ub, zb) = pr(P[a]), pr(P[b])
        col = (0, 255, 255) if a[0] in "TF" else (0, 255, 0)
        if a.startswith("w") or a.startswith("iF"): col = (255, 128, 0)
        cv2.line(img, tuple(int(round(v)) for v in ua), tuple(int(round(v)) for v in ub), col, 1, cv2.LINE_AA)
for nme, v in s["points"].items():
    if nme in P:
        u, _ = pr(P[nme])
        cv2.circle(img, (int(round(v[0])), int(round(v[1]))), 3, (0, 0, 255), 1)
        cv2.line(img, (int(round(v[0])), int(round(v[1]))), (int(round(u[0])), int(round(u[1]))), (255, 0, 255), 1)
        cv2.putText(img, nme, (int(v[0]) + 4, int(v[1]) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
for ln, seg in (s.get("lines") or {}).items():
    cv2.line(img, (int(seg[0]), int(seg[1])), (int(seg[2]), int(seg[3])), (255, 0, 0), 1)
if crop:
    x0, y0, x1, y1 = crop; img = img[y0:y1, x0:x1]
if scale != 1.0:
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA)
cv2.imwrite(out_f, img); print(out_f, img.shape)
