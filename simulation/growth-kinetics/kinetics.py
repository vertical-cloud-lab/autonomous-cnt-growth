#!/usr/bin/env python3
"""Growth kinetics with catalyst termination, fitted to published in-situ height-vs-time curves.

Question: can a small kinetic model with catalyst termination, fitted to published in-situ growth
curves, act as the prior and simulated instrument for the closed loop, and what does it say about
how growth ends? It decides (1) whether the loop's planner can start from a physics-based model
rather than from nothing, (2) the in-situ height sensor's rate and resolution (sensor_sizing.py) and
(3) the simulated objective for the closed-loop benchmark (closed_loop.py).

Data: Einarsson et al., Carbon 46, 923 (2008), Fig. 3 (data/einarsson2008_fig3.csv, 25 curves).

Models for one curve (H = forest height, t = growth time):

  exponential  H = beta * tau * (1 - exp(-t / tau))                  (Futaba et al. PRL 2005)
               one catalyst lifetime; constant hazard.
  stretched    H = beta * integral_0^t exp(-(s / lam)^k) ds
                 = beta * (lam / k) * Gamma(1/k) * P(1/k, (t / lam)^k)
               a Weibull distribution of catalyst lifetimes (survival exp(-(t/lam)^k)); k = 1 is the
               exponential model, k < 1 a falling hazard (a mix of short- and long-lived catalysts),
               k > 1 a rising hazard (growth that ends abruptly, as in Meshot and Hart, APL 2008).
  abrupt stop  exponential that stops at t_stop (the repo's growth_kinetics_fit.py alternative).

Global model across temperature T and ethanol pressure P (agent-proposed empirical form, fitted
here; not a mechanism):

  beta(T, P) = c * (P / 1000 Pa)^m * exp(-E_b / kB * (1/T - 1/T_ref))     initial growth rate
  lam(T, P)  = lam0 * exp(+E_d / kB * (1/T - 1/T_ref)) * (P / 1000 Pa)^q(T) / (1 + (P / P_c(T))^n)
               catalyst lifetime: a power of pressure below a cliff at P_c(T), above which it
               collapses (excess carbon supply; Einarsson et al.'s optimum pressure, their Fig. 4)
  q(T)       = q_ref + q_T * (T - T_ref)
  P_c(T)     = P_c_ref * exp(-E_c / kB * (1/T - 1/T_ref))
  k(T)       = k_ref + k_T * (T - T_ref)

It is fitted in two stages: each curve's stretched fit gives (ln beta, ln lam, k); the three
regressions above are fitted to those 25 triples (ln beta and k are linear; ln lam by nonlinear
least squares from several starts). Two other routes were tried and dropped (README): fitting all
1003 points at once fell into a poor local minimum, and a Gaussian ridge of lifetime in ln P put
the optimum pressure falling with temperature, against Einarsson et al.'s Fig. 4.

Checks inside the script: the stretched model reproduces the exponential one at k = 1 (analytic
identity, to 1e-9); the global fit is checked by leave-one-curve-out cross-validation; the skill's
growth_kinetics_fit.py is run on every curve and its verdicts are recorded.

    python kinetics.py [--data data/einarsson2008_fig3.csv] [--out out/]

Writes out/kinetics.json (all numbers, input hash, versions, commit, run time), out/kinetics.txt
(the summary) and out/fits.png (data and fits; labeled as simulation). Not validated: see README.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import io
import json
import math
import platform
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy
from scipy import optimize, special

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SKILL_FIT = REPO / ".claude/skills/simulation/scripts/growth_kinetics_fit.py"
KB = 8.617333262e-5          # eV/K
T_REF = 800.0                # C
GLOBAL_NAMES = ["c", "m", "E_b", "lam0", "E_d", "q_ref", "q_T", "P_c_ref", "E_c", "n", "k_ref", "k_T"]
GLOBAL_UNITS = ["um/s", "-", "eV", "s", "eV", "-", "1/C", "Pa", "eV", "-", "-", "1/C"]


# ----------------------------------------------------------------------------- models

def h_exponential(t, beta, tau):
    t = np.clip(np.asarray(t, float), 0.0, None)
    return beta * tau * (1.0 - np.exp(-t / tau))


def h_stretched(t, beta, lam, k):
    """beta * integral_0^t exp(-(s/lam)^k) ds, via the regularized lower incomplete gamma function."""
    t = np.clip(np.asarray(t, float), 0.0, None)
    a = 1.0 / k
    return beta * (lam / k) * special.gamma(a) * special.gammainc(a, (t / lam) ** k)


def active_fraction(t, lam, k):
    return np.exp(-(np.clip(np.asarray(t, float), 0.0, None) / lam) ** k)


def h_abrupt(t, beta, tau, t_stop):
    return h_exponential(np.minimum(np.asarray(t, float), t_stop), beta, tau)


def inv_t(Tc):
    return 1.0 / (np.asarray(Tc, float) + 273.15) - 1.0 / (T_REF + 273.15)


def global_params(theta, Tc, P):
    """(beta, lam, k) of the global model at temperature Tc (C) and pressure P (Pa)."""
    c, m, E_b, lam0, E_d, q_ref, q_T, P_c_ref, E_c, n, k_ref, k_T = theta
    Tc, P = np.asarray(Tc, float), np.asarray(P, float)
    it = inv_t(Tc)
    beta = c * (P / 1000.0) ** m * np.exp(-E_b / KB * it)
    lam = (lam0 * np.exp(E_d / KB * it) * (P / 1000.0) ** (q_ref + q_T * (Tc - T_REF))
           / (1.0 + (P / p_c(theta, Tc)) ** n))
    k = np.clip(k_ref + k_T * (Tc - T_REF), 0.2, 3.0)
    return beta, lam, k


def p_c(theta, Tc):
    """Cliff pressure: above it the catalyst lifetime collapses."""
    return theta[7] * np.exp(-theta[8] / KB * inv_t(Tc))


def global_height(theta, Tc, P, t):
    beta, lam, k = global_params(theta, Tc, P)
    return h_stretched(t, beta, lam, k)


# ----------------------------------------------------------------------------- fitting helpers

def aicc(ssr, n, k):
    return n * math.log(max(ssr, 1e-300) / n) + 2 * k + 2 * k * (k + 1) / (n - k - 1)


def fit_curve(t, h):
    """Exponential, stretched and abrupt-stop fits of one curve, with AICc and standard errors."""
    out = {}
    p, cov = optimize.curve_fit(h_exponential, t, h, p0=[max(h[2] / max(t[2], 1), 1e-4), 150.0],
                                bounds=([0, 1], [10, 1e5]), maxfev=20000)
    r = h - h_exponential(t, *p)
    out["exponential"] = {"beta": p[0], "tau": p[1], "se": np.sqrt(np.diag(cov)).tolist(),
                          "rmse": float(np.sqrt(np.mean(r ** 2))), "aicc": aicc(float(r @ r), len(t), 2)}
    p2, cov2 = optimize.curve_fit(h_stretched, t, h, p0=[p[0], p[1], 0.8],
                                  bounds=([0, 1, 0.2], [10, 1e5, 5]), maxfev=20000)
    r2 = h - h_stretched(t, *p2)
    out["stretched"] = {"beta": p2[0], "lam": p2[1], "k": p2[2], "se": np.sqrt(np.diag(cov2)).tolist(),
                        "rmse": float(np.sqrt(np.mean(r2 ** 2))), "aicc": aicc(float(r2 @ r2), len(t), 3)}
    best = None
    for ts in t[len(t) // 5:-1]:
        try:
            p3, _ = optimize.curve_fit(lambda tt, b, ta: h_abrupt(tt, b, ta, ts), t, h, p0=list(p),
                                       bounds=([0, 1], [10, 1e5]), maxfev=5000)
        except (RuntimeError, ValueError):
            continue
        r3 = h - h_abrupt(t, *p3, ts)
        ssr = float(r3 @ r3)
        if best is None or ssr < best[0]:
            best = (ssr, p3, float(ts))
    out["abrupt_stop"] = {"beta": best[1][0], "tau": best[1][1], "t_stop": best[2],
                          "rmse": math.sqrt(best[0] / len(t)), "aicc": aicc(best[0], len(t), 3)}
    for d in out.values():
        for key, v in list(d.items()):
            if isinstance(v, (np.floating,)):
                d[key] = float(v)
    return out


def fit_global(per_curve, exclude=None):
    """Two-stage global fit: regressions of each curve's (ln beta, ln lam, k) on T and P.

    per_curve maps (T, P) to the stretched fit {beta, lam, k}. Returns (theta, se)."""
    keys = [k for k in per_curve if k != exclude]
    T = np.array([k[0] for k in keys], float)
    P = np.array([k[1] for k in keys], float)
    lb = np.log([per_curve[k]["beta"] for k in keys])
    ll = np.log([per_curve[k]["lam"] for k in keys])
    kk = np.array([per_curve[k]["k"] for k in keys])
    it = inv_t(T)
    # ln beta = ln c + m ln(P/1000) - (E_b/kB) it      (linear)
    A = np.vstack([np.ones_like(T), np.log(P / 1000.0), -it / KB]).T
    cb, *_ = np.linalg.lstsq(A, lb, rcond=None)
    rb = lb - A @ cb
    cov_b = np.linalg.pinv(A.T @ A) * (rb @ rb) / max(len(lb) - 3, 1)
    # k = k_ref + k_T (T - T_ref)                       (linear)
    Ak = np.vstack([np.ones_like(T), T - T_REF]).T
    ck, *_ = np.linalg.lstsq(Ak, kk, rcond=None)
    rk = kk - Ak @ ck
    cov_k = np.linalg.pinv(Ak.T @ Ak) * (rk @ rk) / max(len(kk) - 2, 1)

    # ln lam = ln lam0 + (E_d/kB) it + q(T) ln(P/1000) - ln(1 + (P/P_c(T))^n)       (nonlinear)
    def resid(q):
        l0, Ed, qr, qT, lPc, Ec, nn = q
        Pc = np.exp(lPc - Ec / KB * it)
        return l0 + Ed / KB * it + (qr + qT * (T - T_REF)) * np.log(P / 1000.0) - np.log1p((P / Pc) ** nn) - ll

    lo = [0.0, -5.0, -5.0, -0.5, math.log(200.0), -5.0, 1.0]
    hi = [10.0, 5.0, 5.0, 0.5, math.log(6000.0), 8.0, 60.0]
    best = None
    for Ec0 in (0.5, 1.5, 2.5):
        for Pc0 in (1000.0, 2000.0, 3000.0):
            for n0 in (5.0, 15.0):
                q0 = [math.log(80.0), 0.5, 0.5, -0.03, math.log(Pc0), Ec0, n0]
                res = optimize.least_squares(resid, q0, bounds=(lo, hi), max_nfev=5000)
                if best is None or res.cost < best.cost:
                    best = res
    q = best.x
    cov_l = np.linalg.pinv(best.jac.T @ best.jac) * 2 * best.cost / max(len(ll) - 7, 1)
    theta = np.array([math.exp(cb[0]), cb[1], cb[2], math.exp(q[0]), q[1], q[2], q[3], math.exp(q[4]), q[5], q[6],
                      ck[0], ck[1]])
    se_b, se_l, se_k = np.sqrt(np.diag(cov_b)), np.sqrt(np.diag(cov_l)), np.sqrt(np.diag(cov_k))
    se = np.array([theta[0] * se_b[0], se_b[1], se_b[2], theta[3] * se_l[0], se_l[1], se_l[2], se_l[3],
                   theta[7] * se_l[4], se_l[5], se_l[6], se_k[0], se_k[1]])
    return theta, se


def points_rmse(theta, curves):
    r = np.concatenate([global_height(theta, T, P, t) - h for (T, P), (t, h) in curves.items()])
    return float(np.sqrt(np.mean(r ** 2))), len(r)


def skill_verdict(t, h, tmpdir: Path, label: str):
    """Run the repo's growth_kinetics_fit.py on one curve; return its verdict and warnings."""
    f = tmpdir / f"{label}.csv"
    with f.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["time_s", "height_um"])
        w.writerows(zip(t, h))
    j = tmpdir / f"{label}.json"
    r = subprocess.run([sys.executable, str(SKILL_FIT), str(f), "--t-col", "time_s", "--h-col", "height_um",
                        "--json", str(j)], capture_output=True, text=True)
    d = json.loads(j.read_text()) if j.exists() else {}
    return {"exit": r.returncode, "verdict": d.get("verdict"), "warnings": d.get("warnings", []),
            "reasons": d.get("reasons", [])}


