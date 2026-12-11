"""VGGT (1B, CPU) on the photos of one unit at a time, background masked out with the SAM 2 silhouettes.
Compares VGGT's relative camera rotations, baseline directions and focal lengths with the per-view
calibrations in cams.json (fitted independently, one photo at a time). Output: JSON of the comparisons."""
import sys, json, glob, time
import numpy as np, cv2, torch
from vggt.models.vggt import VGGT
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
torch.set_num_threads(4)
ROOT = '/tmp/recon'
cams = json.load(open(f'{ROOT}/views/cams.json'))
GROUPS = {'GSO-25 unit B': ['i06', 'i16', 'i11'], 'GSO-25 unit A': ['i40', 'i33'],
          'GSO-30 116890': ['i02', 'i04'], 'GSO-10 243101-HTI': ['i03', 'i01']}
OUT = sys.argv[1]
S = 518
t0 = time.time()
model = VGGT.from_pretrained("facebook/VGGT-1B").eval()
print('loaded', round(time.time() - t0, 1), 's', flush=True)


def prep(vid):
    img = cv2.imread(glob.glob(f'{ROOT}/src/img/{vid}.*')[0])
    m = cv2.imread(f'{ROOT}/work/sam_{vid}.png', 0) > 127
    m = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    img = img.copy(); img[~m] = 255
    ys, xs = np.nonzero(m)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    half = 0.5 * 1.25 * max(xs.max() - xs.min(), ys.max() - ys.min())
    x0, y0 = cx - half, cy - half; sc = S / (2 * half)
    M = np.array([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    crop = cv2.warpAffine(img, M, (S, S), flags=cv2.INTER_AREA, borderValue=(255, 255, 255))
    t = torch.from_numpy(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).float().permute(2, 0, 1) / 255.0
    return t, dict(x0=float(x0), y0=float(y0), scale=float(sc))


def rot_angle(Ra):
    return float(np.degrees(np.arccos(np.clip((np.trace(Ra) - 1) / 2, -1, 1))))


res = {}
for gname, vids in GROUPS.items():
    t1 = time.time()
    ims, tf = zip(*[prep(v) for v in vids])
    x = torch.stack(ims)[None]
    with torch.no_grad():
        pr = model(x)
    E, K = pose_encoding_to_extri_intri(pr['pose_enc'], x.shape[-2:])
    E, K = E[0].numpy().astype(float), K[0].numpy().astype(float)
    out = {'views': vids, 'seconds': round(time.time() - t1, 1), 'pairs': {}, 'focal': {}}
    Ro, Co = {}, {}
    for v in vids:
        Rv, _ = cv2.Rodrigues(np.array(cams[v]['rvec'], float)); Ro[v] = Rv
        Co[v] = -Rv.T @ np.array(cams[v]['tvec'], float)
    Rg = {v: E[k][:, :3] for k, v in enumerate(vids)}
    Cg = {v: -E[k][:, :3].T @ E[k][:, 3] for k, v in enumerate(vids)}
    for k, v in enumerate(vids):
        fx = K[k][0, 0] / tf[k]['scale']; fy = K[k][1, 1] / tf[k]['scale']
        out['focal'][v] = dict(vggt_f_px=round(0.5 * (fx + fy), 1), ours_f_px=round(cams[v]['f'], 1),
                               ratio=round(0.5 * (fx + fy) / cams[v]['f'], 3))
    for a in range(len(vids)):
        for b in range(a + 1, len(vids)):
            va, vb = vids[a], vids[b]
            Rab_o = Ro[vb] @ Ro[va].T; Rab_g = Rg[vb] @ Rg[va].T
            d_o = Ro[va] @ (Co[vb] - Co[va]); d_o /= np.linalg.norm(d_o)
            d_g = Rg[va] @ (Cg[vb] - Cg[va]); d_g /= np.linalg.norm(d_g)
            out['pairs'][f'{va}-{vb}'] = dict(
                rel_rot_ours_deg=round(rot_angle(Rab_o), 2), rel_rot_vggt_deg=round(rot_angle(Rab_g), 2),
                rot_disagreement_deg=round(rot_angle(Rab_o.T @ Rab_g), 2),
                baseline_dir_disagreement_deg=round(float(np.degrees(np.arccos(np.clip(d_o @ d_g, -1, 1)))), 2))
    res[gname] = out
    print(gname, out['seconds'], 's', json.dumps(out['pairs']), json.dumps(out['focal']), flush=True)
    np.savez(f'{ROOT}/da2/vggt_{vids[0]}.npz', E=E, K=K, wp=pr['world_points'][0].numpy(), wpc=pr['world_points_conf'][0].numpy(),
             dep=pr['depth'][0].numpy(), tf=json.dumps(tf))
json.dump(res, open(OUT, 'w'), indent=1)
