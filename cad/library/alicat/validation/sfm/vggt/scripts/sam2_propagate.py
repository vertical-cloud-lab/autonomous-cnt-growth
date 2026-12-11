"""Propagate housing / rest-of-unit masks from keyframe labels through all 6 fps frames a..b with the SAM 2 video predictor."""
import sys, os, numpy as np, cv2, torch, json
torch.set_num_threads(4)
from sam2.build_sam import build_sam2_video_predictor
a, b = int(sys.argv[1]), int(sys.argv[2]); d = '/tmp/vggt/flip/jpg'
for f in os.listdir(d): os.remove(os.path.join(d, f))
for j, i in enumerate(range(a, b + 1)): os.symlink(f'/tmp/sfm/frames6/f_{i:04d}.jpg', f'{d}/{j:05d}.jpg')
pred = build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_t.yaml', '/tmp/sfm/ckpt_dl/sam2.1_hiera_tiny.pt', device='cpu')
kf = [e['idx'] for e in json.load(open('/tmp/sfm/keyframes.json')) if a <= e['idx'] <= b]
with torch.inference_mode():
    st = pred.init_state(video_path=d)
    for i in kf:
        L = cv2.imread(f'/tmp/sfm/colmap/labels/k_{i:04d}.jpg.png', 0); rp = f'/tmp/sfm/refined/k_{i:04d}.jpg.png'
        hous = (cv2.imread(rp, 0) > 0) if os.path.exists(rp) else (L == 1); rest = (L == 2) & ~hous
        pred.add_new_mask(st, frame_idx=i - a, obj_id=1, mask=hous)
        if rest.sum() > 500: pred.add_new_mask(st, frame_idx=i - a, obj_id=2, mask=rest)
    for fi, ids, logits in pred.propagate_in_video(st):
        i = a + fi; m = {oid: (logits[k, 0] > 0).numpy() for k, oid in enumerate(ids)}
        h = m.get(1, np.zeros((1080, 1920), bool)); r = m.get(2, np.zeros((1080, 1920), bool)) & ~h
        lab = np.zeros((1080, 1920), np.uint8); lab[r] = 2; lab[h] = 1
        cv2.imwrite(f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png', lab)
        print(i, 'housing', int(h.sum()), 'rest', int(r.sum()), flush=True)
