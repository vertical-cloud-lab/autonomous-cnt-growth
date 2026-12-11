"""Contact sheet of frames. Usage: python contact_sheet.py <frames_dir> <out.jpg> <step> [cols] [crop x0 y0 x1 y1]"""
import sys, os, glob
import numpy as np, cv2
fd, outp, step = sys.argv[1], sys.argv[2], int(sys.argv[3])
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8
crop = [int(v) for v in sys.argv[5:9]] if len(sys.argv) > 8 else None
files = sorted(glob.glob(os.path.join(fd, '*.png')))[::step]
tw = 240
tiles = []
for f in files:
    im = cv2.imread(f)
    if crop: im = im[crop[1]:crop[3], crop[0]:crop[2]]
    th = int(round(im.shape[0] * tw / im.shape[1]))
    t = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(t, os.path.basename(f)[:-4], (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    tiles.append(t)
th = tiles[0].shape[0]
rows = []
for r in range(0, len(tiles), cols):
    row = tiles[r:r + cols]
    row += [np.full_like(tiles[0], 255)] * (cols - len(row))
    rows.append(np.hstack(row))
cv2.imwrite(outp, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(outp, len(files))
