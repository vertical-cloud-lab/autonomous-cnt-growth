#!/usr/bin/env python3
"""Which chemistry-to-growth link holds? A held-out test on Hart 2006's tube-furnace series, then option C's four
points and the water series (issue 84, option C transients, part 3). Agent-run; every number is a model output.

Three links from the gas's thermal history to growth:
  M3  this folder's catalyst model (catalyst.py, fitted by fit.py): every species at the catalyst feeds carbon at
      its own fitted weight (acetylene b_C2H2, the C3-C4 unsaturates b_act), and the encapsulation grows with that
      supply and with tar. A species link, made mechanistic.
  M2  PR 89's species link (../../sweep-c/growth.py): CRECK's active and tar carbon shares mapped onto the
      conversion that gives the same shares on Meshot 2009's preheat series, through the twin's truth.
  M1  the twin's own law: first-order ethylene conversion over the history, a = 1 - exp(-k (p/8)^n int exp(-E/kT)),
      driving a rate gain G_a phi(a) and, past a_pah, a lifetime penalty.

The test: Hart 2006 (MIT thesis, Ch. 7; the twin's growth__hart2006_insitu_kinetics) grew forests on a heated
platform at 810 C from C2H4/H2 100/500 sccm, either fresh or pretreated in a tube furnace (22 mm ID, 30 cm heated
zone: about 3 s) at 720, 740, 760, 780 or 800 C. Neither the twin nor fit.py saw these runs. Each link gets its two
reactor offsets (rate, lifetime) from the fresh run bx101 alone and then predicts the pretreated runs. Residence
1.5 and 4.5 s bracket the 3 s estimate.

    TWIN_ROOT=... OMP_NUM_THREADS=1 nice -n 10 python links.py      # -> out/links_hart.csv, out/links_points.csv,
                                                                     #    out/water.csv, out/links.json
"""
from __future__ import annotations

import json
import math
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SWEEP = HERE.parent.parent / "sweep-c"
TC = HERE.parent
os.environ.setdefault("TWIN_ROOT", "/home/runner/work/autonomous-cnt-growth/twin-truth")
sys.path.insert(0, str(HERE))
import catalyst as CAT  # noqa: E402
import fit as F  # noqa: E402

sys.path.insert(0, str(SWEEP))
import growth as GW  # noqa: E402   (PR 89's links; imports the twin's truth from TWIN_ROOT)
from twin import physics as ph  # noqa: E402

sys.path.insert(0, str(TC))
import cases as CS  # noqa: E402

CHEM = F.CHEM
LIT = F.LIT
N_DRAWS = int(os.environ.get("LINK_DRAWS", "100"))
HART_T = 810.0
PPM = 10.0
TF_RUNS = {"bx115": (720, 810.0), "bx112": (740, 810.0), "bx111": (760, 810.0), "bx110": (780, 810.0),
           "bx102": (800, 810.0), "bx097": (760, 765.0), "bx100": (760, 695.0)}
RES = (1.5, 3.0, 4.5)
# option C coupon temperatures: PR 89's 1D sweep (out/growth/cases_runner_1d_growth.csv, T_coupon_C) at the
# points (1,700 sccm is off its grid; its 1,500 sccm values are used, 0.1 K apart from 1,700 in the 3D cases)
T_COUPON = {"center": 737.1, "low": 737.8, "high725": 712.1, "high775": 762.1}


# ---------------------------------------------------------------------------------------------- data
def hart_curves() -> dict:
    d = pd.read_csv(LIT / "growth__hart2006_insitu_kinetics.csv", comment="#")
    out = {}
    for rid in ["bx101"] + list(TF_RUNS):
        g = d[d.run_id == rid].sort_values("time_min")
        out[rid] = (g.time_min.values, g.thickness_mm.values * 1e3, str(g.curve_end.iloc[0]))
    return out


def metrics(t, h, t_last=None):
    """Height at 5 and 10 min and the mean slopes over 1-4 and 4-8 min (NaN past the curve's end)."""
    t_last = t[-1] if t_last is None else t_last
    f = lambda x: float(np.interp(x, t, h)) if x <= t_last + 1e-9 else math.nan     # noqa: E731
    return dict(H5=f(5.0), H10=f(10.0), s14=(f(4.0) - f(1.0)) / 3.0, s48=(f(8.0) - f(4.0)) / 4.0)


