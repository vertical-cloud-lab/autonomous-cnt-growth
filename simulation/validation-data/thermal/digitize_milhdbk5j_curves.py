"""Vector extraction from a MIL-HDBK-5J figure page: intersect every thick curve segment with vertical lines
at the requested temperatures (F) and print the distinct y values (axis units).
args: pdf page minwidth maxwidth xcal(x0p,x0v,x1p,x1v) ycal(y0p,y0v,y1p,y1v) frame(xl,yt,xr,yb) temps_F(comma) [exclude_idx]"""
import sys, pymupdf
pdf, pno = sys.argv[1], int(sys.argv[2]); wmin, wmax = float(sys.argv[3]), float(sys.argv[4])
x0p, x0v, x1p, x1v = map(float, sys.argv[5].split(",")); y0p, y0v, y1p, y1v = map(float, sys.argv[6].split(","))
xl, yt, xr, yb = map(float, sys.argv[7].split(",")); temps = [float(t) for t in sys.argv[8].split(",")]
excl = set(int(i) for i in sys.argv[9].split(",")) if len(sys.argv) > 9 and sys.argv[9] else set()
doc = pymupdf.open(pdf); p = doc[pno - 1]
fx = lambda x: x0v + (x - x0p) * (x1v - x0v) / (x1p - x0p)
fy = lambda y: y0v + (y - y0p) * (y1v - y0v) / (y1p - y0p)
segs = []
for i, d in enumerate(p.get_drawings()):
    w = d.get("width") or 0
    if i in excl or not (wmin <= w <= wmax) or d.get("color") != (0.0, 0.0, 0.0):
        continue
    for it in d["items"]:
        if it[0] != "l":
            continue
        a, b = it[1], it[2]
        on_border = (abs(a.x - b.x) < 0.05 and (abs(a.x - xl) < 0.3 or abs(a.x - xr) < 0.3)) or \
                    (abs(a.y - b.y) < 0.05 and (abs(a.y - yt) < 0.3 or abs(a.y - yb) < 0.3))
        if on_border:
            continue
        if abs(a.y - b.y) < 0.05 and abs(a.x - b.x) > 0.5 * (xr - xl):
            continue  # long reference line
        if abs(a.x - b.x) < 0.05 and abs(a.y - b.y) > 0.5 * (yb - yt):
            continue
        segs.append((fx(a.x), fy(a.y), fx(b.x), fy(b.y)))
print("segments", len(segs))
for T in temps:
    ys = []
    for xa, ya, xb, yb2 in segs:
        lo, hi = min(xa, xb), max(xa, xb)
        if lo <= T <= hi and hi - lo > 1e-9:
            ys.append(ya + (T - xa) * (yb2 - ya) / (xb - xa))
    ys = sorted(ys)
    distinct = []
    for y in ys:
        if not distinct or abs(y - distinct[-1]) > 0.3:
            distinct.append(y)
    print(f"T_F={T:.1f} T_C={(T-32)/1.8:.1f}: " + ", ".join(f"{y:.4g}" for y in distinct))
