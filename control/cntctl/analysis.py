"""Derived quantities for the run record's `results` stream, in pure Python (no numpy on the
instrument computer's critical path). The full fit with refusal rules is the simulation skill's
growth_kinetics_fit.py; this is the quick in-run version.
"""
from __future__ import annotations

import math

CNT_WALL_DENSITY_MG_PER_CM3 = (1800.0, 200.0)   # placeholder skeletal density of multiwall CNTs, with sigma


def fit_growth(t_min: list[float], h_um: list[float]) -> dict:
    """Fit H = beta*tau*(1 - exp(-(t - t0)/tau)) with t0 = first time H rises above 3 sigma (1 um
    sensor) of zero. beta is linear for fixed tau, so tau is found by golden-section search on SSE."""
    pts = [(t, h) for t, h in zip(t_min, h_um)]
    if len(pts) < 8:
        return {"ok": False, "why": "fewer than 8 points"}
    onset = next((t for t, h in pts if h > 3.0), None)
    if onset is None:
        return {"ok": False, "why": "no growth seen"}
    t0 = max(onset - 0.1, pts[0][0])
    data = [(t - t0, h) for t, h in pts if t >= t0]

    def solve(tau: float) -> tuple[float, float]:
        g = [tau * (1 - math.exp(-dt / tau)) for dt, _ in data]
        sgg = sum(x * x for x in g)
        beta = sum(x * h for x, (_, h) in zip(g, data)) / sgg if sgg > 0 else 0.0
        sse = sum((h - beta * x) ** 2 for x, (_, h) in zip(g, data))
        return beta, sse

    lo, hi = math.log(0.2), math.log(500.0)
    phi = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - phi * (b - a), a + phi * (b - a)
    for _ in range(80):
        if solve(math.exp(c))[1] < solve(math.exp(d))[1]:
            b, d = d, c
            c = b - phi * (b - a)
        else:
            a, c = c, d
            d = a + phi * (b - a)
    tau = math.exp((a + b) / 2)
    beta, sse = solve(tau)
    span = data[-1][0] - data[0][0]
    return {"ok": True, "beta_um_per_min": beta, "tau_min": tau, "t0_min": t0,
            "rmse_um": math.sqrt(sse / max(len(data) - 2, 1)),
            "tau_resolved": tau < span, "note": "" if tau < span else "tau longer than the observed span: only the initial rate is determined"}


def linear_slope(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx if sxx > 0 else float("nan")


def unloading_stiffness(depth: list[float], force: list[float]) -> float:
    """Slope of the top 30 % of the unloading branch (mN/um)."""
    k = max(range(len(force)), key=lambda i: force[i])
    d_un, f_un = depth[k:], force[k:]
    fmax = f_un[0]
    sel = [(d, f) for d, f in zip(d_un, f_un) if f >= 0.7 * fmax]
    if len(sel) < 3:
        return float("nan")
    return linear_slope([d for d, _ in sel], [f for _, f in sel])


def mean_sd(xs: list[float]) -> tuple[float, float]:
    xs = [x for x in xs if math.isfinite(x)]
    if not xs:
        return float("nan"), float("nan")
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) if len(xs) > 1 else 0.0
    return m, sd


def density_and_porosity(mass_mg: float, mass_sigma: float, substrate_mg: float, substrate_sigma: float,
                         area_cm2: float, height_um: float, height_sigma: float) -> dict:
    m_a = (mass_mg - substrate_mg) / area_cm2
    s_ma = math.hypot(mass_sigma, substrate_sigma) / area_cm2
    h_cm = height_um * 1e-4
    rho = m_a / h_cm if h_cm > 0 else float("nan")
    s_rho = abs(rho) * math.hypot(s_ma / m_a if m_a else 0.0, height_sigma / height_um if height_um else 0.0)
    rw, srw = CNT_WALL_DENSITY_MG_PER_CM3
    por = 1 - rho / rw
    s_por = abs(rho / rw) * math.hypot(s_rho / rho if rho else 0.0, srw / rw)
    return {"areal_mass_mg_per_cm2": m_a, "areal_mass_mg_per_cm2_sigma": s_ma,
            "density_mg_per_cm3": rho, "density_mg_per_cm3_sigma": s_rho,
            "porosity_fraction": por, "porosity_fraction_sigma": s_por}
