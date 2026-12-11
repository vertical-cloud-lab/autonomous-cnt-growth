import sys, json, importlib.util
sys.path.insert(0, "/tmp/r13/tools")
import numpy as np, cv2
from pfit import rot, project
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
spec = importlib.util.spec_from_file_location("asv", BP); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = json.load(open(sys.argv[1])); R = rot(p["rvec"]); t = np.array(p["tvec"]); f = p["f"]
L = m.LABEL; xs = L["x"]; y = m.SADDLE["w"] / 2 + L["t"]
# label corners in the model: x across (h = 20), z along (w = 52)
C = np.array([[xs - L["h"] / 2, y, L["z"] - L["w"] / 2], [xs - L["h"] / 2, y, L["z"] + L["w"] / 2],
              [xs + L["h"] / 2, y, L["z"] + L["w"] / 2], [xs + L["h"] / 2, y, L["z"] - L["w"] / 2]])
uv, _ = project(C, f, R, t, 960, 540)
lab = cv2.imread("/tmp/r13/vid/m583/label.png", 0) > 0
cnts, _ = cv2.findContours(lab.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)
box = cv2.boxPoints(cv2.minAreaRect(c))
print("model label corners px:", uv.round(1).tolist())
print("photo label corners px:", box.round(1).tolist())
# match corners: nearest
d = [np.min(np.hypot(*(box - q).T)) for q in uv]
print("corner reprojection error px:", np.round(d, 1).tolist(), "rms %.1f" % np.sqrt(np.mean(np.square(d))))
cm = uv.mean(0); cp = box.mean(0)
print("label center: model %s photo %s, offset %.1f px; size model %.0f x %.0f px, photo %.0f x %.0f px" % (
    cm.round(1).tolist(), cp.round(1).tolist(), np.hypot(*(cm - cp)), np.hypot(*(uv[1] - uv[0])), np.hypot(*(uv[2] - uv[1])),
    *sorted(cv2.minAreaRect(c)[1])[::-1]))