# ---------------------------------------------------------------------------------------------- the links' curves
def m3_curve(P, key, T, t, lv, lt, ppm=PPM, anneal_min=5.0):
    c = CAT.curve_const(P, T, F.X_of(key, ppm), np.asarray(t, float), lv, lt, anneal_min=anneal_min, n_grid=500,
                        t_end=max(30.0, float(np.max(t))))
    return c["H_at"]


def twin_inputs(key):
    """xc_in, xh, p_c2h4 at the catalyst (kPa), M1's conversion args and M2's shares for one chem_inputs row."""
    c = CHEM[key]
    return dict(xc_in=c["X_C2H4_in"], xh=c["X_H2_in"], p_cat=c["X_C2H4"] * ph.P_ATM_KPA,
                p_in=c["X_C2H4_in"] * ph.P_ATM_KPA, arr=c.get("arrhenius_int_s", 0.0) or 0.0,
                T_eff_K=max(c.get("T_pre_C") or 0.0, c.get("Tf_C") or 0.0, c.get("Tp_C") or 0.0,
                        c.get("T_C") or 0.0) + 273.15,
                f_act=c["cshare_act_m2"], f_tar=c["cshare_tar"])


def twin_state(Pt, link, key, T, cal, lv, lt, ppm=PPM, Fe=1.0, Al=10.0, fresh=False):
    I = twin_inputs(key)
    if link == "M1":
        a = np.array([0.0]) if fresh else GW.a_first_order(Pt, np.array([I["p_in"]]), np.array([I["arr"]]),
                                                            np.array([I["T_eff_K"]]))
        st = GW.kin(Pt, np.array([T]), np.array([I["xc_in"]]), np.array([I["xh"]]), np.array([ppm]),
                    np.array([I["p_in"]]), a, a, lv, lt, 0.0, Fe, Al)
    else:
        if fresh:
            a_b = a_t = np.array([0.0])
        else:
            a_b, a_t = GW.species_map(Pt, cal, np.array([I["f_act"]]), np.array([I["f_tar"]]))
        st = GW.kin(Pt, np.array([T]), np.array([I["xc_in"]]), np.array([I["xh"]]), np.array([ppm]),
                    np.array([I["p_cat"]]), a_b, a_t, lv, lt, 0.0, Fe, Al)
    return {k: float(np.squeeze(v)) for k, v in st.items() if k in ("v0", "tau", "k", "t_c", "H_term", "boost",
                                                                    "L_pah")}


def twin_curve(Pt, st, t):
    t = np.asarray(t, float)
    return st["v0"] * ph.weib_int(np.minimum(t, st["t_c"]), Pt["R_v"] * st["tau"], st["k"])


# ---------------------------------------------------------------------------------------------- Hart test
def fit_offsets(curve_fn, t, h):
    m = h >= 20.0
    t, h = F.thin(t[m], h[m], 14)
    f = lambda z: np.log(curve_fn(t, z[0], z[1]) + F.H_FLOOR) - np.log(h + F.H_FLOOR)     # noqa: E731
    r = least_squares(f, [0.0, 0.0], bounds=([-8, -8], [8, 8]), diff_step=1e-4)
    return r.x, float(np.sqrt(np.mean(r.fun ** 2)))


