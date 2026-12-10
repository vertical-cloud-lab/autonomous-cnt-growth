"""How the plug diameters measured in P1 depend on P1's focal length.

    python recon/plug_f_sensitivity.py      # writes recon/plug_f_sensitivity.json

The plugs are read with the camera fixed (recon/plug_profile.py), so an error in f carries into them: the
plugs lie 60 to 110 mm farther from the camera than the shaft and the body that fix the pose. P1's pose is
re-solved at f x 0.95, 1.00 and 1.05 (the silhouette IoU drops 0.006 at +-5 %), and the summed-limb step
model is fitted again at each.
"""
import sys, json, copy
from pathlib import Path
import numpy as np, yaml
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_views as FV, plug_profile as PP
from mesh import load_build
from scipy.optimize import curve_fit
b = load_build()
cfg0 = yaml.safe_load(open(HERE / "views.yaml"))["views"]["P1"]
rep0 = json.load(open(HERE / "fit_report.json"))["P1"]
out = {}
for s in (0.95, 1.0, 1.05):
    cfg = copy.deepcopy(cfg0); cfg["f_fixed"] = rep0["f"] * s
    r = FV.fit(f"P1_f{s}", cfg, b, cache={})
    prof = PP.profile("P1", b, r, cfg0)
    a = np.array(prof["excitation"], float); c = np.array(prof["collection"], float)
    z, D = a[:, 0], a[:, 1] + c[:, 1]
    ok = np.isfinite(D) & (z > -112) & (z < -69)
    p, _ = curve_fit(PP.step_model, z[ok], D[ok], p0=[8.5, 6.7, 4.1, -80.5, -98.0, -102.5, 1.0],
                     bounds=([6, 4, 2, -90, -106, -110, 0.05], [12, 9, 6, -72, -90, -95, 4]))
    out[s] = {"f": round(r["f"], 1), "iou": r["iou"], "bd": r["boundary_mean_px"], "grip": round(float(p[0]), 3), "sleeve": round(float(p[1]), 3), "armor": round(float(p[2]), 3), "z_step": round(float(p[3]), 2)}
    print(s, out[s], flush=True)
json.dump({str(k): {kk: (float(vv) if isinstance(vv, (np.floating, float)) else vv) for kk, vv in v.items()} for k, v in out.items()},
          open(HERE / "plug_f_sensitivity.json", "w"), indent=1)
