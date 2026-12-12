"""Calibrate the growth truth on Run 10's literature datasets and report the fit, dataset by dataset.

    python -m twin.calibrate_truth            # -> twin/data/truth_growth_params.json, twin/out/truth/calibration.*

Two stages:

A. **Shape.** Every published in-situ height curve (Einarsson 2008's 25, Hart 2006's 20 runs, Meshot 2008's 4,
   Bedewy 2009, Li 2016, Plata 2009's 5, Meshot 2020's 2, Nessim 2009's series) is fitted on its own with the
   truth's growth-curve form, H(t) = v0 int_0^min(t, t_c) exp(-(s/tau)^k) ds, to check the form and to measure
   the stretched-exponential shape k.
B. **Physics.** The truth's shared parameters (activation energies, the water, preheat, Fe and carbon-supply
   responses, the shape against temperature, the tube density and diameter, the alignment profile, the
   pyrolysis rate) are fitted jointly to every dataset whose conditions map onto the recipe, by least squares on
   log residuals with Gaussian priors (``truth_growth.PRIOR``). Different reactors and catalyst depositions grow
   at different absolute rates, so each reactor family gets its own log offsets on rate and lifetime (prior SD
   0.7), except BYU's own furnaces, which set the absolute scale (no offset): the twin's cell inherits BYU's
   catalyst and gases. Unknown conditions (water in most papers, Plata's platform temperature) are stated
   assumptions, listed in the report.

What it cannot do: no dataset was measured in this cell, so the cell's own rate scale, coupon cooling and
preheat residence time are carried over, not fitted. The fit quality per dataset is in
``twin/out/truth/calibration_per_dataset.csv``; ``calibration.md`` lists all 92 Run 10 datasets with how each
was used or why not.
"""
from __future__ import annotations

import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize

from twin import physics as ph
from twin import truth_growth as G

HERE = Path(__file__).resolve().parent
LIT = HERE / "data" / "literature"
EINARSSON = HERE.parent / "simulation" / "growth-kinetics" / "data" / "einarsson2008_fig3.csv"
OUT = HERE / "out" / "truth"

# parameters fitted in stage B (the rest stay at their prior value)
N_STARTS, MAX_NFEV = 3, 250
FIT = ["v_ref", "E_v", "p_sat", "Fe_opt_v", "s_Fe_v", "w_amp", "w_half", "tau_ref", "E_tau", "p_c", "G_w", "r_opt",
       "s_w", "k_ref", "k_T", "f_c", "R_v", "k_p1173", "E_p", "G_a", "a_half", "m_a", "a_pah", "n_pah", "f_act", "d_a", "d_b", "d_e",
       "N_S", "f_h", "c_crust", "t_org"]
SOURCES = ["sabretube", "hotwall_mit", "plata"]          # reactor families with their own offsets (BYU has none)
NUIS = dict(t_hw=(0.9, 0.7, "log", "s, hot-wall gas residence at 1000 sccm before the sample (assumed)"))
OFFSET_SD = 0.7
# physical bounds (natural units) so the fit cannot trade one mechanism for an absurd value of another
BOUNDS = dict(v_ref=(0.5, 200.0), E_v=(0.6, 2.8), p_sat=(2.0, 300.0), Fe_opt_v=(0.6, 6.0), s_Fe_v=(0.3, 3.0),
              w_amp=(0.05, 6.0), w_half=(1.0, 500.0), tau_ref=(1.0, 300.0), E_tau=(-0.3, 2.5), p_c=(30.0, 600.0),
              G_w=(0.2, 15.0), r_opt=(0.05, 10.0), s_w=(0.3, 3.0), k_ref=(0.35, 1.5), k_T=(-0.005, 0.012),
              f_c=(0.03, 0.8), R_v=(0.3, 30.0), k_p1173=(0.1, 5.0), E_p=(0.8, 3.0), G_a=(1.0, 200.0), a_half=(0.01, 1.0),
              m_a=(0.5, 4.0), a_pah=(0.03, 1.0), n_pah=(0.8, 6.0), f_act=(0.002, 0.3), d_a=(0.5, 8.0),
              d_b=(1.0, 15.0), d_e=(0.15, 1.0), N_S=(5e8, 2e11), f_h=(0.02, 0.9), c_crust=(0.05, 0.95), t_org=(0.05, 10.0),
              t_hw=(0.05, 5.0))


def rd(name):
    return pd.read_csv(LIT / name, comment="#")


# =================================================================== stage A: one curve at a time
def fit_curve(t, H):
    """Fit H(t) = v0 int_0^min(t,t_c) exp(-(s/tau)^k) ds; returns dict with v0, tau, k, t_c, R2, rel. RMSE."""
    t, H = np.asarray(t, float), np.asarray(H, float)
    m = np.isfinite(t) & np.isfinite(H) & (t >= 0)
    t, H = t[m], H[m]
    Hmax, tmax = max(H.max(), 1e-9), max(t.max(), 1e-9)
    v_guess = max(np.max(np.gradient(H, t)) if len(t) > 2 else Hmax / tmax, Hmax / tmax)

    def model(p, tt):
        v0, tau, k, tc = np.exp(p[0]), np.exp(p[1]), p[2], np.exp(p[3])
        return v0 * ph.weib_int(np.minimum(tt, tc), tau, k)

    def res(p):
        return (model(p, t) - H) / Hmax

    best = None
    for tau0 in (0.3 * tmax, tmax, 3 * tmax):
        for tc0 in (0.7 * tmax, 1.5 * tmax, 5 * tmax):
            p0 = [math.log(v_guess), math.log(tau0), 0.8, math.log(tc0)]
            try:
                r = optimize.least_squares(res, p0, bounds=([-20, -10, 0.3, -10], [20, 15, 2.5, 15]), max_nfev=400)
            except Exception:
                continue
            if best is None or r.cost < best.cost:
                best = r
    p = best.x
    pred = model(p, t)
    ss = np.sum((H - H.mean()) ** 2)
    return dict(v0=float(np.exp(p[0])), tau=float(np.exp(p[1])), k=float(p[2]), t_c=float(np.exp(p[3])),
                r2=float(1 - np.sum((H - pred) ** 2) / ss) if ss > 0 else float("nan"),
                rmse_rel=float(np.sqrt(np.mean((H - pred) ** 2)) / Hmax), n=int(len(t)), t_max=float(tmax),
                H_max=float(Hmax))