def load(path: Path):
    curves = defaultdict(lambda: ([], []))
    with path.open() as f:
        for r in csv.DictReader(f):
            k = (int(r["temperature_C"]), int(r["pressure_Pa"]))
            curves[k][0].append(float(r["time_s"]))
            curves[k][1].append(float(r["thickness_um"]))
    return {k: (np.array(v[0]), np.array(v[1])) for k, v in sorted(curves.items())}


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=REPO).stdout.strip() or None
    except OSError:
        return None


# ----------------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=HERE / "data/einarsson2008_fig3.csv")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-loo", action="store_true", help="skip leave-one-curve-out cross-validation")
    a = ap.parse_args(argv)
    t_start = time.time()
    a.out.mkdir(parents=True, exist_ok=True)
    curves = load(a.data)
    log = io.StringIO()

    def say(s=""):
        print(s)
        log.write(s + "\n")

    # 1. Known answer: the stretched model at k = 1 is the exponential model.
    tt = np.linspace(0, 600, 61)
    ident = float(np.max(np.abs(h_stretched(tt, 0.05, 120.0, 1.0) - h_exponential(tt, 0.05, 120.0))))
    assert ident < 1e-9, ident
    say(f"check: stretched(k=1) - exponential, max |diff| = {ident:.1e} um (must be < 1e-9)")

    # 2. Per-curve fits.
    per = {}
    tmp = Path("/tmp/kinetics-skillfit")
    tmp.mkdir(exist_ok=True)
    say("\nper-curve fits (RMSE in um; dAICc > 10 = strong preference)")
    say(f"{'T C':>5} {'P Pa':>5} {'H_end':>6} | {'exp beta':>8} {'tau s':>6} {'rmse':>6} | "
        f"{'str beta':>8} {'lam s':>6} {'k':>5} {'+-':>4} {'rmse':>6} | {'dAICc exp-str':>13} | skill script")
    n_k_below_1 = 0
    for (T, P), (t, h) in curves.items():
        f = fit_curve(t, h)
        f["skill_fit"] = skill_verdict(t, h, tmp, f"{T}C_{P}Pa")
        f["H_end_um"] = float(h[-1])
        f["t_end_s"] = float(t[-1])
        per[f"{T}C_{P}Pa"] = f
        e, s = f["exponential"], f["stretched"]
        d = e["aicc"] - s["aicc"]
        n_k_below_1 += int(s["k"] + 2 * s["se"][2] < 1.0)
        sk = f["skill_fit"]
        flag = (sk["verdict"] or "?") + ("; warns: " + " | ".join(w.split(" (")[0][:48] for w in sk["warnings"])
                                         if sk["warnings"] else "")
        say(f"{T:5d} {P:5d} {h[-1]:6.2f} | {e['beta']:8.4f} {e['tau']:6.1f} {e['rmse']:6.3f} | "
            f"{s['beta']:8.4f} {s['lam']:6.1f} {s['k']:5.2f} {s['se'][2]:4.2f} {s['rmse']:6.3f} | {d:13.1f} | {flag}")
    ks = np.array([v["stretched"]["k"] for v in per.values()])
    d_aicc = np.array([v["exponential"]["aicc"] - v["stretched"]["aicc"] for v in per.values()])
    rm_ratio = np.array([v["exponential"]["rmse"] / v["stretched"]["rmse"] for v in per.values()])
    say(f"\nstretched shape k: median {np.median(ks):.2f}, range {ks.min():.2f} to {ks.max():.2f}; "
        f"{n_k_below_1} of {len(ks)} curves have k + 2 se < 1")
    say(f"AICc preference for stretched over exponential: median {np.median(d_aicc):.0f}, "
        f"min {d_aicc.min():.0f}; RMSE ratio exp/stretched median {np.median(rm_ratio):.1f}")

    # 3. Global model.
    per_tp = {(T, P): per[f"{T}C_{P}Pa"]["stretched"] for (T, P) in curves}
    theta, se = fit_global(per_tp)
    rmse, n = points_rmse(theta, curves)
    say(f"\nglobal model ({len(theta)} parameters fitted to {len(curves)} curves' stretched parameters; "
        f"{n} points): RMSE on the points {rmse:.3f} um")
    for nm, u, v, s_ in zip(GLOBAL_NAMES, GLOBAL_UNITS, theta, se):
        say(f"  {nm:<10} {v:10.4g} +/- {s_:.2g} {u}")
    for Tc in (750, 775, 800, 825):
        say(f"  P_c({Tc} C) = {p_c(theta, Tc):.0f} Pa (lifetime cliff)")
    # run-to-run scatter: per-curve stretched parameters relative to the global model
    dev = []
    for (T, P), _ in curves.items():
        s = per[f"{T}C_{P}Pa"]["stretched"]
        b, l, k = global_params(theta, T, P)
        dev.append((math.log(s["beta"] / b), math.log(s["lam"] / l), s["k"] - float(k)))
    dev = np.array(dev)
    scatter = {"sd_log_beta": float(dev[:, 0].std(ddof=1)), "sd_log_lam": float(dev[:, 1].std(ddof=1)),
               "sd_k": float(dev[:, 2].std(ddof=1)), "corr": np.corrcoef(dev.T).round(3).tolist()}
    say(f"  curve-to-curve scatter about the global model: sd(ln beta) {scatter['sd_log_beta']:.2f}, "
        f"sd(ln lam) {scatter['sd_log_lam']:.2f}, sd(k) {scatter['sd_k']:.2f}")

    # final heights: global model vs data
    hf_err = []
    for (T, P), (t, h) in curves.items():
        hf_err.append(math.log(float(global_height(theta, T, P, t[-1])) / h[-1]))
    hf_err = np.array(hf_err)
    say(f"  final height, global model vs data (in-sample): median |error| "
        f"{np.median(np.abs(np.expm1(hf_err))) * 100:.0f} %, worst {np.max(np.abs(np.expm1(hf_err))) * 100:.0f} %")

    # 4. Leave-one-curve-out cross-validation of the global model (predicting an unseen recipe).
    loo = {}
    if not a.no_loo:
        errs = []
        for key in curves:
            th_k, _ = fit_global(per_tp, exclude=key)
            t, h = curves[key]
            pred = float(global_height(th_k, key[0], key[1], t[-1]))
            errs.append(pred / h[-1] - 1.0)
            loo[f"{key[0]}C_{key[1]}Pa"] = {"pred_H_end_um": pred, "H_end_um": float(h[-1]),
                                            "rel_error": pred / h[-1] - 1.0}
        errs = np.array(errs)
        say(f"\nleave-one-curve-out: final height of an unseen recipe predicted with median |error| "
            f"{np.median(np.abs(errs)) * 100:.0f} % (IQR {np.percentile(np.abs(errs), 25) * 100:.0f} to "
            f"{np.percentile(np.abs(errs), 75) * 100:.0f} %, worst {np.max(np.abs(errs)) * 100:.0f} %)")
        # Baseline: nearest measured recipe (same T, nearest P) as the prediction
        base = []
        for key in curves:
            same = [k2 for k2 in curves if k2[0] == key[0] and k2 != key]
            near = min(same, key=lambda k2: abs(math.log(k2[1] / key[1])))
            base.append(curves[near][1][-1] / curves[key][1][-1] - 1.0)
        base = np.array(base)
        say(f"  baseline (nearest measured pressure at the same temperature): median |error| "
            f"{np.median(np.abs(base)) * 100:.0f} %")
        loo["summary"] = {"median_abs_rel_error": float(np.median(np.abs(errs))),
                          "iqr_abs_rel_error": [float(np.percentile(np.abs(errs), 25)),
                                                float(np.percentile(np.abs(errs), 75))],
                          "max_abs_rel_error": float(np.max(np.abs(errs))),
                          "baseline_nearest_pressure_median_abs_rel_error": float(np.median(np.abs(base)))}

    # 5. Figure.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 4, figsize=(15, 7.2), dpi=110, gridspec_kw={"height_ratios": [3, 1.3]})
    cmap = plt.get_cmap("viridis")
    for j, Tc in enumerate((750, 775, 800, 825)):
        ax, axr = axs[0, j], axs[1, j]
        keys = [k for k in curves if k[0] == Tc]
        for i, key in enumerate(sorted(keys, key=lambda k: k[1])):
            col = cmap(i / max(len(keys) - 1, 1))
            t, h = curves[key]
            s = per[f"{key[0]}C_{key[1]}Pa"]["stretched"]
            e = per[f"{key[0]}C_{key[1]}Pa"]["exponential"]
            tt = np.linspace(0, 600, 300)
            ax.plot(t, h, "o", ms=2.6, color=col, alpha=0.8)
            ax.plot(tt, h_stretched(tt, s["beta"], s["lam"], s["k"]), "-", lw=1.2, color=col,
                    label=f"{key[1]} Pa, k={s['k']:.2f}")
            ax.plot(tt, global_height(theta, Tc, key[1], tt), ":", lw=1.0, color=col)
            axr.plot(t, h - h_exponential(t, e["beta"], e["tau"]), "-", lw=0.9, color=col)
            axr.plot(t, h - h_stretched(t, s["beta"], s["lam"], s["k"]), "--", lw=0.9, color=col)
        ax.set_title(f"{Tc} °C", fontsize=10)
        ax.set_xlabel("growth time (s)")
        ax.legend(fontsize=6.5, frameon=False, loc="upper left")
        axr.axhline(0, color="0.6", lw=0.6)
        axr.set_xlabel("growth time (s)")
        axr.set_ylim(-0.45, 0.45)
        if j == 0:
            ax.set_ylabel("forest height (µm)")
            axr.set_ylabel("residual (µm)\nsolid: exponential\ndashed: stretched", fontsize=8)
    fig.suptitle("Simulation (fits) on published data: points = Einarsson et al., Carbon 46, 923 (2008), Fig. 3; "
                 "solid = per-curve stretched fit; dotted = global model", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(a.out / "fits.png")
    plt.close(fig)

    result = {
        "question": "Can a kinetic model with catalyst termination, fitted to published in-situ growth curves, "
                    "serve as the closed loop's prior and simulated instrument, and how does growth end?",
        "data": {"file": str(a.data.relative_to(REPO)), "sha256": hashlib.sha256(a.data.read_bytes()).hexdigest(),
                 "source": "Einarsson et al., Carbon 46, 923 (2008), doi:10.1016/j.carbon.2008.02.021, Fig. 3 "
                           "(arXiv:0708.1682v2)", "curves": len(curves), "points": n},
        "check_stretched_k1_equals_exponential_max_abs_um": ident,
        "per_curve": per,
        "stretched_k_summary": {"median": float(np.median(ks)), "min": float(ks.min()), "max": float(ks.max()),
                                "n_k_plus_2se_below_1": n_k_below_1, "n": len(ks)},
        "aicc_exp_minus_stretched": {"median": float(np.median(d_aicc)), "min": float(d_aicc.min())},
        "global_model": {"T_ref_C": T_REF, "names": GLOBAL_NAMES, "units": GLOBAL_UNITS,
                         "theta": theta.tolist(), "se": se.tolist(), "rmse_um": rmse,
                         "P_c_Pa": {str(Tc): float(p_c(theta, Tc)) for Tc in (750, 775, 800, 825)},
                         "scatter": scatter,
                         "in_sample_final_height_median_abs_rel_error": float(np.median(np.abs(np.expm1(hf_err))))},
        "leave_one_curve_out": loo,
        "validation": "not validated: fitted to one group's alcohol-CVD SWCNT data (2008); no measurement from "
                      "this instrument exists yet",
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "commit": git_commit(), "command": "python simulation/growth-kinetics/kinetics.py",
        "run_time_s": round(time.time() - t_start, 1),
    }
    (a.out / "kinetics.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    (a.out / "kinetics.txt").write_text(log.getvalue())
    say(f"\nwrote {a.out / 'kinetics.json'}, kinetics.txt, fits.png in {time.time() - t_start:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
