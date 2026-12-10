"""Plate and contacts on the calibrated product render (calibration D from chg_measure.py), plate top at t = 20,
22, 24 mm (the MiR250 drives over it with 25 to 28 mm ground clearance). Also the foot and the body's bottom."""
import json, numpy as np, cv2
from PIL import Image
from scipy.optimize import least_squares
exec(open('/tmp/an16/chg/chg_measure.py').read().split('# contacts: orange pixels')[0])   # calib(), hit(), PT, FEAT, S
rgb = np.array(Image.open('/tmp/src16/img/charger-48v.png').convert('RGB'))
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
orange = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 120)
n, lab, st, cen = cv2.connectedComponentsWithStats(orange.astype(np.uint8), 8)
blobs = sorted([i for i in range(1, n) if st[i, 4] > 800], key=lambda i: cen[i][0])
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ramp_top = [(805.3, 970.5), (833.5, 979.4), (886.0, 988.0), (926.9, 999.2), (960.9, 1009.8), (1001.8, 1021.1), (1030.1, 1036.3), (1079.2, 1048.8)]
res = {}
for cam in ('ortho', 'center'):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R']); C, W, xf, e = calib(K, R, PT)
    fb = hit(K, R, C, (633.5, 779.6), Z, 0.0)                       # foot: front-left bottom corner on the floor
    ft = hit(K, R, C, (632.0, 721.0), X, fb[0])                     # foot: top of its front-left edge
    fr = hit(K, R, C, (687.0, 780.0), Z, 0.0)                       # foot: front-right bottom corner
    bl = hit(K, R, C, (632.5, 719.0), X, xf)                        # body front-bottom edge above the foot
    floor_under_front = [hit(K, R, C, u, X, xf) for u in ((511.7, 690.0),)]
    print(f'{cam}: W {W:.1f}, xf {xf:.1f}, rms {np.sqrt((e**2).mean()):.2f} px; foot front x {fb[0]:.0f}, y {fb[1]:.0f} to {fr[1]:.0f}, top z {ft[2]:.1f}; '
          f'body front-bottom edge z {bl[2]:.1f} (at y {bl[1]:.0f})')
    for t in (20.0, 22.0, 24.0):
        rt = np.array([hit(K, R, C, u, Z, t) for u in ramp_top]); strips = []
        for i in blobs:
            ys, xs = np.where(lab == i); Q = np.array([hit(K, R, C, (x, y), Z, t + 0.5)[:2] for x, y in zip(xs[::3], ys[::3])])
            x0, x1 = np.percentile(Q[:, 0], [1, 99]); y0, y1 = np.percentile(Q[:, 1], [2, 98]); strips.append((x0, x1, y0, y1))
        cy = [0.5 * (s[2] + s[3]) for s in strips]
        print(f'  t {t:.0f}: ramp top edge x {rt[:,0].mean():.0f} (+/- {rt[:,0].std():.1f}), y {rt[0,1]:.0f}..{rt[-1,1]:.0f}; strips: ' +
              '; '.join(f'x {s[0]:.0f}-{s[1]:.0f} y {s[2]:.0f}-{s[3]:.0f}' for s in strips) + f'; strip centers y {np.round(cy,0)}, mid {np.mean(cy):.0f}')
        res[f'{cam}_t{int(t)}'] = dict(W=W, xf=xf, ramp_top_x=float(rt[:, 0].mean()), strips=[list(map(float, s)) for s in strips], strip_mid_y=float(np.mean(cy)))
    res[cam + '_foot'] = dict(front_x=float(fb[0]), y=[float(fb[1]), float(fr[1])], top_z=float(ft[2]), body_bottom_z=float(bl[2]))
json.dump(res, open('/tmp/an16/chg/chg_plate.json', 'w'), indent=1)
