"""Vector extraction of MIL-HDBK-5J Fig. 2.7.1.0 (AISI 301 and related 300-series physical properties, p. 2-224).
Paths 30-31 hold the alpha (annealed) and C curves, paths 21-22 the K curve. args: pdf [page]"""
import sys, pymupdf
pdf = sys.argv[1]; page = int(sys.argv[2]) if len(sys.argv) > 2 else 278
p = pymupdf.open(pdf)[page - 1]; dr = p.get_drawings()
xF = lambda x: -400 + (x - 191.45) * 2000 / (489.04 - 191.45)        # gridlines -400 F and 1600 F
yK = lambda y: (624.24 - y) / (624.24 - 591.24) * 5                  # K: 0 at 624.24, 5 at 591.24
yC = lambda y: (624.24 - y) / (624.24 - 591.24) * 0.05
yA = lambda y: 5 + (558.24 - y) / (558.24 - 525.30)                  # alpha: 5 at 558.24, 6 at 525.30
def segs(idx):
    out = []
    for i in idx:
        for it in dr[i]["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.x - b.x) < 0.05 and abs(a.y - b.y) > 100:   # vertical reference line
                    continue
                out.append((xF(a.x), a.y, xF(b.x), b.y))
    return out
def cross(ss, T):
    ys = []
    for xa, ya, xb, yb in ss:
        if min(xa, xb) <= T <= max(xa, xb) and abs(xb - xa) > 1e-9:
            ys.append(ya + (T - xa) * (yb - ya) / (xb - xa))
    ys.sort(); d = []
    for y in ys:
        if not d or abs(y - d[-1]) > 0.3:
            d.append(y)
    return d
s_ac, s_k = segs([30, 31]), segs([21, 22])
print("T_F,T_C,alpha_1e6_per_F,C_Btu_lbF,K_Btu_hftF")
for T in [68, 75, 122, 167, 212, 302, 392, 482, 572, 662, 752, 842, 932, 1022, 1112, 1202, 1292, 1382, 1472, 1562, 1600]:
    yy = cross(s_ac, T); kk = cross(s_k, T)
    a = c = k = ""
    if len(yy) == 2:
        a, c = f"{yA(yy[0]):.2f}", f"{yC(yy[1]):.4f}"
    elif len(yy) == 1:
        a, c = "?", f"one crossing y={yy[0]:.1f}"
    if kk:
        k = f"{yK(kk[0]):.2f}"
    print(f"{T},{(T-32)/1.8:.1f},{a},{c},{k}")
