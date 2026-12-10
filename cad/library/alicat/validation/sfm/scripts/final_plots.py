import sys, os, json, numpy as np, cv2, pycolmap, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sd = sys.argv[1]
C1, C2 = '#2a6f97', '#c44e52'
fig, ax = plt.subplots(figsize=(9.5, 4.8))
for k, (m, lab) in enumerate((('m0', 'back face'), ('m1', 'front face'))):
    v = json.load(open(f'{sd}/meas_{m}_valid.json')); g = json.load(open(f'{sd}/grad_{m}.json'))
    r_mask = [x['H'] / x['W'] for x in v]; r_fin = [x['H_fb'] / x['W'] for x in g]
    xs = np.linspace(-0.13, 0.13, len(r_mask))
    ax.scatter(k + xs - 0.18, r_mask, s=18, color='0.6', label='SAM silhouette, bottom at mask edge' if k == 0 else None)
    ax.scatter(k + xs + 0.18, r_fin, s=22, color=C1, label='gradient edges, bottom at flow-body top surface' if k == 0 else None)
for y, t in ((76.14 / 60.36, 'drawing: 76.14/60.36 = 1.261'), (78.1 / 60.36, 'photo fit: 78.1/60.36 = 1.294')):
    ax.axhline(y, color=C2, lw=0.9, ls='--'); ax.text(1.55, y + 0.0012, t, fontsize=9, color=C2, ha='right', va='bottom')
ax.set_xticks([0, 1]); ax.set_xticklabels(['back face (model 0, 13 views)', 'front face (model 1, 4 views)']); ax.set_xlim(-0.55, 1.6)
ax.set_ylabel('housing height / width'); ax.set_title('Per-view H/W, views square to the face', fontsize=11)
ax.legend(fontsize=8, frameon=False, loc='upper left'); plt.tight_layout(); plt.savefig(f'{sd}/hw_ratio_per_view.png', dpi=90); plt.close()
# bottom-edge illustration for one back view
nm = 'k_0355.jpg'; r = pycolmap.Reconstruction(f'{sd}/colmap_cls/sparse/0'); im = [i for i in r.images.values() if i.name == nm][0]
cam = list(r.cameras.values())[0]; f, cx, cy, kk = cam.params
S = np.load(f'{sd}/meas_m0_slice1.npz'); n, p0, cen, A3, B3, a, b = S['n'], S['p0'], S['cen'], S['A3'], S['B3'], S['a'], S['b']; rx, ry = S['rect'][:2]
ctr = p0 + cen[0] * a + cen[1] * b + rx * a + ry * b
fb = {x['name']: x for x in json.load(open(f'{sd}/fb_edge_m0.json'))}[nm]; gq = {x['name']: x for x in json.load(open(f'{sd}/grad_m0.json'))}[nm]
cw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world; Rm = cw.rotation.matrix(); t = cw.translation
def proj(X):
    Xc = X @ Rm.T + t; x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]; d = 1 + kk * (x * x + y * y); return np.stack([f * x * d + cx, f * y * d + cy], 1)
us = np.linspace(gq['left'], gq['right'], 50)
contact = proj(ctr + us[:, None] * A3 + fb['fb_edge_h'] * B3)
maskb = proj(ctr + us[:, None] * A3 + fb['mask_bottom_h'] * B3)
img = cv2.imread(f'{sd}/colmap/images/{nm}'); M = (cv2.imread(f'{sd}/refined/{nm}.png', 0) > 0).astype(np.uint8)
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
ov = img.copy(); cv2.drawContours(ov, cnts, -1, (0, 255, 0), 1)
cv2.polylines(ov, [np.round(contact).astype(np.int32).reshape(-1, 1, 2)], False, (255, 255, 0), 1)
yc = int(np.median(contact[:, 1])); xc = int(np.median(contact[:, 0]))
crop = ov[yc - 45:yc + 35, xc - 160:xc + 160]; crop = cv2.resize(crop, (crop.shape[1] * 3, crop.shape[0] * 3), interpolation=cv2.INTER_NEAREST)
cv2.putText(crop, 'green: SAM housing mask edge   cyan: contact line from flow-body top edge', (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
cv2.imwrite(f'{sd}/bottom_edge_example.png', crop)
print('saved')
