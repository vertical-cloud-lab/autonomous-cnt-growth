#!/usr/bin/env python3
"""Analyze the forest compression sweep (sweep.py) and map it onto measured forests.

    python analyze_forest.py --out ../out/forest

Reads ../out/forest/*.json (forest.py) and ../data/forest_modulus_literature.csv. Writes, in --out:
- summary.csv and summary.json: one row per forest; the modulus against areal density (power-law fit,
  with a bootstrap over forests); checks (rate, temperature, size, seed, NVE drift); comparison with
  two non-interacting references (Castigliano compliance of each curved tube, and Tong's wave-guided
  formula E = 2 pi^2 n_A EI <1/lambda^2>);
- literature_mapping.csv: each measured forest reduced to the same dimensionless form, the bending
  span l_eff = (n_A EI / E)^(1/2) against the tube spacing s = n_A^(-1/2) (EI from the outer diameter
  and wall count with E_wall = 1 TPa; n_A from the mass density when not reported);
- punch_forces.csv: forces on the REQ-504 flat punches for the measured range of forest moduli and
  plateau stresses, against REQ-501 (0.1 mN to 1 N, 0.05 mN resolution);
- forest_curves.png and forest_scaling.png (labeled "simulation").
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesolib as ml  # noqa: E402

HERE = Path(__file__).resolve().parent
LIT = HERE.parent / "data" / "forest_modulus_literature.csv"
EV_A_TO_N_M = 1.602176634e-19 * 1e-10  # eV*A -> J*m (N m^2)
EI_SIM = ml.EI * EV_A_TO_N_M  # N m^2, (10,10) in angle_style mesocnt
E_WALL = 1.0e12  # Pa, wall modulus for literature EI (agent-proposed; CVD tubes may be 0.1 to 1 TPa)
T_WALL = 0.34e-9  # m, wall spacing
GRAPHENE_KG_M2 = 7.6e-7  # kg/m2, areal mass of one graphene wall
COL = {100.0: "#257de0", 150.0: "#00b894", 200.0: "#f47230", 300.0: "#6a4ce2"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)


def num(x):
    """First number of a field such as '3-7', '20-30', '~1e10', '1-4 (mostly 2)'; midpoint for a range."""
    if x is None:
        return None
    s = str(x).replace("~", "").replace("−", "-").strip()
    m = re.match(r"^\s*([0-9.]+(?:e-?[0-9]+)?)\s*(?:-|to)\s*([0-9.]+(?:e-?[0-9]+)?)", s)
    if m:
        return 0.5 * (float(m.group(1)) + float(m.group(2)))
    m = re.match(r"^\s*([0-9.]+(?:e-?[0-9]+)?)", s)
    return float(m.group(1)) if m else None


def measures(r):
    """Initial modulus (contact to peak), peak (buckling) stress, plateau stress and unloading slope.

    forest.py's own E_max_tangent uses 2 % windows from contact and E_unload fits the end of unloading
    rather than its start; both are recomputed here from the stored curves.
    """
    e, s = np.array(r["load"]["strain"]), np.array(r["load"]["stress_MPa"])
    eu, su = np.array(r["unload"]["strain"]), np.array(r["unload"]["stress_MPa"])
    ec = r["contact_strain"]
    ipk = int(np.argmax(s))
    spk, epk = float(s[ipk]), float(e[ipk])
    m = (e >= ec) & (e <= epk) & (s <= 0.6 * spk)
    if m.sum() >= 3:
        Ei = float(np.polyfit(e[m], s[m], 1)[0])
    else:
        Ei = spk / max(epk - ec, 1e-6)
    emax = float(e.max())
    pl = (e >= 0.05) & (e <= emax)
    Eu = float("nan")
    if len(eu) and np.ptp(eu) >= 0.019:  # the whole first 2 % of unloading (a cut-off unload may be shorter)
        mu = eu >= eu.max() - 0.02
        Eu = float(np.polyfit(eu[mu], su[mu], 1)[0]) if mu.sum() >= 3 else float("nan")
    m12 = (e >= 0.01) & (e <= 0.02)
    return {"E_initial_MPa": Ei, "n_points_initial": int(m.sum()), "peak_stress_MPa": spk, "peak_strain": epk,
            "mean_1_2pct_MPa": float(s[m12].mean()) if m12.any() else float("nan"),
            "plateau_stress_MPa": float(s[pl].mean()) if pl.any() else float("nan"), "E_unload_start_MPa": Eu}


def load_runs(d: Path):
    runs = {}
    for p in sorted(d.glob("*.json")):
        if p.name.startswith("summary"):
            continue
        r = json.loads(p.read_text())
        if "load" in r:
            runs[p.stem] = r
    return runs


def tong(r):
    a = r["inputs"]
    inv_l2 = 1.0 / (a["wl_min"] * a["wl_max"])  # <1/lambda^2> for lambda uniform in [wl_min, wl_max]
    nA = r["n_tubes"] / r["area_A2"]
    return 2 * math.pi ** 2 * nA * ml.EI * inv_l2 * ml.EV_A3_TO_MPA


def euler(r):
    """Stress at which every tube reaches its clamped-free Euler load (no neighbors)."""
    a = r["inputs"]
    P = math.pi ** 2 * ml.EI / (4 * a["height"] ** 2)
    return P * r["n_tubes"] / r["area_A2"] * ml.EV_A3_TO_MPA


def lspan(E_MPa, nA_per_m2, EI):
    return math.sqrt(nA_per_m2 * EI / (E_MPa * 1e6))


def literature():
    rows = []
    for x in csv.DictReader(open(LIT)):
        E = num(x["modulus_MPa"])
        D = num(x["cnt_outer_diameter_nm"])
        if not E or not D:
            continue
        walls = num(x["n_walls"])
        Do = D * 1e-9
        assumed = []
        if walls is None:
            di = 0.5 * Do
            walls = max(1, round((Do - di) / (2 * T_WALL)))
            assumed.append("inner diameter D/2")
        di = max(Do - 2 * T_WALL * walls, 0.0)
        EI = E_WALL * math.pi * (Do ** 4 - di ** 4) / 64
        lam = sum(2 * math.pi * max(Do / 2 - T_WALL / 2 - j * T_WALL, 0) * GRAPHENE_KG_M2 for j in range(int(walls)))
        nA = num(x["areal_density_per_cm2"])
        if nA:
            nA_m2 = nA * 1e4
            src = "reported"
        elif num(x["mass_density_g_cm3"]):
            nA_m2 = num(x["mass_density_g_cm3"]) * 1e3 / lam
            src = "from mass density"
        else:
            continue
        le = lspan(E, nA_m2, EI)
        s = nA_m2 ** -0.5
        rows.append({"source_key": x["source_key"], "doi": x["doi"], "test_method": x["test_method"][:60],
                     "E_MPa": E, "D_nm": D, "walls": walls, "EI_N_m2": EI, "nA_per_cm2": nA_m2 * 1e-4,
                     "nA_source": src, "spacing_nm": s * 1e9, "l_eff_nm": le * 1e9, "l_eff_over_spacing": le / s,
                     "height_um": x["height_um"], "assumed": "; ".join(assumed) or "none"})
    return rows


def punch_table():
    """Force on each REQ-504 flat punch for the measured range of as-grown forests (literature CSV).

    Rows: CVD forests at least 20 um tall (the instrument grows 0.1 to 3 mm), which drops the 0.2 to 1.3 um
    SiC-decomposition brushes and single-bundle tests; as grown, which drops Cebeci 2014's forests densified
    mechanically to 10 and 20 % volume fraction. Stresses are split into buckling or plateau stresses and
    stresses at 50 % strain (Misra 2011 reports the latter, flagged "not a buckling stress" in the notes).
    """
    lit = [x for x in csv.DictReader(open(LIT)) if (num(x["height_um"]) or 0) >= 20
           and not re.search(r"_Vf(10|20)_", x["source_key"])]
    Es = [num(x["modulus_MPa"]) for x in lit if num(x["modulus_MPa"])]
    st = [(num(x["buckling_or_plateau_stress_MPa"]), "not a buckling stress" in x["notes"]) for x in lit
          if num(x["buckling_or_plateau_stress_MPa"])]
    Sb = [v for v, at50 in st if not at50]
    S50 = [v for v, at50 in st if at50]
    out = []
    for d_mm in (0.1, 0.25, 0.5, 1.0, 2.0):
        A = math.pi / 4 * (d_mm * 1e-3) ** 2
        for lab, E in (("E min", min(Es)), ("E median", float(np.median(Es))), ("E max", max(Es))):
            F = E * 1e6 * 0.01 * A  # force at 1 % strain
            out.append({"punch_mm": d_mm, "case": f"{lab} = {E:.3g} MPa, force at 1 % strain", "force_N": F,
                        "within_REQ501": 1e-4 <= F <= 1.0, "resolution_steps": F / 5e-5})
        for lab, S in (("buckling min", min(Sb)), ("buckling median", float(np.median(Sb))), ("buckling max", max(Sb)),
                       ("50 % strain min", min(S50)), ("50 % strain max", max(S50))):
            F = S * 1e6 * A
            what = "buckling or plateau force" if lab.startswith("buckling") else "force at 50 % strain"
            out.append({"punch_mm": d_mm, "case": f"{lab} = {S:.3g} MPa, {what}", "force_N": F,
                        "within_REQ501": 1e-4 <= F <= 1.0, "resolution_steps": F / 5e-5})
    return (out, (min(Es), float(np.median(Es)), max(Es), len(Es)),
            (min(Sb), float(np.median(Sb)), max(Sb), len(Sb)), (min(S50), max(S50), len(S50)))


def punch_coverage(f_min=1e-3, f_max=1.0, punches=(0.1, 0.25, 0.5, 1.0, 2.0)):
    """Per measured as-grown forest: which REQ-504 punches keep the test inside REQ-501.

    A punch works when the smallest signal of interest (the force at 1 % strain, or at buckling if the forest
    buckles first) is at least f_min (1 mN, 20 steps of the 0.05 mN resolution) and the largest force (at the
    reported buckling or plateau stress, or at 50 % strain where that is what is reported) is at most f_max.
    Forests with only a modulus are checked to 1 % strain, which understates their largest force.
    """
    lit = [x for x in csv.DictReader(open(LIT)) if (num(x["height_um"]) or 0) >= 20
           and not re.search(r"_Vf(10|20)_", x["source_key"])]
    rows = []
    for x in lit:
        E = num(x["modulus_MPa"])
        S = num(x["buckling_or_plateau_stress_MPa"])
        if not E and not S:
            continue
        lo = min(v for v in (E * 0.01 if E else None, S) if v)
        hi = S if S else E * 0.01  # a forest that buckles before 1 % strain never carries E * 1 %
        ok = [d for d in punches if lo * 1e6 * math.pi / 4 * (d * 1e-3) ** 2 >= f_min
              and hi * 1e6 * math.pi / 4 * (d * 1e-3) ** 2 <= f_max]
        rows.append({"source_key": x["source_key"], "modulus_MPa": E, "stress_MPa": S,
                     "stress_is_at_50pct_strain": "not a buckling stress" in x["notes"],
                     "smallest_signal_MPa": lo, "largest_stress_MPa": hi,
                     "punches_within_REQ501_mm": " ".join(f"{d:g}" for d in ok) or "none"})
    return rows


def rate_series(out: Path):
    """Damping and rate test (damping_test.py): peak stress against punch speed, rate fit, figure."""
    d = out / "damping"
    runs = load_runs(d) if d.exists() else {}
    if not runs:
        return None
    rows = []
    for nm, r in runs.items():
        i = r["inputs"]
        q = measures(r)
        v = r["H0_A"] * i["max_strain"] / (i["load_ns"] / i.get("rate_factor", 1.0) * 1e3)  # A/ps
        emax = float(max(r["load"]["strain"])) if r["load"]["strain"] else 0.0
        if emax < 0.018:  # stopped short of 2 % (complete runs reach 1.89 to 1.94 % in their last bin): no 1 to 2 %
            # mean; kept only for the matched-window seed spread
            rows.append({"name": nm, "seed": i["seed"], "height_A": i["height"], "damp_ps": i["damp_ps"],
                         "load_ns": i["load_ns"], "max_strain": i["max_strain"], "speed_A_per_ps": v,
                         "speed_m_per_s": v * 100.0, "partial_stopped_at_strain": emax})
            continue
        rows.append({"name": nm, "seed": i["seed"], "height_A": i["height"], "damp_ps": i["damp_ps"], "load_ns": i["load_ns"],
                     "max_strain": i["max_strain"], "speed_A_per_ps": v, "speed_m_per_s": v * 100.0,
                     "strain_rate_per_s": r["strain_rate_per_s"], "peak_stress_MPa": q["peak_stress_MPa"],
                     "peak_strain": q["peak_strain"],
                     "mean_stress_1_2pct_MPa": float(np.mean([b for a_, b in zip(r["load"]["strain"], r["load"]["stress_MPa"])
                                                             if 0.01 <= a_ <= 0.02])),
                     "recovery_fraction": r["recovery_fraction"],
                     "loss_coefficient": r["loss_coefficient"], "euler_stress_MPa": euler(r)})
    res = {"cases": rows}
    # second seeds (same case, other roots, phases and wavelengths): spread of each measure, kept out of the fits
    sp = {}
    for x in rows:
        if x["seed"] != 1:
            b = next((y for y in rows if y["seed"] == 1 and y["height_A"] == x["height_A"] and y["damp_ps"] == x["damp_ps"]
                      and abs(y["load_ns"] / x["load_ns"] - 1) < 1e-6 and y["max_strain"] == x["max_strain"]), None)
            if b and "partial_stopped_at_strain" in x:
                # stopped early: compare both seeds' mean stress over 0.5 % to the strain the stopped run reached
                lo, hi = 0.005, x["partial_stopped_at_strain"]

                def wmean(nm):
                    rr = runs[nm]["load"]
                    return float(np.mean([s_ for e_, s_ in zip(rr["strain"], rr["stress_MPa"]) if lo <= e_ <= hi]))
                sp[f"{x['name']} vs {b['name']}"] = {
                    "window_strain": [lo, hi], "mean_stress_window_MPa": [wmean(x["name"]), wmean(b["name"])],
                    "mean_stress_window": wmean(x["name"]) / wmean(b["name"]) - 1,
                    "note": "second seed stopped for time before 2 % strain; matched window, not the 1 to 2 % mean"}
            elif b:
                sp[f"{x['name']} vs {b['name']}"] = {q: x[q] / b[q] - 1 for q in ("peak_stress_MPa", "mean_stress_1_2pct_MPa")}
    res["seed_spread_second_over_first_minus_1"] = sp
    rows_all, rows = rows, [x for x in rows if x["seed"] == 1]
    # sigma = s_qs + alpha * v^beta, per height at near-critical damping (100 nm: 150 ps; 200 nm: 600 ps). Exact
    # through the three fastest cases (speed ratio 4); a fourth, slower case tests that extrapolation, then all
    # four are fitted by least squares.
    for tag, H, dmp in (("100nm", 1000.0, 150.0), ("200nm", 2000.0, 600.0)):
        S = sorted([x for x in rows if x["height_A"] == H and x["damp_ps"] == dmp], key=lambda x: x["speed_A_per_ps"])
        if len(S) < 3:
            continue
        for key, qn in ((f"fit_{tag}", "peak_stress_MPa"), (f"fit_{tag}_mean_1_2pct", "mean_stress_1_2pct_MPa")):
            def exact3(P):
                (v1, s1), (v2, s2), (v3, s3) = [(x["speed_A_per_ps"], x[qn]) for x in P]
                # equal speed ratios (4x): (s3 - q)(s1 - q) = (s2 - q)^2
                q = (s1 * s3 - s2 ** 2) / (s1 + s3 - 2 * s2) if s1 + s3 != 2 * s2 else float("-inf")
                if not (s3 > s2 > s1 > q):
                    return None, "not monotonic in speed"
                b = math.log((s3 - q) / (s2 - q)) / math.log(v3 / v2)
                # equal steps (b near 0) mean the cases are not yet in the power-law regime: q runs off to -inf
                if q <= 0 or b < 0.25:
                    return None, f"steps not shrinking (beta {b:.3g}, limit {q:.3g} MPa): not yet in the power-law regime"
                return (q, b, (s3 - q) / v3 ** b, s1), ""
            window, P = "three fastest", S[-3:]
            g3, why = exact3(P)
            if g3 is None and len(S) >= 4:
                window, P = "three slowest", S[:3]
                g3, why2 = exact3(P)
                why = f"three fastest: {why}; three slowest: {why2 or 'ok'}"
            if g3 is None:
                res[key] = {"measure": qn, "points": [x["name"] for x in P], "note": f"{why}: no extrapolation"}
                continue
            qs, beta, alpha, s1 = g3
            v3 = P[-1]["speed_A_per_ps"]
            if window == "three slowest":
                S = S[:3]  # no held-out case and no four-point fit: the fastest case is outside the regime
            v10 = (0.1 * qs / alpha) ** (1 / beta) if qs > 0 else float("nan")
            f = {"measure": qn, "window": window, "window_note": why, "points": [x["name"] for x in P],
                 "sigma_qs_MPa": qs, "beta": beta,
                 "alpha_MPa_per_(A/ps)^beta": alpha,
                 "speed_for_10pct_excess_A_per_ps": v10, "speed_for_10pct_excess_m_per_s": v10 * 100,
                 "loading_time_to_2pct_ns_at_that_speed": 0.02 * H / v10 / 1e3,
                 "slowest_case_excess_fraction": s1 / qs - 1,
                 "euler_free_tube_MPa": S[0]["euler_stress_MPa"],
                 "note": "three points, three parameters: an exact fit, no uncertainty from it"}
            if len(S) >= 4:
                v0, s0 = S[0]["speed_A_per_ps"], S[0][qn]
                pred = qs + alpha * v0 ** beta
                f["test_case"] = S[0]["name"]
                f["test_predicted_MPa"] = pred
                f["test_measured_MPa"] = s0
                f["test_rel_error"] = s0 / pred - 1
                V = np.array([x["speed_A_per_ps"] for x in S])
                Y = np.array([x[qn] for x in S])
                try:
                    from scipy.optimize import curve_fit
                    popt, pcov = curve_fit(lambda v, q, a_, b_: q + a_ * v ** b_, V, Y, p0=(qs, alpha, beta), maxfev=20000)
                    perr = np.sqrt(np.diag(pcov))
                    f["fit_all"] = {"points": [x["name"] for x in S], "sigma_qs_MPa": float(popt[0]),
                                    "sigma_qs_se_MPa": float(perr[0]), "alpha": float(popt[1]), "beta": float(popt[2]),
                                    "beta_se": float(perr[2]), "dof": len(S) - 3,
                                    "slowest_case_excess_fraction": float(s0 / popt[0] - 1),
                                    "note": "least squares, standard errors from the covariance with "
                                            f"{len(S) - 3} degree(s) of freedom: indicative only"}
                except Exception as exc:  # noqa: BLE001
                    f["fit_all"] = {"error": str(exc)}
            res[key] = f
    # L^2 test: with relaxation time ~ H^2 and stress ~ the free-tube Euler load ~ 1/H^2, a 200 nm case at speed v
    # should match the 100 nm forest at the same scaled loading time, i.e. at speed v * H / 100 nm
    g = (res.get("fit_100nm_mean_1_2pct") or {})
    g = g.get("fit_all") if "sigma_qs_MPa" in (g.get("fit_all") or {}) else (g if "sigma_qs_MPa" in g else None)
    if g:
        q, a_, b_ = g["sigma_qs_MPa"], g.get("alpha", g.get("alpha_MPa_per_(A/ps)^beta")), g["beta"]
        S1 = [x for x in rows if x["height_A"] == 1000.0 and x["damp_ps"] == 150.0]
        vmin, vmax = min(x["speed_A_per_ps"] for x in S1), max(x["speed_A_per_ps"] for x in S1)
        E1 = S1[0]["euler_stress_MPa"]
        L2 = []
        for x in sorted([x for x in rows if x["height_A"] == 2000.0 and x["damp_ps"] == 600.0], key=lambda x: -x["speed_A_per_ps"]):
            veq = x["speed_A_per_ps"] * x["height_A"] / 1000.0
            pred = x["euler_stress_MPa"] * (q + a_ * veq ** b_) / E1
            L2.append({"case": x["name"], "speed_m_per_s": x["speed_m_per_s"],
                       "scaled_time_to_2pct_ns": 0.02 * x["height_A"] / x["speed_A_per_ps"] / 1e3 / (x["height_A"] / 1000.0) ** 2,
                       "predicted_mean_1_2pct_MPa": pred, "measured_mean_1_2pct_MPa": x["mean_stress_1_2pct_MPa"],
                       "measured_over_predicted": x["mean_stress_1_2pct_MPa"] / pred,
                       "inside_100nm_speed_range": bool(vmin <= veq <= vmax)})
        E2 = next((x["euler_stress_MPa"] for x in rows if x["height_A"] == 2000.0), None)
        res["l2_test_200nm_from_100nm_fit"] = {
            "fit_used": "100 nm four-point least squares" if "dof" in g else "100 nm three-point exact fit",
            "predicted_quasi_static_200nm_MPa": q * E2 / E1 if E2 else None, "cases": L2}
        # Post hoc, after the second seeds (not part of the prediction committed before the 0.078 m/s result):
        # scale each prediction by the 100 nm seeds' mean over seed 1 at 16 ns (assumes seed 2 has seed 1's rate
        # dependence, untested) and compare with the mean of the 200 nm seeds at that speed. With two seeds the
        # standard error of a mean is |a - b| / 2 (one degree of freedom), so the band below is indicative only.
        def pair(nm):
            a1 = next((x for x in rows_all if x["name"] == nm), None)
            a2 = next((x for x in rows_all if x["name"] == nm + "_s2"), None)
            if not (a1 and a2) or "partial_stopped_at_strain" in a2:
                return None
            m1, m2 = a1["mean_stress_1_2pct_MPa"], a2["mean_stress_1_2pct_MPa"]
            return a1, (m1 + m2) / 2, abs(m1 - m2) / 2
        p100 = pair("h1000_damp150_t16")
        if p100:
            f100 = p100[1] / p100[0]["mean_stress_1_2pct_MPa"]
            rel100 = p100[2] / p100[1]
            post = []
            for c in L2:
                p200 = pair(c["case"])
                if not p200:
                    continue
                pr = c["predicted_mean_1_2pct_MPa"] * f100
                ratio = p200[1] / pr
                post.append({"case": c["case"], "speed_m_per_s": c["speed_m_per_s"],
                             "predicted_from_100nm_seed_mean_MPa": pr, "measured_200nm_seed_mean_MPa": p200[1],
                             "measured_200nm_seed_se_MPa": p200[2], "measured_over_predicted": ratio,
                             "measured_over_predicted_se": ratio * float(np.hypot(rel100, p200[2] / p200[1]))})
            res["l2_test_200nm_from_100nm_fit"]["post_hoc_seed_averaged"] = {
                "note": "computed after the second seeds; the prediction committed before the result is 'cases'",
                "factor_100nm_seed_mean_over_seed1_at_16ns": f100, "relative_se_100nm": rel100, "cases": post}
    (out / "rate_series.json").write_text(json.dumps(res, indent=1, default=float))
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
    cols = {"damp10_rate1": "#ec4647", "damp600_rate1": "#f47230", "damp600_rate0.25": "#257de0",
            "damp600_v0.31_2pct": "#00b894", "damp600_v0.078_2pct": "#6a4ce2",
            "h1000_damp150_t1": "#f47230", "h1000_damp150_t4": "#00b894", "h1000_damp150_t16": "#257de0",
            "h1000_damp150_t64": "#6a4ce2", "h1000_damp150_t16_s2": "#9ec5f5", "damp600_v0.31_2pct_s2": "#8fdcc9",
            "damp600_v0.078_2pct_s2": "#b3a5f0"}
    labs = {"damp10_rate1": "10 ps damping, sweep rate (2 ns to 5 %)", "damp600_rate1": "600 ps, sweep rate",
            "damp600_rate0.25": "600 ps, quarter rate (run stopped at 3.2 %)",
            "damp600_v0.31_2pct": "600 ps, 0.31 m/s (12.8 ns to 2 %)", "damp600_v0.078_2pct": "600 ps, 0.078 m/s (51 ns to 2 %)",
            "h1000_damp150_t1": "1 ns to 2 %", "h1000_damp150_t4": "4 ns to 2 %", "h1000_damp150_t16": "16 ns to 2 %",
            "h1000_damp150_t64": "64 ns to 2 %", "h1000_damp150_t16_s2": "16 ns to 2 %, seed 2",
            "damp600_v0.31_2pct_s2": "600 ps, 0.31 m/s, seed 2",
            "damp600_v0.078_2pct_s2": "600 ps, 0.078 m/s, seed 2 (stopped for time)"}
    for k, (ax, H) in enumerate(((axs[0], 2000.0), (axs[1], 1000.0))):
        for nm, r in sorted(runs.items(), key=lambda kv: (kv[1]["inputs"]["damp_ps"], kv[1]["inputs"]["load_ns"]
                                                          / kv[1]["inputs"]["max_strain"])):
            if r["inputs"]["height"] != H:
                continue
            ax.plot(r["load"]["strain"], r["load"]["stress_MPa"], color=cols.get(nm, MUTED), lw=1.6, label=labs.get(nm, nm))
            ax.plot(r["unload"]["strain"], r["unload"]["stress_MPa"], color=cols.get(nm, MUTED), lw=0.8, ls="--")
            eu = euler(r)
        ax.axhline(eu, color=MUTED, lw=1, ls=":")
        if H == 2000.0:  # log scale: the slow cases and their second seeds sit 10 to 100 times below the sweep's peak
            ax.set_yscale("log")
            ax.set_ylim(0.005, 20)
        ax.text(ax.get_xlim()[1] * 0.98 if k else 0.049, eu * (1.04 if k else 1.15), "Euler load of free tubes", ha="right",
                fontsize=7.5, color=MUTED)
        ax.set_title(("200 nm tubes: damping and rate" if H == 2000.0 else "100 nm tubes, critical damping (150 ps): rate")
                     + "\nload solid, unload dashed; 4 × 4 forest, pitch 200 Å", fontsize=9.2, loc="left")
        ax.set_xlabel("engineering strain", fontsize=8.5)
        ax.set_ylabel("punch stress (MPa" + (", log scale)" if H == 2000.0 else ")"), fontsize=8.5)
        style(ax)
        ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    ax = axs[2]
    # L^2 test: relaxation time ~ H^2, so the loading time to 2 % strain scaled by (H / 100 nm)^2 should collapse
    # the two heights, with stress scaled by each height's free-tube Euler load
    for tag, H, dmp, c, mk in (("100nm", 1000.0, 150.0, "#257de0", "o"), ("200nm", 2000.0, 600.0, "#f47230", "s")):
        S = sorted([x for x in rows if x["height_A"] == H and x["damp_ps"] == dmp], key=lambda x: -x["speed_A_per_ps"])
        if not S:
            continue
        sc = (H / 1000.0) ** 2
        eu = S[0]["euler_stress_MPa"]
        T = np.array([0.02 * H / x["speed_A_per_ps"] / 1e3 for x in S]) / sc
        ax.plot(T, [x["mean_stress_1_2pct_MPa"] / eu for x in S], mk + "-", color=c, ms=7, lw=1.2,
                label=f"{H / 10:.0f} nm, {dmp:g} ps damping")
        g = res.get(f"fit_{tag}_mean_1_2pct")
        if g and "sigma_qs_MPa" in g:
            # the 100 nm fit spans the 200 nm cases' scaled times too: it is the L^2 prediction for them
            lo = S[-1]["speed_A_per_ps"] / 8
            hi = (S[0]["speed_A_per_ps"] * 5 if tag == "100nm"  # 100 nm: carried over the 200 nm cases' range
                  else max(x["speed_A_per_ps"] for x in S if x["name"] in g["points"]))  # 200 nm: its fit window
            vv = np.logspace(np.log10(lo), np.log10(hi), 80)
            ax.plot(0.02 * H / vv / 1e3 / sc, (g["sigma_qs_MPa"] + g["alpha_MPa_per_(A/ps)^beta"] * vv ** g["beta"]) / eu,
                    color=c, lw=1, ls="--")
            ax.axhline(g["sigma_qs_MPa"] / eu, color=c, lw=0.9, ls=":")
            if "test_rel_error" in g:
                ax.annotate(f"held out: {100 * g['test_rel_error']:+.2f} %", (T[-1], S[-1]["mean_stress_1_2pct_MPa"] / eu),
                            xytext=(-30, 9), textcoords="offset points", fontsize=7.5, color=c)
    L2 = res.get("l2_test_200nm_from_100nm_fit")
    if L2 and L2["cases"]:
        c2 = L2["cases"][-1]  # the slowest 200 nm case
        e2 = c2["measured_mean_1_2pct_MPa"] / next(x["euler_stress_MPa"] for x in rows if x["name"] == c2["case"])
        ax.annotate(f"L² prediction {e2 / c2['measured_over_predicted']:.2f},\nmeasured {e2:.2f}",
                    (c2["scaled_time_to_2pct_ns"], e2), xytext=(-12, -3), textcoords="offset points", fontsize=7.5,
                    color="#f47230", ha="right", va="top")
    for x in rows_all:
        if x["seed"] != 1 and "partial_stopped_at_strain" not in x:
            sc = (x["height_A"] / 1000.0) ** 2
            c = "#257de0" if x["height_A"] == 1000.0 else "#f47230"
            ax.plot([0.02 * x["height_A"] / x["speed_A_per_ps"] / 1e3 / sc], [x["mean_stress_1_2pct_MPa"] / x["euler_stress_MPa"]],
                    "o" if x["height_A"] == 1000.0 else "s", ms=9, mfc="none", mec=c, mew=1.5)
    if any(x["seed"] != 1 for x in rows_all):
        ax.plot([], [], "s", ms=9, mfc="none", mec="#6b6b6b", mew=1.5, label="second seed (open)")
    S10 = [x for x in rows if x["damp_ps"] < 100]
    for x in S10:
        sc = (x["height_A"] / 1000.0) ** 2
        ax.plot([0.02 * x["height_A"] / x["speed_A_per_ps"] / 1e3 / sc], [x["mean_stress_1_2pct_MPa"] / x["euler_stress_MPa"]],
                "x", color="#ec4647", ms=9, mew=2, label="200 nm, 10 ps damping (the sweep's protocol)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("loading time to 2 % strain ÷ (height / 100 nm)² (ns)", fontsize=8.5)
    ax.set_ylabel("mean stress over 1 to 2 % ÷ Euler load of free tubes", fontsize=8.5)
    ax.set_title("Rate convergence, time scaled by L² (collapse if L² holds)\n"
                 "dashed: exact fits (100 nm: the L² prediction); dotted: limits", fontsize=9.2, loc="left")
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.suptitle("Is the punch loading quasi-static? Damping and rate test on one forest (simulation)", fontsize=10.5,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "rate_series.png", dpi=150)
    plt.close(fig)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(HERE.parent / "out" / "forest"))
    a = ap.parse_args()
    out = Path(a.out)
    rs = rate_series(out)
    if rs:
        print(json.dumps(rs.get("fit_100nm"), indent=1, default=float))
    runs = load_runs(out)
    rows = []
    for nm, r in runs.items():
        i = r["inputs"]
        nA_m2 = r["n_tubes"] / r["area_A2"] * 1e20
        q = measures(r)
        E = q["E_initial_MPa"]
        rows.append({
            "name": nm, "nx": i["nx"], "pitch_A": i["pitch"], "amp_A": i["amp"], "seed": i["seed"], "T_K": i["T"],
            "rate_factor": i.get("rate_factor", 1.0), "height_A": i["height"], "H0_relaxed_A": r["H0_A"],
            "areal_density_per_cm2": r["areal_density_per_cm2"], "mass_density_g_cm3": r["mass_density_g_cm3"],
            "strain_rate_per_s": r["strain_rate_per_s"], "contact_strain": r["contact_strain"],
            "E_initial_MPa": E, "n_points_initial": q["n_points_initial"], "peak_stress_MPa": q["peak_stress_MPa"],
            "peak_strain": q["peak_strain"], "mean_1_2pct_MPa": q["mean_1_2pct_MPa"],
            "plateau_stress_MPa": q["plateau_stress_MPa"], "max_strain_reached": float(max(r["load"]["strain"])),
            "E_unload_start_MPa": q["E_unload_start_MPa"],
            "stress_5pct_MPa": r["stress_at_5pct_MPa"], "stress_10pct_MPa": r["stress_at_10pct_MPa"],
            "recovery_fraction": r["recovery_fraction"], "loss_coefficient": r["loss_coefficient"],
            "partial": r.get("partial", False), "unload_partial": r.get("unload_partial"),
            "unload_stopped_at_strain": float(min(r["unload"]["strain"])) if r.get("unload_partial") and r["unload"]["strain"] else None,
            "E_castigliano_MPa": r["E_noninteracting_castigliano_MPa"], "E_tong_MPa": tong(r),
            "euler_stress_MPa": euler(r), "l_eff_nm": lspan(E, nA_m2, EI_SIM) * 1e9 if E and E > 0 else None,
            "spacing_nm": nA_m2 ** -0.5 * 1e9, "tortuosity": r["build"]["tortuosity_mean"],
            "nve_drift_rel_ke_per_ns": (r.get("nve_check") or {}).get("drift_rel_ke_per_ns"),
            "wall_s": r["wall_s"], "node_steps_per_s": r["node_steps_per_s"],
        })
    for x in rows:
        x["l_eff_over_spacing"] = x["l_eff_nm"] / x["spacing_nm"] if x["l_eff_nm"] else None
        x["E_over_castigliano"] = x["E_initial_MPa"] / x["E_castigliano_MPa"]
        x["peak_over_euler"] = x["peak_stress_MPa"] / x["euler_stress_MPa"]
    keys = list(rows[0].keys()) if rows else []
    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        for x in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in x.items()})
    by = {x["name"]: x for x in rows}
    summ = {"n_forests": len(rows), "forests": rows}
    # power law E ~ n_A^b over the production-like set (6x6, 10 K, rate 1), per waviness
    rng = np.random.default_rng(9)
    for amp in sorted({x["amp_A"] for x in rows}):
        S = [x for x in rows if x["amp_A"] == amp and x["nx"] == 6 and x["T_K"] < 50 and x["rate_factor"] == 1.0]
        if len({x["pitch_A"] for x in S}) >= 2:
            X = np.log([x["areal_density_per_cm2"] for x in S])
            for qn in ("E_initial_MPa", "peak_stress_MPa", "mean_1_2pct_MPa", "stress_10pct_MPa", "plateau_stress_MPa"):
                Y = np.log([x[qn] for x in S])
                b = float(np.polyfit(X, Y, 1)[0])
                bs = []
                for _ in range(2000):
                    k = rng.integers(0, len(S), len(S))
                    if len(set(X[k])) >= 2:
                        bs.append(np.polyfit(X[k], Y[k], 1)[0])
                summ[f"exponent_{qn}_vs_nA_amp{amp:g}"] = {"b": b, "p16": float(np.percentile(bs, 16)),
                                                            "p84": float(np.percentile(bs, 84)), "n": len(S)}
    # checks against the reference forest p200_a40_s1
    ref = by.get("p200_a40_s1")
    chk = {}
    if ref:
        for nm, lab in (("p200_a40_s1_rate0.5", "half rate"), ("p200_a40_s1_rate2", "double rate"),
                        ("p200_a40_s1_T300", "300 K"), ("p200_a40_s1_10x10", "10 x 10 tubes"),
                        ("p200_a40_s2", "second seed")):
            if nm in by:
                chk[lab] = {q: by[nm][q] / ref[q] - 1 for q in ("E_initial_MPa", "peak_stress_MPa", "mean_1_2pct_MPa",
                                                              "plateau_stress_MPa", "E_unload_start_MPa") if ref[q]}
        if ref["nve_drift_rel_ke_per_ns"] is not None:
            chk["NVE drift, fraction of kinetic energy per ns"] = ref["nve_drift_rel_ke_per_ns"]
    summ["checks_relative_to_p200_a40_s1"] = chk
    # seed-to-seed spread: forests built identically except for the random roots, phases and wavelengths
    spread = {}
    for x in rows:
        if x["seed"] == 1 or x["nx"] != 6 or x["T_K"] >= 50 or x["rate_factor"] != 1.0:
            continue
        base = next((y for y in rows if y["seed"] == 1 and y["pitch_A"] == x["pitch_A"] and y["amp_A"] == x["amp_A"]
                     and y["nx"] == 6 and y["T_K"] < 50 and y["rate_factor"] == 1.0), None)
        if base:
            spread[f"{x['name']} vs {base['name']}"] = {
                q: (x[q] / base[q] - 1 if base[q] and x[q] is not None and base[q] is not None else None)
                for q in ("E_initial_MPa", "peak_stress_MPa", "mean_1_2pct_MPa", "stress_10pct_MPa",
                          "plateau_stress_MPa", "recovery_fraction", "loss_coefficient")}
    summ["seed_spread_second_over_first_minus_1"] = spread
    lit = literature()
    with open(out / "literature_mapping.csv", "w", newline="") as f:
        if lit:
            w = csv.DictWriter(f, list(lit[0].keys()))
            w.writeheader()
            for x in lit:
                w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})
    summ["literature_l_eff_over_spacing"] = {"n": len(lit), "median": float(np.median([x["l_eff_over_spacing"] for x in lit])) if lit else None,
                                             "min": min((x["l_eff_over_spacing"] for x in lit), default=None),
                                             "max": max((x["l_eff_over_spacing"] for x in lit), default=None)}
    pt, Er, Sr, S50 = punch_table()
    with open(out / "punch_forces.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(pt[0].keys()))
        w.writeheader()
        for x in pt:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})
    summ["punch"] = {"basis": "as-grown forests 20 um or taller in the literature CSV (Cebeci 2014 Vf10 and Vf20 "
                              "densified forests excluded)", "E_min_median_max_n": Er,
                     "buckling_or_plateau_min_median_max_n": Sr, "stress_at_50pct_strain_min_max_n": S50,
                     "outside_REQ501": [f"{x['punch_mm']} mm, {x['case']}: {x['force_N']:.3g} N" for x in pt if not x["within_REQ501"]]}
    cov = punch_coverage()
    with open(out / "punch_coverage.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(cov[0].keys()))
        w.writeheader()
        for x in cov:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})
    summ["punch_coverage"] = {
        "rule": "a punch works if the force at 1 % strain (or at buckling, if earlier) is >= 1 mN and the force at "
                "the largest reported stress is <= 1 N (REQ-501)",
        "n_forests": len(cov), "n_with_a_working_punch": sum(x["punches_within_REQ501_mm"] != "none" for x in cov),
        "none": [x["source_key"] for x in cov if x["punches_within_REQ501_mm"] == "none"],
        "per_punch_count": {f"{d:g} mm": sum(f"{d:g}" in x["punches_within_REQ501_mm"].split() for x in cov)
                            for d in (0.1, 0.25, 0.5, 1.0, 2.0)}}
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    md = ["| Forest | Pitch (Å) | Waviness (Å) | Tubes per cm² | Density (g/cm³) | Peak (MPa) at strain | Mean 1 to 2 % (MPa) "
          "| At 10 % (MPa) | Peak / Euler | Recovery | Loss coefficient | Strain reached |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in sorted(rows, key=lambda x: (x["rate_factor"] != 1.0, x["pitch_A"], -x["amp_A"])):
        f = lambda v, fmt: (fmt.format(v) if v is not None and v == v else "n/a")  # noqa: E731
        md.append(f"| {x['name']} | {x['pitch_A']:g} | {x['amp_A']:g} | {x['areal_density_per_cm2']:.2g} | "
                  f"{x['mass_density_g_cm3']:.4f} | {x['peak_stress_MPa']:.3g} at {x['peak_strain']:.4f} | "
                  f"{f(x['mean_1_2pct_MPa'], '{:.3g}')} | {f(x['stress_10pct_MPa'], '{:.3g}')} | "
                  f"{x['peak_over_euler']:.0f} | {f(x['recovery_fraction'], '{:.2f}')} | {f(x['loss_coefficient'], '{:.2f}')} | "
                  f"{x['max_strain_reached']:.3f}{' (loading cut off)' if x['partial'] else ''}"
                  f"{'; unloading cut off at {:.3f}'.format(x['unload_stopped_at_strain']) if x['unload_stopped_at_strain'] is not None else ''} |")
    (out / "summary.md").write_text("\n".join(md) + "\n")
    if rows:
        figures(runs, rows, lit, out)
    print(json.dumps({k: v for k, v in summ.items() if k not in ("forests",)}, indent=1, default=float)[:4000])


def figures(runs, rows, lit, out):
    by = {x["name"]: x for x in rows}
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
    # a: pitch series, waviness 40 (seed 1 solid, seed 2 dashed), load and unload
    ax = axs[0]
    for nm, r in runs.items():
        i = r["inputs"]
        if i["amp"] != 40 or i["T"] > 50 or i.get("rate_factor", 1.0) != 1.0 or i["nx"] != 6:
            continue
        c = COL.get(float(i["pitch"]), MUTED)
        ls = "-" if i["seed"] == 1 else "--"
        ax.plot(r["load"]["strain"], r["load"]["stress_MPa"], color=c, ls=ls, lw=1.6,
                label=f"pitch {i['pitch']:g} Å" if i["seed"] == 1 else None)
        ax.plot(r["unload"]["strain"], r["unload"]["stress_MPa"], color=c, ls=ls, lw=0.9, alpha=0.7)
    ax.set_yscale("log")
    ax.set_ylim(bottom=1e-3)
    seed2 = any(r["inputs"]["seed"] != 1 and r["inputs"]["amp"] == 40 for r in runs.values())
    cut = sorted({f"{r['inputs']['pitch']:g}" for r in runs.values() if r.get("unload_partial") and r["inputs"]["amp"] == 40})
    ax.set_title("Load (thick) and unload (thin), waviness 40 Å" + ("; seed 2 dashed" if seed2 else "")
                 + (f"\npitch {', '.join(cut)} Å: unloading cut off for time" if cut else ""),
                 fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("punch stress (MPa)", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    # b: checks on p200_a40_s1
    ax = axs[1]
    lab = {"p200_a40_s1": "reference (6 × 6, 10 K)", "p200_a40_s1_rate0.5": "half rate", "p200_a40_s1_rate2": "double rate",
           "p200_a40_s1_T300": "300 K", "p200_a40_s1_10x10": "10 × 10 tubes", "p200_a40_s2": "second seed",
           "p200_a10_s1": "waviness 10 Å"}
    cols = ["#1f1f1f", "#257de0", "#f47230", "#ec4647", "#00b894", "#6a4ce2", "#f2a600"]
    for (nm, l), c in zip(lab.items(), cols):
        if nm in runs:
            r = runs[nm]
            ax.plot(r["load"]["strain"], r["load"]["stress_MPa"], color=c, lw=1.5, label=l)
    ax.set_title("Checks at pitch 200 Å (loading)", fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("punch stress (MPa)", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    # c: kinked angle sites per tube against strain
    ax = axs[2]
    for nm, r in runs.items():
        i = r["inputs"]
        if i["T"] > 50 or i.get("rate_factor", 1.0) != 1.0 or i["nx"] != 6 or i["seed"] != 1:
            continue
        c = COL.get(float(i["pitch"]), MUTED)
        ax.plot(r["load"]["strain"], np.array(r["load"]["kinked"]) / r["n_tubes"], color=c,
                ls="-" if i["amp"] == 40 else ":", lw=1.5, label=f"p {i['pitch']:g} Å, a {i['amp']:g} Å")
    ax.set_title("Kinked sites per tube during loading", fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("kinked angle sites per tube", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.suptitle("Mesoscale (10,10) CNT forests, 200 nm tall, flat-punch load-unload in LAMMPS mesocnt (simulation)",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "forest_curves.png", dpi=150)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(13.5, 6.4))
    ax = axs[0]
    base = [x for x in rows if x["nx"] == 6 and x["T_K"] < 50 and x["rate_factor"] == 1.0]
    for qn, c, lab in (("peak_stress_MPa", "#257de0", "peak"), ("mean_1_2pct_MPa", "#f47230", "mean over 1 to 2 %"),
                       ("stress_10pct_MPa", "#00b894", "at 10 %")):
        for amp, mk, fill in ((40.0, "o", True), (10.0, "s", False)):
            S = sorted([x for x in base if x["amp_A"] == amp and x[qn] == x[qn] and x[qn]],
                       key=lambda x: x["areal_density_per_cm2"])
            if S:
                ax.plot([x["areal_density_per_cm2"] for x in S], [x[qn] for x in S], mk + "-", color=c, lw=1.0, ms=7,
                        mfc=c if fill else "white", mec=c, mew=1.5, label=f"{lab}, waviness {amp:g} Å")
    nn = np.logspace(np.log10(min(x["areal_density_per_cm2"] for x in base) * 0.8),
                     np.log10(max(x["areal_density_per_cm2"] for x in base) * 1.25), 50)
    r0 = next(r for nm, r in runs.items() if nm in by and by[nm] in base)
    e_per_n = euler(r0) / r0["areal_density_per_cm2"]
    ax.plot(nn, e_per_n * nn, color=MUTED, lw=1.2, ls=":")
    ax.text(nn[-1], e_per_n * nn[-1] * 1.15, "Euler load of free\n200 nm tubes", ha="right", va="bottom", fontsize=7.5,
            color=MUTED)
    # the slowest 200 nm near-critical damping case (damping_test.py), to show how far the sweep sits above it
    slow = [r for r in load_runs(out / "damping").values()
            if r["inputs"]["height"] == 2000 and r["inputs"]["damp_ps"] == 600] if (out / "damping").exists() else []
    if slow:
        rq = max(slow, key=lambda r: r["inputs"]["load_ns"] / r["inputs"]["max_strain"])
        qd = measures(rq)
        nd = rq["areal_density_per_cm2"]
        vq = rq["H0_A"] * rq["inputs"]["max_strain"] / (rq["inputs"]["load_ns"] * 1e3) * 100.0
        if rq["inputs"]["max_strain"] >= 0.02 and np.isfinite(qd["mean_1_2pct_MPa"]):
            ax.plot([nd], [qd["peak_stress_MPa"]], "*", ms=13, color="#257de0", mec="white", mew=0.8)
            ax.plot([nd], [qd["mean_1_2pct_MPa"]], "*", ms=13, color="#f47230", mec="white", mew=0.8,
                    label=f"4 × 4, 600 ps damping, {vq:.2g} m/s\n(peak and 1 to 2 % mean)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("areal density of tubes (cm⁻²)", fontsize=8.5)
    ax.set_ylabel("punch stress (MPa)", fontsize=8.5)
    ax.set_title("Stress against areal density, 6 × 6 forests at 5 m/s and 10 ps damping\n"
                 "(rate-dominated: upper bounds, not quasi-static values)", fontsize=9.2, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    ax = axs[1]
    pt, Er, Sr, S50 = punch_table()
    d = sorted({x["punch_mm"] for x in pt})
    def series(prefix):
        return [next(x["force_N"] for x in pt if x["punch_mm"] == dd and x["case"].startswith(prefix)) for dd in d]
    ax.axhspan(1e-4, 1.0, color="#e9e9e9", zorder=0)
    ax.text(d[0], 1.0 * 0.75, "REQ-501 range, 0.1 mN to 1 N", fontsize=7.5, color=INK, va="top")
    ax.axhline(5e-5, color=MUTED, lw=1, ls=":")
    ax.text(d[-1], 5e-5 * 0.75, "0.05 mN resolution", fontsize=7.5, color=MUTED, ha="right", va="top")
    ax.fill_between(d, series("E min"), series("E max"), color="#f47230", alpha=0.16, lw=0)
    ax.plot(d, series("E median"), "s-", color="#f47230", ms=5, lw=1.6,
            label=f"at 1 % strain: modulus {Er[0]:.2g} to {Er[2]:.3g} MPa, median {Er[1]:.2g} ({Er[3]} forests)")
    ax.fill_between(d, series("buckling min"), series("buckling max"), color="#257de0", alpha=0.20, lw=0)
    ax.plot(d, series("buckling median"), "o-", color="#257de0", ms=5, lw=1.6,
            label=f"at buckling or plateau: {Sr[0]:.2g} to {Sr[2]:.2g} MPa, median {Sr[1]:.2g} ({Sr[3]} forests)")
    ax.fill_between(d, series("50 % strain min"), series("50 % strain max"), color="#00b894", alpha=0.20, lw=0)
    ax.plot(d, series("50 % strain max"), "^-", color="#00b894", ms=5, lw=1.2,
            label=f"at 50 % strain: {S50[0]:.3g} to {S50[1]:.3g} MPa (Misra 2011, {S50[2]} tests; line: max)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(d)
    ax.set_xticklabels([f"{x:g}" for x in d])
    ax.set_xlabel("flat punch diameter (mm), REQ-504 set", fontsize=8.5)
    ax.set_ylabel("force (N)", fontsize=8.5)
    ax.set_title("Forces on the REQ-504 punches, measured as-grown forests 20 µm or taller\n"
                 "line: median; band: measured range (data/forest_modulus_literature.csv)", fontsize=9.2, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=1)
    fig.suptitle("Forest compression: runner-scale simulation and what the in-situ punch must cover "
                 "(left: simulation; right: published measurements)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out / "forest_scaling.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
