"""The clip is a 32-photo product spin (each photo held 2-3 video frames, looped 5 times).
Average every video frame that shows the same photo (about 12 per photo) into one clean
1920x1080 view, and record the timestamps of every occurrence.
Usage: python build_views.py <pn_dir> [period]"""
import sys, os, json
import numpy as np, cv2
d = sys.argv[1]
period = int(sys.argv[2]) if len(sys.argv) > 2 else 32
groups = json.load(open(os.path.join(d, 'stills.json')))['groups']
meta = json.load(open(os.path.join(d, 'frames_all.json')))
fps = meta['fps']
os.makedirs(os.path.join(d, 'views'), exist_ok=True)
views = []
for v in range(period):
    gs = [g for k, g in enumerate(groups) if k % period == v]
    idx = [i for g in gs for i in g]
    stack = np.array([cv2.imread(os.path.join(d, 'frames_all', f'f{i:04d}.png')).astype(np.float32) for i in idx])
    mean = stack.mean(0)
    spread = float(np.abs(stack - mean).mean())
    im = np.clip(np.round(mean), 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(d, 'views', f'v{v:02d}.png'), im)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    first = gs[0]
    views.append({'view': v, 'image': f'views/v{v:02d}.png',
                  'timestamp_s': round((first[0] + first[-1]) / 2 / fps, 4),
                  'video_frames_first_run': first,
                  'occurrence_timestamps_s': [round((g_[0] + g_[-1]) / 2 / fps, 4) for g_ in gs],
                  'n_frames_averaged': len(idx), 'frame_noise_mean_abs': round(spread, 3),
                  'lapvar': round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 2)})
json.dump({'fps': fps, 'size': meta['size'], 'period_stills': period,
           'n_stills_in_clip': len(groups), 'views': views}, open(os.path.join(d, 'views.json'), 'w'), indent=1)
print(d, 'views', period, 'lapvar range', min(x['lapvar'] for x in views), max(x['lapvar'] for x in views),
      'noise', np.mean([x['frame_noise_mean_abs'] for x in views]))
