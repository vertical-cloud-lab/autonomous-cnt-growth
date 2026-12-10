#!/usr/bin/env python3
"""Subpixel edge rows on a photo: where each 3-px-wide column profile crosses the midpoint of its 10th and 90th
percentiles. Gives the edge check points in label_points.json (S4: the outlet end face's top edge and the housing's
bottom seam).

    python edge_rows.py <photo> <v0,v1> <u1,u2,...>
"""
import sys, cv2, numpy as np
img = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE).astype(float)
y0, y1 = map(int, sys.argv[2].split(","))
for x in map(int, sys.argv[3].split(",")):
    col = img[y0:y1, x - 1:x + 2].mean(axis=1)
    lo, hi = np.percentile(col, 10), np.percentile(col, 90)
    mid = (lo + hi) / 2
    # crossings with subpixel interpolation
    s = np.sign(col - mid)
    idx = np.where(np.diff(s) != 0)[0]
    xs = [round(float(y0 + i + (mid - col[i]) / (col[i + 1] - col[i])), 2) for i in idx]
    print(x, "lo %.0f hi %.0f" % (lo, hi), "crossings", xs)