def stage_a():
    rows = []

    def add(dataset, curve, t, H, T_C, gas, time_unit, height_unit):
        f = fit_curve(t, H)
        rows.append(dict(dataset=dataset, curve=curve, T_C=T_C, gas=gas, time_unit=time_unit,
                         height_unit=height_unit, **f))

    e = pd.read_csv(EINARSSON, comment="#")
    for (T, p), g in e.groupby(["temperature_C", "pressure_Pa"]):
        add("einarsson2008_fig3 (growth-kinetics/data)", f"{T} C, {p} Pa", g.time_s / 60, g.thickness_um, T,
            "ethanol (low pressure)", "min", "um")
    h = rd("growth__hart2006_insitu_kinetics.csv")
    for (fig, run, T), g in h.groupby(["figure", "run_id", "platform_T_C"]):
        add("hart2006_insitu_kinetics", f"Fig. {fig} {run} ({g.curve_end.iloc[0]})", g.time_min, g.thickness_mm * 1e3,
            T, "C2H4/H2", "min", "um")
    m = rd("growth__meshot2008_fig2_insitu_height.csv")
    for (Tp, Ts), g in m.groupby(["preheat_T_C", "substrate_T_C"]):
        add("meshot2008_fig2_insitu_height", f"Ts {Ts} C, Tp {Tp} C", g.time_s / 60, g.height_mm * 1e3, Ts,
            "C2H4/H2/He", "min", "um")
    b = rd("growth__bedewy2009_fig2b_insitu_height.csv")
    g = b[b.curve == "self-termination"]
    add("bedewy2009_fig2b_insitu_height", "self-termination", g.time_min, g.height_mm * 1e3, 825, "C2H4/H2/He",
        "min", "um")
    li = rd("growth__li2016_fig3a.csv")
    g = li[li.panel == "main"]
    add("li2016_fig3a", "main", g.time_min, g.height_um, 775, "C2H4/H2/He", "min", "um")
    lf = rd("growth__li2016_fig8.csv")
    for w, g in lf.groupby("moisture_ppm"):
        add("li2016_fig8", f"{w} ppm water", g.time_min, g.height_um, 775, "C2H4/H2/He", "min", "um")
    pk = rd("growth__plata2009_preheat_kinetics.csv")
    for Tp, g in pk.groupby("preheater_T_C"):
        add("plata2009_preheat_kinetics", f"Tp {Tp} C", g.time_min, g.height_mm * 1e3, float("nan"), "C2H4/H2",
            "min", "um")
    m20 = rd("growth__meshot2020_fig6b.csv")
    for c, g in m20.groupby("curve"):
        add("meshot2020_fig6b", c, g.time_min, g.height_um, 800, "C2H2/H2/Ar (80 mbar)", "min", "um")
    n = rd("gas-chemistry__Nessim2009thesis_height_vs_time.csv")
    g = n[n.growth_time_min <= 45]                     # the forest shrinks after 45 min (etching): fit the growth
    add("Nessim2009thesis_height_vs_time", "Tp 750 C, zone 475 C (to 45 min)", np.r_[0, g.growth_time_min],
        np.r_[0, g.height_nm / 1e3], 515, "C2H4/H2/Ar", "min", "um")
    return pd.DataFrame(rows)


# =================================================================== stage B: data mapped onto the recipe
def cond(n, Ts, Fe, Al, xc, xh, xhe, water, Q, Tp, t_res=None, source="byu", hot_wall=False):
    a = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
    return dict(Ts=a(Ts), Fe=a(Fe), Al=a(Al), xc=a(xc), xh=a(xh), xhe=a(xhe), water=a(water), Q=a(Q), Tp=a(Tp),
                t_res=None if t_res is None else a(t_res), source=source, hot_wall=hot_wall)


