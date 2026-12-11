#!/usr/bin/env python3
"""Reference cases, uniformity maps and in-situ signals for carbon infiltration (model I).

Answers, for REQ-312's recipe (C2H4/Ar, about 1 atm, 800 to 900 C):
  1. Reference runs: a BYU-style hot-wall furnace (isothermal forest, gas matured on its way in)
     against the instrument's cold-wall cell (forest heated from below; preheater off or on).
  2. Maps: fill fraction when the top seals, and the time to get there, over temperature and
     forest height (isothermal and cold-wall), over pressure, and over forest spacing.
  3. Signals: what the balance (REQ-404) and the reed (REQ-508) see, how fast they resolve the
     deposition rate and the seal, and whether they tell a uniform fill from a skin.

    python run_cases.py [--out out] [--quick]

Writes out/cases.json, out/maps.json, out/signals.json and the figures out/fig_*.png (all labeled
"Simulation"). Inputs: params.py.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_model as cm
import gas_props as gp
import params as P
import signals as sg

HERE = Path(__file__).resolve().parent
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]   # dataviz reference palette
STYLES = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1))]
SIM = "Simulation"


def numerics(t_end=3 * 3600.0, N=100, n_out=361):
    return cm.Numerics(N=N, grade=20.0, t_end=t_end, n_out=n_out, rtol=1e-6, max_step=60.0)


# ---------------------------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------------------------
def process(T_C: float, x: dict | None = None, cold_wall: bool = False, P_Pa: float = P.P_CELL,
            k_scale: float = 1.0, thermal_over: dict | None = None, species=None) -> cm.Process:
    x = dict(x or P.FEED)
    sp = species or [s for s in x if s in P.KIN]
    return cm.Process(T=T_C + P.C2K, P=P_Pa, x=x, kinetics=P.kinetics(sp), delta_bl=P.DELTA_BL[0],
                      rho_pyc=P.RHO_PYC[0], k_scale=k_scale,
                      thermal=P.thermal(**(thermal_over or {})) if cold_wall else None)


def scenarios(T_C: float = 900.0) -> dict:
    """The four reference cases at one substrate temperature."""
    mat = P.MATURED if hasattr(P, "MATURED") else None
    out = {
        "hot-wall, matured gas (BYU furnace)": process(T_C, mat, cold_wall=False) if mat else None,
        "hot-wall, fresh gas": process(T_C, None, cold_wall=False),
        "cold-wall, preheater off": process(T_C, None, cold_wall=True),
        "cold-wall, preheater on": process(T_C, mat, cold_wall=True) if mat else None,
    }
    return {k: v for k, v in out.items() if v is not None}


# ---------------------------------------------------------------------------------------------
# 1. Reference runs
# ---------------------------------------------------------------------------------------------
def reference(out: Path, T_C: float = 900.0, H: float | None = None) -> dict:
    f = P.forest(H=H)
    res_all, summ = {}, {}
    for name, p in scenarios(T_C).items():
        t0 = time.time()
        res = cm.simulate(f, p, numerics())
        s = cm.summarize(f, p, res)
        s["cpu_s"] = round(time.time() - t0, 2)
        res_all[name], summ[name] = res, s
    return {"forest": f, "results": res_all, "summary": summ}


# ---------------------------------------------------------------------------------------------
# 2. Maps
# ---------------------------------------------------------------------------------------------
def fill_map(T_list, H_list, cold_wall: bool, x=None, spacing=None, P_Pa=P.P_CELL, t_end=12 * 3600.0):
    fill = np.full((len(H_list), len(T_list)), np.nan)
    tseal = np.full_like(fill, np.nan)
    phi0 = np.full_like(fill, np.nan)
    for i, H in enumerate(H_list):
        f = P.forest(H=H, spacing=spacing)
        for j, T_C in enumerate(T_list):
            p = process(T_C, x, cold_wall=cold_wall, P_Pa=P_Pa)
            res = cm.simulate(f, p, replace(numerics(t_end=t_end, N=60, n_out=61), stop_at_seal=True))
            s = cm.summarize(f, p, res)
            fill[i, j] = s.get("fill_fraction_at_seal", s["fill_fraction_end"])
            tseal[i, j] = res.t_seal
            phi0[i, j] = s["phi0"]
    return {"fill_at_seal": fill, "t_seal_s": tseal, "phi0": phi0}


def maps(out: Path, quick: bool) -> dict:
    T_list = np.arange(750.0, 1001.0, 50.0 if quick else 25.0)
    H_list = np.geomspace(50e-6, 2000e-6, 6 if quick else 11)
    res = {"T_C": T_list, "H_m": H_list}
    res["isothermal_fresh"] = fill_map(T_list, H_list, cold_wall=False)
    res["cold_wall_fresh"] = fill_map(T_list, H_list, cold_wall=True)
    if hasattr(P, "MATURED"):
        res["isothermal_matured"] = fill_map(T_list, H_list, cold_wall=False, x=P.MATURED)
        res["cold_wall_matured"] = fill_map(T_list, H_list, cold_wall=True, x=P.MATURED)
    # pressure at 900 C (isothermal, fresh): 10 to 101 kPa, same mole fractions
    P_list = np.array([10e3, 25e3, 50e3, 101.325e3])
    res["P_Pa"] = P_list
    res["pressure_900C"] = {k: np.array([fill_map([900.0], H_list, False, P_Pa=pp)[k][:, 0] for pp in P_list]).T
                            for k in ("fill_at_seal", "t_seal_s", "phi0")}
    # spacing at 900 C
    S_list = np.array([200e-9, 300e-9, 450e-9, 600e-9, 800e-9])
    res["spacing_m"] = S_list
    res["spacing_900C"] = {k: np.array([fill_map([900.0], H_list, False, spacing=ss)[k][:, 0] for ss in S_list]).T
                           for k in ("fill_at_seal", "t_seal_s", "phi0")}
    return res


# ---------------------------------------------------------------------------------------------
# 3. Signals
# ---------------------------------------------------------------------------------------------
def signals(ref: dict, areas_cm2=(1.0, 4.0), sigma_ug=10.0) -> dict:
    f = ref["forest"]
    out = {"sigma_10s_ug": sigma_ug, "cases": {}}
    windows = np.array([20, 30, 60, 120, 300, 600], float)
    se = sg.rate_resolution(sigma_ug * 1e-9, windows)          # kg/s
    out["rate_se_ug_per_min"] = dict(zip([f"{int(w)} s" for w in windows], (se * 1e9 * 60).tolist()))
    for name, res in ref["results"].items():
        rows = {}
        for A in areas_cm2:
            m = res.m_area * A * 1e-4                                # kg
            rate0 = res.rate_area[0] * A * 1e-4                      # kg/s
            rel = se / max(rate0, 1e-30)
            det = sg.detect_seal(res.t, m, res.t_seal, sigma_ug * 1e-9, n_mc=100)
            m_max = (cm.density(f, ref_proc(name), np.array([cm.r_closed(f)]))[0] - f.rho_f) * f.H * A * 1e-4
            rows[f"{A:g} cm2"] = {
                "initial_rate_ug_per_min": rate0 * 1e9 * 60,
                "rate_rel_se_by_window": dict(zip([f"{int(w)} s" for w in windows], rel.tolist())),
                "mass_at_seal_mg": (res.m_seal * A * 1e-4 * 1e6) if np.isfinite(res.m_seal) else None,
                "mass_full_fill_mg": m_max * 1e6,
                "fill_fraction_se_from_noise": sigma_ug * 1e-9 / m_max if m_max > 0 else None,
                "seal_detection": det,
            }
        out["cases"][name] = rows
    return out


_REF_PROCS: dict = {}


def ref_proc(name):
    return _REF_PROCS[name]


def reed(ref: dict) -> dict:
    """Reed frequency against deposited mass for each reference case, and for the same mass laid
    down uniformly (rho(z) flat) as a comparison."""
    f = ref["forest"]
    out = {}
    for name, res in ref["results"].items():
        p = ref_proc(name)
        f_case, f_unif, m_list = [], [], []
        for k in range(0, len(res.t), 6):
            rho = res.rho[k]
            m_list.append(float(res.m_area[k]))
            f_case.append(sg.reed_frequency(rho, res.w, f.rho_f, p.rho_pyc))
            rho_u = np.full_like(rho, f.rho_f + float(np.sum((rho - f.rho_f) * res.w)) / f.H)
            f_unif.append(sg.reed_frequency(rho_u, res.w, f.rho_f, p.rho_pyc))
        out[name] = {"m_area_kg_m2": m_list, "f_Hz": f_case, "f_uniform_same_mass_Hz": f_unif}
    return out


# ---------------------------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------------------------
def figures(out: Path, ref: dict, mp: dict | None, sigs: dict | None, rd: dict | None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "0.9", "grid.linewidth": 0.6})
    f = ref["forest"]
    names = list(ref["results"])
    # --- profiles: one panel per case, lines = times (light to dark) --------------------------
    fig, axs = plt.subplots(1, len(names), figsize=(3.2 * len(names), 3.6), sharey=True)
    axs = np.atleast_1d(axs)
    for ax, name in zip(axs, names):
        res = ref["results"][name]
        tend = res.t_seal if np.isfinite(res.t_seal) else res.t[-1]
        times = np.linspace(0, tend, 6)
        cmap = plt.get_cmap("Blues")
        for i, tt in enumerate(times):
            k = int(np.argmin(np.abs(res.t - tt)))
            ax.plot(res.rho[k], res.z * 1e6, color=cmap(0.3 + 0.7 * i / (len(times) - 1)), lw=1.6,
                    label=f"{res.t[k] / 60:.0f} min")
        ax.set_title(name, fontsize=8.5)
        ax.set_xlabel("local density (kg/m$^3$)")
        ax.legend(fontsize=7, title="time", title_fontsize=7, loc="lower right", frameon=False)
    axs[0].set_ylabel("height above substrate (um)")
    fig.suptitle(f"{SIM}: density profile, {f.H * 1e6:.0f} um forest, "
                 f"{ref_proc(names[0]).T - 273.15:.0f} C substrate\n(last line: top sealed or end of run)", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_profiles.png", dpi=150)
    plt.close(fig)
    # --- mass and rate ------------------------------------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.8))
    for i, name in enumerate(names):
        res = ref["results"][name]
        mg = res.m_area * 1e-4 * 1e6     # mg on 1 cm2
        axs[0].plot(res.t / 60, mg, color=PAL[i], ls=STYLES[i], lw=1.6, label=name)
        axs[1].plot(res.t / 60, res.rate_area * 1e-4 * 1e9 * 60, color=PAL[i], ls=STYLES[i], lw=1.6, label=name)
        if np.isfinite(res.t_seal):
            axs[0].axvline(res.t_seal / 60, color=PAL[i], lw=0.8, ls=":")
    axs[0].set_xlabel("time (min)"); axs[0].set_ylabel("deposited mass on 1 cm$^2$ (mg)")
    axs[1].set_xlabel("time (min)"); axs[1].set_ylabel("deposition rate on 1 cm$^2$ (ug/min)")
    axs[1].set_yscale("log")
    axs[0].legend(fontsize=7, frameon=False)
    fig.suptitle(f"{SIM}: what the balance sees (dotted: top sealed). Balance noise 10 ug per 10 s (REQ-404) is far below these scales", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_mass_rate.png", dpi=150)
    plt.close(fig)
    # --- maps -----------------------------------------------------------------------------------
    if mp is not None:
        keys = [k for k in ("isothermal_fresh", "cold_wall_fresh", "isothermal_matured", "cold_wall_matured") if k in mp]
        fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.6), sharey=True)
        axs = np.atleast_1d(axs)
        T, Hs = mp["T_C"], np.array(mp["H_m"]) * 1e6
        for ax, k in zip(axs, keys):
            Z = np.array(mp[k]["fill_at_seal"])
            pc = ax.pcolormesh(T, Hs, Z, cmap="Blues", vmin=0, vmax=1, shading="nearest")
            cs = ax.contour(T, Hs, Z, levels=[0.5, 0.8, 0.9], colors="k", linewidths=0.8)
            ax.clabel(cs, fmt="%.1f", fontsize=7)
            ax.set_yscale("log")
            ax.set_title(k.replace("_", " "), fontsize=8.5)
            ax.set_xlabel("substrate temperature (C)")
        axs[0].set_ylabel("forest height (um)")
        fig.colorbar(pc, ax=axs, label="fill fraction when the top seals", shrink=0.9)
        fig.suptitle(f"{SIM}: how full the forest is when its top seals (1 = uniform fill)", fontsize=9)
        fig.savefig(out / "fig_fill_map.png", dpi=150, bbox_inches="tight")
        plt.close(fig)
    # --- reed ---------------------------------------------------------------------------------
    if rd is not None:
        fig, ax = plt.subplots(figsize=(5.6, 3.8))
        for i, name in enumerate(names):
            d = rd[name]
            m = np.array(d["m_area_kg_m2"]) * 1e-4 * 1e6
            ax.plot(m, np.array(d["f_Hz"]), color=PAL[i], ls=STYLES[i], lw=1.6, label=name)
            ax.plot(m, np.array(d["f_uniform_same_mass_Hz"]), color=PAL[i], ls=STYLES[i], lw=0.8, alpha=0.6)
        ax.set_xlabel("deposited mass per cm$^2$ (mg)")
        ax.set_ylabel("reed first resonance (Hz)")
        ax.set_yscale("log")
        ax.legend(fontsize=7, frameon=False, title="thick: simulated profile; thin: same mass, uniform", title_fontsize=7)
        ax.set_title(f"{SIM}: 25 um x 15 mm reed carrying the forest (composite-beam estimate)", fontsize=9)
        fig.tight_layout()
        fig.savefig(out / "fig_reed.png", dpi=150)
        plt.close(fig)


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    return o


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--T", type=float, default=900.0)
    ap.add_argument("--skip-maps", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for name, p in scenarios(a.T).items():
        _REF_PROCS[name] = p
    ref = reference(a.out, a.T)
    sigs = signals(ref)
    rd = reed(ref)
    mp = None if a.skip_maps else maps(a.out, a.quick)
    figures(a.out, ref, mp, sigs, rd)
    (a.out / "cases.json").write_text(json.dumps(jsonable({"T_C": a.T, "forest": ref["forest"].__dict__,
                                                            "summary": ref["summary"]}), indent=1))
    (a.out / "signals.json").write_text(json.dumps(jsonable({"balance": sigs, "reed": rd}), indent=1))
    if mp is not None:
        (a.out / "maps.json").write_text(json.dumps(jsonable(mp), indent=1))
    print(json.dumps(jsonable(ref["summary"]), indent=1)[:3000])
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
