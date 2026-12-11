#!/usr/bin/env python3
"""Carbon infiltration (CVI) of a vertically aligned CNT forest: model I of simulation/plan.md.

Question (Q-S3, SQ-07, SQ-34, REQ-312): does pyrolytic carbon from ethylene fill a forest uniformly
or skin first, at which temperatures, pressures, heights and densities, and what does the in-situ
balance (REQ-404) and reed (REQ-508) see while it happens?

Model (one dimension along the tubes, z = 0 at the substrate, z = H at the forest top):

* Structure. The forest is an array of parallel cylinders (CNTs) of initial outer radius r0 with
  tube length per unit volume n (from the forest density and the wall cross-section). Pyrocarbon
  thickens every tube by the same normal velocity, r = r0 + delta. Two arrangements bound the
  geometry: randomly placed, overlapping cylinders (Poisson; porosity exp(-n pi r^2), the
  fiber-overlap model of CVI, Currier 1990 and Tomadakis and Sotirchos) and an ordered hexagonal
  array (coatings touch at r = a/2 and the pores close at r = a/sqrt(3)). d(solid fraction)/dr =
  S_v, the surface area per volume, in both.
* Transport. Quasi-steady diffusion (the gas relaxes in H^2/D_eff, about 0.01 to 1 s, against
  minutes of densification) with a Bosanquet transition-regime diffusivity,
  1/D = 1/D_m + 1/D_K, D_K = (d_p/3) v_mean, d_p = 4 eps / S_v (mean pore chord), and
  D_eff = eps * g(eps) / (tau / D_m + tau_k / D_K) with g = ((eps - eps_p) / (1 - eps_p))^alpha (the percolation
  form of Tomadakis and Sotirchos; eps_p = alpha = 0 recovers straight parallel pores).
* Kinetics. First-order, irreversible deposition of each carbon-bearing species on the carbon
  surface, rate (mol species / m^2 s) = k_s,i(T) c_i, k_s Arrhenius about a reference temperature.
  No gas-phase reaction inside the forest (gas spends about H^2/D_eff there, 0.01 to 1 s; the
  gas arriving at the top carries whatever the preheater and boundary layer made of it).
* Boundaries. No flux into the substrate (z = 0); at the top, a boundary-layer conductance k_m =
  D_m / delta_BL in series with the half cell. After the top seals, the flat top keeps growing a
  film at k_s c (external deposition).

Numerics: cell-centered finite volumes (harmonic face conductances), one banded solve per species
per right-hand-side call, and scipy's adaptive RK45 for the tube radii. Checks against analytic
answers live in validate.py.

Units: SI. Times in s, lengths in m, densities in kg/m^3, mass per projected area in kg/m^2.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Callable

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import solve_banded

import gas_props as gp

M_C = 12.011e-3   # kg/mol


# --------------------------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------------------------
@dataclass
class Forest:
    H: float = 500e-6             # forest height, m
    d_out: float = 8e-9           # CNT outer diameter, m
    d_in: float = 4e-9            # CNT inner diameter, m
    rho_f: float = 20.0           # as-grown forest density, kg/m^3
    rho_wall: float = 2100.0      # density of the graphitic walls, kg/m^3
    arrangement: str = "random"   # "random" (overlapping Poisson cylinders) or "hex"
    tau: float = 1.0              # tortuosity factor along the tubes, bulk (molecular) diffusion
    tau_k: float | None = None    # tortuosity factor along the tubes, Knudsen diffusion (None: same as tau);
                                  # Ofori and Sotirchos 1996 Table I, parallel fibers: 0.541
    eps_p: float = 0.0            # percolation threshold of the pore space
    alpha: float = 0.0            # percolation exponent

    @property
    def m_line(self) -> float:
        """Mass per length of one tube, kg/m."""
        return self.rho_wall * math.pi / 4.0 * (self.d_out**2 - self.d_in**2)

    @property
    def n(self) -> float:
        """Tube length per unit volume (tubes crossing a unit area if straight), 1/m^2."""
        return self.rho_f / self.m_line

    @property
    def r0(self) -> float:
        return 0.5 * self.d_out

    @property
    def spacing(self) -> float:
        """Center-to-center spacing of an equivalent hexagonal array, m."""
        return math.sqrt(2.0 / (math.sqrt(3.0) * self.n))


@dataclass
class Kinetics:
    """Surface deposition rate (mol of species per m^2 s) = k_s(T) c_ref (c / c_ref)^order with
    k_s(T) = k_ref exp(-Ea/R (1/T - 1/T_ref)) in m/s and c_ref the concentration outside the forest,
    so k_s is the first-order-equivalent constant at the outside gas. order = 1 is linear."""
    k_ref: float
    Ea: float          # J/mol
    T_ref: float       # K
    order: float = 1.0

    def k(self, T):
        return self.k_ref * np.exp(-self.Ea / gp.R * (1.0 / np.asarray(T, dtype=float) - 1.0 / self.T_ref))


@dataclass
class Thermal:
    """Temperature drop across a forest heated from below in a cold-wall cell (the substrate is at
    Process.T): steady 1-D conduction through the forest, radiation and convection from its top.
    None (the default) means an isothermal forest, as in a hot-wall tube furnace."""
    k_forest: float = 2.0     # axial thermal conductivity of the as-grown forest, W/(m K)
    k_pyc: float = 6.0        # conductivity of pyrocarbon, applied to its volume fraction (parallel paths)
    emissivity: float = 0.95  # forest top (forests are near-black)
    T_wall: float = 300.0     # K, the water-cooled walls the top sees
    h: float = 0.0            # convective coefficient from the top to the gas, W/(m^2 K)
    T_gas: float = 300.0      # K


@dataclass
class Process:
    T: float = 1173.15                     # substrate (forest base) temperature, K
    P: float = gp.P_ATM                    # total pressure, Pa
    x: dict = field(default_factory=lambda: {"C2H4": 189.9 / 389.4, "AR": 199.5 / 389.4})
    kinetics: dict = field(default_factory=dict)   # species -> Kinetics
    delta_bl: float = 3e-3                 # boundary-layer thickness above the forest, m
    rho_pyc: float = 1900.0                # density of the deposit (pyrocarbon unless stated), kg/m^3
    M_dep: float = M_C                     # molar mass of the deposited atom, kg/mol (carbon; Si for checks)
    k_scale: float = 1.0                   # multiplies every k_s (uncertainty runs)
    thermal: Thermal | None = None         # None: isothermal forest (hot-wall furnace)


@dataclass
class Numerics:
    N: int = 100            # cells along the height
    grade: float = 20.0     # bottom cell size / top cell size (geometric grading toward the top)
    rtol: float = 1e-6
    atol_r: float = 1e-14   # m
    max_step: float = 60.0  # s
    t_end: float = 7200.0   # s
    n_out: int = 241        # stored output times (uniform in t)
    stop_at_seal: bool = False


def mesh(H: float, nm: Numerics) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Faces, centers and widths of cells graded geometrically so the top cell is `grade` times
    thinner than the bottom one (the skin forms at the top)."""
    N = nm.N
    if nm.grade == 1.0 or N == 1:
        w = np.full(N, H / N)
    else:
        q = nm.grade ** (-1.0 / (N - 1))          # ratio of neighboring widths (< 1)
        w = q ** np.arange(N)
        w *= H / w.sum()
    zf = np.concatenate([[0.0], np.cumsum(w)])
    zf[-1] = H
    zc = 0.5 * (zf[1:] + zf[:-1])
    return zf, zc, w


