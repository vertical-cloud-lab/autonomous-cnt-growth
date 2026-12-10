"""Single-dimension fits on the GSO-1K photo (H alone, W alone; camera free, then held), reusing dimfit_i53.py's setup.
Writes /tmp/recon/i53b/dims_single.json."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/recon/scripts')
exec(open('/tmp/recon/scripts/dimfit_i53.py').read().split("cams = {'i53': c}")[0])
cams = {'i53': c}
out = {}
for names in (['H'], ['W']):
    r = dimfit.fit('i53', cams, names, None, free_cam=True)
    out[names[0]] = dict(val=r['dims'][names[0]], sd=r['sd'][names[0]], med=r['med'], inl=r['inl'], f=float(r['cam']['f']), cx=float(r['cam']['cx']), cy=float(r['cam']['cy']))
    print(names, out[names[0]])
r = dimfit.fit('i53', cams, ['H'], None, free_cam=False)
out['H_cam_held'] = dict(val=r['dims']['H'], sd=r['sd']['H'], med=r['med'], inl=r['inl'])
print('H cam held', out['H_cam_held'])
json.dump(out, open('/tmp/recon/i53b/dims_single.json', 'w'), indent=1)
