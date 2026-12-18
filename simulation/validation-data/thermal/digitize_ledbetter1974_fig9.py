"""Trace the polycrystal least-squares line of Ledbetter-Naimon Fig. 9 column by column from a seed point.
usage: digitize_ledbetter1974_fig9.py LN1974.pdf seed_T_K seed_E   (we used seed 700 1.02)"""
import sys, numpy as np, pymupdf
pdf, Ts, Es = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
p = pymupdf.open(pdf)[32]; r = p.rect
clip = pymupdf.Rect(r.x0 + 0.2 * r.width, r.y0 + 0.29 * r.height, r.x0 + 0.83 * r.width, r.y0 + 0.63 * r.height)
pix = p.get_pixmap(dpi=600, clip=clip, colorspace=pymupdf.csGRAY)
dark = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width) < 110
xt_px = np.array([258.0, 453.5, 651.5, 848.5, 1046.0, 1245.5, 1444.5, 1641.5, 1842.5, 2042.5, 2241.5, 2440.0, 2638.5, 2838.0, 3035.5]); xt_K = np.arange(0, 1500, 100.0)
yt_px = np.array([129.0, 723.5, 919.5, 1116.5, 1315.0, 1509.0, 1706.5, 1902.5, 2101.5]); yt_E = np.array([1.60, 1.30, 1.20, 1.10, 1.00, 0.90, 0.80, 0.70, 0.60])
ax, bx = np.polyfit(xt_px, xt_K, 1); ay, by = np.polyfit(yt_px, yt_E, 1)
px = lambda T: (T - bx) / ax; py = lambda E: (E - by) / ay
def runs(x):
    idx = np.where(dark[:, x])[0]
    if not len(idx): return []
    gs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    return [(g.mean(), len(g)) for g in gs]
def trace(x0, y0, step, xend):
    pts = {}; y = y0; miss = 0; x = x0
    while (x - xend) * step < 0:
        cand = [c for c in runs(x) if c[1] <= 9 and abs(c[0] - y) <= 5 + 2 * miss]
        if cand:
            c = min(cand, key=lambda c: abs(c[0] - y)); 
            slope_ok = True
            pts[x] = c[0]; y = c[0]; miss = 0
        else:
            miss += 1; y = y + (pts[x - step] - pts[x - 2 * step] if (x - step) in pts and (x - 2 * step) in pts else 0)
            if miss > 40: break
        x += step
    return pts
x0 = int(round(px(Ts))); y0 = py(Es)
# snap the seed to the nearest thin run
c = min([c for c in runs(x0) if c[1] <= 9], key=lambda c: abs(c[0] - y0)); y0 = c[0]
pts = trace(x0, y0, 1, int(px(1345))); pts.update(trace(x0, y0, -1, int(px(250))))
xs = np.array(sorted(pts)); ys = np.array([pts[x] for x in xs])
T = ax * xs + bx; E = ay * ys + by
print(f"traced {len(xs)} columns, T {T.min():.0f}-{T.max():.0f} K")
lin = (T > 500) & (T < 1300)
k, b0 = np.polyfit(T[lin], E[lin], 1); res = E[lin] - (k * T[lin] + b0)
print(f"straight-line fit 500-1300 K: E = {b0:.4f} + ({k:.6e}) T  [1e11 N/m2, K]; rms residual {res.std():.4f}, max {abs(res).max():.4f}")
# robust cubic fit to all traced pixels (symbols sitting on the line pull single columns off it)
m = (T > 280) & (T < 1340)
TT, EE = T[m], E[m]
keep = np.ones(len(TT), bool)
for it in range(10):
    c = np.polyfit(TT[keep], EE[keep], 3); res = EE - np.polyval(c, TT)
    s_ = res[keep].std(); new = abs(res) < max(2.5 * s_, 0.002)
    if (new == keep).all(): break
    keep = new
print(f"robust cubic: kept {keep.sum()} of {len(TT)} columns, rms {res[keep].std():.4f}; coefficients (T in K) {c}")
print("T_K,E_traced_1e11Nm2,E_cubic_1e11Nm2")
for Tq in [300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 900, 950, 1000, 1050, 1100, 1150, 1200, 1250, 1300]:
    j = np.argmin(abs(T - Tq))
    tr = f"{E[j]:.4f}" if abs(T[j] - Tq) < 1.5 else ""
    print(f"{Tq},{tr},{np.polyval(c, Tq):.4f}")
