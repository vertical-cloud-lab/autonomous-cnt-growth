"""Checks of the product photographs' intrinsics against single-image VGGT.

    python recon/intrinsics_checks.py        # writes recon/intrinsics_checks.json (about 9 minutes on the runner)

recon/vggt_intrinsics.json holds VGGT-1B's single-image estimates for P1, P3 and P4 (tags *_single; run
recon/vggt_intrinsics.py P1_single /tmp/views/P1.png, and so on). They agree with the silhouette for P1
(1573 against 1612 px) but not for P3 (1133 against 546 px). Three tests, each a full fit
(recon/fit_views.py) with the drawn model:
- f fixed at VGGT's value, principal point at the image center, for P1 and P3;
- P3 with its principal point moved by a quarter of the image (five positions), f free: a crop whose
  optical center is far from the crop's center would favor another position;
- P3 rescaled vertically (0.85, 1.15, 1.33), f free: a photo squeezed to 16:9 would favor a rescale.
"""
import copy
import json
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_views as FV  # noqa: E402
from mesh import load_build  # noqa: E402


def row(r, **extra):
    return dict(extra, f=round(r["f"], 1), iou=r["iou"], boundary_mean_px=r["boundary_mean_px"],
                boundary_p90_px=r["boundary_p90_px"], contour_rms_px=round(r["contour"]["rms_px"], 2))


def reading(out):
    """The plain-language reading, with every number taken from the results (P1's own fit from fit_report.json)."""
    own = json.load(open(HERE / "fit_report.json"))["P1"]["iou"]
    p1, p3 = out["f_fixed_at_vggt"]
    pp = out["p3_principal_point"]; center = pp[0]
    conv = [r for r in pp if r["iou"] > 0.9]; bad = [r for r in pp if r["iou"] <= 0.9]
    best = max(conv, key=lambda r: r["iou"]); left = next(r for r in pp if r["pp"] == [256.0, 288.0])
    resc = out["p3_vertical_rescale"]; best_resc = max(resc, key=lambda r: r["iou"])
    same = abs(p1["iou"] - own) < 0.001
    txt = (f"P1: the silhouette fits {'as well' if same else 'differently'} at VGGT's f as at its own (IoU {p1['iou']:.4f} "
           f"against {own:.4f}){', so the two agree' if same else ''}. P3: at VGGT's f the fit drops to IoU {p3['iou']:.3f}. ")
    txt += (f"Of the principal points where the fit converged, the image center is "
            f"{'best' if best is center else 'not best'} ({center['iou']:.3f}; a quarter-width shift to the left gives "
            f"{left['iou']:.3f} at f {left['f']:.0f})")
    if bad:
        n = ("no", "one", "two", "three", "four", "five")[len(bad)]
        txt += (f"; {n} position{'s' if len(bad) > 1 else ''} did not converge from the look-at start (IoU "
                + " and ".join(f"{r['iou']:.2f}" for r in bad) + ") and say nothing")
    txt += (f". The photo as delivered fits {'better than any' if center['iou'] > best_resc['iou'] else 'worse than a'} "
            f"vertical rescale (best {best_resc['iou']:.3f} at x{best_resc['y_scale']}). ")
    vg = json.load(open(HERE / "vggt_intrinsics.json")); h = [vg[f"{v}_single"]["hfov_deg"] for v in ("P1", "P3")]
    txt += (f"So VGGT's single-image f for P3 is not supported. VGGT gives about {sum(h) / 2:.1f} deg for both cut-outs "
            f"({h[0]:.2f} and {h[1]:.2f}), which looks like its prior: a weak check only. P3's f changes no dimension of the model.")
    return txt


def main():
    b = load_build()
    cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
    vg = json.load(open(HERE / "vggt_intrinsics.json"))
    out = {"f_fixed_at_vggt": [], "p3_principal_point": [], "p3_vertical_rescale": []}
    for view in ("P1", "P3"):
        cfg = copy.deepcopy(cfgs[view]); cfg["f_fixed"] = vg[f"{view}_single"]["f_median_px"]
        out["f_fixed_at_vggt"].append(row(FV.fit(f"{view}_vggt_single", cfg, b, cache={}), view=view))
        print(out["f_fixed_at_vggt"][-1], flush=True)
    for cx, cy in ((512.0, 288.0), (256.0, 288.0), (768.0, 288.0), (512.0, 100.0), (512.0, 476.0)):
        cfg = copy.deepcopy(cfgs["P3"]); cfg["pp"] = [cx, cy]
        out["p3_principal_point"].append(row(FV.fit(f"P3_pp{int(cx)}_{int(cy)}", cfg, b, cache={}), pp=[cx, cy]))
        print(out["p3_principal_point"][-1], flush=True)
    c0 = cfgs["P3"]
    for s in (0.85, 1.15, 1.33):
        im, mk = Image.open(c0["image"]), Image.open(c0["mask"])
        W, H = im.size; H2 = int(round(H * s))
        im.resize((W, H2), Image.LANCZOS).save(f"/tmp/views/P3_ys{s}.png")
        mk.resize((W, H2), Image.LANCZOS).save(f"/tmp/views/P3_ys{s}_mask.png")
        cfg = copy.deepcopy(c0); cfg["image"] = f"/tmp/views/P3_ys{s}.png"; cfg["mask"] = f"/tmp/views/P3_ys{s}_mask.png"
        cfg["exclude"] = [[[x, y * s] for x, y in poly] for poly in c0.get("exclude", [])]
        out["p3_vertical_rescale"].append(row(FV.fit(f"P3_ys{s}", cfg, b, cache={}), y_scale=s))
        print(out["p3_vertical_rescale"][-1], flush=True)
    out["reading"] = reading(out)
    json.dump(out, open(HERE / "intrinsics_checks.json", "w"), indent=1)


if __name__ == "__main__":
    main()
