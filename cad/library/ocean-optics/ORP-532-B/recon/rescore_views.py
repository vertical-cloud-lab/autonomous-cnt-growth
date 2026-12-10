"""Re-score every stored camera (recon/fit_report.json) on the current geometry, without re-fitting.

After a geometry change that the fits should not depend on (the plug nut and sleeve lengths, 2026-12-10,
which lie in hidden or excluded regions), this shows whether the stored fits still hold:

    python recon/rescore_views.py            # writes recon/rescore_views.json

Each view uses its own configuration in recon/views.yaml (barrel, stub, hidden parts, exclusions) and the
pose, f and principal point stored in fit_report.json. Images live in /tmp/views (not committed).
"""
import json
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_views as FV  # noqa: E402
from mesh import load_build, meshes  # noqa: E402


def main():
    b = load_build()
    rep = json.load(open(HERE / "fit_report.json"))
    views = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    cache, out = {}, {}
    for name, r in rep.items():
        cfg = views.get(name)
        if cfg is None or "rvec" not in r:
            continue
        img, mask, roi = FV.load_view(cfg)
        key = (cfg.get("barrel", "standard"), cfg.get("stub", 25.0), bool(cfg.get("fibers", True)))
        if key not in cache:
            cache[key] = meshes(barrel=key[0], fibers=key[2], markings=False, stub=key[1], tol=0.05, ang=0.3, build=b)
        ms = cache[key]
        if cfg.get("hide"):
            ms = {k: m for k, m in ms.items() if not any(h in k for h in cfg["hide"])}
        p = np.r_[r["rvec"], r["t"], r["f"]]
        _, iou, md, p90 = FV.score(ms, mask, roi, p, *r["pp"])
        out[name] = {"stored": {"iou": r["iou"], "boundary_mean_px": r["boundary_mean_px"], "boundary_p90_px": r["boundary_p90_px"]},
                     "current_geometry": {"iou": round(iou, 4), "boundary_mean_px": round(md, 2), "boundary_p90_px": round(p90, 1)},
                     "plugs": "hidden" if cfg.get("hide") else "drawn, inside exclusion polygons"}
        print(name, out[name]["stored"], "->", out[name]["current_geometry"], flush=True)
    out["note"] = ("Stored cameras from fit_report.json scored on build.py as it is now. A refit of P3, P4 and P4 at P3's "
                   "principal point on the 2026-12-10 geometry moved f by 0.0 to 0.6 % and IoU by -0.0003 to +0.0006, "
                   "so the stored fits (and every number derived from them) were kept.")
    json.dump(out, open(HERE / "rescore_views.json", "w"), indent=1)


if __name__ == "__main__":
    main()
