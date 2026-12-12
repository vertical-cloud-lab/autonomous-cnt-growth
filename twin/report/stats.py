"""Statistics for comparing two labs over seeds: Kaplan-Meier medians with censoring, factors with paired bootstrap
intervals, nearest-rank quantiles, and bands of a time series over seeds.

Ported from vertical-cloud-lab/byu-vcl, branch ``claude/twin-round6`` (read 2026-12-12):
``vertical-lab/twin/accel.py`` (``km_median``, ``_q``), ``like3b.py`` (``_ratio``) and ``like6.py`` (``factor``).
What changed: the factor takes plain arrays of (time, reached) per seed instead of byu-vcl's row dicts, so it works on
any quantity a CNT row records (days to within 1, 2 or 5 % of the true maximum, dollars to it, forests to it).

The convention is byu-vcl's: a factor is the conventional lab's median over the autonomous lab's, so a factor above 1
means the autonomous lab got there sooner (or cheaper).
"""
from __future__ import annotations

import math

import numpy as np


def km_median(t, reached) -> float:
    """Kaplan-Meier median of times with right-censoring (reached False = censored at that time).

    Returns inf if the survival curve stays above 0.5 (fewer than half the seeds got there), nan for no seeds."""
    t = np.asarray(t, float)
    e = np.asarray(reached, bool)
    if len(t) == 0:
        return float("nan")
    order = np.lexsort((~e, t))                 # events before censorings at the same time
    t, e = t[order], e[order]
    n = len(t)
    s = 1.0
    at_risk = n
    i = 0
    while i < n:
        tt = t[i]
        d = c = 0
        while i < n and t[i] == tt:
            d += int(e[i])
            c += int(not e[i])
            i += 1
        if d:
            s *= 1.0 - d / at_risk
            if s <= 0.5 + 1e-12:
                return float(tt)
        at_risk -= d + c
    return float("inf")


def km_curve(t, reached, grid):
    """Share of seeds that got there by each time in ``grid`` (1 - Kaplan-Meier survival), for plotting."""
    t = np.asarray(t, float)
    e = np.asarray(reached, bool)
    out = np.zeros(len(grid))
    if len(t) == 0:
        return out
    order = np.lexsort((~e, t))
    t, e = t[order], e[order]
    s, at_risk, i, n = 1.0, len(t), 0, len(t)
    steps = []                                   # (time, survival after it)
    while i < n:
        tt = t[i]
        d = c = 0
        while i < n and t[i] == tt:
            d += int(e[i])
            c += int(not e[i])
            i += 1
        if d:
            s *= 1.0 - d / at_risk
            steps.append((tt, s))
        at_risk -= d + c
    for k, g in enumerate(grid):
        sv = 1.0
        for tt, ss in steps:
            if tt <= g:
                sv = ss
            else:
                break
        out[k] = 1.0 - sv
    return out


def quantiles(x, qs):
    """Quantiles that tolerate infinities (nearest rank, no interpolation), as byu-vcl's ``accel._q``."""
    x = np.sort(np.asarray(x, float))
    if len(x) == 0:
        return [float("nan")] * len(qs)
    return [float(x[min(int(round(q * (len(x) - 1))), len(x) - 1)]) for q in qs]


def ratio(a, b) -> float:
    """a / b with byu-vcl's rules for medians that never came (inf): inf/inf is nan, x/inf is 0, inf/x is inf."""
    if not math.isfinite(a) and not math.isfinite(b):
        return float("nan")
    if not math.isfinite(b):
        return 0.0
    if not math.isfinite(a):
        return float("inf")
    return a / b if b > 0 else float("inf")


