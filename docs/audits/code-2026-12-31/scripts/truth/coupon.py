import numpy as np
from common import *
d = np.load(ROOT + '/simulation/coupled-cht/out/cht/byua_950_coarse_bare_coupon.npz')
print({k: (d[k].shape, float(np.min(d[k])), float(np.max(d[k]))) for k in d.files})
cm = G.CouponMap.load()
print('offsets', cm.offsets_K, 'within sd', cm.within_sd_K)
gx, gy, Tm = d['gx'] * 1e3, d['gy'] * 1e3, d['T']
X, Y = np.meshgrid(gx, gy)
for xc in (-4.5, 0.0, 4.5):
    m = (np.abs(X - xc) <= 2.0) & (np.abs(Y) <= 6.5)
    print('stripe at', xc, 'cells', int(m.sum()))
cen = (np.abs(Y) < 1.0) & (np.abs(X) < 1.0)
print('center cells', int(cen.sum()), 'T center', float(Tm[cen].mean()))
# is the map symmetric? the stripes at -4.5 and +4.5 differ by 4.4 K
print('row through y=0, x from -10 to 10 mm (every 8th cell):', np.round(Tm[np.argmin(np.abs(gy)), ::8] - Tm[cen].mean(), 2))
