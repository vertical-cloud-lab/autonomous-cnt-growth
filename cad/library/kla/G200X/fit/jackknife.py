#!/usr/bin/env python3
"""Leave-one-view-out refits of the joint fit (results in jackknife.yaml), plus a refit with a free pixel aspect
ratio for S1 (saved as fit_result_free_aspect_S1.yaml). Each refit starts from fit_result.yaml and frees the same
parameters, less those that only the dropped view determines (None). A departure that lies within the scatter
expected from dropping the view, sqrt(sigma_refit^2 - sigma_full^2), is statistical, not systematic: such refits are
listed under "noise" and count as no departure (dimensions.py does the same for derived dimensions).

    python jackknife.py [OUT.yaml] [--save DIR]     # --save: also write each refit's full result to DIR/<name>.yaml

sys (per parameter): half the largest departure from the full fit among the refits that still determine it;
total = sqrt(stat^2 + sys^2). dimensions.py applies the same rule to every reported dimension.
"""
from __future__ import annotations

import contextlib
import copy
import io
import math
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_views  # noqa: E402

# parameters only one view determines: the open lid's hinge offset, the fixed wall and the isolator (S1), the door
# latch (S2c)
ONLY = {"S1": {"hdy", "hdz", "wsz", "wy0", "wy1", "sv", "t_wall", "w_in", "iso_w", "iso_h", "iso_yf", "iso_x"},
        "S2c": {"latch_x", "latch_z"}}
# reported in jackknife.yaml (wy0, wy1 and sv, the wall's front edge, are too weakly determined to report)
SKIP = {"wy0", "wy1", "sv"}


def refit(ann, params, out=None):
    with tempfile.TemporaryDirectory() as td:
        af, rf = Path(td) / "a.yaml", Path(td) / "r.yaml"
        af.write_text(yaml.safe_dump(ann, sort_keys=False))
        with contextlib.redirect_stdout(io.StringIO()):
            r = fit_views.main([str(af), "--params", ",".join(params), "--init", str(HERE / "fit_result.yaml"),
                                "--out", str(out or rf)])
    return r


def main():
    args = sys.argv[1:]
    save = None
    if "--save" in args:
        i = args.index("--save"); save = Path(args[i + 1]); del args[i:i + 2]
        save.mkdir(parents=True, exist_ok=True)
    out_path = Path(args[0]) if args else HERE / "jackknife.yaml"
    base = yaml.safe_load(open(HERE / "annotations.yaml"))
    fit = yaml.safe_load(open(HERE / "fit_result.yaml"))
    params = list(fit["params"])
    groups = {"S1": ["S1"], "S2c": ["S2c"], "N1": ["N1"], "V1": [v for v in base["views"] if v.startswith("V1_")]}
    runs = {}
    for g, drop in groups.items():
        ann = copy.deepcopy(base)
        ann["views"] = {k: v for k, v in ann["views"].items() if k not in drop}
        used = {v.get("clip") for v in ann["views"].values()}
        ann["clips"] = {k: v for k, v in (ann.get("clips") or {}).items() if k in used}
        keep = [p for p in params if p not in ONLY.get(g, set())]
        runs[f"no_{g}"] = (refit(ann, keep, save / f"no_{g}.yaml" if save else None), keep)
        print(f"no_{g}", runs[f"no_{g}"][0]["chi2_reduced"], flush=True)
    ann = copy.deepcopy(base); ann["views"]["S1"]["free_asp"] = True
    runs["free_aspect_S1"] = (refit(ann, params, HERE / "fit_result_free_aspect_S1.yaml"), params)
    asp = runs["free_aspect_S1"][0]["views"]["S1"]["asp"]
    print("free_aspect_S1", runs["free_aspect_S1"][0]["chi2_reduced"], "asp", asp, flush=True)
    out = {"note": f"Leave-one-view-out refits of fit_result.yaml (jackknife.py; no_V1 drops all five V1 frames), plus a refit "
                   f"with a free pixel aspect ratio for S1 (asp {asp[0]} +- {asp[1]}). None: the remaining views do not "
                   f"determine the parameter. noise: refits whose departure lies within the scatter expected from "
                   f"dropping the view, sqrt(sigma_refit^2 - sigma_full^2); they count as no departure. sys is half "
                   f"the largest departure from the full fit among the other refits; total = sqrt(stat^2 + sys^2).",
           "params": {}}
    for k in params:
        if k in SKIP:
            continue
        v0, s0 = fit["params"][k]
        ref = {n: (round(float(r["params"][k][0]), 2) if k in keep else None) for n, (r, keep) in runs.items()}
        noise = [n for n, (r, keep) in runs.items() if k in keep
                 and abs(r["params"][k][0] - v0) <= math.sqrt(max(r["params"][k][1] ** 2 - s0 ** 2, 0.0))]
        deps = [abs(v - v0) for n, v in ref.items() if v is not None and n not in noise]
        sys_ = 0.5 * max(deps) if deps else 0.0
        out["params"][k] = {"fit": [v0, s0], "refits": ref, "sys": round(sys_, 2), "total": round(math.hypot(s0, sys_), 2)}
        if noise:
            out["params"][k]["noise"] = noise
    lid0 = fit["views"]["S1"]["lid_deg"]
    lr = {n: float(r["views"]["S1"]["lid_deg"][0]) for n, (r, _) in runs.items() if "S1" in r["views"]}
    out["S1_lid_deg"] = {"fit": lid0, "refits": lr, "sys": round(0.5 * max(abs(v - lid0[0]) for v in lr.values()), 2)}
    out_path.write_text("# Generated by jackknife.py.\n" + yaml.safe_dump(out, sort_keys=False, width=150, default_flow_style=None))


if __name__ == "__main__":
    main()