def factor(conv_t, conv_ok, auto_t, auto_ok, n_boot=2000, seed=0, min_seeds=12):
    """The conventional lab's Kaplan-Meier median over the autonomous lab's, on paired seeds.

    ``conv_t[i]`` and ``auto_t[i]`` belong to the same seed index (the same truth noise stream and the same
    stand-in or facility draws where the two labs share them). Returns None with fewer than ``min_seeds`` seeds
    (the lab's standard: never fewer than 12).

    Also returns: a bound when only one lab's median exists (">=" when the conventional lab never got there in
    half its seeds), a 95 % paired bootstrap interval (nearest rank, so an infinite draw stays one), the mean paired
    difference over the seeds where both got there, and in how many seeds each lab got there first (a seed where only
    one did counts for that one)."""
    xc, ec = np.asarray(conv_t, float), np.asarray(conv_ok, bool)
    xa, ea = np.asarray(auto_t, float), np.asarray(auto_ok, bool)
    n = len(xc)
    if n < min_seeds or len(xa) != n:
        return None
    mc, ma = km_median(xc, ec), km_median(xa, ea)
    f = ratio(mc, ma)
    bound = None
    if not math.isfinite(mc) and math.isfinite(ma):
        bound = ("lower", float(np.max(xc)) / ma)
    elif math.isfinite(mc) and not math.isfinite(ma):
        bound = ("upper", mc / float(np.max(xa)))
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        i = rng.integers(n, size=n)
        boots.append(ratio(km_median(xc[i], ec[i]), km_median(xa[i], ea[i])))
    b = np.array([v for v in boots if not math.isnan(v)])
    lo, hi = quantiles(b, [0.025, 0.975]) if len(b) else (float("nan"),) * 2
    both = ec & ea
    d = (xc - xa)[both]
    inf_c, inf_a = np.where(ec, xc, np.inf), np.where(ea, xa, np.inf)
    return dict(n=n, median_conv=mc, median_auto=ma, factor=f, bound=bound, lo=lo, hi=hi,
                hit_conv=int(ec.sum()), hit_auto=int(ea.sum()), n_both=int(both.sum()),
                diff_mean=float(d.mean()) if len(d) else None,
                diff_se=float(d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else None,
                auto_first=int(np.sum(inf_a < inf_c)), conv_first=int(np.sum(inf_c < inf_a)))


def fmt_factor(f: dict | None, unit="x") -> str:
    """'2.3x (1.8-3.1); 16/16 vs 9/16' in byu-vcl's style, or a bound ('>= 4.1x') when one median never came."""
    if f is None:
        return "too few seeds"
    tail = f"; {f['hit_auto']}/{f['n']} vs {f['hit_conv']}/{f['n']}"
    if f["bound"] is not None:
        kind, v = f["bound"]
        return (">= " if kind == "lower" else "<= ") + f"{v:.1f}{unit}" + tail
    if not math.isfinite(f["factor"]):
        return "neither lab in half the seeds" + tail
    lo = "inf" if not math.isfinite(f["lo"]) else f"{f['lo']:.1f}"
    hi = "inf" if not math.isfinite(f["hi"]) else f"{f['hi']:.1f}"
    return f"{f['factor']:.1f}{unit} ({lo}-{hi})" + tail


def band(curves, grid, qs=(0.25, 0.5, 0.75)):
    """Quantiles over seeds of step curves sampled on a common grid.

    ``curves`` is a list of (x, y) arrays per seed with x increasing; y holds its last value after the last x and is
    nan before the first x. Returns an array (len(qs), len(grid))."""
    Y = np.full((len(curves), len(grid)), np.nan)
    for k, (x, y) in enumerate(curves):
        x, y = np.asarray(x, float), np.asarray(y, float)
        if len(x) == 0:
            continue
        j = np.searchsorted(x, grid, side="right") - 1
        ok = j >= 0
        Y[k, ok] = y[j[ok]]
    out = np.full((len(qs), len(grid)), np.nan)
    for g in range(len(grid)):
        col = Y[:, g]
        col = col[np.isfinite(col)]
        if len(col) >= max(1, len(curves) // 2):
            out[:, g] = np.quantile(col, qs)
    return out
