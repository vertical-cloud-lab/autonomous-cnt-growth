#!/usr/bin/env python3
"""Fit the growth-decay model to CNT forest height versus time, or refuse to.

Model (Futaba et al., PRL 95, 056104 (2005); explicit form as in Einarsson et al., arXiv:0708.1682):

    H(t) = beta * tau * (1 - exp(-(t - t0) / tau))   for t > t0, else 0

beta is the initial growth rate, tau the catalyst lifetime (time constant), beta * tau the height the
forest would reach if it grew forever, and t0 an optional onset (incubation) time (--onset).

The fit is refused (exit code 2) when the data cannot determine the parameters:
  - fewer points than --min-points, or fewer than 4 degrees of freedom;
  - tau longer than the observed time span (no saturation seen: only the initial rate is known;
    extend the run or fit a line) or shorter than the median sampling interval (the decay was not
    resolved);
  - the fit fails or its covariance cannot be estimated.
It warns (exit code 0) when a parameter's relative standard error is above --max-rse, when the
residual signs show a systematic pattern (runs test), and when a model with an abrupt stop of growth
at t_stop (Meshot and Hart, APL 92, 113107 (2008): decay models fit the growth phase but miss the
abrupt stop) fits much better (AICc lower by more than 10). A warning means: compare models before
drawing a conclusion. A good fit is not proof of the mechanism.

Usage:
  python growth_kinetics_fit.py run.csv --t-col time_min --h-col height_um [--sigma-col sd_um]
      [--onset] [--json fit.json] [--plot fit.png]

Needs numpy and scipy (matplotlib only for --plot). Units are whatever the columns hold; the labels
are taken from the column-name suffix (time_min -> min) unless --t-unit/--h-unit are given.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy import optimize, stats


def model(t, beta, tau, t0=0.0):
    dt = np.clip(np.asarray(t, dtype=float) - t0, 0.0, None)
    return beta * tau * (1.0 - np.exp(-dt / tau))


def read_columns(path: Path, cols: list[str | None]) -> list[np.ndarray | None]:
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in cols if c and c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"error: column(s) {missing} not in {path} (has {reader.fieldnames})")
        rows = [r for r in reader if any(v.strip() for v in r.values() if v)]
    out = []
    for c in cols:
        if c is None:
            out.append(None)
            continue
        vals = []
        for i, r in enumerate(rows, start=2):
            try:
                vals.append(float(r[c]))
            except (TypeError, ValueError):
                raise SystemExit(f"error: {path}:{i}: column {c!r} is not a number: {r[c]!r}")
        out.append(np.array(vals))
    return out


def runs_test_z(residuals: np.ndarray) -> float:
    """Wald-Wolfowitz runs test on residual signs; strongly negative z = too few runs = systematic."""
    s = np.sign(residuals[residuals != 0])
    n_pos, n_neg = int((s > 0).sum()), int((s < 0).sum())
    if n_pos == 0 or n_neg == 0:
        return -math.inf
    runs = 1 + int((s[1:] != s[:-1]).sum())
    n = n_pos + n_neg
    mu = 2.0 * n_pos * n_neg / n + 1.0
    var = 2.0 * n_pos * n_neg * (2.0 * n_pos * n_neg - n) / (n ** 2 * (n - 1))
    return (runs - mu) / math.sqrt(var) if var > 0 else 0.0


def aicc(ssr: float, n: int, k: int) -> float:
    """Small-sample Akaike criterion for a least-squares fit (ssr weighted if sigma was given)."""
    return n * math.log(max(ssr, 1e-300) / n) + 2 * k + (2 * k * (k + 1) / (n - k - 1) if n - k - 1 > 0 else math.inf)


def fit_abrupt_stop(t, h, sd, onset: bool, p_decay):
    """Decay model that stops at t_stop and stays flat: grid over t_stop, fit the rest. Returns (ssr, t_stop, p)."""
    best = (math.inf, None, None)
    w = 1.0 / sd if sd is not None else 1.0
    lower = [0.0, 1e-12] + ([0.0] if onset else [])
    upper = [np.inf, np.inf] + ([float(t.max())] if onset else [])
    for ts in t[len(t) // 5: -1]:
        if onset:
            g = lambda tt, b, ta, t0, ts=ts: model(np.minimum(tt, ts), b, ta, t0)
        else:
            g = lambda tt, b, ta, ts=ts: model(np.minimum(tt, ts), b, ta)
        try:
            p, _ = optimize.curve_fit(g, t, h, p0=p_decay, sigma=sd, bounds=(lower, upper), maxfev=5000)
        except (RuntimeError, ValueError):
            continue
        ssr = float(np.sum(((h - g(t, *p)) * w) ** 2))
        if ssr < best[0]:
            best = (ssr, float(ts), p)
    return best


def unit_from(col: str) -> str:
    return col.rsplit("_", 1)[1] if "_" in col else "units"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--t-col", default="time_min")
    ap.add_argument("--h-col", default="height_um")
    ap.add_argument("--sigma-col", default=None, help="per-point standard deviation of height (weights the fit)")
    ap.add_argument("--t-unit", default=None)
    ap.add_argument("--h-unit", default=None)
    ap.add_argument("--onset", action="store_true", help="also fit an onset (incubation) time t0 >= 0")
    ap.add_argument("--min-points", type=int, default=6)
    ap.add_argument("--max-rse", type=float, default=0.30, help="warn above this relative standard error")
    ap.add_argument("--json", type=Path, default=None, help="write the result here (for provenance)")
    ap.add_argument("--plot", type=Path, default=None, help="write a data-and-fit plot here (needs matplotlib)")
    a = ap.parse_args(argv)

    t, h, sd = read_columns(a.csv, [a.t_col, a.h_col, a.sigma_col])
    order = np.argsort(t)
    t, h = t[order], h[order]
    sd = sd[order] if sd is not None else None
    tu, hu = a.t_unit or unit_from(a.t_col), a.h_unit or unit_from(a.h_col)
    names = ["beta", "tau"] + (["t0"] if a.onset else [])
    n, k = len(t), len(names)

    result: dict = {
        "input": str(a.csv), "input_sha256": hashlib.sha256(a.csv.read_bytes()).hexdigest(),
        "model": "H = beta*tau*(1 - exp(-(t - t0)/tau))" + ("" if a.onset else ", t0 = 0"),
        "units": {"t": tu, "H": hu, "beta": f"{hu}/{tu}", "tau": tu},
        "n_points": n, "versions": {"python": platform.python_version(), "numpy": np.__version__,
                                    "scipy": scipy.__version__},
        "verdict": None, "reasons": [], "warnings": [],
    }

    def finish(code: int) -> int:
        result["verdict"] = {0: "accepted", 2: "refused"}[code]
        print(f"verdict: {result['verdict'].upper()}")
        for r in result["reasons"]:
            print(f"  REFUSED: {r}")
        for w in result["warnings"]:
            print(f"  WARN: {w}")
        if a.json:
            a.json.write_text(json.dumps(result, indent=2) + "\n")
        return code

    if n < max(a.min_points, k + 4):
        result["reasons"].append(f"{n} points; need at least {max(a.min_points, k + 4)} for {k} parameters")
        return finish(2)
    if sd is not None and np.any(sd <= 0):
        raise SystemExit("error: every sigma must be positive")

    span = float(t.max() - t.min())
    dt_med = float(np.median(np.diff(t))) if n > 1 else 0.0
    # Starting guesses: initial slope from the first third, plateau from the last points.
    m = max(3, n // 3)
    slope0 = max(np.polyfit(t[:m], h[:m], 1)[0], 1e-12)
    plateau0 = max(float(np.max(h)), 1e-12)
    p0 = [slope0, max(plateau0 / slope0, dt_med or 1.0)] + ([float(t.min())] if a.onset else [])
    lower = [0.0, 1e-12] + ([0.0] if a.onset else [])
    upper = [np.inf, np.inf] + ([float(t.max())] if a.onset else [])
    f = (lambda tt, b, ta, t0: model(tt, b, ta, t0)) if a.onset else (lambda tt, b, ta: model(tt, b, ta))
    try:
        p, cov = optimize.curve_fit(f, t, h, p0=p0, sigma=sd, absolute_sigma=sd is not None,
                                    bounds=(lower, upper), maxfev=20000)
    except (RuntimeError, ValueError) as e:
        result["reasons"].append(f"fit failed: {e}")
        return finish(2)
    if not np.all(np.isfinite(cov)):
        result["reasons"].append("covariance could not be estimated (parameters not identifiable from these data)")
        return finish(2)

    se = np.sqrt(np.diag(cov))
    dof = n - k
    tq = stats.t.ppf(0.975, dof)
    resid = h - f(t, *p)
    ss_res, ss_tot = float(np.sum(resid ** 2)), float(np.sum((h - h.mean()) ** 2))
    beta, tau = float(p[0]), float(p[1])
    hmax = beta * tau
    hmax_se = math.sqrt(max(tau ** 2 * cov[0, 0] + beta ** 2 * cov[1, 1] + 2 * beta * tau * cov[0, 1], 0.0))
    z = runs_test_z(resid)

    result["parameters"] = {
        nm: {"value": float(v), "se": float(s), "ci95": [float(v - tq * s), float(v + tq * s)]}
        for nm, v, s in zip(names, p, se)
    }
    result["parameters"]["H_max = beta*tau"] = {"value": hmax, "se": hmax_se,
                                                "ci95": [hmax - tq * hmax_se, hmax + tq * hmax_se]}
    result["fit"] = {"dof": dof, "rmse": math.sqrt(ss_res / n), "r2": 1 - ss_res / ss_tot if ss_tot > 0 else None,
                     "residual_runs_z": z, "time_span": span, "median_dt": dt_med}

    units = {"beta": f"{hu}/{tu}", "tau": tu, "t0": tu, "H_max = beta*tau": hu}
    print(f"{a.csv}: {n} points, t from {t.min():g} to {t.max():g} {tu}")
    for nm, d in result["parameters"].items():
        print(f"  {nm:<17} {d['value']:.4g} +/- {d['se']:.2g} {units[nm]}   "
              f"(95% CI {d['ci95'][0]:.4g} to {d['ci95'][1]:.4g})")
    print(f"  RMSE {result['fit']['rmse']:.3g} {hu}, R^2 {result['fit']['r2']:.4f}, residual runs z {z:.2f}")

    if tau > span:
        result["reasons"].append(
            f"tau = {tau:.3g} {tu} is longer than the observed span ({span:.3g} {tu}): no saturation was seen, "
            "so only the initial rate is determined. Extend the run, or report a linear growth rate instead.")
    if dt_med > 0 and tau < dt_med:
        result["reasons"].append(
            f"tau = {tau:.3g} {tu} is shorter than the median sampling interval ({dt_med:.3g} {tu}): "
            "the decay was not resolved. Sample faster.")
    if result["reasons"]:
        return finish(2)

    for nm, v, s in zip(names, p, se):
        if v != 0 and s / abs(v) > a.max_rse:
            result["warnings"].append(f"{nm} relative standard error {s / abs(v):.0%} is above {a.max_rse:.0%}")
    if z < -2.0:
        result["warnings"].append(
            f"residual signs run in long blocks (runs test z = {z:.2f}): the model misses a systematic feature, "
            "such as an onset delay (try --onset) or an abrupt stop of growth. Compare models before using tau.")

    # Alternative: the same decay, stopped abruptly at t_stop.
    w = 1.0 / sd if sd is not None else 1.0
    ssr_decay = float(np.sum((resid * w) ** 2))
    ssr_stop, t_stop, p_stop = fit_abrupt_stop(t, h, sd, a.onset, list(p))
    d_aicc = aicc(ssr_decay, n, k) - aicc(ssr_stop, n, k + 1) if t_stop is not None else None
    result["abrupt_stop_model"] = None if t_stop is None else {
        "t_stop": t_stop, "parameters": dict(zip(names, map(float, p_stop))), "delta_aicc_vs_decay": d_aicc}
    if d_aicc is not None:
        print(f"  abrupt-stop model: t_stop {t_stop:.3g} {tu}, beta {p_stop[0]:.4g} {hu}/{tu}, tau {p_stop[1]:.4g} {tu}, "
              f"AICc better by {d_aicc:.1f}")
        if d_aicc > 10:
            result["warnings"].append(
                f"a decay that stops abruptly at t = {t_stop:.3g} {tu} fits much better (AICc lower by {d_aicc:.1f}); "
                "tau from the plain decay model is then not the catalyst lifetime. Check the in-situ rate curve.")

    if a.plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            result["warnings"].append("--plot needs matplotlib; no plot written")
        else:
            tt = np.linspace(min(0.0, float(t.min())), float(t.max()), 400)
            fig, ax = plt.subplots(figsize=(6, 4), dpi=150)
            ax.errorbar(t, h, yerr=sd, fmt="o", ms=4, color="0.2", label="data")
            ax.plot(tt, f(tt, *p), color="C0", label=f"fit: beta {beta:.3g} {hu}/{tu}, tau {tau:.3g} {tu}")
            ax.axhline(hmax, color="C0", ls=":", lw=1, label=f"beta*tau = {hmax:.3g} {hu}")
            ax.set_xlabel(f"time ({tu})")
            ax.set_ylabel(f"forest height ({hu})")
            ax.legend(frameon=False, fontsize=8)
            fig.tight_layout()
            fig.savefig(a.plot)
            print(f"  plot: {a.plot}")
    return finish(0)


if __name__ == "__main__":
    sys.exit(main())
