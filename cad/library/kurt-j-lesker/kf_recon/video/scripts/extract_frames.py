"""Decode every frame of the 4K clip, downscale to 1920x1080 (area filter), save PNGs and
a per-frame sharpness table. Usage: python extract_frames.py <pn_dir>"""
import json, subprocess, sys, os
import numpy as np, cv2

d = sys.argv[1]
src = os.path.join(d, 'clip4k.webm')
out = os.path.join(d, 'frames_all'); os.makedirs(out, exist_ok=True)
W, H = 1920, 1080
cmd = ['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo',
       '-pix_fmt', 'bgr24', '-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
fps = 24.0
rows = []
i = 0
while True:
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    im = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    lv = float(cv2.Laplacian(g, cv2.CV_64F).var())
    cv2.imwrite(os.path.join(out, f'f{i:04d}.png'), im)
    rows.append({'index': i, 't': i / fps, 'lapvar': lv})
    i += 1
p.wait()
json.dump({'fps': fps, 'size': [W, H], 'frames': rows}, open(os.path.join(d, 'frames_all.json'), 'w'))
print(d, 'frames', i)