def build_datasets():
    """List of dicts: name, cond, observables (kind -> (t, value, sigma, censor)), notes."""
    D = []
    # --- Meshot 2009: SabreTube, rate, terminal height and lifetime against Ts and Tp
    m = rd("gas-chemistry__Meshot2009_growth_vs_preheat.csv")
    rate = m.rate_fig8d_um_s.fillna(m.rate_fig8a_um_s) * 60.0
    sig_h = np.where(m.terminal_height_mm < 0.05, 0.8, 0.30)
    cens = np.where(m["flags"].fillna("").str.contains("lower bound"), 1, 0)
    c = cond(len(m), m.Ts_C, 1.0, 10.0, 0.197, 0.508, 0.295, 20.0, 610.0, m.Tp_C, t_res=0.08, source="sabretube")
    D.append(dict(name="Meshot2009_growth_vs_preheat", cond=c, obs=[
        ("v0", None, rate.values, 0.25, None),
        ("H_term", None, m.terminal_height_mm.values * 1e3, sig_h, cens),
        ("tau_eff", None, m.catalyst_lifetime_min.values, 0.8, None)],
        notes="water 20 ppm and residence 0.08 s assumed (the paper: under 0.1 s); rate = fig. 8d, else 8a"))
    # --- Meshot 2008: SabreTube in-situ curves at Ts 825 and four preheat temperatures
    m8 = rd("growth__meshot2008_fig2_insitu_height.csv")
    for Tp, g in m8.groupby("preheat_T_C"):
        g = g.iloc[np.linspace(0, len(g) - 1, 10).astype(int)]
        g = g[g.height_mm > 0.02]
        c = cond(len(g), 825.0, 1.0, 10.0, 0.197, 0.508, 0.295, 20.0, 610.0, Tp, t_res=0.08, source="sabretube")
        D.append(dict(name="meshot2008_fig2_insitu_height", curve=f"Tp {Tp}", cond=c,
                      obs=[("H", g.time_s.values / 60, g.height_mm.values * 1e3, 0.20, None)],
                      notes="same reactor and gas as Meshot 2009; water 20 ppm assumed"))
    # --- Bedewy 2009 Fig. 2b: SabreTube self-terminated curve (Ts 825, Tp 1040)
    b = rd("growth__bedewy2009_fig2b_insitu_height.csv")
    g = b[b.curve == "self-termination"]
    g = g.iloc[np.linspace(0, len(g) - 1, 12).astype(int)]
    g = g[g.height_mm > 0.02]
    c = cond(len(g), 825.0, 1.0, 10.0, 120 / 610, 310 / 610, 180 / 610, 20.0, 610.0, 1040.0, t_res=0.08,
             source="sabretube")
    D.append(dict(name="bedewy2009_fig2b_insitu_height", cond=c,
                  obs=[("H", g.time_min.values, g.height_mm.values * 1e3, 0.20, None)], notes="water 20 ppm assumed"))
    # --- Bedewy 2011 Fig. 6: areal mass kinetics (SabreTube, Ts 775, Tp 1050)
    a = rd("growth__gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv")
    t_s = np.array([100.0, 200.0, 300.0, 400.0])
    mass = np.interp(t_s, a.time_s, a.areal_density_mg_per_cm2) * 1e-3          # g/cm^2
    c = cond(4, 775.0, 1.0, 10.0, 120 / 610, 310 / 610, 180 / 610, 20.0, 610.0, 1050.0, t_res=0.08,
             source="sabretube")
    D.append(dict(name="gravimetric_bedewy2011_fig6_areal_mass_kinetics", cond=c,
                  obs=[("mass", t_s / 60, mass, 0.30, None)], notes="mass from X-ray mapping (not a balance)"))
    # --- Li 2016 Fig. 8: height and density against time at four water levels (hot-wall, 775 C)
    lf = rd("growth__li2016_fig8.csv")
    c = cond(len(lf), 775.0, 1.0, 10.0, 100 / 600, 100 / 600, 400 / 600, lf.moisture_ppm, 600.0, 775.0,
             source="hotwall_mit", hot_wall=True)
    D.append(dict(name="li2016_fig8", cond=c, obs=[
        ("H", lf.time_min.values, lf.height_um.values, 0.15, None),
        ("rho", lf.time_min.values, lf.density_g_per_cm3.values, 0.30, None)],
        notes="15 ppm is an upper bound (dry case); the density is the forest average (caption)"))
    l8 = rd("growth__li2016_fig8c.csv")
    c = cond(len(l8), 775.0, 1.0, 10.0, 100 / 600, 100 / 600, 400 / 600, l8.moisture_ppm, 600.0, 775.0,
             source="hotwall_mit", hot_wall=True)
    D.append(dict(name="li2016_fig8c", cond=c, obs=[("v0", None, l8.growth_rate_um_per_min.values, 0.15, None)],
                  notes="initial growth rate against water"))
    # --- Bedewy 2009 Fig. 3: hot-wall areal mass and height against time (775 C)
    b3 = rd("growth__bedewy2009_fig3_mass_density_kinetics.csv")
    g = b3[(b3.panel == "A") & (b3.time_min > 0)]
    c = cond(len(g), 775.0, 1.0, 10.0, 100 / 600, 400 / 600, 100 / 600, 15.0, 600.0, 775.0, source="hotwall_mit",
             hot_wall=True)
    D.append(dict(name="bedewy2009_fig3_mass_density_kinetics", cond=c, obs=[
        ("H", g.time_min.values, g.height_mm.values * 1e3, 0.20, None),
        ("mass", g.time_min.values, g.mass_per_area_ug_per_mm2.values * 1e-4, 0.25, None)],
        notes="water 15 ppm assumed (Li 2016's dry level in the same group's furnace)"))
    # --- Oliver 2013 Robofurnace: mean density at the standard recipe (Hart group, hot-wall)
    c = cond(1, 775.0, 1.0, 10.0, 1 / 6, 1 / 6, 4 / 6, 12.0, 600.0, 775.0, source="hotwall_mit", hot_wall=True)
    D.append(dict(name="run_to_run_variation (Oliver 2013, Robofurnace)", cond=c, obs=[
        ("rho", np.array([10.0]), np.array([0.012]), 0.30, None),
        ("H", np.array([10.0]), np.array([368.0]), 0.30, None)],
        notes="1 nm Fe on 10 nm Al2O3 assumed (stack not given); 10 to 15 ppm water"))
    # --- Plata 2009: terminal thickness, average rate and growth time against the preheater temperature
    p = rd("growth__plata2009_preheat_summary.csv")
    c = cond(len(p), 775.0, 1.2, 10.0, 70 / 400, 330 / 400, 0.0, 10.0, 400.0, p.preheater_T_C, t_res=0.10,
             source="plata")
    D.append(dict(name="plata2009_preheat_summary", cond=c, obs=[
        ("H_term", None, p.terminal_thickness_mm.values * 1e3, 0.30, None),
        ("rate_avg", None, p.avg_growth_rate_mm_per_min.values * 1e3, 0.30, None),
        ("t_c", None, p.implied_growth_time_min.values, 0.45, None)],
        notes="platform temperature not stated: 775 C assumed; residence 0.10 s (130 ms transit, 30 ms to heat)"))
    # --- BYU (no offset): Moulton 2010 Fe series, Song 2011, Robison 2015, Kane 2018 and other measured heights
    y = rd("growth__byu_baseline_growth.csv")
    keep = y.source_key.isin(["Moulton2010", "Song2011thesis", "Robison2015", "Kane2018", "Syme2019", "Roberts2023",
                              "Olsen2024", "Stevens2018", "JensenDS2012", "Lund2019"]) & y.Fe_nm.notna()
    keep &= ~((y.source_key == "Lund2019") & y.quantity.str.contains("target"))
    y = y[keep].copy()
    measured = y.source_key.isin(["Moulton2010", "Song2011thesis", "Robison2015"])
    tot = y.H2_sccm + y.C2H4_sccm + y.Ar_sccm.fillna(0)
    c = cond(len(y), y.T_C, y.Fe_nm, y.Al2O3_nm.fillna(30.0), y.C2H4_sccm / tot, y.H2_sccm / tot, 0.0, 10.0, tot,
             y.T_C, source="byu", hot_wall=True)
    D.append(dict(name="byu_baseline_growth", cond=c, obs=[
        ("H", y.growth_time_s.values / 60, y.height_um.values, np.where(measured, 0.25, 0.45), None)],
        notes="water 10 ppm assumed; 'typical' and 'approximate' heights weighted at 0.45, measured ones at 0.25; "
              "design targets left out"))
    # --- tube diameters and densities (BYU and literature)
    c = cond(4, [750.0, 750.0, 750.0, 750.0], [1.0, 2.0, 4.0, 1.0], [10.0, 30.0, 50.0, 10.0], 0.3, 0.4, 0.0, 10.0,
             1000.0, 750.0, source="byu", hot_wall=True)
    D.append(dict(name="byu_forest_density + growth_kinetics_vs_T_compiled (diameters)", cond=c,
                  obs=[("d_o", None, np.array([8.0, 7.5, 10.5, 11.0]), np.array([0.15, 0.2, 0.2, 0.35]), None)],
                  notes="Hart 2006 (8 nm on 1 nm Fe), Roberts 2023 (7.5 nm on 2 nm), Kane 2018 (8 to 15 nm by depth "
                        "on 4 nm, mean 10.5), Bedewy 2009's Eq. 4 value (11 nm on 1 nm, an assumption of theirs)"))
    c = cond(2, [775.0, 750.0], [1.0, 4.0], [10.0, 50.0], [1 / 6, 337 / 649], [4 / 6, 312 / 649], [1 / 6, 0.0],
             15.0, [600.0, 649.0], [775.0, 750.0], source="byu", hot_wall=True)
    D.append(dict(name="bedewy2009_fig3 + byu_forest_density (tube number density)", cond=c,
                  obs=[("N_a", None, np.array([1.64e10, 1.2e10]), 0.35, None)],
                  notes="Bedewy 2009 early number density (Eq. 4); Kane 2018's 120 per um^2"))
    c = cond(1, 750.0, 6.0, 35.0, 1002 / 1402, 400 / 1402, 0.0, 10.0, 1402.0, 750.0, source="byu", hot_wall=True)
    D.append(dict(name="byu_forest_density (Jensen 2012)", cond=c,
                  obs=[("rho", np.array([2.0]), np.array([0.009]), 0.7, None)],
                  notes="a cited typical value, not measured on this recipe (weighted at 0.7)"))
    # --- alignment profiles
    hz = rd("growth__bedewy2009_fig2c_hermans_vs_depth.csv")
    g = hz[hz.curve == "self-termination"]
    c = cond(len(g), 825.0, 1.0, 10.0, 120 / 610, 310 / 610, 180 / 610, 20.0, 610.0, 1040.0, t_res=0.08,
             source="sabretube")
    D.append(dict(name="bedewy2009_fig2c_hermans_vs_depth", cond=c,
                  obs=[("S_depth_term", g.z_mm.values * 1e3, g.hermans_H.values, 0.06, None)],
                  notes="self-terminated forest; depth from the top"))
    h5 = rd("growth__meshot2008_fig5_hermans_vs_height.csv")
    c = cond(len(h5), 825.0, 1.0, 10.0, 0.197, 0.508, 0.295, 20.0, 610.0, 1010.0, t_res=0.08, source="sabretube")
    D.append(dict(name="meshot2008_fig5_hermans_vs_height", cond=c,
                  obs=[("S_height_term", h5.distance_above_substrate_mm.values * 1e3, h5.hermans_orientation.values,
                        0.06, None)], notes="the Tp = 1010 C forest (terminal 1.53 mm); distance from the substrate"))
    h4 = rd("growth__bedewy2009_fig4_hermans_vs_depth_time.csv")
    h4["t"] = h4.growth_time.str.replace(" min", "").astype(float)
    h4 = h4[h4.hermans_H > 0]
    c = cond(len(h4), 775.0, 1.0, 10.0, 100 / 600, 400 / 600, 100 / 600, 15.0, 600.0, 775.0, source="hotwall_mit",
             hot_wall=True)
    D.append(dict(name="bedewy2009_fig4_hermans_vs_depth_time", cond=c,
                  obs=[("S_depth_t", np.c_[h4.t.values, h4.z_mm.values * 1e3], h4.hermans_H.values, 0.07, None)],
                  notes="forests grown 2.5 to 30 min, mapped after growth"))
    return D


