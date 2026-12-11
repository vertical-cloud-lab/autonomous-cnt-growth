import sys, cv2, numpy as np, glob, os, json
src, out_json = sys.argv[1], sys.argv[2]
t0, fps, group = 97.0, 6.0, 3
files = sorted(glob.glob(os.path.join(src, 'f_*.jpg')))
sharp = []
for f in files:
    g = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    g = cv2.resize(g, (960, 540), interpolation=cv2.INTER_AREA)
    c = g[60:500, 200:760]
    sharp.append(float(cv2.Laplacian(c, cv2.CV_64F).var()))
sharp = np.array(sharp)
# exclusion windows (s): full-frame montage
excl = [(116.5, 119.2)]
keys = []
for s in range(0, len(files), group):
    idx = list(range(s, min(s + group, len(files))))
    best = max(idx, key=lambda i: sharp[i])
    t = t0 + best / fps
    if any(a <= t <= b for a, b in excl):
        continue
    keys.append({'idx': best, 't': round(t, 3), 'file': files[best], 'sharp': sharp[best]})
json.dump(keys, open(out_json, 'w'), indent=1)
print(len(keys), 'keyframes; sharpness pctl 10/50/90:', np.percentile([k['sharp'] for k in keys], [10, 50, 90]).round(1))
