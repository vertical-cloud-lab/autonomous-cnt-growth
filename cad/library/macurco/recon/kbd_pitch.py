import json, numpy as np, cv2
img = cv2.imread("/tmp/work/kbd_ortho.jpg", cv2.IMREAD_GRAYSCALE).astype(np.float32)
fr = json.load(open("/tmp/work/kbd_frame.json")); res = fr["res"]
def pitch(strip):
    gx = np.abs(cv2.Sobel(strip, cv2.CV_32F, 1, 0, ksize=5)).mean(0)
    valid = strip.mean(0) < 200                      # ignore the white (outside) border
    g = gx * valid; g = g - g[valid].mean(); g[~valid] = 0
    ac = np.correlate(g, g, "full")[len(g) - 1:]; ac /= ac[0]
    lo, hi = int(2.6 / res), int(4.4 / res)          # search 2.6-4.4 units
    k = lo + int(np.argmax(ac[lo:hi])); y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
    kk = k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    k2 = int(round(2 * kk)); w = ac[k2 - 3:k2 + 4]; k2r = k2 - 3 + int(np.argmax(w))  # second peak
    a, b, c = ac[k2r - 1], ac[k2r], ac[k2r + 1]; k2f = k2r + 0.5 * (a - c) / (a - 2 * b + c)
    return kk, ac[k], k2f / 2
best = []
for ang in np.arange(-8, 8.01, 0.25):
    M = cv2.getRotationMatrix2D((img.shape[1] / 2, img.shape[0] / 2), ang, 1.0)
    r = cv2.warpAffine(img, M, img.shape[::-1], flags=cv2.INTER_CUBIC, borderValue=255)
    for (y0, y1, nm) in ((300, 420, "row X..Shift"), (430, 560, "row D..Enter")):
        kk, peak, k2 = pitch(r[y0:y1])
        best.append((peak, ang, nm, kk, k2))
for nm in ("row X..Shift", "row D..Enter"):
    b = max([x for x in best if x[2] == nm]); print(f"{nm}: best angle {b[1]:+.2f} deg, peak {b[0]:.3f}, pitch {b[3]:.2f} px (from 2nd peak {b[4]:.2f} px) = {b[3]*res:.4f} units")
p = np.mean([max([x for x in best if x[2] == nm])[3] for nm in ("row X..Shift", "row D..Enter")]) * res
print(f"mean pitch {p:.4f} units -> scale {19.05 / p:.4f} mm per unit (19.05 mm key pitch)")
json.dump(dict(pitch_units=float(p), mm_per_unit=float(19.05 / p)), open("/tmp/work/scale_kbd.json", "w"))
