"""Consecutive-frame differences and sharpness, to find duplicate stills and the spin period.
Usage: python frame_diffs.py <pn_dir>"""
import sys, os, glob, json
import numpy as np, cv2
d = sys.argv[1]
files = sorted(glob.glob(os.path.join(d, 'frames_all', '*.png')))
prev = None
diffs = []
small = []
for f in files:
    g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
    s = cv2.resize(g, (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32)
    small.append(s)
    if prev is not None:
        diffs.append(float(np.abs(s - prev).mean()))
    prev = s
diffs = np.array(diffs)
np.save(os.path.join(d, 'small_frames.npy'), np.array(small))
print('n', len(files), 'diff stats: min %.3f med %.3f max %.3f' % (diffs.min(), np.median(diffs), diffs.max()))
print('consecutive diffs (x100, first 120):')
print(' '.join('%d' % (100 * v) for v in diffs[:120]))
print(' '.join('%d' % (100 * v) for v in diffs[120:240]))
print(' '.join('%d' % (100 * v) for v in diffs[240:]))
