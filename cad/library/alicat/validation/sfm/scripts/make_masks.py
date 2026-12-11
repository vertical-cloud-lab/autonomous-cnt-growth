import sys, os, json, cv2, numpy as np
keys = json.load(open(sys.argv[1])); mdir = sys.argv[2]; out = sys.argv[3]
os.makedirs(os.path.join(out, 'images'), exist_ok=True); os.makedirs(os.path.join(out, 'masks'), exist_ok=True)
os.makedirs(os.path.join(out, 'labels'), exist_ok=True)
# NPT 1/4 caption box: orange/yellow text, strongest in the 119.2-124.0 s stretch
cap = [k for k in keys if 119.2 <= k['t'] <= 124.05]
best, bbox = 0, None
for k in cap:
    hsv = cv2.cvtColor(cv2.imread(k['file']), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 12) & (hsv[..., 0] <= 40) & (hsv[..., 1] > 100) & (hsv[..., 2] > 150)).astype(np.uint8)
    m[:300] = 0; m[950:] = 0
    n = int(m.sum())
    if n > best:
        ys, xs = np.nonzero(m); best = n
        bbox = (max(xs.min() - 25, 0), max(ys.min() - 25, 0), xs.max() + 25, ys.max() + 25)
print('caption bbox', bbox, 'px', best)
info = []
for k in keys:
    lp = os.path.join(mdir, f"lab_{k['idx']:04d}.png")
    if not os.path.exists(lp): continue
    im = cv2.imread(k['file'])
    lab = cv2.resize(cv2.imread(lp, 0), (1920, 1080), interpolation=cv2.INTER_NEAREST)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    reg = hsv[400:1000, 250:650]
    page = float(((reg[..., 1] < 45) & (reg[..., 2] > 170)).mean())
    m = (lab > 0).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((11, 11), np.uint8))
    flags = []
    if page > 0.5: m[:, :880] = 0; lab[:, :880] = 0; flags.append('page')
    if 119.2 <= k['t'] <= 124.05 and bbox is not None:
        x0, y0, x1, y1 = bbox; m[y0:y1, x0:x1] = 0; lab[y0:y1, x0:x1] = 0; flags.append('caption')
    if k['t'] < 98.3:
        m[:, :900] = 0; flags.append('title')   # MC SERIES title text on the left
    name = f"k_{k['idx']:04d}.jpg"
    dst = os.path.join(out, 'images', name)
    if not os.path.exists(dst): os.symlink(k['file'], dst)
    cv2.imwrite(os.path.join(out, 'masks', name + '.png'), m)
    cv2.imwrite(os.path.join(out, 'labels', name + '.png'), lab)
    info.append({'name': name, 't': k['t'], 'page': round(page, 2), 'flags': flags, 'mask_frac': round(float((m > 0).mean()), 3)})
json.dump(info, open(os.path.join(out, 'mask_info.json'), 'w'), indent=1)
print(len(info), 'images;', sum('page' in i['flags'] for i in info), 'page frames;', sum('caption' in i['flags'] for i in info), 'caption frames')
print('mask fraction pctl 5/50/95', np.percentile([i['mask_frac'] for i in info], [5, 50, 95]).round(3))
print('page frames t:', [i['t'] for i in info if 'page' in i['flags']][:3], '...', [i['t'] for i in info if 'page' in i['flags']][-3:])