def r_top_face(r: np.ndarray, zc: np.ndarray, H: float) -> float:
    """Tube radius extrapolated linearly from the top two cell centers to the forest top."""
    if len(r) < 2:
        return float(r[-1])
    return float(r[-1] + (r[-1] - r[-2]) * (H - zc[-1]) / (zc[-1] - zc[-2]))


# --------------------------------------------------------------------------------------------
# Structure: porosity and surface area per volume against tube radius
# --------------------------------------------------------------------------------------------
def structure(f: Forest, r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (porosity, S_v [1/m]) for tube radius r (array)."""
    n = f.n
    if f.arrangement == "random":
        eps = np.exp(-n * math.pi * r**2)
        sv = 2.0 * math.pi * r * n * eps
        return eps, sv
    if f.arrangement == "currier":
        # Currier (1990) overlap model as used by Devlin et al. (1990): starts from the true pore
        # volume of non-overlapping fibers (eps0 = 1 - n pi r0^2) and decays as
        # eps = eps0 exp(-(S_v0/eps0) d - n pi d^2), d = r - r0. It equals the Poisson model's
        # functional form with the initial overlap removed; for forests (solid fraction of a few
        # percent) the two agree to a fraction of a percent.
        eps0 = 1.0 - n * math.pi * f.r0**2
        sv0 = 2.0 * math.pi * f.r0 * n
        d = np.maximum(r - f.r0, 0.0)
        eps = eps0 * np.exp(-(sv0 / eps0) * d - n * math.pi * d**2)
        sv = eps * (sv0 / eps0 + 2.0 * n * math.pi * d)
        return eps, sv
    if f.arrangement == "hex":
        a = f.spacing
        eps = np.empty_like(r)
        sv = np.empty_like(r)
        lo = r < 0.5 * a
        eps[lo] = 1.0 - n * math.pi * r[lo] ** 2
        sv[lo] = 2.0 * math.pi * r[lo] * n
        mid = (~lo) & (r < a / math.sqrt(3.0))
        if np.any(mid):
            rm = r[mid]
            th = np.arccos(np.clip(a / (2.0 * rm), -1.0, 1.0))
            lens = 2.0 * rm**2 * th - 0.5 * a * np.sqrt(np.maximum(4.0 * rm**2 - a**2, 0.0))
            eps[mid] = 1.0 - n * (math.pi * rm**2 - 3.0 * lens)
            sv[mid] = n * 2.0 * rm * (math.pi - 6.0 * th)
        hi = ~(lo | mid)
        eps[hi] = 0.0
        sv[hi] = 0.0
        return np.clip(eps, 0.0, 1.0), np.maximum(sv, 0.0)
    raise ValueError(f"unknown arrangement {f.arrangement}")


def r_closed(f: Forest) -> float:
    """Tube radius at which the pore space reaches the percolation threshold (closure)."""
    eps_c = max(f.eps_p, 1e-6)
    if f.arrangement == "random":
        return math.sqrt(-math.log(eps_c) / (f.n * math.pi))
    if f.arrangement == "currier":
        eps0 = 1.0 - f.n * math.pi * f.r0**2
        a, b = f.n * math.pi, 2.0 * math.pi * f.r0 * f.n / eps0
        L = -math.log(eps_c / eps0)               # a d^2 + b d = L
        return f.r0 + (-b + math.sqrt(b * b + 4 * a * L)) / (2 * a)
    # hex: bisection on eps(r) = eps_c between a/2 and a/sqrt(3)
    a = f.spacing
    lo, hi = 0.5 * a, a / math.sqrt(3.0)
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        e, _ = structure(f, np.array([mid]))
        lo, hi = (mid, hi) if e[0] > eps_c else (lo, mid)
    return 0.5 * (lo + hi)


def density(f: Forest, p: Process, r: np.ndarray) -> np.ndarray:
    """Local density of forest plus pyrocarbon, kg/m^3."""
    eps0, _ = structure(f, np.array([f.r0]))
    eps, _ = structure(f, r)
    return f.rho_f + p.rho_pyc * (eps0[0] - eps)


# --------------------------------------------------------------------------------------------
# Transport and kinetics
# --------------------------------------------------------------------------------------------
SIGMA_SB = 5.670374419e-8


def temperature_profile(f: Forest, p: Process, eps: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, float, float]:
    """Cell-center temperatures, the top temperature and the heat flux out of the top (W/m^2)."""
    if p.thermal is None:
        return np.full(len(eps), p.T), p.T, 0.0
    th = p.thermal
    eps0 = float(structure(f, np.array([f.r0]))[0][0])
    phi_pyc = np.clip(eps0 - eps, 0.0, 1.0)
    k = th.k_forest + th.k_pyc * phi_pyc
    res_cells = w / k
    r_tot = float(res_cells.sum())
    r_center = np.cumsum(res_cells) - 0.5 * res_cells

    def q_of(tt):
        return th.emissivity * SIGMA_SB * (tt**4 - th.T_wall**4) + th.h * (tt - th.T_gas)

    lo, hi = min(th.T_wall, th.T_gas), p.T
    for _ in range(60):                       # bisection on T_s - T_top - R q(T_top) = 0
        mid = 0.5 * (lo + hi)
        if p.T - mid - r_tot * q_of(mid) > 0:
            lo = mid
        else:
            hi = mid
    t_top = 0.5 * (lo + hi)
    q = q_of(t_top)
    return p.T - q * r_center, t_top, q


def d_eff(f: Forest, p: Process, sp: str, eps: np.ndarray, sv: np.ndarray, dm, T=None) -> np.ndarray:
    """Effective diffusivity along the forest (per unit total area), m^2/s. dm and T may be arrays."""
    with np.errstate(divide="ignore", invalid="ignore"):
        dp = np.where(sv > 0, 4.0 * eps / np.maximum(sv, 1e-300), 0.0)
    Tz = p.T if T is None else T
    dk = dp / 3.0 * np.sqrt(8.0 * gp.R * np.asarray(Tz) / (math.pi * gp.SPECIES[sp].M))
    tk = f.tau if f.tau_k is None else f.tau_k
    # Bosanquet with separate bulk and Knudsen tortuosity factors: D = 1 / (tau/D_m + tau_k/D_K)
    d = np.where(dk > 0, 1.0 / (f.tau / dm + tk / np.maximum(dk, 1e-300)), 0.0)
    if f.alpha > 0 or f.eps_p > 0:
        g = np.clip((eps - f.eps_p) / (1.0 - f.eps_p), 0.0, 1.0) ** f.alpha
        g = np.where(eps > f.eps_p, g, 0.0)
    else:
        g = 1.0
    return eps * g * d


def carbon_species(p: Process) -> list[str]:
    return [s for s in p.x if s in p.kinetics and p.x[s] > 0]


@dataclass
class State:
    """Quasi-steady gas solution for given tube radii."""
    eps: np.ndarray
    sv: np.ndarray
    c: dict           # species -> concentration in each cell, mol/m^3
    c_inf: dict       # species -> concentration outside, mol/m^3
    flux_top: dict    # species -> molar flux into the forest through the top, mol/(m^2 s)
    sink: dict        # species -> volumetric consumption in each cell, mol/(m^3 s)
    deff: dict
    ks: dict          # species -> surface rate constant in each cell, m/s
    T: np.ndarray     # cell temperatures, K
    T_top: float      # forest top temperature, K
    q_top: float      # heat flux out of the top, W/m^2


def solve_gas(f: Forest, p: Process, nm: Numerics, r: np.ndarray, cache: dict | None = None) -> State:
    N = len(r)
    key = ("mesh", N, nm.grade, f.H)
    if cache is not None and key in cache:
        zf, zc, w = cache[key]
    else:
        zf, zc, w = mesh(f.H, replace(nm, N=N))
        if cache is not None:
            cache[key] = (zf, zc, w)
    eps, sv = structure(f, r)
    Tz, T_top, q_top = temperature_profile(f, p, eps, w)
    ctot = gp.concentration(T_top, p.P)
    c, c_inf, flux, sink, deffs, kss = {}, {}, {}, {}, {}, {}
    for sp in carbon_species(p):
        dm = (cache or {}).get(("dm", sp))
        if dm is None:
            dm = gp.d_mix(sp, p.x, p.T, p.P)
            if cache is not None:
                cache[("dm", sp)] = dm
        dmz = dm * (Tz / p.T) ** 1.75 if p.thermal is not None else dm
        ks = p.kinetics[sp].k(Tz) * p.k_scale
        De = np.maximum(d_eff(f, p, sp, eps, sv, dmz, Tz), 1e-30)
        km = dm * (T_top / p.T) ** 1.75 / p.delta_bl
        cinf = p.x[sp] * ctot
        # face conductances (m/s): interior harmonic; top in series with the boundary layer
        g_int = 1.0 / ((zf[1:-1] - zc[:-1]) / De[:-1] + (zc[1:] - zf[1:-1]) / De[1:])
        g_top = 1.0 / ((f.H - zc[-1]) / De[-1] + 1.0 / km)
        react = w * sv * ks
        main = np.empty(N)
        main[:] = react
        main[:-1] += g_int
        main[1:] += g_int
        main[-1] += g_top
        ab = np.zeros((3, N))
        ab[0, 1:] = -g_int
        ab[1, :] = main
        ab[2, :-1] = -g_int
        rhs = np.zeros(N)
        rhs[-1] = g_top * cinf
        ci = solve_banded((1, 1), ab, rhs, check_finite=False)
        ci = np.maximum(ci, 0.0)
        n_ord = p.kinetics[sp].order
        if n_ord != 1.0:
            # Newton on A c + react * cinf^(1-n) c^n = rhs, starting from the first-order solution
            floor = 1e-12 * cinf
            for _ in range(50):
                cc = np.maximum(ci, floor)
                rr = react * cinf ** (1 - n_ord) * cc**n_ord
                Ac = main * cc - react * cc          # diffusion part of the diagonal times c
                Ac[:-1] -= g_int * cc[1:]
                Ac[1:] -= g_int * cc[:-1]
                F = Ac + rr - rhs
                J = ab.copy()
                J[1, :] = main - react + react * n_ord * cinf ** (1 - n_ord) * cc ** (n_ord - 1)
                dc = solve_banded((1, 1), J, -F, check_finite=False)
                ci = np.maximum(cc + dc, floor)
                if np.max(np.abs(dc)) < 1e-10 * cinf:
                    break
            # equivalent first-order constant in each cell, so the rest of the code is unchanged
            ks = ks * (np.maximum(ci, floor) / cinf) ** (n_ord - 1)
        c[sp], c_inf[sp] = ci, cinf
        flux[sp] = g_top * (cinf - ci[-1])
        sink[sp] = sv * ks * ci
        deffs[sp] = De
        kss[sp] = ks
    return State(eps, sv, c, c_inf, flux, sink, deffs, kss, Tz, T_top, q_top)


def growth_velocity(p: Process, st: State) -> np.ndarray:
    """Normal growth velocity of the pyrocarbon surface in each cell, m/s."""
    v = np.zeros_like(st.eps)
    for sp, ci in st.c.items():
        v += gp.SPECIES[sp].nC * st.ks[sp] * ci
    return v * p.M_dep / p.rho_pyc


def external_velocity(p: Process) -> float:
    """Growth velocity of a flat, fully dense top (after sealing), m/s, at the outside concentration
    (boundary-layer depletion of a flat film is negligible)."""
    ctot = gp.concentration(p.T, p.P)
    v = 0.0
    for sp in carbon_species(p):
        v += gp.SPECIES[sp].nC * p.kinetics[sp].k(p.T) * p.k_scale * p.x[sp] * ctot
    return v * p.M_dep / p.rho_pyc


def thiele(f: Forest, p: Process, st: State, sp: str = "C2H4") -> float:
    """Thiele modulus of the column, phi = H sqrt(<S_v k_s> / <D_eff>), with the arithmetic mean of
    the reaction term and the harmonic mean of the diffusivity over the height."""
    if sp not in st.c:
        return float("nan")
    kv = np.mean(st.sv * st.ks[sp])
    dh = 1.0 / np.mean(1.0 / st.deff[sp])
    return f.H * math.sqrt(kv / dh) if dh > 0 else float("inf")


# --------------------------------------------------------------------------------------------
# Time integration
# --------------------------------------------------------------------------------------------
@dataclass
class Result:
    t: np.ndarray            # s
    z: np.ndarray            # cell centers, m
    r: np.ndarray            # tube radius, (nt, N), m
    rho: np.ndarray          # local density, (nt, N), kg/m^3
    eps: np.ndarray          # porosity, (nt, N)
    m_area: np.ndarray       # deposited mass per projected area (internal + external film), kg/m^2
    rate_area: np.ndarray    # deposition rate per projected area, kg/(m^2 s)
    phi: np.ndarray          # Thiele modulus of C2H4 (or the first carbon species)
    eta: np.ndarray          # effectiveness factor: rate / rate at the outside concentration
    t_seal: float            # s, top porosity reached eps_seal (nan if never)
    eps_seal: float
    film: np.ndarray         # external film thickness after sealing, m
    w: np.ndarray            # cell widths, m
    r_seal: np.ndarray | None  # tube radii when the top sealed
    m_seal: float            # deposited mass per area when the top sealed, kg/m^2
    info: dict


def simulate(f: Forest, p: Process, nm: Numerics, eps_seal: float | None = None) -> Result:
    N = nm.N
    zf, z, w = mesh(f.H, nm)
    r_init = np.full(N, f.r0)
    rc = r_closed(f)
    if eps_seal is None:
        eps_seal = max(f.eps_p, 0.0) + 0.02
    cache: dict = {("mesh", N, nm.grade, f.H): (zf, z, w)}
    sp0 = carbon_species(p)[0]
    v_ext = external_velocity(p)

    def top_eps(r: np.ndarray) -> float:
        return float(structure(f, np.array([min(r_top_face(r, z, f.H), rc)]))[0][0])

    # state y = [r_1..r_N, film]; once the porosity extrapolated to the top face reaches eps_seal,
    # the column is cut off (sealed) and only the external film grows.
    def rhs(t, y):
        r = np.minimum(y[:N], rc)
        if top_eps(r) <= eps_seal:
            return np.concatenate([np.zeros(N), [v_ext]])
        st = solve_gas(f, p, nm, r, cache)
        v = growth_velocity(p, st)
        v = np.where(r >= rc, 0.0, v)
        return np.concatenate([v, [0.0]])

    def seal_event(t, y):
        return top_eps(np.minimum(y[:N], rc)) - eps_seal
    seal_event.terminal = nm.stop_at_seal
    seal_event.direction = -1

    t_eval = np.linspace(0.0, nm.t_end, nm.n_out)
    y0 = np.concatenate([r_init, [0.0]])
    sol = solve_ivp(rhs, (0.0, nm.t_end), y0, method="RK45", t_eval=t_eval, rtol=nm.rtol,
                    atol=np.concatenate([np.full(N, nm.atol_r), [nm.atol_r]]), max_step=nm.max_step,
                    events=seal_event)
    if not sol.success:
        raise RuntimeError(sol.message)
    t_seal, r_seal = float("nan"), None
    if sol.t_events[0].size:
        t_seal = float(sol.t_events[0][0])
        r_seal = np.minimum(sol.y_events[0][0][:N], rc)
    R = np.minimum(sol.y[:N].T, rc)
    film = sol.y[N]
    nt = R.shape[0]
    rho = np.array([density(f, p, R[k]) for k in range(nt)])
    eps = np.array([structure(f, R[k])[0] for k in range(nt)])
    m_area = ((rho - f.rho_f) * w).sum(axis=1) + p.rho_pyc * film
    m_seal = float(((density(f, p, r_seal) - f.rho_f) * w).sum()) if r_seal is not None else float("nan")
    rate = np.zeros(nt)
    phi = np.zeros(nt)
    eta = np.zeros(nt)
    t_top = np.full(nt, np.nan)
    for k in range(nt):
        if top_eps(R[k]) <= eps_seal:
            rate[k] = p.rho_pyc * v_ext
            phi[k] = float("inf")
            eta[k] = 0.0
            continue
        st = solve_gas(f, p, nm, R[k], cache)
        t_top[k] = st.T_top
        v = growth_velocity(p, st)
        rate[k] = p.rho_pyc * float(np.sum(st.sv * v * w))
        phi[k] = thiele(f, p, st, sp0)
        # rate if every cell saw the outside concentration
        v_inf = sum(gp.SPECIES[s].nC * st.ks[s] * st.c_inf[s] for s in st.c) * p.M_dep / p.rho_pyc
        r_inf = p.rho_pyc * float(np.sum(st.sv * v_inf * w))
        eta[k] = rate[k] / r_inf if r_inf > 0 else 0.0
    e0, s0 = structure(f, np.array([f.r0]))
    info = {"nfev": int(sol.nfev), "r_closed_m": rc, "n_per_m2": f.n, "spacing_m": f.spacing,
            "eps0": float(e0[0]), "sv0_per_m": float(s0[0]), "v_external_m_s": v_ext,
            "T_top_K": t_top}
    return Result(sol.t, z, R, rho, eps, m_area, rate, phi, eta, t_seal, eps_seal, film, w, r_seal, m_seal, info)


def summarize(f: Forest, p: Process, res: Result) -> dict:
    """Deciding numbers of one run."""
    rho_end = res.rho[-1]
    rc = r_closed(f)
    rho_max = density(f, p, np.array([rc]))[0]
    m_max = (rho_max - f.rho_f) * f.H
    m_end = res.m_area[-1]
    ks = {s: p.kinetics[s].k(p.T) * p.k_scale for s in carbon_species(p)}
    out = {
        "T_C": p.T - 273.15, "P_Pa": p.P, "H_um": f.H * 1e6, "rho_f": f.rho_f, "d_out_nm": f.d_out * 1e9,
        "arrangement": f.arrangement, "k_s_m_s": ks,
        "phi0": float(res.phi[0]),
        "t_seal_s": res.t_seal,
        "rho_bottom_end": float(rho_end[0]), "rho_top_end": float(rho_end[-1]),
        "rho_mean_end": float(f.rho_f + (res.m_area[-1] - p.rho_pyc * res.film[-1]) / f.H),
        "bottom_to_top_added_density_end": float((rho_end[0] - f.rho_f) / max(rho_end[-1] - f.rho_f, 1e-30)),
        "fill_fraction_end": float(m_end / m_max) if m_max > 0 else float("nan"),
        "m_end_kg_m2": float(m_end), "m_max_kg_m2": float(m_max), "rho_max": float(rho_max),
        "rate0_kg_m2_s": float(res.rate_area[0]),
        "T_top0_C": float(res.info["T_top_K"][0] - 273.15),
    }
    if res.r_seal is not None:
        rho_s = density(f, p, res.r_seal)
        out["fill_fraction_at_seal"] = float(res.m_seal / m_max)
        out["bottom_to_top_added_density_at_seal"] = float((rho_s[0] - f.rho_f) / max(rho_s[-1] - f.rho_f, 1e-30))
        out["rho_mean_at_seal"] = float(f.rho_f + res.m_seal / f.H)
    return out


if __name__ == "__main__":
    import json
    f = Forest()
    p = Process(kinetics={"C2H4": Kinetics(3e-7, 250e3, 1173.15)})
    nm = Numerics(N=100, t_end=7200)
    res = simulate(f, p, nm)
    s = summarize(f, p, res)
    print(json.dumps(s, indent=1, default=float))
    print("nfev", res.info)
