"""Score a mesh of a KF clamp against the John Morris turntable clips.
The mesh must be in Lesker's frame, in mm (optionally after a 4x4 transform --T).
For every stored camera it renders the mesh silhouette (pinhole + SIMPLE_RADIAL k1) and compares
it with the SAM 2.1 mask: IoU, symmetric contour distance (mean, p95; px and mm at the part).
If <pn>/points.npy exists, it also reports the points-to-mesh distance (median, p90, mm).
Usage: python score_mesh.py --pn QF25-100-C --mesh ours.stl [--T T.npy] [--out score.json] [--pose turntable|refined]"""
import sys, os, json, argparse
import numpy as np, cv2, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from camlib import render, iou, contour_dist

ap = argparse.ArgumentParser()
ap.add_argument('--pn', required=True); ap.add_argument('--mesh', required=True)
ap.add_argument('--T', default=None); ap.add_argument('--out', default=None)
ap.add_argument('--pose', default='chosen', choices=['chosen', 'turntable', 'refined'])
a = ap.parse_args()
base = os.path.join(HERE, a.pn)
cams = json.load(open(os.path.join(base, 'cameras.json')))
m = trimesh.load(a.mesh, force='mesh', process=False)
V = np.asarray(m.vertices, float); F = np.asarray(m.faces, int)
if a.T:
    T = np.load(a.T); V = V @ T[:3, :3].T + T[:3, 3]
intr = cams['intrinsics']; f, k1 = intr['f'], intr['k1']
H, W = cams['image_size'][1], cams['image_size'][0]
cen = V.mean(0)
rows = []
for fr in cams['frames']:
    key = {'chosen': '', 'turntable': '_turntable', 'refined': '_refined'}[a.pose]
    R = np.array(fr['R' + key]); t = np.array(fr['t' + key])
    mask = cv2.imread(os.path.join(base, fr['mask']), 0) > 0
    sil = render(V, F, R, t, f, k1)
    d = contour_dist(sil, mask)
    z = float((R @ cen + t)[2]); mmpp = z / f
    rows.append({'view': fr['view'], 'iou': round(iou(sil, mask), 4),
                 'contour_mean_px': round(float(d.mean()), 2), 'contour_p95_px': round(float(np.percentile(d, 95)), 2),
                 'contour_mean_mm': round(float(d.mean() * mmpp), 3), 'contour_p95_mm': round(float(np.percentile(d, 95) * mmpp), 3),
                 'mm_per_px': round(mmpp, 5)})
ious = np.array([r['iou'] for r in rows]); cm = np.array([r['contour_mean_px'] for r in rows])
out = {'pn': a.pn, 'mesh': os.path.abspath(a.mesh), 'T': a.T, 'pose': a.pose,
       'summary': {'iou_mean': round(float(ious.mean()), 4), 'iou_median': round(float(np.median(ious)), 4),
                   'iou_min': round(float(ious.min()), 4),
                   'contour_mean_px': round(float(cm.mean()), 2),
                   'contour_mean_mm': round(float(np.mean([r['contour_mean_mm'] for r in rows])), 3),
                   'contour_p95_px_mean': round(float(np.mean([r['contour_p95_px'] for r in rows])), 2),
                   'contour_p95_mm_mean': round(float(np.mean([r['contour_p95_mm'] for r in rows])), 3)},
       'reference_views': {k: next(r for r in rows if r['view'] == v) for k, v in cams.get('reference_views', {}).items()},
       'frames': rows}
pp = os.path.join(base, 'points.npy')
if os.path.exists(pp):
    P = np.load(pp)
    if len(P):
        _, dist, _ = trimesh.proximity.closest_point(trimesh.Trimesh(V, F, process=False), P)
        out['points_to_mesh_mm'] = {'n': int(len(P)), 'median': round(float(np.median(dist)), 3),
                                    'p90': round(float(np.percentile(dist, 90)), 3)}
s = out['summary']
print('%s  IoU mean %.4f (median %.4f, min %.4f)  contour mean %.2f px / %.3f mm, p95 %.2f px / %.3f mm' % (
    a.pn, s['iou_mean'], s['iou_median'], s['iou_min'], s['contour_mean_px'], s['contour_mean_mm'],
    s['contour_p95_px_mean'], s['contour_p95_mm_mean']))
for k, r in out['reference_views'].items():
    print('  %-9s v%02d  IoU %.4f  contour %.2f px (%.3f mm)' % (k, r['view'], r['iou'], r['contour_mean_px'], r['contour_mean_mm']))
if 'points_to_mesh_mm' in out: print('  points to mesh:', out['points_to_mesh_mm'])
op = a.out or os.path.join(base, 'score_' + os.path.splitext(os.path.basename(a.mesh))[0] + '.json')
json.dump(out, open(op, 'w'), indent=1); print('wrote', op)
