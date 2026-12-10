"""Side-by-side zoom of a view and its mask (contour in red, excluded area tinted).
Usage: python mask_zoom.py <pn_dir> <mask_subdir> <view> <out.jpg> [x0 y0 x1 y1]"""
import sys, os
import numpy as np, cv2
d, md, v, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
im = cv2.imread(os.path.join(d, 'views', f'v{v:02d}.png')); m = cv2.imread(os.path.join(d, md, f'v{v:02d}.png'), 0)
if len(sys.argv) > 8:
    x0, y0, x1, y1 = [int(a) for a in sys.argv[5:9]]
else:
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min() - 20, xs.max() + 20, ys.min() - 20, ys.max() + 20
a = im[y0:y1, x0:x1].copy(); mm = m[y0:y1, x0:x1]
b = a.copy(); b[mm == 0] = (0.4 * b[mm == 0] + 0.6 * np.array([255, 120, 120])).astype(np.uint8)
cs, _ = cv2.findContours((mm > 0).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(b, cs, -1, (0, 0, 255), 1)
cv2.imwrite(outp, np.hstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(outp, a.shape)
