import sys, os, numpy as np, pycolmap
src, dst, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
r = pycolmap.Reconstruction(src)
for cid, cam in r.cameras.items():
    p = np.array(cam.params); p[0] *= scale; cam.params = p
o = pycolmap.BundleAdjustmentOptions()
for attr, val in (('refine_focal_length', False), ('refine_principal_point', False), ('refine_extra_params', True)):
    if hasattr(o, attr): setattr(o, attr, val)
print('mre before', round(r.compute_mean_reprojection_error(), 3))
try:
    pycolmap.bundle_adjustment(r, o)
except TypeError as e:
    print('BA call failed', e); raise
print('scale', scale, 'cam', np.round(list(r.cameras.values())[0].params, 4), 'mre after', round(r.compute_mean_reprojection_error(), 3))
os.makedirs(dst, exist_ok=True); r.write(dst)
