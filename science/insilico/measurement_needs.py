#!/usr/bin/env python3
"""In-silico check for the science questions: what in-situ height and mass measurements can tell apart,
and the resolution each needs. Simulation, not validated against any measurement.

Question (traces to SQ-01 and SQ-02 in requirements/questions.yaml): can height alone tell whether a
forest slows down because each nanotube grows more slowly, or because fewer nanotubes are still
growing, and what height and mass resolution does each question need?
Decision it informs: the in-situ measurement needs listed in questions.yaml (height and mass noise,
sampling rate, sample area); the in-situ characterization task picks the method.

Model (base growth; Bedewy et al. 2009 describe the collective version). Height grows at the
per-nanotube rate v(t), so H(t) = integral of v; the material added at the base has mass density
rho_new(t) = (number of growing tubes per area) x (mass per length) x (tortuosity), so
dm/dt = A * rho_new(t) * dH/dt. Two scenarios share v(t) exactly:
  A  "every tube slows down": v = beta exp(-t/tau_v), rho_new constant;
  B  "tubes stop one by one":  same v(t), rho_new = rho0 exp(-t/tau_N) (stopped tubes are carried
     up by their neighbors, as in the collective mechanism).
Height curves are identical, so height alone cannot tell A from B (that is the analytic known
answer, checked below); height plus mass recovers rho_new slice by slice.

Inputs (sources in INPUTS); every number marked agent-proposed is a first guess for a person to set.
Outputs, in out/ next to this file: output.json (deciding numbers, input hash, versions, run time)
and density_from_height_and_mass.png (labeled "Simulation"), with a MANIFEST.json from the
provenance skill's manifest.py.

    python science/insilico/measurement_needs.py
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

INPUTS = {
    "beta_um_per_s": {"value": 1.0, "source": "agent-proposed, inside the 0.1 to 10 um/s range of the papers in science/bibliography.md (kinetics)"},
    "tau_v_min": {"value": 10.0, "source": "agent-proposed catalyst lifetime, inside the minutes-scale lifetimes of the growth-decay model (Futaba et al. 2005)"},
    "run_min": {"value": 20.0, "source": "agent-proposed: two lifetimes"},
    "rho0_g_per_cm3": {"value": 0.03, "source": "near the low end of the 0.018 to 0.95 g/cm3 range of forest densities cited by Pathak et al. 2013 (doi:10.1021/nn402710j), where mass resolution is hardest; agent-proposed"},
    "decay_fraction_B": {"value": 0.5, "source": "agent-proposed: scenario B loses half its growing tubes by the end of the run"},
    "area_cm2": {"value": [1.0, 0.25], "source": "agent-proposed sample areas: 10 x 10 mm and 5 x 5 mm substrates"},
    "slice_um": {"value": 50.0, "source": "agent-proposed depth resolution of the density profile"},
    "detect_change": {"value": 0.20, "source": "agent-proposed: resolve a 20 % change in density between slices at 3 sigma"},
    "rate_change": {"value": 0.10, "source": "agent-proposed: detect a 10 % change in growth rate within the 10 s window of REQ-104 (PR 15, agent-proposed)"},
    "window_s": {"value": 10.0, "source": "REQ-104 on PR 15's branch: commands acting on a growing forest within 10 s of the measurement (agent-proposed there)"},
    "sample_hz": {"value": 1.0, "source": "agent-proposed sampling rate"},
    "sigma_m_ug_grid": {"value": [1, 3, 10, 30, 100], "source": "mass noise levels tested (1 sample at sample_hz)"},
    "sigma_h_um": {"value": 0.5, "source": "agent-proposed height noise for the Monte Carlo"},
    "trials": {"value": 300, "source": "Monte Carlo trials per noise level"},
    "seed": {"value": 17, "source": "fixed for repeatability"},
}


def p(name):
    return INPUTS[name]["value"]


def truth(t_s: np.ndarray, scenario: str):
    beta, tau_v = p("beta_um_per_s"), 60 * p("tau_v_min")
    h = beta * tau_v * (1 - np.exp(-t_s / tau_v))  # um
    v = beta * np.exp(-t_s / tau_v)
    if scenario == "A":
        rho = np.full_like(t_s, p("rho0_g_per_cm3"))
    else:
        tau_n = -60 * p("run_min") / np.log(p("decay_fraction_B"))
        rho = p("rho0_g_per_cm3") * np.exp(-t_s / tau_n)
    return h, v, rho


def mass_ug(t_s, area_cm2, scenario):
    """Cumulative mass (ug): integral of A * rho_new * dH/dt dt, trapezoid on a fine grid."""
    h, v, rho = truth(t_s, scenario)
    dm = area_cm2 * rho * v * 1e-4 * 1e6  # cm2 * g/cm3 * um/s * (1e-4 cm/um) -> g/s; * 1e6 -> ug/s
    return np.concatenate([[0.0], np.cumsum(0.5 * (dm[1:] + dm[:-1]) * np.diff(t_s))])


def slice_density(t, h_meas, m_meas, area_cm2, slice_um, half_window=5):
    """Density of each depth slice from measured height and mass: mean mass in +-half_window
    samples around the times the smoothed height crosses each slice boundary."""
    k = 2 * half_window + 1
    h_s = np.convolve(h_meas, np.ones(k) / k, mode="same")
    inner = h_s[half_window:len(h_s) - half_window]
    edges = np.arange(0, inner.max(), slice_um)
    idx = [int(np.searchsorted(inner, e)) + half_window for e in edges]
    idx = [min(max(i, half_window), len(t) - half_window - 1) for i in idx]
    m_at = np.array([m_meas[i - half_window:i + half_window + 1].mean() for i in idx])
    h_at = np.array([h_meas[i - half_window:i + half_window + 1].mean() for i in idx])
    dm, dh = np.diff(m_at), np.diff(h_at)
    rho = dm * 1e-6 / (area_cm2 * dh * 1e-4)  # g/cm3
    t_mid = 0.5 * (t[idx][1:] + t[idx][:-1])
    return t_mid, rho


def main() -> int:
    t0 = time.time()
    rng = np.random.default_rng(p("seed"))
    run_s = 60 * p("run_min")
    out: dict = {"question": __doc__.split("\n\n")[1].replace("\n", " "), "status": "simulation, not validated"}

    # 1. Known answer: height curves of A and B are identical; noise-free slices recover rho_new.
    tf = np.linspace(0, run_s, 20001)
    hA, _, _ = truth(tf, "A")
    hB, _, rhoB = truth(tf, "B")
    checks = {"height_A_equals_B_max_diff_um": float(np.max(np.abs(hA - hB)))}
    dt = 1 / p("sample_hz")
    t = np.arange(0, run_s + dt / 2, dt)
    fine_m = mass_ug(tf, 1.0, "B")
    m_clean = np.interp(t, tf, fine_m)
    h_clean, _, rho_t = truth(t, "B")
    tm, rho_rec = slice_density(t, h_clean, m_clean, 1.0, p("slice_um"), half_window=0)
    rho_ref = np.interp(tm, t, rho_t)
    checks["noise_free_recovery_max_rel_err"] = float(np.max(np.abs(rho_rec / rho_ref - 1)))
    # Convergence: halve the sampling interval; recovered profile should change < 2 %.
    t2 = np.arange(0, run_s + dt / 4, dt / 2)
    tm2, rho_rec2 = slice_density(t2, truth(t2, "B")[0], np.interp(t2, tf, fine_m), 1.0, p("slice_um"), 0)
    n = min(len(rho_rec), len(rho_rec2))
    checks["convergence_halved_dt_max_rel_change"] = float(np.max(np.abs(rho_rec2[:n] / rho_rec[:n] - 1)))
    checks["pass"] = bool(checks["height_A_equals_B_max_diff_um"] < 1e-9
                          and checks["noise_free_recovery_max_rel_err"] < 0.02
                          and checks["convergence_halved_dt_max_rel_change"] < 0.02)
    out["checks"] = checks

    # 2. Hand calculations (the deciding numbers).
    hand = {}
    for area in p("area_cm2"):
        slice_mass = area * p("slice_um") * 1e-4 * p("rho0_g_per_cm3") * 1e6  # ug
        need_dm = p("detect_change") * slice_mass / 3  # 1 sigma on a slice's mass
        hand[f"area_{area}_cm2"] = {
            "slice_mass_ug": round(slice_mass, 1),
            "max_sigma_slice_mass_ug": round(need_dm, 1),
            "max_sigma_single_sample_ug_at_11_sample_means": round(need_dm / np.sqrt(2 / 11), 1),
            "forest_mass_at_end_scenarioA_ug": round(float(mass_ug(tf, area, "A")[-1]), 0),
        }
    n_w = int(p("window_s") * p("sample_hz"))
    sigma_v_per_sigma_h = np.sqrt(12 / (n_w * p("window_s") ** 2))  # slope error of a line fit, 1/s
    for beta in (0.1, 1.0, 10.0):
        need_sigma_v = p("rate_change") * beta / 3
        hand[f"height_noise_for_rate_change_at_{beta}_um_per_s"] = round(need_sigma_v / sigma_v_per_sigma_h, 3)
    out["hand_calculations"] = hand

    # 3. Monte Carlo: how well height + mass recover the density profile (scenario B), per mass noise.
    mc = {}
    for area in p("area_cm2"):
        m_true = np.interp(t, tf, mass_ug(tf, area, "B"))
        rows = {}
        for sig in p("sigma_m_ug_grid"):
            errs, decay_ok = [], 0
            for _ in range(p("trials")):
                hm = h_clean + rng.normal(0, p("sigma_h_um"), t.size)
                mm = m_true + rng.normal(0, sig, t.size)
                tm_, r = slice_density(t, hm, mm, area, p("slice_um"))
                ref = np.interp(tm_, t, rho_t)
                errs.append(np.sqrt(np.mean((r / ref - 1) ** 2)))
                # Does a straight-line fit of log(rho) vs time see the decay (slope < 0 at 3 sigma)?
                good = r > 0
                if good.sum() >= 4:
                    A = np.vstack([tm_[good], np.ones(good.sum())]).T
                    coef, res, *_ = np.linalg.lstsq(A, np.log(r[good]), rcond=None)
                    resid = np.log(r[good]) - A @ coef
                    s2 = resid @ resid / max(good.sum() - 2, 1)
                    se = np.sqrt(s2 * np.linalg.inv(A.T @ A)[0, 0])
                    decay_ok += coef[0] + 3 * se < 0
            rows[str(sig)] = {"median_rel_rms_err_slice_density": round(float(np.median(errs)), 3),
                              "fraction_detecting_density_decay": round(decay_ok / p("trials"), 3)}
        mc[f"area_{area}_cm2"] = rows
    out["monte_carlo_scenario_B"] = mc

    # 4. Figure (simulation).
    try:
        make_figure(tf, t, h_clean, area=1.0, sig=10, rng=np.random.default_rng(p("seed") + 1))
        out["figure"] = "density_from_height_and_mass.png"
    except ImportError:
        out["figure"] = "skipped (matplotlib not installed)"

    blob = json.dumps(INPUTS, sort_keys=True).encode()
    out["inputs"] = INPUTS
    out["input_sha256"] = hashlib.sha256(blob).hexdigest()
    out["versions"] = {"python": platform.python_version(), "numpy": np.__version__}
    out["run_s"] = round(time.time() - t0, 1)
    OUT.mkdir(exist_ok=True)
    (OUT / "output.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("checks", "hand_calculations", "monte_carlo_scenario_B")}, indent=2))
    return 0 if checks["pass"] else 1


def make_figure(tf, t, h_clean, area, sig, rng):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    c = {"A": "#257de0", "B": "#f47230", "pts": "#00b894", "ink": "#191919", "ink2": "#666666", "grid": "#e6e6e6"}
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": c["ink2"], "axes.labelcolor": c["ink"],
                         "xtick.color": c["ink2"], "ytick.color": c["ink2"], "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.8), constrained_layout=True)
    tmin = tf / 60
    hA = truth(tf, "A")[0]
    ax[0].plot(tmin, hA / 1000, color=c["A"], lw=2)
    ax[0].plot(tmin, truth(tf, "B")[0] / 1000, color=c["B"], lw=2, ls=(0, (4, 3)))
    ax[0].set(title="Height: identical in A and B", xlabel="Growth time (min)", ylabel="Forest height (mm)")
    ax[0].annotate("A and B overlap", xy=(tmin[12000], hA[12000] / 1000), xytext=(6, 0.15),
                   color=c["ink"], arrowprops={"arrowstyle": "-", "color": c["ink2"]})
    for s, lab in (("A", "A: every tube slows"), ("B", "B: tubes stop one by one")):
        ax[1].plot(tmin, mass_ug(tf, area, s) / 1000, color=c[s], lw=2)
        ax[1].text(tmin[-1] * 1.01, mass_ug(tf, area, s)[-1] / 1000, lab.split(":")[0], color=c["ink"], va="center")
    ax[1].set(title=f"Deposited mass on {area:g} cm$^2$", xlabel="Growth time (min)", ylabel="Mass (mg)")
    m_true = np.interp(t, tf, mass_ug(tf, area, "B"))
    hm = h_clean + rng.normal(0, p("sigma_h_um"), t.size)
    mm = m_true + rng.normal(0, sig, t.size)
    tm_, r = slice_density(t, hm, mm, area, p("slice_um"))
    for s, lab in (("A", "A (truth)"), ("B", "B (truth)")):
        ax[2].plot(tmin, truth(tf, s)[2] * 1000, color=c[s], lw=2, label=lab)
    ax[2].plot(tm_ / 60, r * 1000, "o", ms=6, color=c["pts"], mec="white", mew=1.5,
               label=f"B recovered: {p('slice_um'):g} µm slices,\nmass noise {sig} µg, height noise {p('sigma_h_um')} µm")
    ax[2].set(title="Density of newly grown forest", xlabel="Growth time (min)", ylabel="Mass density (mg/cm$^3$)",
              ylim=(0, 40))
    ax[2].legend(frameon=False, fontsize=8, loc="lower left")
    for a in ax:
        a.grid(True, color=c["grid"], lw=0.8)
        a.set_axisbelow(True)
    fig.suptitle("Simulation (not measured): height alone cannot tell scenario A from B; height plus mass can",
                 color=c["ink"], fontsize=11)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "density_from_height_and_mass.png", dpi=150)


if __name__ == "__main__":
    sys.exit(main())
