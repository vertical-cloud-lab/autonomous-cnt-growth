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
    # strong grading at the top: the capping precursor deposits within a micrometer or so of it
    return cm.Numerics(N=N, grade=100.0, t_end=t_end, n_out=n_out, rtol=1e-6, max_step=60.0)


# ---------------------------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------------------------
def gas(T_hot_C: float, tau_hot: float, x_feed: dict | None = None) -> dict:
    """Feed plus the capping precursor made in tau_hot seconds at T_hot_C (params.x_matured)."""
    x = dict(x_feed or P.FEED)
    xm = P.x_matured(T_hot_C, tau_hot, x["C2H4"]) if tau_hot > 0 else 0.0
    if xm > 0:
        x["C6H6"] = xm
        x["AR"] = x.get("AR", 0.0) - xm
    return x


def process(T_C: float, tau_hot: float = P.TAU_HOT["preheater_off"][0], cold_wall: bool = False, P_Pa: float = P.P_CELL,
            k_scale: float = 1.0, thermal_over: dict | None = None, x_feed: dict | None = None,
            T_hot_C: float | None = None, gamma_scale: float = 1.0, delta_bl: float | None = None) -> cm.Process:
    x = gas(T_C if T_hot_C is None else T_hot_C, tau_hot, x_feed)
    sp = [s for s in x if s in P.KIN]
    kin = P.kinetics(sp, scale={"C6H6": gamma_scale}, T_C=T_C)
    if k_scale != 1.0:
        kin["C2H4"] = replace(kin["C2H4"], k_ref=kin["C2H4"].k_ref * k_scale)
    return cm.Process(T=T_C + P.C2K, P=P_Pa, x=x, kinetics=kin, delta_bl=delta_bl or P.DELTA_BL[0],
                      rho_pyc=P.RHO_PYC[0], thermal=P.thermal(**(thermal_over or {})) if cold_wall else None)


SCEN = {
    # name: (tau_hot key or seconds, cold_wall)
    "hot-wall furnace (BYU-like)": ("byu_furnace", False),
    "cold-wall, preheater on": ("preheater_on", True),
    "cold-wall, preheater off": ("preheater_off", True),
    "isothermal, no precursor": (0.0, False),
}


def scenario_process(name: str, T_C: float, **kw) -> cm.Process:
    tau, cold = SCEN[name]
    tau = P.TAU_HOT[tau][0] if isinstance(tau, str) else tau
    return process(T_C, tau_hot=tau, cold_wall=cold, **kw)


def scenarios(T_C: float = 900.0) -> dict:
    return {name: scenario_process(name, T_C) for name in SCEN}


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
def fill_map(T_list, H_list, scen: str, spacing=None, P_Pa=P.P_CELL, t_end=12 * 3600.0):
    fill = np.full((len(H_list), len(T_list)), np.nan)
    tseal = np.full_like(fill, np.nan)
    phi0 = np.full_like(fill, np.nan)
    for i, H in enumerate(H_list):
        f = P.forest(H=H, spacing=spacing)
        for j, T_C in enumerate(T_list):
            p = scenario_process(scen, T_C, P_Pa=P_Pa)
            res = cm.simulate(f, p, replace(numerics(t_end=t_end, N=60, n_out=61), stop_at_seal=True))
            s = cm.summarize(f, p, res)
            # NaN where the top had not sealed by t_end (the slowest corner: 750 C, tallest cold-wall forests)
            fill[i, j] = s.get("fill_fraction_at_seal", np.nan)
            tseal[i, j] = res.t_seal
            phi0[i, j] = s["phi0"]
    return {"fill_at_seal": fill, "t_seal_s": tseal, "phi0": phi0}