def norinaga():
    n8 = rd("gas-chemistry__Norinaga2008_c2h4_pyrolysis_8kPa_major.csv")
    n8 = n8[(n8.species == "C2H4") & (n8.T_nominal_K > 1080)]
    n7 = rd("gas-chemistry__Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure.csv")
    n7 = n7[n7.species == "C2H4"]
    return n8, n7


# =================================================================== the fit
class Problem:
    def __init__(self, D, n8, n7, kfits):
        self.D, self.n8, self.n7, self.kf = D, n8, n7, kfits
        self.names = list(FIT) + list(NUIS) + [f"lv_{s}" for s in SOURCES] + [f"lt_{s}" for s in SOURCES]

    def unpack(self, z):
        P = dict(G.load_params(Path("/nonexistent")))         # the prior values
        nu, off = {}, {}
        for i, nm in enumerate(self.names):
            if nm in G.PRIOR:
                P[nm] = math.exp(z[i]) if G.PRIOR[nm][2] == "log" else z[i]
            elif nm in NUIS:
                nu[nm] = math.exp(z[i]) if NUIS[nm][2] == "log" else z[i]
            else:
                off[nm] = z[i]
        return P, nu, off

    def z0(self):
        z = []
        for nm in self.names:
            if nm in G.PRIOR:
                v, _, sp, _ = G.PRIOR[nm]
            elif nm in NUIS:
                v, _, sp, _ = NUIS[nm]
            else:
                v, sp = 0.0, "lin"
            z.append(math.log(v) if sp == "log" else v)
        return np.array(z)

    def bounds(self):
        lo, hi = [], []
        for nm in self.names:
            sp = G.PRIOR[nm][2] if nm in G.PRIOR else (NUIS[nm][2] if nm in NUIS else "lin")
            b = BOUNDS.get(nm, (-3.0, 3.0))
            lo.append(math.log(b[0]) if sp == "log" else b[0])
            hi.append(math.log(b[1]) if sp == "log" else b[1])
        return np.array(lo), np.array(hi)

    def state(self, d, P, nu, off):
        c = d["cond"]
        s = c["source"]
        lv = off.get(f"lv_{s}", 0.0)
        lt = off.get(f"lt_{s}", 0.0)
        t_res = c["t_res"]
        if c["hot_wall"]:
            t_res = nu["t_hw"] * 1000.0 / c["Q"] * (G.ph.T_REF_K / (c["Tp"] + 273.15))
        return G.kinetics(P, c["Ts"], c["Fe"], c["Al"], c["xc"], c["xh"], c["xhe"], c["water"], c["Q"], c["Tp"],
                          t_res=t_res, cell=False, lv=lv, lt=lt)

    def predict(self, d, P, nu, off):
        st = self.state(d, P, nu, off)
        out = []
        for kind, t, val, sg, cens in d["obs"]:
            if kind == "v0":
                pr = st["v0"] * st["g_crowd"]
            elif kind == "H_term":
                pr = G.height(st, st["t_c"])
            elif kind == "tau_eff":
                pr = G.height(st, st["t_c"]) / np.maximum(st["v0"] * st["g_crowd"], 1e-9)
            elif kind == "t_c":
                pr = st["t_c"]
            elif kind == "rate_avg":
                pr = G.height(st, st["t_c"]) / st["t_c"]
            elif kind == "H":
                pr = G.height(st, t)
            elif kind == "mass":
                pr = G.areal_mass(st, t)
            elif kind == "rho":
                pr = G.mean_density(st, t)
            elif kind == "d_o":
                pr = st["d_o"]
            elif kind == "N_a":
                pr = st["N_a"]
            elif kind in ("S_depth_term", "S_height_term", "S_depth_t"):
                pr = self._hermans(kind, st, t, P)
            out.append((kind, np.asarray(pr, float), np.asarray(val, float), sg, cens))
        return out

    @staticmethod
    def _hermans(kind, st, t, P):
        pr = np.empty(len(st["v0"]))
        for i in range(len(pr)):
            s1 = {k: (v[i] if np.ndim(v) else v) for k, v in st.items()}
            if kind == "S_depth_t":
                tg, z = t[i]
            else:
                tg, z = s1["t_c"], t[i]
            pf = G.profile(P, s1, tg, n=200)
            Htot = pf["depth_um"][0]
            if kind == "S_height_term":
                z = Htot - z                                    # distance above the substrate -> depth
            pr[i] = np.interp(z, pf["depth_um"][::-1], pf["hermans"][::-1])
        return pr

    def residuals(self, z, detail=False):
        P, nu, off = self.unpack(z)
        r, det = [], []
        for d in self.D:
            for kind, pr, val, sg, cens in self.predict(d, P, nu, off):
                if kind.startswith("S_"):
                    e = (pr - val) / sg
                else:
                    e = (np.log(np.maximum(pr, 1e-12)) - np.log(np.maximum(val, 1e-12))) / sg
                if cens is not None:
                    e = np.where((np.asarray(cens) == 1) & (e > 0), 0.0, e)
                e = np.nan_to_num(e, nan=0.0, posinf=50.0, neginf=-50.0)
                r.append(e)
                if detail:
                    det.append((d["name"] + (f" [{d['curve']}]" if "curve" in d else ""), kind, pr, val, sg))
        # Norinaga: C2H4 left after the space time, first order with pressure order n_p
        kp0 = P["k_p1173"] * math.exp(P["E_p"] / (ph.KB * 1173.0))
        T = self.n8.T_nominal_K.values
        kk = kp0 * np.exp(-P["E_p"] / (ph.KB * T)) * (8.0 / 8.0) ** P["n_p"]
        pr = np.exp(-kk * 0.5)
        e = (np.log(pr) - np.log(self.n8.mole_fraction.values)) / 0.08
        r.append(e)
        det.append(("Norinaga2008_c2h4_pyrolysis_8kPa_major", "x_C2H4", pr, self.n8.mole_fraction.values, 0.08))
        k7 = P["k_p1173"] * (self.n7.pressure_kPa.values / 8.0) ** P["n_p"]
        pr7 = np.exp(-k7 * self.n7.time_s.values)
        e = (np.log(pr7) - np.log(self.n7.mole_fraction.values)) / 0.06
        r.append(e)
        det.append(("Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure", "x_C2H4", pr7, self.n7.mole_fraction.values,
                    0.06))
        # stretched-exponential shape k against temperature, from stage A's C2H4 curves (and Einarsson's)
        kf = self.kf
        kT = np.clip(P["k_ref"] + P["k_T"] * (kf.T_C.values - ph.T_REF_C), 0.35, 1.6)
        r.append((kT - kf.k.values) / 0.2)
        det.append(("stage A shape k (in-situ curves)", "k", kT, kf.k.values, 0.2))
        # priors
        z0 = self.z0()
        for i, nm in enumerate(self.names):
            if nm in G.PRIOR:
                sd = G.PRIOR[nm][1]
            elif nm in NUIS:
                sd = NUIS[nm][1]
            else:
                sd = OFFSET_SD
            if sd > 0:
                r.append(np.array([(z[i] - z0[i]) / sd]))
        out = np.concatenate([np.atleast_1d(x) for x in r])
        return (out, det) if detail else out


