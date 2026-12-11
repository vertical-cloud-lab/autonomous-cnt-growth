"""Uniform compression of a forest pillar (a punch wider than the pillar), on the explicit solver.

The pillar is one axisymmetric element wide and N elements tall, so every material point is in
uniaxial strain (zero Poisson ratios): this is the 1-D column of folds in which sequential buckling
develops (Hutchens et al. 2011; the spring chains of Fraternali et al. 2011 are its discrete form).
The element height is the height one fold consumes (a material length; see README, section 3).
Nominal stress is force over the pillar's area; nominal strain is punch travel over height.
"""
from __future__ import annotations

import numpy as np

from . import explicit as X
from . import mesh as M


def density_profile(H: float, ratio_top_to_base: float, shape: str = "linear"):
    """rho(z)/rho_ref with rho_ref at mid-height: base lowest when ratio > 1 (Thevamaran 2015, SI)."""
    r = ratio_top_to_base

    def f(z):
        s = np.clip(z / H, 0, 1)
        if shape == "linear":
            v = 1 + (r - 1) * s
        else:  # "top-flat": rises over the lower two thirds, flat above (15 % H2 profile)
            v = 1 + (r - 1) * np.minimum(s / (2 / 3), 1)
        mid = 1 + (r - 1) * 0.5 if shape == "linear" else 1 + (r - 1) * 0.75
        return v / mid

    return f


def _pillar(H: float, n_el: int, R: float) -> M.Mesh:
    m = M.structured(np.array([0.0, R]), np.linspace(0, H, n_el + 1), axisym=True)
    m.sets["punch"] = m.sets["top"]
    m.sets["free_top"] = np.array([], int)
    return m


def compress(params: X.ForestParams, H: float, n_el: int, strain_path, ratio: float = 1.0,
             shape: str = "linear", transits: float = 1500.0, xi: float = 0.5, eta_frac: float = 0.02,
             n_out: int = 600, snaps: int | None = None, R: float = 0.5e-3, contact: bool = True,
             rho_fn=None):
    """Run a strain path (callable s in [0, 1] -> nominal strain) on a pillar.

    contact=True: the punch only pushes (penalty contact), so the pillar recovers freely on unloading.
    eta_frac: overstress at the simulated strain rate as a fraction of the reference strength.
    Returns (nominal strain, nominal stress (Pa, compression positive), result).
    """
    m = _pillar(H, n_el, R)
    rho_fn = rho_fn if rho_fn is not None else (density_profile(H, ratio, shape) if ratio != 1.0 else None)
    rho_of_z = None if rho_fn is None else (lambda z: params.rho_ref * rho_fn(z))
    c = np.sqrt((params.EA_z + params.EB_z) / params.rho)
    T = transits * H / c
    # strain-rate scale for the overstress viscosity
    s = np.linspace(0, 1, 2001)
    path = np.array([strain_path(x) for x in s])
    rate = np.abs(np.diff(path)).sum() / T
    g_ref = params.g_s[0]
    p = X.ForestParams(**{**params.__dict__})
    p.eta = eta_frac * g_ref / max(rate, 1e-12)
    ind = X.Indenter("flat_penalty", a=R * 1.0001, beta=200.0) if contact else X.Indenter("flat", a=R * 1.0001)
    res = X.run(m, p, lambda x: H * strain_path(x), ind, rho_of_z=rho_of_z, n_out=n_out, xi=xi,
                T_total=T, snap_every=snaps)
    A0 = np.pi * R ** 2
    return np.array(res.delta) / H, np.array(res.F) / A0, res, m


def loop_metrics(eps: np.ndarray, sig: np.ndarray):
    """Energy input on loading, energy returned on unloading, dissipated fraction, residual strain."""
    k = int(np.argmax(eps))
    w_in = np.trapezoid(sig[:k + 1], eps[:k + 1])
    w_out = -np.trapezoid(sig[k:], eps[k:])
    # residual strain: where the unloading branch reaches zero stress
    un_e, un_s = eps[k:], sig[k:]
    z = np.where(un_s <= 1e-3 * sig.max())[0]
    res = float(un_e[z[0]]) if len(z) else float(un_e[-1])
    return {"max_strain": float(eps[k]), "W_in_J_per_m3": float(w_in), "W_returned_J_per_m3": float(w_out),
            "dissipated_J_per_m3": float(w_in - w_out), "dissipated_fraction": float((w_in - w_out) / w_in),
            "residual_strain": res, "recovery_fraction": float((eps[k] - res) / eps[k])}
