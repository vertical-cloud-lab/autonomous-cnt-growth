import json, sys; sys.path.insert(0, "/tmp/work")
import numpy as np, pycolmap, cv2
from ortho import ortho
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
cf = np.load("/tmp/work/cloud_frontframe.npz"); n, d, c0, e1, e2 = cf["n"], float(cf["d"]), cf["c0"], cf["e1"], cf["e2"]
mmu = json.load(open("/tmp/work/scale_kbd.json"))["mm_per_unit"]
for nm in ("t007.233.jpg", "t003.067.jpg", "t000.000.jpg"):
    im = [i for i in rec.images.values() if i.name == nm][0]; C = im.projection_center()
    print(nm, "camera in front frame (mm): u %.1f v %.1f h %.1f" % ((C - c0) @ e1 * mmu, (C - c0) @ e2 * mmu, (C @ n + d) * mmu))
res = 0.1 / mmu
# flange top plane: about 1 mm above the bench, i.e. h = -(D_total - 1 mm); try the measured 56 mm total
for dz in (55.0,):
    for nm in ("t007.233.jpg", "t003.067.jpg", "t000.000.jpg"):
        out, us, vs = ortho(rec, "/tmp/sfm/front_on/images", nm, n, d + dz / mmu, c0, e1, e2, (-16, 18), (-18, 16), res)
        cv2.imwrite(f"/tmp/work/flange_ortho_{nm[:-4]}.png", cv2.flip(out, 1))
print("ok")
