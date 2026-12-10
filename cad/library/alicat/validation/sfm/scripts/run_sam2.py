import sys, os, json, time, numpy as np, torch, cv2
from sam2.build_sam import build_sam2_video_predictor
keys_json, prompts_json, ckpt, outdir, segname = sys.argv[1:6]
torch.set_num_threads(3)
keys = json.load(open(keys_json)); P = json.load(open(prompts_json))[segname]
seg = [k for k in keys if P['start_t'] <= k['t'] <= P['end_t']]
segdir = os.path.join(outdir, 'segframes_' + segname); os.makedirs(segdir, exist_ok=True)
for f in os.listdir(segdir): os.remove(os.path.join(segdir, f))
for n, k in enumerate(seg):  # downscale to 960x540 copies for speed
    im = cv2.imread(k['file']); im = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(segdir, f'{n:05d}.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
pos = {k['idx']: n for n, k in enumerate(seg)}
imsz = int(sys.argv[6]) if len(sys.argv) > 6 else 1024
pred = build_sam2_video_predictor('configs/sam2.1/sam2.1_hiera_t.yaml', ckpt, device='cpu', hydra_overrides_extra=[f'++model.image_size={imsz}', '++model.max_cond_frames_in_attn=2'])
t0 = time.time()
with torch.inference_mode():
    st = pred.init_state(video_path=segdir)
    print('loaded', len(seg), 'frames in', round(time.time() - t0, 1), 's', flush=True)
    sc = 0.5  # prompts are in 1920x1080 coords; frames are 960x540
    for fidx, pr in P['frames'].items():
        n = pos[int(fidx)]
        H, R, N = [np.array(pr[x], np.float32).reshape(-1, 2) * sc for x in ('H', 'R', 'N')]
        pts1 = np.concatenate([H, R, N]); lab1 = np.array([1]*len(H) + [0]*(len(R) + len(N)), np.int32)
        pts2 = np.concatenate([R, H, N]); lab2 = np.array([1]*len(R) + [0]*(len(H) + len(N)), np.int32)
        pred.add_new_points_or_box(st, frame_idx=n, obj_id=1, points=pts1, labels=lab1)
        pred.add_new_points_or_box(st, frame_idx=n, obj_id=2, points=pts2, labels=lab2)
    res = {}
    for fi, obj_ids, logits in pred.propagate_in_video(st):
        res[fi] = {oid: (logits[j, 0] > 0).cpu().numpy() for j, oid in enumerate(obj_ids)}
        if fi % 20 == 0: print('frame', fi, round(time.time() - t0, 1), 's', flush=True)
    # backward pass to fill frames before the first prompt (if any)
    first = min(pos[int(f)] for f in P['frames'])
    if first > 0:
        for fi, obj_ids, logits in pred.propagate_in_video(st, start_frame_idx=first, reverse=True):
            if fi not in res: res[fi] = {oid: (logits[j, 0] > 0).cpu().numpy() for j, oid in enumerate(obj_ids)}
mdir = os.path.join(outdir, 'sam_masks'); os.makedirs(mdir, exist_ok=True)
for n, k in enumerate(seg):
    m1 = res[n][1].astype(np.uint8); m2 = res[n][2].astype(np.uint8)
    lab = np.zeros_like(m1); lab[m2 > 0] = 2; lab[m1 > 0] = 1   # 1 housing, 2 rest of unit
    cv2.imwrite(os.path.join(mdir, f"lab_{k['idx']:04d}.png"), lab)
print('done', len(seg), 'frames', round(time.time() - t0, 1), 's')
