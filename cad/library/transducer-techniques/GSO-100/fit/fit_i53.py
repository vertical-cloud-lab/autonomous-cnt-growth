"""Second attempt at the GSO-1K listing photo (i53): point features first (pins, counterbore, set screws,
top corners), then chamfer refinement with the cable masked and the point features as constraints."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/recon/scripts')
import fitview, camfit, chamfer, ovfit, tapemask
from PIL import Image
g = fitview.model(); kp = g.keypoints()
img = '/tmp/recon/src/img/i53.jpg'
obs = {'x1ymz1': (600, 566), 'x1ypz1': (646, 619), 'x0ypz1': (883, 567), 'x0ymz1': (803, 527),
       'pin_ym': (615.5, 627), 'pin_yp': (646, 658.5), 'cb_top': (814.5, 553), 'set_top_ym': (788, 540), 'set_top_yp': (838, 568)}
json.dump(obs, open('/tmp/recon/i53b/obs.json', 'w'))
size = Image.open(img).size
cam0 = camfit.fit(kp, obs, size, free_pp=False)
names = sorted(obs)
P = np.array([kp[n] for n in names], float); uv = np.array([obs[n] for n in names], float)
pr, _ = camfit.project(P, cam0['f'], cam0['cx'], cam0['cy'], cam0['rvec'], cam0['tvec'], cam0.get('k1', 0.0))
print('init: f %.0f rms %.2f px' % (cam0['f'], cam0['rms']))
for n, a, b in zip(names, pr, uv):
    print(f'  {n:12s} resid {np.linalg.norm(a-b):5.1f} px  pred ({a[0]:.0f},{a[1]:.0f}) obs ({b[0]:.0f},{b[1]:.0f})')
# predicted bottom corners and other features, to compare with the photo
for n in ('x1ypz0', 'x0ypz0', 'x1ymz0', 'notch_top_apex', 'cable_exit'):
    q, _ = camfit.project(np.array([kp[n]], float), cam0['f'], cam0['cx'], cam0['cy'], cam0['rvec'], cam0['tvec'], cam0.get('k1', 0.0))
    print(f'  predicted {n}: ({q[0][0]:.0f},{q[0][1]:.0f})')
mode = sys.argv[1] if len(sys.argv) > 1 else 'init'
cam = cam0
if mode == 'refine':
    gray = cv2.imread(img, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    ign = tapemask.cable_mask(img, [obs[k] for k in obs])
    pts = [n for n in names if not n.startswith('x0ymz1')]
    kpc = (np.array([kp[n] for n in pts], float), np.array([obs[n] for n in pts], float))
    cam, e = chamfer.refine_ms(gray, g, cam0, free_pp=True, ignore=ign, kp=kpc)
    pr, _ = camfit.project(kpc[0], cam['f'], cam['cx'], cam['cy'], cam['rvec'], cam['tvec'], cam['k1'])
    print('refined: f %.0f pp (%.0f,%.0f) edge median %.2f inl %.2f' % (cam['f'], cam['cx'], cam['cy'], cam['edge_med'], cam['edge_inl']))
    print('  keypoint residuals px:', dict(zip(pts, np.round(np.linalg.norm(pr - kpc[1], axis=1), 1).tolist())))
out = {}
for k, v in cam.items():
    try:
        out[k] = list(map(float, np.ravel(v))) if hasattr(v, '__len__') else float(v)
    except (TypeError, ValueError):
        pass
out['size'] = list(size)
json.dump(out, open(f'/tmp/recon/i53b/cam_{mode}.json', 'w'), indent=1)
ovfit.draw(img, g, cam, f'/tmp/recon/i53b/ov_{mode}.png')
