#!/usr/bin/env python3
"""Option C: from the profile-family runs to the twin's prior and the spread it gives (both growth links).

For every run in out/runs.csv (sensitivity.py) it sets the coupon's temperature, carries the gas to growth with PR 89's
growth model (../../sweep-c/growth.predict, imported: the species link and the twin's own law, best-fit constants),
then samples the prior (prior.py's weights on the flat half-length a and the taper shape, and the channel offset dT
from a normal distribution, mean 0, sd 5 K, cut at +/-10 K) and reports percentiles per point.

The coupon's temperature in a run: the channel runs at T_f + dT, the coupon sits below that by PR 89's coupon fit
(drivers s, g, k at T_f + dT, with g from this run's 1D gas) plus alpha x (T_eff of the modeled profile minus this
run's T_eff), where T_eff is the radiative mean wall temperature the coupon sees and alpha comes from PR 89's one 3D
check (prior.py). The offset reported is from the controller's set point T_f.

    TWIN_ROOT=<twin checkout> python options/transient-c/profile/analyze.py   # writes out/profile_prior.json, out/spread.csv
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TC = HERE.parent
OPT = TC.parent
for p in (str(OPT / "sweep-c"), str(TC), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import cases as K  # noqa: E402
import family as F  # noqa: E402

OUT = HERE / "out"
DT_SD, DT_CUT = 5.0, 10.0
N_MC = 20000
SEED = 84
KEYS = {  # output name: (column, label)
    "coupon_offset_K": ("coupon_offset_K", "coupon below the set point, K"),
    "coupon_C": ("T_coupon_C", "coupon, C"),
    "time_above_700C_s": ("time_above_700C_before_coupon_s", "gas above 700 C before the coupon, s"),
    "ethylene_left_pct": ("C2H4_left_pct", "ethylene left at the coupon, % of carbon"),
    "tar_pct": ("tar_pct", "tar at the coupon, % of carbon"),
    "C2H2_ppm": ("x_C2H2_ppm", "acetylene at the coupon, ppm"),
    "v0_species_um_min": ("v0_species_um_min", "initial growth rate, species link, um/min"),
    "H_species_um": ("H_term_species_um", "terminal height, species link, um"),
    "H_twin_law_um": ("H_term_twin_law_um", "terminal height, twin's own law, um"),
}


def coupon_temperature(df: pd.DataFrame) -> pd.DataFrame:
    import coupon as CP
    fits = json.loads((OPT / "sweep-c" / "out" / "coupon_fits.json").read_text())["fits"]["offset_K"]
    alpha = json.loads((OUT / "prior_inputs.json").read_text())["calibration"]["alpha"]
    d = df.copy()
    d["Tf_ch_C"] = d.Tf_C + d.dT                                  # the channel's actual temperature
    X = CP.drivers(d.assign(Tf_C=d.Tf_ch_C))
    A = np.column_stack([np.ones(len(d))] + [X[c].values for c in fits["features"][1:]])
    off_fit = A @ np.array(fits["beta"])
    ref = d[(d.a_mm == 100.0) & (d["shape"] == "cos2")].set_index(["point", "dT"])["T_eff_wall_C"]
    teff_ref = np.array([ref.get((p, t), np.nan) for p, t in zip(d.point, d.dT)])
    off = off_fit + alpha * (teff_ref - d.T_eff_wall_C.values)
    d["T_coupon_C"] = d.Tf_ch_C - off
    d["coupon_offset_K"] = d.Tf_C - d.T_coupon_C
    return d


def main() -> int:
    import growth as GR
    df = pd.read_csv(OUT / "runs.csv")
    df["Tp_C"] = df["Tp_C"].map(C.tp_value)
    df = df.drop_duplicates(subset=["point", "a_mm", "shape", "dT"], keep="last").reset_index(drop=True)
    df = coupon_temperature(df)
    g, _ = GR.predict(df, df["T_coupon_C"].values, n_draws=2)       # draw 0 is the best fit
    df["H_term_species_um"] = g["H_term_M2_nominal"].values
    df["H_term_twin_law_um"] = g["H_term_M1_nominal"].values
    df["v0_species_um_min"] = g["v0_M2_nominal"].values
    df["C2H4_left_pct"] = 100 * df.cshare_C2H4
    df["tar_pct"] = 100 * df.cshare_tar
    keep = ["point", "a_mm", "shape", "dT", "Q_sccm", "Tf_C", "Tp_C", "T_eff_wall_C", "T_coupon_C", "coupon_offset_K",
            "time_above_700C_before_coupon_s", "C2H4_left_pct", "tar_pct", "x_C2H2_ppm", "x_C6H6_ppm",
            "v0_species_um_min", "H_term_species_um", "H_term_twin_law_um", "seal_inlet_C", "seal_outlet_C",
            "heat_to_tube_growth_W"]
    df[keep].to_csv(OUT / "spread_runs.csv", index=False, float_format="%.5g")
    pri = json.loads((OUT / "prior_inputs.json").read_text())
    res = mc(df, pri, "weight")
    alt = mc(df, pri, "weight_zone_only")
    alt_w = mc(df, pri, "weight_wall")
    W = {(z["a_mm"], z["shape"]): z["weight"] for z in pri["zones"]}
    profs = sorted(W)
    for pt in res:
        print(pt, " | ".join(f"{k} {v['modeled']:.3g} [{v['p05']:.3g}, {v['p50']:.3g}, {v['p95']:.3g}]"
                             for k, v in res[pt]["outputs"].items()))
        for lab, r in (("zone-only prior", alt), ("wall-read prior", alt_w)):
            print(f"   {lab}:", " | ".join(f"{k} [{v['p05']:.3g}, {v['p50']:.3g}, {v['p95']:.3g}]"
                                            for k, v in r[pt]["outputs"].items()
                                            if k in ("coupon_offset_K", "H_species_um", "H_twin_law_um")))
    _write(res, alt, alt_w, pri, W, profs)
    return 0


def mc(df, pri, wkey):
    W = {(z["a_mm"], z["shape"]): z[wkey] for z in pri["zones"]}
    rng = np.random.default_rng(SEED)
    profs = sorted(W)
    pw = np.array([W[k] for k in profs])
    pw = pw / pw.sum()
    pick = rng.choice(len(profs), size=N_MC, p=pw)
    dT = rng.normal(0.0, DT_SD, N_MC)
    while np.any(np.abs(dT) > DT_CUT):
        bad = np.abs(dT) > DT_CUT
        dT[bad] = rng.normal(0.0, DT_SD, bad.sum())
    res = {}
    for pt in K.POINTS:
        sub = df[df.point == pt]
        per = {}
        for key, (col, lab) in KEYS.items():
            tab = {(r.a_mm, r.shape, r.dT): getattr(r, col) if col in sub.columns else np.nan for r in sub.itertuples()}
            vals = np.empty(N_MC)
            missing = 0
            for i, (j, t) in enumerate(zip(pick, dT)):
                a, sh = profs[j]
                v0 = tab.get((a, sh, 0.0))
                side = 10.0 if t >= 0 else -10.0
                v1 = tab.get((a, sh, side))
                if v1 is None or v0 is None:                      # no offset run for this profile: use the modeled one's slope
                    m0, m1 = tab.get((100.0, "cos2", 0.0)), tab.get((100.0, "cos2", side))
                    v1 = (v0 + (m1 - m0)) if (v0 is not None and m1 is not None) else np.nan
                    missing += 1
                vals[i] = v0 + (v1 - v0) * abs(t) / 10.0 if v0 is not None else np.nan
            q = np.nanpercentile(vals, [5, 16, 50, 84, 95])
            mod = tab.get((100.0, "cos2", 0.0), np.nan)
            per[key] = dict(label=lab, modeled=float(mod), p05=float(q[0]), p16=float(q[1]), p50=float(q[2]),
                            p84=float(q[3]), p95=float(q[4]), interpolated_without_own_offset_run=int(missing))
        res[pt] = dict(Q_sccm=K.POINTS[pt]["Q_sccm"], Tf_C=K.POINTS[pt]["Tf_C"], Tp_C=K.POINTS[pt]["Tp_C"], outputs=per)
    return res


def _write(res, alt, alt_w, pri, W, profs):
    out = dict(
        what="Prior on option C's furnace wall profile (both MTI furnaces) and the spread it gives, for the twin",
        status="SIMULATED; prior from the maker's uniform-zone spec through the 1D model; nothing measured in this tube",
        profile_function=("channel wall T(s) = T_set + dT for s <= a; T_room + (T_set + dT - T_room) * taper((s - a)/(b - a)) "
                          "for a < s <= b = 220 mm (body half-length); room temperature beyond; s = |x - furnace center|"),
        tapers=dict(cos2="cos(pi u / 2)^2", linear="1 - u", exp="(exp(-3 u) - exp(-3)) / (1 - exp(-3))"),
        prior=dict(a_shape_weights=[dict(a_mm=a, shape=sh, weight=float(W[(a, sh)]),
                                         zone_2K_mm_at_600C=next(z["zone_2K_mm"] for z in pri["zones"]
                                                                 if z["a_mm"] == a and z["shape"] == sh),
                                         tube_center_below_set_K_at_600C=next(z["center_deficit_K"] for z in pri["zones"]
                                                                              if z["a_mm"] == a and z["shape"] == sh),
                                         weight_zone_only=next(z["weight_zone_only"] for z in pri["zones"]
                                                               if z["a_mm"] == a and z["shape"] == sh),
                                         zone_2K_mm_wall_at_600C=next(z["zone_2K_mm_wall"] for z in pri["zones"]
                                                                      if z["a_mm"] == a and z["shape"] == sh),
                                         weight_wall_read=next(z["weight_wall"] for z in pri["zones"]
                                                               if z["a_mm"] == a and z["shape"] == sh))
                                    for a, sh in profs],
                   dT_K=dict(dist="normal", mean=0.0, sd=DT_SD, truncate=[-DT_CUT, DT_CUT]),
                   spec=pri["spec"], applies_to="both furnaces (the same profile; a furnace that is off stays at room "
                                                "temperature)"),
        modeled=F.MODELED, coupon_alpha=pri["calibration"]["alpha"], n_samples=N_MC, seed=SEED,
        per_point=res,
        per_point_zone_only_prior={p: {k: {kk: v[kk] for kk in ("p05", "p16", "p50", "p84", "p95")}
                                       for k, v in r["outputs"].items()} for p, r in alt.items()},
        per_point_wall_read_prior={p: {k: {kk: v[kk] for kk in ("p05", "p16", "p50", "p84", "p95")}
                                       for k, v in r["outputs"].items()} for p, r in alt_w.items()},
        sensitivities=("per_point_zone_only_prior: MTI's zone length alone, without the center term; "
                       "per_point_wall_read_prior: zone and center read off the tube wall itself instead of what a "
                       "probe on the axis reads (the earlier version of this prior; favors steeper profiles)"),
        how_to_use=("draw (a, shape) from a_shape_weights and dT from dT_K; set the furnace profile; or use per_point's "
                    "percentiles as the uncertainty to carry; a measured traverse (fit_traverse.py) replaces the prior"))
    (OUT / "profile_prior.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print("wrote out/profile_prior.json and out/spread_runs.csv")


if __name__ == "__main__":
    raise SystemExit(main())
