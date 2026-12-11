"""Summarize the Depth Anything V2 and edge-alignment depth checks (numbers for part.yaml)."""
import json, numpy as np
D = '/tmp/recon/da2'
OBL = ['i02', 'i04', 'i03', 'i01', 'i16', 'i11', 'i33']      # oblique views (depth-sensitive)
out = {}
for m in ('small', 'large'):
    r = json.load(open(f'{D}/{m}.json'))
    for res in ('518', '1036'):
        row = {}
        for k in ('notch_depth_from_face_gradient_in', 'cb_depth_from_face_gradient_in', 'cb_depth_in'):
            v = {vid: round(r[vid][res][k], 3) for vid in r if vid in OBL + ['i40'] and k in r[vid][res] and r[vid][res]['face_1overZ_span'] > 0.04}
            a = np.array(list(v.values()))
            row[k] = dict(per_view=v, mean=round(float(a.mean()), 3) if len(a) else None, sd=round(float(a.std(ddof=1)), 3) if len(a) > 1 else None)
        out[f'depth_anything_v2_{m}_{res}'] = row
s = json.load(open(f'{D}/depthscan.json'))['views']
def pick(feat, views, alt=None):
    v = {}
    for vid in views:
        if feat in s.get(vid, {}):
            e = s[vid][feat]
            v[vid] = dict(d=e['d_peak_in'], contrast=e['contrast'], second=e['second_d_in'], second_ratio=e['second_ratio'])
    return v
out['edge_scan'] = {f: pick(f, OBL) for f in ('notch_plate_lower', 'cb_floor_wall', 'cb_floor_hole', 'load_hole_rim', 'set_top_ym', 'set_top_yp')}
ctrl = [s[v]['notch_plate_lower']['d_peak_in'] for v in ('i02', 'i04', 'i16', 'i11', 'i33')]
seam = [s['i02']['cb_floor_wall']['d_peak_in'], s['i04']['cb_floor_wall']['d_peak_in'], s['i11']['cb_floor_wall']['d_peak_in'],
        s['i33']['cb_floor_wall']['d_peak_in'], s['i16']['cb_floor_wall']['second_d_in']]
out['edge_scan_summary'] = dict(
    notch_plate_lower_control=dict(views=['i02', 'i04', 'i16', 'i11', 'i33'], d=ctrl, mean=round(float(np.mean(ctrl)), 3), sd=round(float(np.std(ctrl, ddof=1)), 3), expected=0.080),
    cb_wall_seam=dict(views=['i02', 'i04', 'i11', 'i33', 'i16 (second peak)'], d=seam, mean=round(float(np.mean(seam)), 3), sd=round(float(np.std(seam, ddof=1)), 3)),
    note='near-vertical views (i06, i40, i47, i45) have no depth sensitivity and are left out; i01 and i03 have a load stem in the notch')
json.dump(out, open(f'{D}/depth_checks.json', 'w'), indent=1)
for k, v in out.items():
    if k.startswith('depth'):
        print(k, {kk: (vv['mean'], vv['sd'], len(vv['per_view'])) for kk, vv in v.items()})
print(out['edge_scan_summary'])