def run(verbose=True):
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A = stage_a()
    A.to_csv(OUT / "curve_fits.csv", index=False, float_format="%.5g")
    if verbose:
        print(f"stage A: {len(A)} curves, median R2 {A.r2.median():.4f}, min {A.r2.min():.4f}", flush=True)
    # the shape k only where the curve resolves the decay (tau within twice the record, k off its bounds)
    kf = A[A.T_C.notna() & (A.r2 > 0.95) & ~A.curve.str.contains("signal lost") & (A.k < 2.4) & (A.k > 0.31)
           & (A.tau < 2.0 * A.t_max)]
    kf = kf[["dataset", "curve", "T_C", "k"]]
    D = build_datasets()
    n8, n7 = norinaga()
    prob = Problem(D, n8, n7, kf)
    z0 = prob.z0()
    r0 = prob.residuals(z0)
    lo, hi = prob.bounds()
    zs = np.clip(z0, lo + 1e-9, hi - 1e-9)
    best = None
    rs = np.random.default_rng(20261212)
    for i_start in range(N_STARTS):
        zi = zs if i_start == 0 else np.clip(zs + rs.normal(0, 0.3, len(zs)), lo + 1e-9, hi - 1e-9)
        sol = optimize.least_squares(prob.residuals, zi, method="trf", bounds=(lo, hi), x_scale="jac",
                                     max_nfev=MAX_NFEV, diff_step=1e-3, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        if verbose:
            print(f"  start {i_start}: cost {sol.cost:.1f}, nfev {sol.nfev}, status {sol.status}", flush=True)
        if best is None or sol.cost < best.cost:
            best = sol
    sol = best
    z = sol.x
    res, det = prob.residuals(z, detail=True)
    P, nu, off = prob.unpack(z)
    # standard errors from the Jacobian (Gauss-Newton), scaled by the reduced chi-square
    J = sol.jac
    dof = max(len(res) - len(z), 1)
    s2 = float(np.sum(res ** 2) / dof)
    try:
        cov = np.linalg.pinv(J.T @ J) * max(s2, 1.0)
        se = np.sqrt(np.clip(np.diag(cov), 0, None))
    except Exception:
        se = np.full(len(z), np.nan)
    params, ses = {}, {}
    for i, nm in enumerate(prob.names):
        if nm in G.PRIOR:
            params[nm] = P[nm]
            ses[nm] = float(se[i] * (P[nm] if G.PRIOR[nm][2] == "log" else 1.0))
    # per-dataset fit quality
    rows = []
    for name, kind, pr, val, sg in det:
        pr, val = np.asarray(pr, float), np.asarray(val, float)
        sg = np.broadcast_to(np.asarray(sg, float), val.shape)
        ok = np.isfinite(pr) & np.isfinite(val)
        pr, val, sg = pr[ok], val[ok], sg[ok]
        if kind.startswith("S_") or kind == "k":
            err = pr - val
            rmse = float(np.sqrt(np.mean(err ** 2)))
            bias = float(np.mean(err))
            unit = "absolute"
        else:
            err = np.log(np.maximum(pr, 1e-12)) - np.log(np.maximum(val, 1e-12))
            rmse = float(np.sqrt(np.mean(err ** 2)))
            bias = float(np.mean(err))
            unit = "log (about relative)"
        ss = np.sum((val - val.mean()) ** 2)
        r2 = float(1 - np.sum((val - pr) ** 2) / ss) if ss > 0 and len(val) > 2 else float("nan")
        rows.append(dict(dataset=name, observable=kind, n=int(len(val)), rmse=rmse, bias=bias, metric=unit,
                         r2_linear=r2, within_2sigma=float(np.mean(np.abs(err) <= 2 * np.asarray(sg)))))
    per = pd.DataFrame(rows)
    per.to_csv(OUT / "calibration_per_dataset.csv", index=False, float_format="%.4g")
    meta = dict(
        note="Growth-truth parameters calibrated on Run 10's literature datasets by twin/calibrate_truth.py. "
             "A model of the literature, not of this instrument.",
        params=params, se=ses, nuisance=nu, source_offsets=off,
        prior={k: dict(value=v[0], sd=v[1], space=v[2], source=v[3]) for k, v in G.PRIOR.items()},
        fitted=FIT, n_residuals=int(len(res)), n_params=int(len(z)), chi2_reduced=s2,
        cost_start=float(0.5 * np.sum(r0 ** 2)), cost_end=float(sol.cost), status=int(sol.status),
        message=str(sol.message), seconds=round(time.time() - t0, 1),
        data_manifest="twin/data/literature/MANIFEST.json",
        versions=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=__import__("scipy").__version__,
                      pandas=pd.__version__))
    (HERE / "data").mkdir(exist_ok=True)
    G.PARAMS_FILE.write_text(json.dumps(meta, indent=1))
    if verbose:
        print(f"stage B: cost {meta['cost_start']:.1f} -> {sol.cost:.1f}, chi2_red {s2:.2f}, {sol.nfev} evals, "
              f"{meta['seconds']} s", flush=True)
        print(per.to_string(), flush=True)
        print(json.dumps({k: round(v, 4) for k, v in params.items()}), flush=True)
        print("offsets", {k: round(v, 3) for k, v in off.items()}, "nuisance", nu, flush=True)
    return meta, per, A




