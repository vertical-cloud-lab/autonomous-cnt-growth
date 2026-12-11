"""ALIKED + LightGlue (cvg/LightGlue) matches into a COLMAP database seeded by pycolmap's own extraction,
then geometric verification and incremental mapping.  python sfm_aliked.py <workdir> [max_kpts] [resize]"""
import sys, time, shutil, itertools
from pathlib import Path
import numpy as np, torch, pycolmap
from lightglue import ALIKED, LightGlue
from lightglue.utils import load_image, rbd
torch.set_num_threads(4); torch.set_grad_enabled(False)
wd = Path(sys.argv[1]); nk = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; rs = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
img = wd / "images"; seed = wd / "db_SIFT.db"; db_path = wd / "db_ALIKED_LG.db"; out = wd / "sparse_ALIKED_LG"
shutil.copy(seed, db_path); shutil.rmtree(out, ignore_errors=True); out.mkdir()
t = time.time()
ext = ALIKED(max_num_keypoints=nk, detection_threshold=0.005).eval(); lg = LightGlue(features="aliked").eval()
db = pycolmap.Database.open(str(db_path))
images = {im.name: im.image_id for im in db.read_all_images()}
db.clear_keypoints(); db.clear_descriptors(); db.clear_matches(); db.clear_two_view_geometries()
feats = {}
for name, iid in sorted(images.items()):
    im = load_image(img / name)
    f = ext.extract(im, resize=rs)
    kp = rbd(f)["keypoints"].numpy().astype(np.float32) + 0.5
    db.write_keypoints(iid, kp); feats[name] = f
print(f"ALIKED {len(feats)} images, mean kpts {np.mean([f['keypoints'].shape[1] for f in feats.values()]):.0f}, {time.time()-t:.0f}s", flush=True)
names = sorted(images); pairs = list(itertools.combinations(names, 2)); nm = []
for a, b in pairs:
    m = lg({"image0": feats[a], "image1": feats[b]})
    mm = rbd(m)["matches"].numpy().astype(np.uint32)
    if len(mm) >= 15: db.write_matches(images[a], images[b], mm); nm.append(len(mm))
db.close()
(wd / "pairs_aliked.txt").write_text("\n".join(f"{a} {b}" for a, b in pairs) + "\n")
print(f"LightGlue {len(pairs)} pairs, {len(nm)} kept, median {np.median(nm):.0f} matches, {time.time()-t:.0f}s", flush=True)
pycolmap.verify_matches(db_path, wd / "pairs_aliked.txt")
opts = pycolmap.IncrementalPipelineOptions(); opts.num_threads = 4
recs = pycolmap.incremental_mapping(db_path, img, out, options=opts)
print(f"map {time.time()-t:.0f}s; models {len(recs)}", flush=True)
for k, r in recs.items():
    print(k, r.summary())
    for cid, c in r.cameras.items(): print("camera", c.model, [round(float(p), 5) for p in c.params])
