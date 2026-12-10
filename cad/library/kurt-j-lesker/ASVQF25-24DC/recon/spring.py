import cv2, numpy as np
from scipy.signal import find_peaks
sp = cv2.imread("/tmp/r13/vid/m331/spring.png", 0) > 0
H, W = sp.shape
xs = np.arange(W); top = np.full(W, np.nan); bot = np.full(W, np.nan)
for x in range(W):
    c = np.nonzero(sp[:, x])[0]
    if len(c): top[x], bot[x] = c.min(), c.max()
ok = ~np.isnan(top)
x0, x1 = xs[ok].min(), xs[ok].max()
t = np.nan_to_num(top, nan=9999); b = np.nan_to_num(bot, nan=-1)
pt, _ = find_peaks(-t, distance=40, prominence=30)      # coil tops (smallest y)
pb, _ = find_peaks(b, distance=40, prominence=30)       # coil bottoms
print("tops x", pt.tolist(), "y", t[pt].round(0).tolist())
print("bottoms x", pb.tolist(), "y", b[pb].round(0).tolist())
ft = np.polyfit(pt, t[pt], 1); fb = np.polyfit(pb, b[pb], 1)
xm = (x0 + x1) / 2
od_px = (np.polyval(fb, xm) - np.polyval(ft, xm)) * np.cos(np.arctan((ft[0] + fb[0]) / 2))
pitch_px = np.median(np.diff(pt)) if len(pt) > 2 else np.nan
print("axis tilt %.2f deg; OD %.1f px; length %d px (x %d..%d); pitch %.1f px; tops %d, bottoms %d" % (
    np.degrees(np.arctan((ft[0] + fb[0]) / 2)), od_px, x1 - x0, x0, x1, pitch_px, len(pt), len(pb)))
# wire thickness: median vertical run length of mask pixels in columns at mid-height crossings
runs = []
for x in range(x0 + 30, x1 - 30, 3):
    c = sp[:, x].astype(np.int8); d = np.diff(np.r_[0, c, 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
    for a, bb in zip(s, e):
        yc = (a + bb) / 2
        if abs(yc - (np.polyval(ft, x) + np.polyval(fb, x)) / 2) < 30:
            runs.append(bb - a)
print("wire crossing runs at mid-height: median %.1f px (n %d)" % (np.median(runs), len(runs)))
np.save("/tmp/r13/vid/m331/spring_px.npy", np.array([od_px, x1 - x0, pitch_px, np.median(runs), len(pt), len(pb)]))
