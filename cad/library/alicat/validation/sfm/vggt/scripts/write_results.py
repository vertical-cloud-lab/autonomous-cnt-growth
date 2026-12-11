import json, numpy as np
info = {k: json.load(open(f'/tmp/vggt/runs/{k}/info.json')) for k in ('t4', 'A24', 'B24', 'F23')}
wf = json.load(open('/tmp/vggt/runs/F23/within_frame.json')); wfB = json.load(open('/tmp/vggt/runs/B24/within_frame.json'))
J = json.load(open('/tmp/vggt/runs/F23/faces_er2.json')); R2 = json.load(open('/tmp/vggt/runs/F23/ratios_er2.json'))['raw']
Wm = R2['W']
bk = lambda lo, hi: [r['center'][1] / Wm for r in J['rows'] if r['face'] == 'back' and r['npts'] > 3000 and lo <= r['t'] <= hi]
fr = [r['center'][1] / Wm for r in J['rows'] if r['face'] == 'front' and r['npts'] > 3000]
pre, post = bk(173.0, 174.3), bk(175.7, 176.3)
s = lambda key, er='er0', w=wf: w[er]['summary'][key]
res = {
 'note': 'All ratios dimensionless. W = 60.3 mm used only to convert ratios to mm. VGGT-1B, CPU fp32, 518x294 input, 4 threads.',
 'bottom_line': {
  'D_over_W_face_to_face': {'value': None, 'status': 'failed: VGGT poses do not register the front and back views consistently (see cross_frame)'},
  'D_over_W_within_frame_top_face': {'value': round(s('D_top_over_W|all')['median'], 3), 'range_over_methods_and_runs': [0.39, 0.54],
      'how': 'top face depth extent / back or front face width, both from the same VGGT depth map; F23 run, erosion 0 px; spread over erosion 0/2 px, W_top vs W_face and runs F23/B24'},
  'H_over_W_within_frame': {'value': round(s('H_ext_over_W|back_views')['median'], 3), 'range_over_methods_and_runs': [1.30, 1.42],
      'how': 'back face height extent / width extent, same depth map; F23 back views, erosion 0 px'},
  'mm_with_W_60.3': {'W': 60.3, 'D_within_frame': round(60.3 * s('D_top_over_W|all')['median'], 1), 'H_within_frame': round(60.3 * s('H_ext_over_W|back_views')['median'], 1)},
  'focal_px_at_1920': {'full_frames_median': float(np.median(info['t4']['fx_1920'])), 'full_frames_range': [min(info['t4']['fx_1920']), max(info['t4']['fx_1920'])],
      'masked_A24_median': float(np.median(info['A24']['fx_1920'])), 'masked_B24_median': float(np.median(info['B24']['fx_1920'])), 'masked_F23_median': float(np.median(info['F23']['fx_1920'])),
      'COLMAP_reference': [885, 894], 'LightGlue_SfM_back_model_this_session': [886.6, 888.5]},
 },
 'cross_frame': {
  'F23_back_plane_v_over_W_pre_flip_173.2_174.2s': [round(x, 3) for x in pre], 'F23_front_plane_v_over_W_175.2_175.5s': [round(x, 3) for x in fr],
  'F23_back_plane_v_over_W_post_flip_175.8_176.2s': [round(x, 3) for x in post],
  'F23_D_over_W_front_minus_pre_flip_back': round(float(np.median(fr) - np.median(pre)), 3), 'F23_D_over_W_front_minus_post_flip_back': round(float(np.median(fr) - np.median(post)), 3),
  'F23_front_back_plane_angle_deg': 174.6, 'B24_front_back_plane_angle_deg': 174.7,
  'B24': 'front-face plane offsets overlap the back-face offsets (D about 0 +- 0.3 W): front and back collapsed',
  'A24': 'back-face normals of individual frames at 47, 146 and 161 deg from the front normal (should be 180)',
  'scale_correction_test': 'per-frame scale about the camera center chosen to make all top planes coincide needs factors 0.97 to 2.41, while the width extents agree within 0.99 to 1.06: errors are pose (translation) errors, not depth scale; correction rejected',
 },
 'within_frame_F23': {k: v for k, v in wf['er0']['summary'].items()}, 'within_frame_F23_erosion2': wf['er2']['summary'], 'within_frame_B24': wfB['er0']['summary'],
 'internal_consistency': {'W_top_over_W_face_F23': round(s('Wtop_over_W|all')['median'], 3), 'meaning': 'top face width vs back/front face width in the same depth map; should be 1.000'},
 'runs': {k: {kk: v[kk] for kk in ('mode', 'n', 't', 't_load_s', 't_aggregator_s', 't_total_inference_s', 'peak_rss_GB', 'fx_1920', 'fy_1080')} for k, v in info.items()},
 'wall_clock_s': {'t4': 101.4, 'A24': 582.2, 'B24': 605.3, 'F23': 594.5}, 'max_rss_GB_usr_bin_time': {'t4': 10.19, 'A24': 10.20, 'B24': 10.19, 'F23': 10.19},
 'lightglue_sfm': {'s1_150_187s_window4': 'models: back 19 imgs f=886.6 k1=-0.0073; 52 imgs 159.5-186.8 s f=981.8 k1=+0.029 FOLDED (front-view points share one plane with back-view points)',
                   's2_same_but_red_logo_keypoints_removed': 'split into 4 models: back 150-159 s (19, f=888.5), 171-177.7 s (14, f=955), top 159.5-171 s (24, f=1528 bad), front 178.3-186.8 s (15, f=994); flipped-front planes in the 14-image model not parallel to back (21 and 70 deg)'},
}
json.dump(res, open('/tmp/vggt/results.json', 'w'), indent=1, default=float)
print(json.dumps(res['bottom_line'], indent=1, default=float)); print(json.dumps({k: res['cross_frame'][k] for k in list(res['cross_frame'])[:5]}, default=float))
