"""Fast 1-D column of folds (uniaxial strain) with the same material routine as explicit.py.

Each element is one fold's worth of height (the material length that sets the force oscillation
period); with zero Poisson ratios every point of a pillar compressed by a punch wider than it is in
uniaxial strain, so this chain is the pillar test without the 2-D bookkeeping. The whole time loop is
compiled (numba), which makes calibration and cyclic runs take seconds. explicit.py's axisymmetric
pillar gives the same answer (checked in cases/calibrate.py, test "chain_vs_2d").
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit

from .explicit import ForestParams, _material


@njit(cache=True)
def _run(z0, rho, CA, CB, sS, ge, gs, e_peak, g_min_post, e_soft_end, Kd, cd, pd, eta, d_hist,
         dt, alpha, kpen, contact, out_every, propagate, snap_every, linear, Kz):
    N = z0.shape[0] - 1
    n_steps = d_hist.shape[0]
    z = z0.copy()
    zold = z0.copy()
    v = np.zeros(N + 1)
    m = np.zeros(N + 1)
    for i in range(N):
        h = z0[i + 1] - z0[i]
        m[i] += 0.5 * rho[i] * h
        m[i + 1] += 0.5 * rho[i] * h
    sA = np.zeros((N, 4))
    eT = np.zeros((N, 4))
    ev = np.zeros(N)
    kap = np.zeros(N)
    emax = np.zeros(N)
    sig = np.zeros(N)
    f = np.zeros(N + 1)
    de = np.zeros(4)
    out4 = np.zeros(4)
    n_out = n_steps // out_every + 2
    D = np.zeros(n_out)
    F = np.zeros(n_out)
    KE = np.zeros(n_out)
    n_snap = n_steps // snap_every + 2 if snap_every > 0 else 1
    snaps_e = np.zeros((n_snap, N))
    snaps_ev = np.zeros((n_snap, N))
    snaps_t = np.zeros((n_snap, 2))
    k_out = 0
    k_snap = 0
    H0 = z0[N]
    nb = np.zeros(N, np.int64)
    for step in range(n_steps):
        d = d_hist[step]
        # accelerations from forces at the current state
        for i in range(1, N + 1):
            a = (f[i] - alpha * m[i] * v[i]) / m[i]
            v[i] += dt * a
        v[0] = 0.0
        for i in range(N + 1):
            zold[i] = z[i]
        for i in range(1, N + 1):
            z[i] += dt * v[i]
        punch = H0 - d
        if not contact:
            z[N] = punch
        # internal forces
        for i in range(N + 1):
            f[i] = 0.0
        for i in range(N):
            # strain increment from the change of element length (log strain)
            l_new = z[i + 1] - z[i]
            l_old = zold[i + 1] - zold[i]
            de[0] = 0.0
            de[1] = math.log(l_new / l_old) if l_old > 0 else 0.0
            de[2] = 0.0
            de[3] = 0.0
            nbi = nb[i] if propagate else 0
            ev[i], kap[i], emax[i], _kt = _material(de, sA[i], eT[i], ev[i], kap[i], emax[i], CA[i], CB[i],
                                                    sS[i], 1.0, 1.0, Kz, ge, gs, e_peak, g_min_post, e_soft_end,
                                                    Kd, cd, pd, eta, dt, linear, out4, nbi)
            s = out4[1]
            sig[i] = s
            # nodal force = -(internal force): an element in compression (s < 0) pushes its upper
            # node up and its lower node down
            f[i + 1] -= s
            f[i] += s
        if propagate:
            for i in range(N):
                nb[i] = 0
                if i > 0 and emax[i - 1] > e_peak:
                    nb[i] = 1
                if i < N - 1 and emax[i + 1] > e_peak:
                    nb[i] = 1
        Fp = 0.0
        if contact:
            pen = z[N] - punch
            if pen > 0:
                Fp = kpen * pen
                f[N] -= Fp
        else:
            Fp = sig[N - 1] * -1.0
        if step % out_every == 0 or step == n_steps - 1:
            D[k_out] = d
            F[k_out] = Fp
            ke = 0.0
            for i in range(N + 1):
                ke += 0.5 * m[i] * v[i] * v[i]
            KE[k_out] = ke
            k_out += 1
        if snap_every > 0 and (step % snap_every == 0):
            for i in range(N):
                snaps_e[k_snap, i] = math.log((z[i + 1] - z[i]) / (z0[i + 1] - z0[i]))
                snaps_ev[k_snap, i] = emax[i]
            snaps_t[k_snap, 0] = d
            snaps_t[k_snap, 1] = Fp
            k_snap += 1
    return D[:k_out], F[:k_out], KE[:k_out], snaps_e[:k_snap], snaps_ev[:k_snap], snaps_t[:k_snap], ev, emax, sig, z


def run(params: ForestParams, H: float, n_el: int, strain_path, ratio: float = 1.0, rho_fn=None,
        transits: float = 1500.0, xi: float = 0.5, eta_frac: float = 0.02, beta: float = 10.0,
        contact: bool = True, n_out: int = 1500, n_snaps: int = 0, cfl: float = 0.5):
    """Compress a pillar along a strain path (s in [0, 1] -> nominal strain).

    ratio: top-to-base density ratio of a linear profile (rho_fn overrides it; both are relative to
    params.rho_ref at mid-height). Returns a dict with nominal strain, nominal stress (Pa) and more.
    """
    z0 = np.linspace(0.0, H, n_el + 1)
    zc = 0.5 * (z0[1:] + z0[:-1])
    if rho_fn is None:
        rel = 1 + (ratio - 1) * zc / H
        rel = rel / (1 + (ratio - 1) * 0.5)
    else:
        rel = rho_fn(zc)
    rho = params.rho_ref * rel
    sE = rel ** params.nE
    sS = rel ** params.nS
    CA = np.stack([params.EA_t * sE, params.EA_z * sE, params.EA_t * sE, params.GA * sE], axis=1)
    CB = np.stack([params.EB_t * sE, params.EB_z * sE, params.EB_t * sE, params.GB * sE], axis=1)
    c = np.sqrt((params.EA_z + params.EB_z) * sE.max() / rho.min())
    h = H / n_el
    T = transits * H / np.sqrt((params.EA_z + params.EB_z) / params.rho_ref)
    kt_max = (params.EA_z + params.EB_z) * sE.max()
    # contact spring per unit area: beta times the top element's axial stiffness per area
    kpen = beta * (params.EA_z + params.EB_z) * sE[-1] / h
    m_top = 0.5 * rho[-1] * h
    dt = cfl * min(h / c, 2.0 / math.sqrt(kpen / m_top) if contact else 1e9)
    # densification stiffens network B: allow for it with a margin (checked by energy balance)
    if params.Kd > 0:
        kd_tan = params.Kd * params.pd * 2.0 ** (params.pd - 1.0) * sS.max()
        dt = min(dt, cfl * h / math.sqrt((kt_max + kd_tan) / rho.min()))
    n_steps = int(math.ceil(T / dt))
    s = (np.arange(n_steps) + 1) / n_steps
    d_hist = H * np.array([strain_path(x) for x in s])
    rate = np.abs(np.diff(np.concatenate([[0.0], d_hist]))).sum() / H / T
    # overstress viscosity: eta_frac of the initial yield strength at the mean test strain rate
    eta = eta_frac * params.g_s[0] / max(rate, 1e-12)
    omega1 = 0.5 * np.pi * np.sqrt((params.EA_z + params.EB_z) / params.rho_ref) / H
    alpha = 2 * xi * omega1
    ge, gs = params.as_arrays()
    out_every = max(1, n_steps // n_out)
    snap_every = max(1, n_steps // n_snaps) if n_snaps else 0
    D, F, KE, se, sev, st, ev, emax, sig, zf = _run(z0, rho, CA, CB, sS, ge, gs, params.e_peak, params.g_min_post,
                                                params.e_soft_end, params.Kd, params.cd, params.pd, eta, d_hist,
                                                dt, alpha, kpen, contact, out_every, params.propagate, snap_every,
                                                bool(params.linear), 1.0 / params.r_ten ** 2)
    if not (np.all(np.isfinite(F)) and np.all(np.isfinite(zf))):
        raise FloatingPointError("chain1d: non-finite state (unstable time step or inverted element)")
    return {"strain": D / H, "stress": F, "KE": KE, "snap_strain": se, "snap_emax": sev, "snap_t": st,
            "z": zc, "rel_density": rel, "ev": ev, "emax": emax, "sig": sig, "n_steps": n_steps, "dt": dt,
            "T": T, "eta": eta,
            # height change at the end of the path (after any hold at zero load), as nominal strain
            "final_strain": float(1.0 - (zf[-1] - zf[0]) / H)}