# =================================================================== mechanics
def mech_data():
    """Points for the property truth: (dataset, kind, rho, S, d_o, strain, value, sigma, note). Hermans S from
    Stein 2015's waviness where the volume fraction is known, else 0.45 (Bedewy 2009's bulk value, assumed)."""
    from twin import physics as phx
    S_w = lambda w: float(phx.hermans_from_waviness(w)[0])
    cb = rd("forest-mechanics__cebeci2014_modulus_vs_volume_fraction.csv")
    gm = cb.groupby("vf_percent").modulus_MPa.apply(lambda v: float(np.exp(np.log(v).mean())))
    yg = rd("forest-mechanics__yaglioglu2012_fixed_vs_floating_catalyst.csv")
    br = rd("forest-mechanics__brieland2014_ald_modulus_strength_vs_density.csv")
    b0 = br[br.coated == "no"].iloc[0]
    rows = [
        ("brieland2014_ald_modulus_strength_vs_density", "E_z", b0.density_kg_m3 / 1e3, 0.45, 9.0, None,
         b0.modulus_GPa * 1e3, 0.3, "as-grown point; diameter 9 nm and Hermans 0.45 assumed"),
        ("cebeci2014_modulus_vs_volume_fraction", "E_z", 0.017, S_w(0.20), 8.0, None, gm[1], 0.8,
         "as grown, 1 vol. % (Berkovich and spherical, geometric mean); waviness 0.20 (Stein 2015)"),
        ("cebeci2014_modulus_vs_volume_fraction", "E_z", 0.17, S_w(0.134), 8.0, None, gm[10], 0.5,
         "densified to 10 vol. %; waviness 0.134 (Stein 2015 fit)"),
        ("cebeci2014_modulus_vs_volume_fraction", "E_z", 0.34, S_w(0.10), 8.0, None, gm[20], 0.5,
         "densified to 20 vol. %; waviness 0.10"),
        ("forest_waviness_vs_volume_fraction", "E_z", 0.017, S_w(0.20), 8.0, None, 4.0, 0.5,
         "Stein 2015: array modulus 4 MPa at 1 vol. %"),
    ]
    for _, r in yg.iterrows():
        rows.append(("yaglioglu2012_fixed_vs_floating_catalyst", "E_z", r.density_kg_m3 / 1e3, 0.40, r.cnt_od_nm, None,
                     r.modulus_MPa, 0.5, f"{r.recipe}; Hermans 0.40 assumed"))
    # run 6's four classes (forest-mechanics calibration on claude/simulation-wave, out/calibration/summary.json)
    cls = [("S", 0.11, 8.0, 0.84, 0.048, 0.876, 0.177), ("L", 0.05, 7.2, 0.133, 0.401, 0.744, None),
           ("M", 0.125, 60.0, 0.80, 0.85, 0.601, 1.39), ("D", 0.23, 60.0, 0.80, 0.806, 0.568, 2.02)]
    for c, rho, d, e, R, eta, sb in cls:
        rows.append((f"run 6 class {c} (forest_mechanics_compiled; pathak/poelma)", "recovery", rho, 0.45, d, e, R, 0.5,
                     "run 6's calibrated class; density of L assumed 0.05 g/cm^3"))
        rows.append((f"run 6 class {c} (forest_mechanics_compiled; pathak/poelma)", "loss", rho, 0.45, d, e, eta, 0.3,
                     "first-cycle dissipated fraction"))
        if sb is not None:
            rho_b = rho / 2.3 if c == "S" else rho
            rows.append((f"run 6 class {c} (forest_mechanics_compiled; pathak/poelma)", "sigma_b", rho_b, 0.45, d, None,
                         sb, 0.4, "peak stress at the base density (class S: 3.6x top-to-base gradient)"))
    fm = rd("forest-mechanics__forest_mechanics_compiled.csv")
    for _, r in fm[fm.recovery_fraction.notna() & fm.source_key.str.startswith("Abadi2012")].iterrows():
        rows.append(("forest_mechanics_compiled (Abadi 2012)", "recovery", 0.05, 0.45, r.cnt_od_nm, 0.3,
                     r.recovery_fraction, 0.8, f"{r['sample']}; density and strain (0.3) assumed"))
    return rows


