"""Write <pn>/cameras.json from fit.json (silhouette fallback) and views.json, and export Lesker's
mesh as an STL in mm (check reference, /tmp only). Usage: python build_cameras.py <PN>"""
import sys, os, json
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(__file__))
from camlib import load_lesker, turntable_poses, W, H
pn = sys.argv[1]
base = os.path.join('/tmp/kfwork/video', pn)
fit = json.load(open(os.path.join(base, 'fit.json'))); vj = json.load(open(os.path.join(base, 'views.json')))
V, F, s = load_lesker(pn)
trimesh.Trimesh(V, F, process=False).export(os.path.join(base, 'lesker_mm.stl'))
prof = fit['profile']; best = max(p[1] for p in prof)
ok = [p[0] for p in prof if p[1] >= best - 0.005]
TT = turntable_poses(np.array(fit['q_best']), fit['sigma'], fit['ctr'])
frames = []
areas = []
import cv2
for k, pv in enumerate(fit['per_view']):
    Rt, tt = TT[k]
    small = pv['delta_rot_deg'] < 3.0 and pv['delta_t_mm'] < 3.0 and pv['iou_half_refined'] >= pv['iou_half_turntable']
    R, t = (np.array(pv['R']), np.array(pv['t'])) if small else (Rt, tt)
    v = vj['views'][k]
    m = cv2.imread(os.path.join(base, 'masks', f'v{k:02d}.png'), 0) > 0; areas.append(int(m.sum()))
    frames.append({'view': k, 'image': v['image'], 'mask': f'masks/v{k:02d}.png', 'timestamp_s': v['timestamp_s'],
                   'occurrence_timestamps_s': v['occurrence_timestamps_s'], 'video_frames_first_run': v['video_frames_first_run'],
                   'pose_source': 'refined' if small else 'turntable',
                   'R': R.tolist(), 't': t.tolist(), 'R_turntable': Rt.tolist(), 't_turntable': tt.tolist(),
                   'R_refined': pv['R'], 't_refined': pv['t'],
                   'refine_delta_rot_deg': round(pv['delta_rot_deg'], 3), 'refine_delta_t_mm': round(pv['delta_t_mm'], 3)})
kf = int(np.argmax(areas)); ke = int(np.argmin(areas)); ko = (kf + 4) % 32
q = fit['q_best']
cams = {'pn': pn, 'source_video': {'QF25-100-C': 'https://www.youtube.com/watch?v=yZifIk3e-po',
                                   'QF16-075-C': 'https://www.youtube.com/watch?v=2Os3C5cARsw'}[pn],
        'image_size': [W, H], 'fps': vj['fps'],
        'frames_note': 'the clip is a 32-photo product spin (each photo held 2-3 video frames, looped 5 times); '
                       'each view is the mean of every video frame showing that photo (4K source, area-downscaled to 1920x1080)',
        'lesker_mesh_scale_applied': s, 'world_frame': "Lesker's mesh frame, millimeters",
        'camera_convention': 'x_cam = R @ X_world + t (world-to-camera, OpenCV axes: x right, y down, z forward); '
                             'u = f*(1+k1*r2)*x/z + cx, v = f*(1+k1*r2)*y/z + cy, r2 = (x/z)^2+(y/z)^2 (COLMAP SIMPLE_RADIAL)',
        'calibration_method': 'silhouette fallback (SfM fragmented): turntable model (13 params, 32 views) fitted to SAM masks '
                              'by IoU with Lesker mesh, then per-view 6-DoF refinement accepted only if < 3 deg and < 3 mm',
        'intrinsics': {'f': fit['f_best'], 'cx': W / 2, 'cy': H / 2, 'k1': 0.0,
                       'f_range_within_0.005_iou': [min(ok), max(ok)],
                       'f_profile_iou_quarter_res': [[p[0], round(p[1], 4)] for p in prof],
                       'k1_note': 'k1 fixed at 0: the part spans |r| < 0.1 (normalized), so k1 is not observable from these clips'},
        'turntable': {'sigma': fit['sigma'], 'step_deg': float(np.degrees(2 * np.pi / 32 + q[11])),
                      'elevation_deg': float(np.degrees(q[5])), 'roll_deg': float(np.degrees(q[6])),
                      'distance_mm': float(q[9])},
        'reference_views': {'front_on': kf, 'oblique': ko, 'edge_on': ke},
        'frames': frames}
json.dump(cams, open(os.path.join(base, 'cameras.json'), 'w'), indent=1)
print(pn, 'f', round(fit['f_best']), 'f range', min(ok), max(ok), 'refined accepted', sum(f_['pose_source'] == 'refined' for f_ in frames),
      'ref views', cams['reference_views'], 'step %.3f deg elev %.2f deg Z %.1f mm' % (cams['turntable']['step_deg'], cams['turntable']['elevation_deg'], q[9]))
