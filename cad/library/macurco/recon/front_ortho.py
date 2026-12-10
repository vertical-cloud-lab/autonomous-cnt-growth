import json, sys; sys.path.insert(0, "/tmp/work")
import numpy as np, pycolmap, cv2
from ortho import ortho
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
cf = np.load("/tmp/work/cloud_frontframe.npz"); n, d, c0, e1, e2 = cf["n"], float(cf["d"]), cf["c0"], cf["e1"], cf["e2"]
mmu = json.load(open("/tmp/work/scale_kbd.json"))["mm_per_unit"]
res = 0.1 / mmu      # 0.1 mm per orthophoto pixel
for nm in ("t007.233.jpg", "t005.933.jpg", "t003.067.jpg", "t001.567.jpg"):
    out, us, vs = ortho(rec, "/tmp/sfm/front_on/images", nm, n, d, c0, e1, e2, (-16, 18), (-18, 16), res)
    cv2.imwrite(f"/tmp/work/front_ortho_{nm[:-4]}.png", out)
print(out.shape, "res", res, "units/px; mm/unit", mmu)
json.dump(dict(res=res, u0=-16, v0=-18, mm_per_px=0.1), open("/tmp/work/front_frame.json", "w"))
