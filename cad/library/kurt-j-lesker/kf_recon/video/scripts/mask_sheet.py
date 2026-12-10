"""Contact sheet of mask contours over the views. Usage: python mask_sheet.py <pn_dir> <mask_subdir> <out.jpg> [cols]"""
import sys, os, glob
import numpy as np, cv2
d, md, outp = sys.argv[1], sys.argv[2], sys.argv[3]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8
tiles = []
for f in sorted(glob.glob(os.path.join(d, 'views', 'v*.png'))):
    v = os.path.basename(f)
    mp = os.path.join(d, md, v)
    if not os.path.exists(mp): continue
    im = cv2.imread(f); m = cv2.imread(mp, 0)
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = max(x1 - x0, y1 - y0) // 2 + 30; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    tint = im.copy(); tint[m == 0] = (0.5 * tint[m == 0] + 0.5 * np.array([255, 160, 160])).astype(np.uint8)
    cs, _ = cv2.findContours((m > 0).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(tint, cs, -1, (0, 0, 255), 2)
    pad = cv2.copyMakeBorder(tint, c, c, c, c, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    t = pad[cy:cy + 2 * c, cx:cx + 2 * c]
    t = cv2.resize(t, (300, 300), interpolation=cv2.INTER_AREA)
    cv2.putText(t, v[:-4], (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    tiles.append(t)
rows = []
for r in range(0, len(tiles), cols):
    row = tiles[r:r + cols]; row += [np.full_like(tiles[0], 255)] * (cols - len(row))
    rows.append(np.hstack(row))
cv2.imwrite(outp, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(outp, len(tiles))