def hart_test(m3_draws, twin_draws, cal):
    curves = hart_curves()
    tf, hf, _ = curves["bx101"]
    t_eval = np.array([1.0, 4.0, 5.0, 8.0, 10.0])
    rows = []
    for link in ("M3", "M2", "M1"):
        draws = m3_draws if link == "M3" else twin_draws
        preds = {}            # (rid, res) -> list of metric dicts
        fresh_rms = []
        for j, P in enumerate(draws):
            if link == "M3":
                fn = lambda t, lv, lt: m3_curve(P, "hart_fresh_100_500", HART_T, t, lv, lt)    # noqa: E731
            else:
                fn = lambda t, lv, lt: twin_curve(P, twin_state(P, link, "hart_fresh_100_500", HART_T, cal,   # noqa
                                                                lv, lt, fresh=True), t)
            (lv, lt), rms = fit_offsets(fn, tf, hf)
            fresh_rms.append(rms)
            for rid, (Tpre, Ts) in TF_RUNS.items():
                for res in RES:
                    key = f"hart_tf{Tpre}_t{res:g}"
                    if link == "M3":
                        H = m3_curve(P, key, Ts, t_eval, lv, lt)
                    else:
                        st = twin_state(P, link, key, Ts, cal, lv, lt)
                        H = twin_curve(P, st, t_eval)
                    mt = dict(H5=H[2], H10=H[4], s14=(H[1] - H[0]) / 3.0, s48=(H[3] - H[1]) / 4.0)
                    if link != "M3":
                        mt.update(boost=st["boost"], L_pah=st["L_pah"])
                    preds.setdefault((rid, res), []).append(mt)
            Hf = fn(t_eval, lv, lt)
            preds.setdefault(("bx101", 0.0), []).append(dict(H5=Hf[2], H10=Hf[4], s14=(Hf[1] - Hf[0]) / 3.0,
                                                             s48=(Hf[3] - Hf[1]) / 4.0))
        for (rid, res), lst in preds.items():
            df = pd.DataFrame(lst)
            row = dict(link=link, run=rid, res_s=res, fresh_fit_rms_log=float(np.median(fresh_rms)))
            for c in df.columns:
                q = np.nanpercentile(df[c].values, [16, 50, 84]) if len(df) > 1 else [df[c].iloc[0]] * 3
                row[f"{c}_p16"], row[f"{c}"], row[f"{c}_p84"] = (float(x) for x in q)
                row[f"{c}_nominal"] = float(df[c].iloc[0])
            rows.append(row)
    pred = pd.DataFrame(rows)
    meas = []
    for rid, (t, h, end) in curves.items():
        mt = metrics(t, h)
        meas.append(dict(run=rid, T_pre_C=TF_RUNS.get(rid, (math.nan,))[0], Ts_C=TF_RUNS.get(rid, (0, HART_T))[1],
                         curve_end=end, **mt))
    return pred, pd.DataFrame(meas)


# ---------------------------------------------------------------------------------------------- option C
def optc_X(point, ppm):
    return F.X_of(f"optc_{point}", ppm)


def m3_point(P, point, ppm=0.0, t_grow=10.0):
    X = optc_X(point, ppm)
    T = T_COUPON[point]
    lv, lt = P.get("lv_byu", 0.0), P.get("lt_byu", 0.0)
    c = CAT.curve_const(P, T, X, np.array([t_grow]), lv, lt, anneal_min=CS.TIMING_MIN["reduce"], n_grid=600,
                        t_end=240.0)
    return dict(v=c["v_max"], tau_e=c["tau_e"], t_c=c["t_c"], H_term=c["H_term"], H_10=float(c["H_at"][0]),
                J=c["J"], tau_inc=c["tau_inc"])


def twin_point(Pt, link, point, cal, ppm=0.0):
    key = f"optc_{point}"
    T = T_COUPON[point]
    if link == "M2":
        lv, lt, _ = GW.byu_anchor(Pt, cal)
    else:
        lv = lt = 0.0
    st = twin_state(Pt, link, key, T, cal, lv, lt, ppm=ppm, Fe=GW.FE, Al=GW.AL)
    H10 = float(twin_curve(Pt, st, np.array([10.0]))[0])
    return dict(v=st["v0"], tau_e=st["tau"], t_c=st["t_c"], H_term=st["H_term"], H_10=H10)


def summarize(lst):
    df = pd.DataFrame(lst)
    out = {}
    for c in df.columns:
        v = df[c].replace([np.inf, -np.inf], np.nan).values.astype(float)
        out[c] = float(v[0])
        q = np.nanpercentile(v[1:], [16, 50, 84]) if len(v) > 2 else [v[0]] * 3
        out[c + "_p16"], out[c + "_p50"], out[c + "_p84"] = (float(x) for x in q)
    return out


