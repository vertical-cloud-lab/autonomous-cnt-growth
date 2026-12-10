import sys, os, json, numpy as np, cv2, pycolmap, scipy.ndimage as ndi
recdir, maskdir, s1npz, edges_json, valid_json, out = sys.argv[1:7]
S = np.load(s1npz); n, p0, cen, A3, B3 = S['n'], S['p0'], S['cen'], S['A3'], S['B3']; a, b = S['a'], S['b']; rx, ry, w, h, ang = S['rect']
E = {e['name']: e for e in json.load(open(edges_json))}; Vd = json.load(open(valid_json))
top = np.median([q['top'] for q in Vd]); Wf = np.median([q['W'] for q in Vd]); L0 = np.median([q['left'] for q in Vd]); R0 = np.median([q['right'] for q in Vd])
ctr = p0 + cen[0] * a + cen[1] * b + rx * a + ry * b - 0.02 * n
r = pycolmap.Reconstruction(recdir); cam = list(r.cameras.values())[0]; f, cx, cy, k = cam.params
byname = {im.name: im for im in r.images.values()}
step = 0.004
gu = np.arange(-0.9 * Wf, 0.9 * Wf, step); gs = np.arange(-2.0, 2.5, step)
rows = []
for delta in (0.03, 0.06, 0.10):
    o = ctr + (top - delta) * B3
    Ug, Sg = np.meshgrid(gu, gs, indexing='ij'); X = (o + Ug[..., None] * A3 - Sg[..., None] * n).reshape(-1, 3)
    for nm, e in sorted(E.items()):
        if not (e['vc'] > top + 0.3 and L0 < e['uc'] < R0): continue
        im = byname[nm]; M = cv2.imread(os.path.join(maskdir, nm + '.png'), 0) > 0
        cw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
        Rm = cw.rotation.matrix(); t = cw.translation
        Xc = X @ Rm.T + t; z = Xc[:, 2]; z = np.where(z > 1e-6, z, np.nan); x, y = Xc[:, 0] / z, Xc[:, 1] / z; dd = 1 + k * (x * x + y * y)
        u = f * x * dd + cx; v = f * y * dd + cy; ok = np.isfinite(u) & (u >= 0) & (u <= 1919) & (v >= 0) & (v <= 1079)
        ins = np.zeros(len(X), bool); ins[ok] = M[np.round(v[ok]).astype(int), np.round(u[ok]).astype(int)]
        reg = ins.reshape(Ug.shape); lab, nl = ndi.label(reg)
        if nl == 0: continue
        sz = ndi.sum(reg, lab, range(1, nl + 1)); reg = lab == (np.argmax(sz) + 1)
        far = []
        for i in np.nonzero((gu > L0 + 0.15 * Wf) & (gu < R0 - 0.15 * Wf))[0]:
            j = np.nonzero(reg[i])[0]
            if len(j): far.append(gs[j.max()])
        Dm = np.median(far) + step / 2 + 0.02
        lefs, rigs = [], []
        for j in np.nonzero((gs > 0.2 * Dm) & (gs < 0.8 * Dm))[0]:
            i = np.nonzero(reg[:, j])[0]
            if len(i): lefs.append(gu[i.min()]); rigs.append(gu[i.max()])
        Wt = np.median(rigs) - np.median(lefs) + step
        rows.append(dict(name=nm, delta=delta, D=float(Dm), Wtop=float(Wt), far_inframe=bool(ok.reshape(Ug.shape)[reg].all())))
        print(f'{nm} delta={delta:.2f} cam(u={e["uc"]:+.2f}, v={e["vc"]:+.2f}, d={e["dist"]:+.2f}) D={Dm:.4f} Wtop={Wt:.4f} D/Wtop={Dm / Wt:.4f} D/Wface={Dm / Wf:.4f}')
json.dump(rows, open(out, 'w'), indent=0)
for delta in (0.03, 0.06, 0.10):
    q = [x for x in rows if x['delta'] == delta]
    if q: print(f'delta {delta}: n={len(q)} median D={np.median([x["D"] for x in q]):.4f} median D/Wface={np.median([x["D"] for x in q]) / Wf:.4f} median D/Wtop={np.median([x["D"] / x["Wtop"] for x in q]):.4f}')
print('W_face (back views) =', round(float(Wf), 4), 'top =', round(float(top), 4))
