"""Line segments (OpenCV LSD) longer than 60 px in MiR's charger product render (kept in /tmp, not committed),
numbered by length; writes /tmp/an16/chg/lsd_segs.npy (and lsd_segs.json here, the derived numbers only)."""
import json, cv2, numpy as np
from PIL import Image
im = np.array(Image.open('/tmp/src16/img/charger-48v.png').convert('L'))
L = np.asarray(cv2.createLineSegmentDetector(cv2.LSD_REFINE_ADV).detect(im)[0]).reshape(-1, 4)
ln = np.hypot(L[:, 2] - L[:, 0], L[:, 3] - L[:, 1]); keep = np.where(ln > 60)[0]; keep = keep[np.argsort(-ln[keep])]
segs = [[k, *[round(float(v), 1) for v in L[i]], round(float(ln[i]), 1)] for k, i in enumerate(keep[:140])]
np.save('/tmp/an16/chg/lsd_segs.npy', np.array(segs))
json.dump({'columns': ['id', 'x0', 'y0', 'x1', 'y1', 'length_px'], 'segments': segs}, open(__file__.replace('lsd_segments.py', 'lsd_segs.json'), 'w'))
print(len(segs), 'segments')
