"""Merge Lesker-mesh scores, SfM attempt summary and triangulated-point summary into cameras.json.
Usage: python merge_scores.py <PN>"""
import sys, os, json
pn = sys.argv[1]; base = os.path.join('/tmp/kfwork/video', pn)
cams = json.load(open(os.path.join(base, 'cameras.json')))
sc = json.load(open(os.path.join(base, 'score_lesker_mm.json')))
by = {r['view']: r for r in sc['frames']}
for fr in cams['frames']:
    r = by[fr['view']]
    fr['iou_lesker'] = r['iou']; fr['contour_mean_px'] = r['contour_mean_px']; fr['contour_p95_px'] = r['contour_p95_px']
    fr['contour_mean_mm'] = r['contour_mean_mm']; fr['contour_p95_mm'] = r['contour_p95_mm']; fr['mm_per_px'] = r['mm_per_px']
cams['lesker_score_summary'] = sc['summary']
cams['lesker_points_to_mesh_mm'] = sc.get('points_to_mesh_mm')
cams['reference_view_scores'] = sc['reference_views']
sfm = json.load(open(os.path.join(base, 'sfm', 'base', 'summary.json')))
cams['sfm_attempt'] = {'result': 'fragmented: no model spans the turn, so cameras come from the silhouette fallback',
                       'keypoints_per_image': sfm['keypoints_per_image'],
                       'models': [{k: m[k] for k in ('registered', 'points', 'mean_reproj_px', 'params', 'images')} for m in sfm['models']]}
cams['triangulated_points'] = json.load(open(os.path.join(base, 'points_summary.json')))
cams['triangulated_points']['note'] = ('verified SIFT matches of the masked SfM database, triangulated two-view with these cameras '
                                       '(both reprojection errors < 2 px, parallax > 3 deg), merged at 0.5 mm; saved as points.npy')
json.dump(cams, open(os.path.join(base, 'cameras.json'), 'w'), indent=1)
print(pn, 'merged; per-view IoU:', ' '.join('%02d:%.3f' % (f['view'], f['iou_lesker']) for f in cams['frames']))
