"""Fit every reference view: keypoint init -> multi-scale chamfer refinement. Saves cameras to /tmp/recon/views/cams.json."""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import fitview, camfit, chamfer, ovfit
from PIL import Image
g = fitview.model(); kp = g.keypoints()
views = sys.argv[1].split(',') if len(sys.argv) > 1 else ['i06', 'i40', 'i22', 'i47', 'i16', 'i11', 'i33', 'i03', 'i02', 'i04']
rough = json.load(open('/tmp/recon/views/rough_obs.json'))
try:
    cams = json.load(open(__import__('os').environ.get('CAMS_OUT', '/tmp/recon/views/cams.json')))
except Exception:
    cams = {}
fpri = {'i06': 2100, 'i40': 2100, 'i22': 2100, 'i16': 2100, 'i11': 2100, 'i33': 2100}
for v in views:
    img = f'/tmp/recon/src/img/{v}.jpg'
    try:
        obs = {k: tuple(x) for k, x in json.load(open(f'/tmp/recon/views/{v}_obs.json')).items()}
    except FileNotFoundError:
        obs = {k: tuple(x) for k, x in rough[v].items()}
    if v == 'i16': obs.pop('x1ypz0', None)
    if v == 'i11': obs.pop('x1ymz0', None)
    size = Image.open(img).size
    chamfer.CANNY.clear()
    if v in ('i01',): chamfer.CANNY.update(sigma=2.5, lo=8, hi=24)
    cam0 = camfit.fit(kp, obs, size, free_pp=False)
    gray = cv2.imread(img, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    ign = None
    if v in ('i02', 'i04'):
        import tapemask; ign = tapemask.tape_mask(img)
    if v in ('i45',):
        import tapemask; ign = tapemask.cable_mask(img, [obs[k] for k in obs])
    kpc = None
    if v in ('i06', 'i22', 'i45'):
        names = sorted(obs)
        kpc = (np.array([kp[n] for n in names], float), np.array([obs[n] for n in names], float))
    K1 = __import__('os').environ.get('FIT_K1') == '1'
    cam, e = chamfer.refine_ms(gray, g, cam0, free_pp=True, ignore=ign, kp=kpc, k1=K1)
    if kpc is not None:
        pr, _ = camfit.project(kpc[0], cam['f'], cam['cx'], cam['cy'], cam['rvec'], cam['tvec'], cam['k1'])
        print('  keypoint residuals px:', np.round(np.linalg.norm(pr - kpc[1], axis=1), 1).tolist())
    cams[v] = {k: (list(map(float, np.ravel(val))) if hasattr(val, '__len__') else float(val)) for k, val in cam.items()}
    cams[v]['size'] = list(size); cams[v]['init_rms'] = cam0['rms']
    print(f"{v}: init rms {cam0['rms']:.1f} px (f {cam0['f']:.0f}) -> f {cam['f']:.0f}, pp ({cam['cx']:.0f}, {cam['cy']:.0f}), "
          f"edge median {cam['edge_med']:.2f} px, inliers(<2px) {cam['edge_inl']:.2f}, rms(inl) {cam['edge_rms_inl']:.2f}")
    ovfit.draw(img, g, cam, f'/tmp/recon/work/ovc_{v}.png')
json.dump(cams, open(__import__('os').environ.get('CAMS_OUT', '/tmp/recon/views/cams.json'), 'w'), indent=1)
