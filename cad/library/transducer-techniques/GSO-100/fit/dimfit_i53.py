"""Dimension fits on the GSO-1K photo (i53) at its refined camera: box ratios (W, H; L is the scale) jointly
with the camera, then local features (bolt-down x, set screws y, pins y and z, counterbore and notch) with
the camera held. Same functions as the other twelve views (dimfit.fit)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/recon/scripts')
import dimfit, tapemask, chamfer
c = json.load(open('/tmp/recon/i53b/cam_refine.json'))
obs = json.load(open('/tmp/recon/i53b/obs.json'))
img = '/tmp/recon/src/img/i53.jpg'
_orig = dimfit.load_view
def load_view(v, cams):
    if v != 'i53':
        return _orig(v, cams)
    chamfer.CANNY.clear()
    gray = cv2.imread(img, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    ign = tapemask.cable_mask(img, list(obs.values()))
    k = cams[v]
    return gray, ign, dict(f=k['f'], cx=k['cx'], cy=k['cy'], rvec=np.array(k['rvec']), tvec=np.array(k['tvec']), k1=k.get('k1', 0.0))
dimfit.load_view = load_view
cams = {'i53': c}
res = {}
r = dimfit.fit('i53', cams, ['W', 'H'], None, free_cam=True)
res['box'] = r['dims'] | {f'sd_{k}': v for k, v in r['sd'].items()} | dict(med=r['med'], inl=r['inl'])
print('box', res['box'])
cam_box = r['cam']
cams = {'i53': {k: (list(map(float, np.ravel(v))) if hasattr(v, '__len__') else float(v)) for k, v in cam_box.items()}}
for names, groups in ((['X_BOLT', 'SET_Y'], ['cb', 'set_top']), (['PIN_Y', 'PIN_Z'], ['pins']), (['CB_D'], ['cb']), (['NOTCH_W'], ['notch_top'])):
    try:
        r = dimfit.fit('i53', cams, names, groups, free_cam=False, x0=dict(W=res['box']['W'], H=res['box']['H']))
        res['+'.join(names)] = r['dims'] | {f'sd_{k}': v for k, v in r['sd'].items()} | dict(med=r['med'], inl=r['inl'], n=r['n'])
        print(names, res['+'.join(names)])
    except Exception as e:
        print(names, 'failed', repr(e)[:200])
json.dump(res, open('/tmp/recon/i53b/dims.json', 'w'), indent=1)
