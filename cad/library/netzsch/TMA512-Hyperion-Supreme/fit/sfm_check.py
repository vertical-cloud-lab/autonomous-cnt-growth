"""Camera-model systematic: refit with V7's intrinsics tied to the structure-from-motion self-calibration.

V7 (S5 youtu.be/vyrlophdTXE at 13:43.6) is the first frame of a 4.3 s b-roll move (13:43.6 to 13:47.9). A
separate SfM job ran COLMAP (SIFT features, sequential matching, no masks) on 44 frames of it and bundle-adjusted
the cameras with one shared SIMPLE_RADIAL camera (the same model as fit.py's Cam):

  * full bundle adjustment: f = 2710.5 px, k1 = -0.1295, 2948 points, 44833 observations, 0.33 px mean
    reprojection error (formal sd 0.8 px and 0.0016, far too small: see below);
  * rotation-only bundle adjustment (the move is mostly a pan): f = 2728.2 px, k1 = -0.3036, 2.1 px mean.

The two agree on f and not on k1, so the distortion is poorly determined by the SfM. The landmark fit gives V7
f = 3134 px, k1 = -0.270. This script refits the joint problem three times with an intrinsics prior on V7 (f only;
f and k1 from the full adjustment; f and k1 from the rotation-only one) and records, per dimension, the largest
shift from the baseline fit. make_part_yaml.py adds that shift to each dimension's uncertainty as a systematic.

Run:  python fit/sfm_check.py      (writes fit/sfm_check.json; about 20 s)
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit as F  # noqa: E402

SFM = {"frames": "S5 13:43.6 to 13:47.9, 44 frames at 10 fps", "camera_model": "SIMPLE_RADIAL, principal point at the center",
       "full_ba": {"f": 2710.5, "k1": -0.1295, "points": 2948, "observations": 44833, "mean_reproj_px": 0.33,
                   "median_reproj_px": 0.24},
       "rotation_only_ba": {"f": 2728.2, "k1": -0.3036, "mean_reproj_px": 2.08, "median_reproj_px": 1.08}}
VARIANTS = {
    "f_only": {"f": 2710.5, "f_sd": 27.0},
    "f_k1_full_ba": {"f": 2710.5, "f_sd": 27.0, "k1": -0.1295, "k1_sd": 0.02},
    "f_k1_rotation_ba": {"f": 2728.2, "f_sd": 27.0, "k1": -0.3036, "k1_sd": 0.03},
}


def run(cfg, tag):
    out = Path("/tmp") / f"tma512_sfm_{tag}.json"
    lm = Path("/tmp") / f"tma512_sfm_{tag}.yaml"
    lm.write_text(yaml.safe_dump(cfg, sort_keys=False))
    return F.main(["--landmarks", str(lm), "--out", str(out)])


def main():
    base_cfg = yaml.safe_load((HERE / "landmarks.yaml").read_text())
    base = json.loads((HERE / "fit_result.json").read_text())
    res = {"sfm": SFM, "baseline": {"residual_sd_norm": base["residual_sd_norm"],
                                    "V7": {k: base["cameras"]["V7"][k] for k in ("f_px", "k1", "rms_px", "max_px")}},
           "variants": {}, "shift": {}}
    shifts = {k: 0.0 for k in base["params"]}
    for tag, prior in VARIANTS.items():
        cfg = copy.deepcopy(base_cfg)
        cfg["views"]["V7"]["intrinsics_prior"] = prior
        r = run(cfg, tag)
        res["variants"][tag] = {"prior": prior, "residual_sd_norm": r["residual_sd_norm"],
                                "V7": {k: r["cameras"]["V7"][k] for k in ("f_px", "k1", "rms_px", "max_px")},
                                "rms_px": {v: r["cameras"][v]["rms_px"] for v in r["cameras"]}}
        for k, e in r["params"].items():
            d = e["value"] - base["params"][k]["value"]
            if abs(d) > abs(shifts[k]):
                shifts[k] = d
    res["shift"] = {k: round(v, 2) for k, v in shifts.items()}
    res["shift_over_sd"] = {k: round(v / base["params"][k]["sd"], 2) for k, v in shifts.items() if base["params"][k]["sd"] > 0}
    (HERE / "sfm_check.json").write_text(json.dumps(res, indent=1) + "\n")
    big = sorted(res["shift_over_sd"].items(), key=lambda kv: -abs(kv[1]))[:10]
    print("largest shifts (in baseline sd):", big)


if __name__ == "__main__":
    main()