def maps(out: Path, quick: bool) -> dict:
    T_list = np.arange(750.0, 1001.0, 50.0 if quick else 25.0)
    H_list = np.geomspace(50e-6, 2000e-6, 6 if quick else 11)
    res = {"T_C": T_list, "H_m": H_list}
    for name in SCEN:
        res[name] = fill_map(T_list, H_list, name)
    # pressure and spacing at 900 C, hot-wall furnace and cold-wall preheater off
    P_list = np.array([10e3, 25e3, 50e3, 86e3, 101.325e3])
    S_list = np.array([100e-9, 125e-9, 150e-9, 175e-9, 200e-9])
    res["P_Pa"], res["spacing_m"] = P_list, S_list
    for name in ("hot-wall furnace (BYU-like)", "cold-wall, preheater off"):
        res[f"pressure_900C | {name}"] = {k: np.array([fill_map([900.0], H_list, name, P_Pa=pp)[k][:, 0] for pp in P_list]).T
                                          for k in ("fill_at_seal", "t_seal_s", "phi0")}
        res[f"spacing_900C | {name}"] = {k: np.array([fill_map([900.0], H_list, name, spacing=ss)[k][:, 0] for ss in S_list]).T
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
    fig, axs = plt.subplots(1, len(names), figsize=(3.2 * len(names), 4.3), sharey=True)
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
        ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False,
                  handlelength=1.2, columnspacing=0.8)
    axs[0].set_ylabel("height above substrate (µm)")
    fig.suptitle(f"{SIM}: density profile, {f.H * 1e6:.0f} µm forest, "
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
    axs[1].set_xlabel("time (min)"); axs[1].set_ylabel("deposition rate on 1 cm$^2$ (µg/min)")
    axs[1].set_yscale("log")
    axs[0].legend(fontsize=7, frameon=False)
    fig.suptitle(f"{SIM}: what the balance sees (dotted: top sealed). Balance noise 10 µg per 10 s (REQ-404) is far below these scales", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_mass_rate.png", dpi=150)
    plt.close(fig)
    # --- maps -----------------------------------------------------------------------------------
    if mp is not None:
        keys = [k for k in SCEN if k in mp]
        fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.6), sharey=True)
        axs = np.atleast_1d(axs)
        T, Hs = mp["T_C"], np.array(mp["H_m"]) * 1e6
        for ax, k in zip(axs, keys):
            Z = np.ma.masked_invalid(np.array(mp[k]["fill_at_seal"], dtype=float))
            ax.set_facecolor("0.82")  # masked cells show this gray: not sealed within 12 h
            pc = ax.pcolormesh(T, Hs, Z, cmap="Blues", vmin=0, vmax=1, shading="nearest")
            cs = ax.contour(T, Hs, Z, levels=[0.5, 0.8, 0.9], colors="k", linewidths=0.8)
            ax.clabel(cs, fmt="%.1f", fontsize=7)
            ax.set_yscale("log")
            ax.set_title(k, fontsize=8.5)
            ax.set_xlabel("substrate temperature (C)")
        axs[0].set_ylabel("forest height (µm)")
        axs[0].plot([], [], ls="none", marker="s", ms=8, color="0.82", label="not sealed within 12 h")
        axs[0].legend(fontsize=7, frameon=True, loc="upper right")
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
        ax.set_title(f"{SIM}: 25 µm x 15 mm reed carrying the forest\n(composite-beam estimate)", fontsize=9)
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
    # mesh check on every reference case (deciding outputs: seal time and fill fraction at seal)
    mesh_check = {}
    for name, pr in _REF_PROCS.items():
        rows = []
        for N in (50, 100, 200, 400):
            res = cm.simulate(ref["forest"], pr, replace(numerics(N=N), stop_at_seal=True))
            sm = cm.summarize(ref["forest"], pr, res)
            rows.append({"N": N, "t_seal_min": res.t_seal / 60, "fill_at_seal": sm.get("fill_fraction_at_seal")})
        mesh_check[name] = rows
    sigs = signals(ref)
    rd = reed(ref)
    mp = None if a.skip_maps else maps(a.out, a.quick)
    figures(a.out, ref, mp, sigs, rd)
    (a.out / "cases.json").write_text(json.dumps(jsonable({"T_C": a.T, "forest": ref["forest"].__dict__,
                                                            "gas": {k: v.x for k, v in _REF_PROCS.items()},
                                                            "summary": ref["summary"], "mesh_check": mesh_check}), indent=1))
    (a.out / "signals.json").write_text(json.dumps(jsonable({"balance": sigs, "reed": rd}), indent=1))
    if mp is not None:
        (a.out / "maps.json").write_text(json.dumps(jsonable(mp), indent=1))
    print(json.dumps(jsonable(ref["summary"]), indent=1)[:3000])
    print(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