def calibrate_mech(verbose=True):
    from twin import truth_mech as M
    rows = mech_data()
    fit = ["E0", "n_E", "m_d", "sb0", "n_sb", "r0", "r_d", "r_S", "r_rho", "r_e", "e0", "e_d"]
    pri = M.PRIOR

    def unpack(z):
        P = dict(M.DEFAULTS)
        for i, nm in enumerate(fit):
            P[nm] = math.exp(z[i]) if pri[nm][2] == "log" else z[i]
        return P

    z0 = np.array([math.log(pri[n][0]) if pri[n][2] == "log" else pri[n][0] for n in fit])

    def pred(P, r):
        _, kind, rho, S, d, e, val, sg, _ = r
        if kind == "E_z":
            return float(M.axial_modulus(P, rho, S, d))
        if kind == "sigma_b":
            return float(M.buckling_stress(P, rho, S))
        if kind == "recovery":
            return float(M.recovery(P, d, S, rho, e))
        return float(M.loss_coefficient(P, d))

    def resid(z):
        P = unpack(z)
        out = []
        for r in rows:
            p, v, sg = pred(P, r), r[6], r[7]
            if r[1] in ("recovery", "loss"):
                lg = lambda q: math.log(min(max(q, 1e-4), 1 - 1e-4) / (1 - min(max(q, 1e-4), 1 - 1e-4)))
                out.append((lg(p) - lg(v)) / sg)
            else:
                out.append((math.log(p) - math.log(v)) / sg)
        for i, nm in enumerate(fit):
            out.append((z[i] - z0[i]) / pri[nm][1])
        return np.array(out)

    sol = optimize.least_squares(resid, z0, method="trf", max_nfev=2000)
    P = unpack(sol.x)
    det = []
    for r in rows:
        det.append(dict(dataset=r[0], observable=r[1], rho=r[2], S=round(r[3], 3), d_o=r[4], strain=r[5],
                        value=r[6], model=pred(P, r), sigma=r[7], note=r[8]))
    det = pd.DataFrame(det)
    det.to_csv(OUT / "calibration_mech_points.csv", index=False, float_format="%.4g")
    meta = dict(note="Property-truth parameters calibrated by twin/calibrate_truth.py (calibrate_mech) on Run 10's "
                     "forest-mechanics datasets and run 6's four calibrated classes. Cyclic forms are assumed.",
                params={k: P[k] for k in M.DEFAULTS}, fitted=fit, cost=float(sol.cost),
                prior={k: dict(value=v[0], sd=v[1], space=v[2], source=v[3]) for k, v in pri.items()})
    M.PARAMS_FILE.write_text(json.dumps(meta, indent=1))
    if verbose:
        print(det[["dataset", "observable", "value", "model"]].to_string(), flush=True)
        print({k: round(P[k], 3) for k in fit}, flush=True)
    return meta, det


