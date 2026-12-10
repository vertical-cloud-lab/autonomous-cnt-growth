import sys, json
sys.path.insert(0, "/tmp/r13/tools")
import numpy as np, cv2
from pfit import model_mesh, rot
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
V, F, _ = model_mesh(BP, dict(part="body"), tol=0.4, ang=0.6)
for js in ("/tmp/r13/fit/fit110.json", "/tmp/r13/fit/fit110b.json"):
    p = json.load(open(js)); R = rot(p["rvec"]); t = np.array(p["tvec"]); f = p["f"]
    P = V @ R.T + t
    print(js.split("/")[-1], "f %.0f iou %.4f valve Z range %.1f .. %.1f (camera z), model axis in cam" % (f, p["iou"], P[:, 2].min(), P[:, 2].max()), (R @ [0, 0, 1]).round(3))
    Zt = np.percentile(P[:, 2], 99.9)
    for n in ("diaphragm", "plate"):
        m = cv2.imread(f"/tmp/r13/vid/m110/{n}.png", 0) > 0
        cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(np.float32)
        (cx, cy), (a, b), ang = cv2.fitEllipse(c)
        d_px = (a + b) / 2
        for h in (0.0, 3.0, 8.0):
            Z = Zt - h
            print("   %s ellipse %.1f x %.1f px (mean %.1f); at height %.0f above the table (Z %.1f): %.2f mm" % (n, a, b, d_px, h, Z, d_px * Z / f))