def main():
    cal = GW.calibration_series()
    P0 = CAT.load()
    m3_draws = [P0] + CAT.draws(N_DRAWS)
    twin_draws, commit = GW.load_draws(N_DRAWS)
    pred, meas = hart_test(m3_draws, twin_draws, cal)
    pred.to_csv(OUT / "links_hart.csv", index=False, float_format="%.4g")
    meas.to_csv(OUT / "hart_measured.csv", index=False, float_format="%.4g")
    # scores on the held-out runs at 3 s: log error of the 1-4 min slope and of the height at 5 min
    score = {}
    for link in ("M3", "M2", "M1"):
        e_s, e_h, e_d = [], [], []
        for rid in TF_RUNS:
            p = pred[(pred.link == link) & (pred.run == rid) & (pred.res_s == 3.0)].iloc[0]
            m = meas[meas.run == rid].iloc[0]
            e_s.append(math.log(p.s14 / m.s14))
            e_h.append(math.log(p.H5 / m.H5))
            if math.isfinite(m.s48) and p.s14 > 0 and p.s48 > 0:
                e_d.append(math.log((p.s48 / p.s14) / (m.s48 / m.s14)))
        score[link] = dict(rms_log_slope_1_4=float(np.sqrt(np.mean(np.square(e_s)))),
                           mean_log_slope_1_4=float(np.mean(e_s)),
                           rms_log_H5=float(np.sqrt(np.mean(np.square(e_h)))),
                           rms_log_decay_ratio=float(np.sqrt(np.mean(np.square(e_d)))) if e_d else math.nan,
                           mean_log_decay_ratio=float(np.mean(e_d)) if e_d else math.nan)
    # option C points (dry) and the water series at the center
    rows = []
    for point in CS.POINTS:
        for link in ("M3", "M2", "M1"):
            if link == "M3":
                s = summarize([m3_point(P, point) for P in m3_draws])
            else:
                s = summarize([twin_point(P, link, point, cal) for P in twin_draws])
            rows.append(dict(point=point, link=link, T_coupon_C=T_COUPON[point], **s))
    pts = pd.DataFrame(rows)
    pts.to_csv(OUT / "links_points.csv", index=False, float_format="%.4g")
    wrows = []
    for ppm in sorted(set(CS.WATER_PPM) | {10.0}):        # 10 ppm: a realistic "dry" for cylinder gas (reference)
        for link in ("M3", "M2", "M1"):
            if link == "M3":
                s = summarize([m3_point(P, "center", ppm) for P in m3_draws])
            else:
                s = summarize([twin_point(P, link, "center", cal, ppm) for P in twin_draws])
            wrows.append(dict(ppm=ppm, link=link, **s))
    wat = pd.DataFrame(wrows)
    wat.to_csv(OUT / "water.csv", index=False, float_format="%.4g")
    # Li 2016's moisture series through M3 (rate = H(20) / 20, as the paper's linear fit over 20 min)
    li = []
    for ppm in (10.0, 40.0, 120.0, 450.0):
        X = F.X_of("li2016_775", ppm)
        t0 = max(P0.get("t0_li", 0.0), 0.0)       # the coupon's heat-up after insertion (fit.py)
        c = CAT.curve_const(P0, 775.0, X, np.array([20.0 - t0]), P0["lv_li"], P0["lt_li"], anneal_min=10.0,
                            t_end=60)
        li.append(dict(ppm=ppm, rate20=float(c["H_at"][0]) / 20.0, t_c=c["t_c"] + t0, tau_e=c["tau_e"],
                       H_term=c["H_term"]))
    li = pd.DataFrame(li)
    li["ratio_to_previous"] = li.rate20 / li.rate20.shift(1)
    li.to_csv(OUT / "li2016_check.csv", index=False, float_format="%.4g")
    (OUT / "links.json").write_text(json.dumps(dict(score=score, twin_commit=commit, n_draws=N_DRAWS,
                                                    T_coupon=T_COUPON, hart_T_C=HART_T, water_ppm_assumed=PPM),
                                               indent=1) + "\n")
    print(json.dumps(score, indent=1))
    show = ["run", "res_s", "s14", "s14_p16", "s14_p84", "H5", "H10", "s48"]
    for link in ("M3", "M2", "M1"):
        print(link)
        print(pred[(pred.link == link)][show + (["boost", "L_pah"] if link != "M3" else [])].round(2).to_string(
            index=False))
    print(meas.round(1).to_string(index=False))
    print(pts[["point", "link", "v", "v_p16", "v_p84", "tau_e", "t_c", "H_term", "H_term_p16", "H_term_p84",
               "H_10"]].round(2).to_string(index=False))
    print(wat[["ppm", "link", "v", "tau_e", "t_c", "H_term", "H_term_p16", "H_term_p84"]].round(2).to_string(
        index=False))
    print(li.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