if __name__ == "__main__" and "--mech" in sys.argv:
    calibrate_mech()


# =================================================================== noise
def oliver2013_recipe():
    """Oliver et al. 2013 (RSI 84, 115105) Table 5 in this cell's terms: 775 C, He/H2/C2H4 400/100/100 sccm, 10 min,
    12 ppm water, preheat off; 1 nm Fe on 10 nm Al2O3 assumed (the stack is not given)."""
    xc, xh = 100 / 600, 100 / 600
    return np.array([775.0, 1.0, 10.0, xc, xh / min(0.6, 1 - xc), 1.0, 12.0, 600.0, 25.0, 10.0])


def noise_stats(truth, x, n_mc=600, seed=7):
    rng = np.random.default_rng(seed)
    H, rho, strip = [], [], []
    for _ in range(n_mc):
        o = truth.sample(x, rng, "indent")
        H.append(o["H_um"][1, -1])
        rho.append(o["rho_g_cm3"])
        h3 = o["H_um"][:, -1]
        strip.append(np.std(h3) / max(np.mean(h3), 1e-9))
    H, rho = np.array(H), np.array(rho)
    return dict(cv_H=float(H.std() / H.mean()), cv_rho=float(np.nanstd(rho) / np.nanmean(rho)),
                H_mean=float(H.mean()), rho_mean=float(np.nanmean(rho)), stripe_cv_median=float(np.median(strip)))


def calibrate_noise(verbose=True, n_mc=600):
    """Scale the run-to-run log scatter so Oliver 2013's standard recipe gives its height CV (15 %, n = 26) and
    density CV (23 %, n = 29); stripes of one coupon are compared with a uniform-film coupon (wedge 1) for the
    within-coupon spread. Writes twin/data/truth_noise_params.json."""
    from twin import noise as NZ
    from twin import truth as T
    x = oliver2013_recipe()
    target = dict(cv_H=0.15, cv_rho=0.23)

    def stats(z):
        nz = dict(run_lv=0.08 * math.exp(z[0]), run_lt=0.10 * math.exp(z[0]), run_ln=0.20 * math.exp(z[1]))
        tr = T.Truth(0, noise=nz)
        return nz, noise_stats(tr, x, n_mc)

    def res(z):
        _, s = stats(z)
        return [math.log(s["cv_H"] / target["cv_H"]), math.log(s["cv_rho"] / target["cv_rho"])]

    sol = optimize.least_squares(res, [0.0, 0.0], diff_step=0.05, max_nfev=40, bounds=([-3, -3], [1.5, 1.5]))
    nz, s = stats(sol.x)
    # within-coupon spread on a uniform film (Oliver's coupons had one film): stripe-to-stripe terms only
    import twin.truth as TT
    w0 = TT.WEDGE
    TT.WEDGE = 1.0
    try:
        s_uniform = noise_stats(T.Truth(0, noise=nz), x, n_mc)
    finally:
        TT.WEDGE = w0
    meta = dict(note="Run-to-run scatter sized by twin/calibrate_truth.py (calibrate_noise) on Oliver 2013's standard "
                     "recipe in this cell (twin.calibrate_truth.oliver2013_recipe).",
                noise=nz, target=target, achieved=s, uniform_film_stripe_cv_median=s_uniform["stripe_cv_median"],
                defaults=NZ.NOISE)
    (HERE / "data" / "truth_noise_params.json").write_text(json.dumps(meta, indent=1))
    if verbose:
        print("noise", json.dumps(meta["noise"]), json.dumps(s), "uniform-film stripe CV",
              round(s_uniform["stripe_cv_median"], 4), flush=True)
    return meta


if __name__ == "__main__" and "--noise" in sys.argv:
    calibrate_noise()


if __name__ == "__main__" and not {"--mech", "--noise"} & set(sys.argv):
    run()
    calibrate_mech()
    calibrate_noise()
