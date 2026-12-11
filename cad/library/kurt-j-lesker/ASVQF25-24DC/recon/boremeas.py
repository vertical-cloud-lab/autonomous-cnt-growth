import cv2, numpy as np
L = np.load("/tmp/r13/vid/m234/lines.npy")   # angle, dist, n, rms, x0, y0, vx, vy
def line(ix):
    a = L[ix]; return a[4], a[5], a[6], a[7]
def isect(l1, l2):
    x1, y1, vx1, vy1 = l1; x2, y2, vx2, vy2 = l2
    A = np.array([[vx1, -vx2], [vy1, -vy2]]); b = np.array([x2 - x1, y2 - y1])
    s = np.linalg.solve(A, b); return np.array([x1 + s[0] * vx1, y1 + s[0] * vy1])
angs = L[:, 0]
def find(a0):
    k = int(np.argmin(np.abs(((angs - a0 + 90) % 180) - 90) + 1e3 * (L[:, 2] < 140))); return k
# the two diagonal pairs: lines near 62 and 122 degrees, two each; corners from intersections
i62 = [i for i in range(len(L)) if abs(L[i, 0] - 63) < 4 and L[i, 2] > 140]
i122 = [i for i in range(len(L)) if abs(L[i, 0] - 122.5) < 4 and L[i, 2] > 140]
itop = [i for i in range(len(L)) if abs(((L[i, 0] + 90) % 180) - 90) < 6 and L[i, 2] > 300]
print("62:", i62, "122:", i122, "top:", itop)
P = [isect(line(a), line(b)) for a in i62 for b in i122]
print("diagonal intersections:", np.round(P, 1).tolist())
c = np.mean(P, axis=0)   # mean of the four corner-ish intersections = hex center (affine-invariant for a parallelogram)
print("hex center %.1f %.1f" % tuple(c))
img = cv2.imread("/tmp/r13/vid/f1/s_0234.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32)
g = cv2.GaussianBlur(img, (0, 0), 1.2)
gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
# radial gradient component about c
Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
dx, dy = X - c[0], Y - c[1]; r = np.hypot(dx, dy) + 1e-6
gr = (gx * dx + gy * dy) / r
Rmax = 330
pol = cv2.warpPolar(np.abs(gr), (Rmax, 720), tuple(c), Rmax, cv2.WARP_POLAR_LINEAR)   # rows: angle, cols: radius
# angular sectors avoiding the bottom (side-port window, pad) : angles in image coords (0 = +x, clockwise)
th = np.arange(720) * 0.5
use = ~((th > 40) & (th < 140))   # skip the bottom sector (window and pad)
prof = np.median(pol[use], axis=0)
from scipy.signal import find_peaks
pk, pr = find_peaks(prof, prominence=np.percentile(prof, 70) * 0.5, distance=4)
s = 94.0 / 649.8
print("radial edge peaks (px -> mm dia at the face scale):")
for p in pk:
    if 40 < p < 320:
        print("  r %5.1f px  dia %6.2f mm  strength %.1f" % (p, 2 * p * s, prof[p]))
np.save("/tmp/r13/vid/m234/prof.npy", prof); np.save("/tmp/r13/vid/m234/center.npy", c)
