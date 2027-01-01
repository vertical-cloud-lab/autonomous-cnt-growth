#!/usr/bin/env python3
"""Pore size from the side view with the needle kept in the drop (PR 124's method), checked for a 6 x 13 mm forest of
finite height, and the two readings run through one Monte Carlo with the same assumptions (issue 122, follow-up of
2027-01-01).

    python metrology/pore-structure/droplet/side_view.py --solve   # recompute the fill curves (about 20 s)
    python metrology/pore-structure/droplet/side_view.py           # physics table and Monte Carlo (about 5 min)
    python metrology/pore-structure/droplet/side_view.py --n 200   # quicker, noisier

Everything here is calculated, not measured. No drop has touched one of these forests in this project.

**The method (PR 124, research/proposal-background/porosity-test.md at 1e24cf6).** A needle brings hexadecane into
contact with the plain twin and stays in the drop. A side camera, looking across the twin as in a contact angle
goniometer, reads the width of the drop's foot on the forest, and the pump is steered to hold it at 1 mm, so the pump
supplies what the forest drinks. The pumped volume against time is the reading. Nothing has to see the wet front.

**Physics** (hexagonal array of straight tubes, the same for both methods):
- Tubes of outer radius ``r_t`` with ``c`` of filled carbon, so flow sees fibers of radius ``a = r_t + c``;
  ``n`` tubes per area, solid fraction ``phi = n pi a^2``, porosity ``eps = 1 - phi``.
- Capillary suction of a fully wetting liquid, ``P_c = gamma S / eps`` with ``S = 2 phi / a`` (the energy, or Carman,
  form, as in both PRs).
- Permeability across the tubes, Drummond and Tahir (1984) for a hexagonal array,
  ``K = a^2 / (8 phi) [-ln phi - 1.490 + 2 phi - phi^2 / 2]``; along the tubes
  ``K_par = a^2 / (4 phi) [-ln phi - 1.498 + 2 phi - phi^2 / 2 - 0.739 phi^4]``. Happel's cell model, which this PR
  used before, is kept only to show how much the choice of law moves an absolute size.
- ``D = K P_c / (mu eps)`` (m2/s). A circular front from a source of radius ``a_s`` obeys
  ``R^2 ln(R/a_s) - R^2/2 + a_s^2/2 = 2 D t`` (PR 124's ``D'`` is ``2 D``).
- The wetted area ``A(D t)`` in the 6 x 13 mm window comes from a quasi-static Darcy solution on a grid (a quarter of
  the window, the front advancing cell by cell at the capillary suction, no flow through the window's edges), with
  the source's grid error removed by matching the exact radial solution before the front meets the long edges
  (``fill_curve``). The uptake is ``U = eps h A``.
- Finite height: under the foot the liquid first runs down the tubes (``t_down = h^2 / (2 D_z)``); while the front
  is within about three forest heights of the foot the flow is three-dimensional, and after that it is the
  two-dimensional flow above with the foot replaced by an effective source radius ``a_eff`` from a steady
  axisymmetric solution (``a_eff``), which shrinks as the forest gets taller than the foot is wide.

**Inversion.** ``D`` from the reading; ``phi`` from weighing; then ``a = 4 mu eps^2 D / (gamma B(phi))`` and
- the gap between neighboring tubes, ``g = s - 2a`` with the hexagonal spacing ``s = a sqrt(2 pi / (sqrt(3) phi))``;
- the mean pore size ``4V/S = 2 a eps / phi``, which does not need a lattice, and which transport equations use.

**Readings compared** (same forests, same noise on everything they share):
- ``A``: this PR's free drop, front radius seen from above (assumes the front can be seen, which Rob doubts);
- ``B``: PR 124's needle, pumped volume over the circular phase only (front up to 2.5 mm), with porosity from weighing
  and height from the in-situ camera turning volume into radius, as in PR 124's script;
- ``C``: the needle, the whole pumped curve to its plateau, scaled by its own plateau, so the forest's height and
  porosity drop out of the pore-size reading (proposed here).

**Errors.** Random per run (``NOISE``), systematic per campaign (``SYSTEMATIC``), and an assumed 8 % per-run model
error on ``D`` (bundling, waviness and the crust differing between forests, which straight tubes do not hold). The 8 %
is an assumption that only POC-261 and the SEM calibration can measure, so every table shows results with and without
it. Errors are one standard deviation of the log (0.04 is about 4 %), from the 16th and 84th percentiles.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import model as free_drop  # noqa: E402  (this PR's free-drop model: front_truth, fit_D)

# ------------------------------------------------------------------------------------------------ liquid and geometry
# n-hexadecane near 25 C (handbook values; ../literature/droplet-physics.md): gamma 27.1 mN/m, mu 3.03 mPa s,
# rho 770 kg/m3, vapor pressure about 0.2 Pa, molar mass 0.2264 kg/mol, diffusivity in air about 4.2e-6 m2/s,
# d ln mu/dT = -0.019 /K and d ln gamma/dT = -0.0033 /K, so D moves 1.6 % per kelvin; volume expansion 8.8e-4 /K;
# melts at 18.2 C.
HEX = dict(gamma=0.0271, mu=3.03e-3, rho=770.0, p_vap=0.2, M=0.2264, D_air=4.2e-6, dlnD_dT=0.016, beta=8.8e-4,
           T_melt=18.2)
WIN_X, WIN_Y = 13e-3, 6e-3          # the twin's forest window (m): 6 x 13 mm on a 7 x 15 mm piece (DEC-208)
A_WIN = WIN_X * WIN_Y
A_S = 0.5e-3                        # foot radius held by the pump: 1 mm wide (PR 124)
R_B_MAX = 2.5e-3                    # PR 124's reading B stops at a 5 mm spot
RHO_WALL, RHO_PYC, IN_OUT = 2.10e3, 1.90e3, 0.5   # tube walls, filled carbon, inner/outer tube diameter (as model.py)


@dataclass
class Forest:
    key: str
    label: str
    h_um: float
    n_per_um2: float
    d_o_nm: float
    coat_nm: float = 0.0
    wettable: bool = True       # False: bare forest, which must not be wetted (PR 124: it collapses)

    @property
    def n(self):
        return self.n_per_um2 * 1e12

    @property
    def a(self):
        return (0.5 * self.d_o_nm + self.coat_nm) * 1e-9

    @property
    def h(self):
        return self.h_um * 1e-6

    @property
    def phi(self):
        return self.n * math.pi * self.a ** 2

    @property
    def eps(self):
        return 1 - self.phi

    def rho_solid(self):
        """Mass per volume of solid, closed tube cores counted as solid (kg/m3), as in model.py."""
        phi_t = self.n * math.pi * (0.5 * self.d_o_nm * 1e-9) ** 2
        m = phi_t * RHO_WALL * (1 - IN_OUT ** 2) + (self.phi - phi_t) * RHO_PYC
        return m / self.phi


# The forests: this PR's six (model.py), on a hexagonal lattice now, plus PR 124's example (54 nm gap, 82 % open) and
# the twin of an ultra-black run filled lightly while its sample stays bare. Tubes 8 nm across at 120 per um2 (6 nm
# and 150 for ultra-black), agent-proposed from the group's published sizes (model.py).
FORESTS = [
    Forest("tlc", "Chromatography, bare (50 um)", 50, 120, 8, 0, wettable=False),
    Forest("tlc_inf", "Chromatography, 10 nm C (50 um)", 50, 120, 8, 10),
    Forest("pr124", "PR 124 example, 18 nm C (100 um)", 100, 120, 8, 18.03),
    Forest("coll", "Collimator, bare (500 um)", 500, 120, 8, 0, wettable=False),
    Forest("coll_inf", "Collimator, 10 nm C (500 um)", 500, 120, 8, 10),
    Forest("coll_inf2", "Collimator, 25 nm C (500 um)", 500, 120, 8, 25),
    Forest("black", "Ultra-black, bare (700 um)", 700, 150, 6, 0, wettable=False),
    Forest("black_inf", "Ultra-black twin, 5 nm C (700 um)", 700, 150, 6, 5),
]


def bracket_dt(phi):
    return -np.log(phi) - 1.490 + 2 * phi - phi ** 2 / 2


def bracket_happel(phi):
    return -np.log(phi) - (1 - phi ** 2) / (1 + phi ** 2)


def K_perp(a, phi, law="dt"):
    return a ** 2 / (8 * phi) * (bracket_dt(phi) if law == "dt" else bracket_happel(phi))


def K_par(a, phi):
    return a ** 2 / (4 * phi) * (-math.log(phi) - 1.498 + 2 * phi - phi ** 2 / 2 - 0.739 * phi ** 4)


def P_c(a, phi, gamma):
    return 2 * gamma * phi / (a * (1 - phi))


def D_of(a, phi, gamma, mu, law="dt"):
    return K_perp(a, phi, law) * P_c(a, phi, gamma) / (mu * (1 - phi))


def a_from_D(D, phi, gamma, mu):
    eps = 1 - phi
    return 4 * mu * eps ** 2 * D / (gamma * bracket_dt(phi))


def gap_of(a, phi):
    return a * math.sqrt(2 * math.pi / (math.sqrt(3) * phi)) - 2 * a


def mean_pore_of(a, phi):
    return 2 * a * (1 - phi) / phi


# ------------------------------------------------------------------------------------------------ fill curve
def solve_fill(a, Lx, Ly, dx):
    """Quarter window (half-lengths Lx, Ly), source circle of radius a at the corner, quasi-static Darcy flow with the
    source at P = 0 and the front at P = -1, D = 1 so tau = D t (m2). Each partly filled cell holds its front at
    (0.5 + f) cells from the wet neighbor; one cell completes per step. Returns tau and the wetted area of the whole
    window (4 quarters)."""
    import scipy.sparse as sp
    import scipy.sparse.linalg as sla
    nx, ny = int(round(Lx / dx)), int(round(Ly / dx))
    x = (np.arange(nx) + 0.5) * dx
    y = (np.arange(ny) + 0.5) * dx
    X, Y = np.meshgrid(x, y, indexing="ij")
    src = (X ** 2 + Y ** 2) <= a * a
    f = np.where(src, 1.0, 0.0)
    I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    tau, out_t, out_A = 0.0, [0.0], [4 * f.sum() * dx * dx]
    while not (f >= 1 - 1e-12).all():
        wet = f >= 1 - 1e-12
        unk = wet & ~src
        uid = -np.ones((nx, ny), int)
        uw = np.argwhere(unk)
        uid[tuple(uw.T)] = np.arange(len(uw))
        n = len(uw)
        rows, cols, vals, diag, rhs, links = [], [], [], np.zeros(n), np.zeros(n), []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ii, jj = I + di, J + dj
            ok = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny) & wet
            d_i, d_j, r_i, r_j = I[ok], J[ok], ii[ok], jj[ok]
            rwet, rsrc, dunk = wet[r_i, r_j], src[r_i, r_j], unk[d_i, d_j]
            m = dunk & rwet & ~rsrc
            u = uid[d_i[m], d_j[m]]
            rows.append(u)
            cols.append(uid[r_i[m], r_j[m]])
            vals.append(-np.ones(int(m.sum())))
            np.add.at(diag, u, 1.0)
            m = dunk & rsrc
            np.add.at(diag, uid[d_i[m], d_j[m]], 1.0)
            m = ~rwet
            c = 1.0 / (0.5 + f[r_i[m], r_j[m]])
            du = dunk[m]
            np.add.at(diag, uid[d_i[m][du], d_j[m][du]], c[du])
            np.add.at(rhs, uid[d_i[m][du], d_j[m][du]], -c[du])
            links.append((d_i[m], d_j[m], r_i[m], r_j[m], c))
        Pf = np.zeros((nx, ny))
        if n:
            M = sp.csc_matrix((np.concatenate(vals + [diag]),
                               (np.concatenate(rows + [np.arange(n)]), np.concatenate(cols + [np.arange(n)]))),
                              shape=(n, n))
            Pf[tuple(uw.T)] = sla.spsolve(M, rhs)
        q = np.zeros((nx, ny))
        for d_i, d_j, r_i, r_j, c in links:
            np.add.at(q, (r_i, r_j), c * (Pf[d_i, d_j] + 1.0))
        act = q > 0
        rate = q[act] / (dx * dx)
        dtau = ((1 - f[act]) / rate).min()
        f[act] += rate * dtau
        f[f > 1 - 1e-9] = 1.0
        tau += dtau
        out_t.append(tau)
        out_A.append(4 * f.sum() * dx * dx)
    return np.array(out_t), np.array(out_A)


def tau_radial(A, a):
    R2 = np.asarray(A, float) / math.pi
    return (R2 * np.log(np.sqrt(R2) / a) - R2 / 2 + a * a / 2) / 2


class FillCurve:
    """tau(A) for the 6 x 13 mm window with a centered source of any radius a: the exact radial law up to R_sw, then
    the grid's flow resistance with its source error removed (the grid's source is a staircase, which adds a constant
    resistance; matching the radial law at R_sw takes it out: 0.1, 0.05 and 0.025 mm grids then agree to 0.03 %)."""

    def __init__(self, tau, A, a0=A_S, R_sw=2.8e-3):
        self.a0 = a0
        self.A_sw = math.pi * R_sw ** 2
        Au, iu = np.unique(A, return_index=True)
        tu = tau[iu]
        self.Ag = np.linspace(self.A_sw, Au[-1] * (1 - 1e-6), 4000)
        tg = np.interp(self.Ag, Au, tu)
        Rn = np.gradient(tg, self.Ag)                          # dtau/dA: flow resistance of the wetted region
        w = self.Ag < self.A_sw * 1.03
        self.offset = float(Rn[w].mean() - (np.log(np.sqrt(self.Ag[w] / math.pi) / a0) / (2 * math.pi)).mean())
        self.Rn = Rn - self.offset                             # source-corrected resistance for a = a0
        self.cum = np.concatenate([[0], np.cumsum(0.5 * (self.Rn[1:] + self.Rn[:-1]) * np.diff(self.Ag))])

    def tau_of_A(self, A, a, lam=1.0):
        """tau (m2) at wetted area A (m2) for source radius a, in a window scaled by lam in both directions."""
        A0 = np.asarray(A, float) / lam ** 2
        a0 = a / lam
        t = np.where(A0 < self.A_sw, tau_radial(np.maximum(A0, math.pi * a0 ** 2 * 1.0001), a0),
                     tau_radial(self.A_sw, a0) + np.interp(A0, self.Ag, self.cum)
                     + math.log(self.a0 / a0) / (2 * math.pi) * (A0 - self.A_sw))
        return t * lam ** 2

    def resistance(self, A, a, lam=1.0):
        """dtau/dA, the wetted region's flow resistance (the foot's share is 1/(2 pi) of it per unit of ln a)."""
        A0 = np.asarray(A, float) / lam ** 2
        a0 = a / lam
        R = np.sqrt(np.maximum(A0, math.pi * a0 ** 2 * 1.0001) / math.pi)
        return np.where(A0 < self.A_sw, np.log(R / a0) / (2 * math.pi),
                        np.interp(A0, self.Ag, self.Rn) + math.log(self.a0 / a0) / (2 * math.pi))

    def A_of_tau(self, tau, a, lam=1.0, n=1500):
        A_grid = np.concatenate([np.geomspace(math.pi * (a / lam) ** 2 * 1.001, self.A_sw, n),
                                 self.Ag[1:]]) * lam ** 2
        t_grid = self.tau_of_A(A_grid, a, lam)
        return np.interp(tau, t_grid, A_grid, left=math.pi * a * a, right=A_WIN * lam ** 2)

    def tau_end(self, a, frac=0.999, lam=1.0):
        return float(self.tau_of_A(frac * A_WIN * lam ** 2, a, lam))


def load_curve(path=None):
    path = path or OUT / "fill_curve.csv"
    d = np.loadtxt(path, delimiter=",", skiprows=1)
    return d[:, 0], d[:, 1]


def a_eff(h, a_s, k_ratio, nr=480, nz=80):
    """Effective source radius: steady flow from a foot of radius a_s on top of a forest of height h (P = 0 there) to
    a far ring at P = -1, with K_z / K_r = k_ratio. The two-dimensional law with a_eff gives the same far flow."""
    import scipy.sparse as sp
    import scipy.sparse.linalg as sla
    R_out = 12 * max(a_s, h)
    core = 2 * max(a_s, h)
    r_f = np.unique(np.concatenate([np.linspace(0, core, nr // 2 + 1), np.geomspace(core, R_out, nr // 2 + 1)]))
    rc, dr = 0.5 * (r_f[1:] + r_f[:-1]), np.diff(r_f)
    NR, dz = len(rc), h / nz
    N = NR * nz
    ii, jj = np.meshgrid(np.arange(NR), np.arange(nz), indexing="ij")
    p = (ii * nz + jj).ravel()
    rows, cols, vals, diag, b = [], [], [], np.zeros(N), np.zeros(N)
    # radial links
    m = (ii < NR - 1).ravel()
    c = (r_f[1:-1][:, None] * dz / np.diff(rc)[:, None] * np.ones((1, nz))).ravel()
    pa, pb = p[m], p[m] + nz
    rows += [pa, pb]
    cols += [pb, pa]
    vals += [-c, -c]
    np.add.at(diag, pa, c)
    np.add.at(diag, pb, c)
    c_out = r_f[-1] * dz / (r_f[-1] - rc[-1])
    last = (NR - 1) * nz + np.arange(nz)
    diag[last] += c_out
    b[last] -= c_out
    # vertical links
    m = (jj < nz - 1).ravel()
    cz = (k_ratio * rc[:, None] * dr[:, None] / dz * np.ones((1, nz))).ravel()[m]
    pa, pb = p[m], p[m] + 1
    rows += [pa, pb]
    cols += [pb, pa]
    vals += [-cz, -cz]
    np.add.at(diag, pa, cz)
    np.add.at(diag, pb, cz)
    top = np.arange(NR) * nz + nz - 1
    src = rc < a_s
    diag[top[src]] += k_ratio * rc[src] * dr[src] / (dz / 2)
    M = sp.csc_matrix((np.concatenate(vals + [diag]), (np.concatenate(rows + [np.arange(N)]),
                                                        np.concatenate(cols + [np.arange(N)]))), shape=(N, N))
    P = sla.spsolve(M, b)
    Q = float(np.sum(c_out * (P[last] + 1.0)))
    return R_out * math.exp(-h / Q)


# ------------------------------------------------------------------------------------------------ noise
NOISE = dict(
    # shared by every reading, random per run (1 sigma)
    T_K=0.3,             # liquid temperature at the forest, logged (PR 124's 0.3 C); D moves 1.6 %/K
    m_mg=0.02,           # forest mass from two weighings on the C72 (this PR; PR 124 assumed 0.002 mg)
    stray_rel=0.01,      # stray carbon, iron and alumina counted as forest (PR 124's budget), per run
    h_rel=0.02, h_um=2.0,  # forest height at the test against the in-situ camera (both PRs)
    win_rel=0.004,       # the window's linear size (0.8 % in area, PR 124)
    model_run=0.08,      # per-run model error on D: ASSUMED (this PR); only POC-261 and SEM can measure it
    # A: free drop seen from above (model.py)
    R_px_um=8.0, R_bias=0.01, fps_top=10.0, V_disp=0.02,
    # B and C: needle kept in the drop
    pump_scale=0.005,    # syringe calibration, per run (PR 124); C divides it out
    q_nL=2.1,            # one pump step: 100 uL syringe over 48,000 steps (Cavro XLP 6000 fine mode, to confirm)
    bridge_nL=5.0,       # volume of the liquid between needle and forest read from the side image, per frame
    offset_uL=0.02,      # uptake at the first frame after contact, once the bridge is subtracted
    foot_run=0.03,       # mean foot width over a run against the width assumed (PR 124: 3 %)
    foot_fluct=0.05, foot_tau_s=2.0,   # the loop's wander around the set width, and its correlation time
    k_rel=0.3,           # along-tube over across-tube permeability, used for a_eff: 30 % (model form)
    dT_line_K=0.05,      # drift of the fluid path's temperature over one test, with the station held (0.5 K without)
    V_line_uL=100.0,     # liquid in the syringe and line that expands with temperature
    x_off_mm=0.07,       # needle off the window's center along its length (fork 0.05, mask 0.05)
    fps_side=1.0,        # pumped volume logged once a second
)
SYSTEMATIC = dict(
    mu=0.03, gamma=0.01,      # liquid lot
    rho=0.10,                 # density of the tube walls and filled carbon (PR 124: 10 %)
    model_after=0.10,         # the model's constant after SEM calibration on about 6 twins a type: ASSUMED (this PR)
    model_before_coated=0.7,  # before calibration, filled forests: capillary-pressure forms differ 3 to 5 times
    model_before_bare=1.5,    # ... bare forests: 12 to 40 times (literature/droplet-physics.md)
)


def robust_sd(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 10:
        return float("nan")
    lo, hi = np.percentile(x, [15.865, 84.135])
    return float(0.5 * (hi - lo))


# ------------------------------------------------------------------------------------------------ one test
# ------------------------------------------------------------------------------------------------ one forest type
class Case:
    """Nominal numbers for one forest with hexadecane at the station's temperature."""

    def __init__(self, f: Forest, curve: FillCurve):
        self.f, self.curve = f, curve
        self.D = D_of(f.a, f.phi, HEX["gamma"], HEX["mu"])
        self.D_happel = D_of(f.a, f.phi, HEX["gamma"], HEX["mu"], law="happel")
        self.Dz = K_par(f.a, f.phi) * P_c(f.a, f.phi, HEX["gamma"]) / (HEX["mu"] * f.eps)
        self.k = self.Dz / self.D                                 # along over across the tubes
        self.a_eff = a_eff(f.h, A_S, self.k)
        # log sensitivities of a_eff to the foot, the height and k (finite differences on the same grid)
        d = 0.02
        self.s_a = math.log(a_eff(f.h, A_S * (1 + d), self.k) / self.a_eff) / math.log(1 + d)
        self.s_h = math.log(a_eff(f.h * (1 + d), A_S, self.k) / self.a_eff) / math.log(1 + d)
        self.s_k = math.log(a_eff(f.h, A_S, self.k * (1 + d)) / self.a_eff) / math.log(1 + d)
        self.R_lo = max(2 * A_S, 3 * f.h / math.sqrt(self.k))   # the flow is two-dimensional beyond this radius
        self.t_down = f.h ** 2 / (2 * self.Dz)
        self.t_lo = float(curve.tau_of_A(math.pi * self.R_lo ** 2, self.a_eff)) / self.D
        self.t_edge = float(curve.tau_of_A(math.pi * (WIN_Y / 2) ** 2, self.a_eff)) / self.D
        self.t_90 = float(curve.tau_of_A(0.9 * A_WIN, self.a_eff)) / self.D
        self.t_end = curve.tau_end(self.a_eff) / self.D
        self.U_tot = f.eps * f.h * A_WIN
        self.gap = gap_of(f.a, f.phi)
        self.mean_pore = mean_pore_of(f.a, f.phi)

    def a_eff_at(self, a_s, h, k):
        return self.a_eff * (a_s / A_S) ** self.s_a * (h / self.f.h) ** self.s_h * (k / self.k) ** self.s_k

    def uptake(self, t, D, a, lam=1.0):
        return self.f.eps * self.f.h * self.curve.A_of_tau(D * np.asarray(t, float), a, lam)

    def peak_rate(self, R=1.0e-3):
        """Uptake rate (m3/s) when the wetted circle has radius R, two-dimensional flow."""
        return 2 * math.pi * self.f.eps * self.f.h * self.D / math.log(R / self.a_eff)


def evaporation_rate(A_wet, T_C=25.0):
    """Volume per second from a wetted area A_wet in still air (diffusion-limited disk, 4 D R c_sat)."""
    p = HEX["p_vap"] * math.exp(0.105 * (T_C - 25.0))          # about 1.7 times from 25 to 30 C (estimate)
    c_sat = p * HEX["M"] / (8.314 * (273.15 + T_C))
    return 4 * HEX["D_air"] * np.sqrt(np.asarray(A_wet, float) / math.pi) * c_sat / HEX["rho"]


# ------------------------------------------------------------------------------------------------ Monte Carlo
def one_run(case: Case, rng, nz=NOISE, fit_source=False):
    """One simulated test. The instrument's readings of D are simulated once, at the true D (its relative error
    does not depend on D's size); the model error, the temperature and the campaign's systematics are then applied
    in the inversion, where they act. Returns a dict of raw readings for ``errors``."""
    from scipy.optimize import least_squares
    f = case.f
    D_real = case.D
    # ---- weighing and height (shared)
    m_true = f.phi * f.rho_solid() * A_WIN * f.h
    m_obs = m_true * (1 + rng.normal(0, nz["stray_rel"])) + rng.normal(0, nz["m_mg"]) * 1e-6
    h_obs = f.h * (1 + rng.normal(0, nz["h_rel"])) + rng.normal(0, nz["h_um"]) * 1e-6
    lam = 1 + rng.normal(0, nz["win_rel"])
    A_obs = A_WIN * lam ** 2 * (1 + rng.normal(0, 2 * nz["win_rel"]))
    phi_w0 = m_obs / (f.rho_solid() * A_obs * h_obs)             # before the density's campaign error
    r = dict(phi_w0=phi_w0, h_obs=h_obs, A_obs=A_obs)
    # ---- A: this PR's free drop, front seen from above
    V = math.pi * free_drop.R_TARGET_M ** 2 * f.h * (0.99 if f.coat_nm == 0 else 0.9) * (1 + rng.normal(0, nz["V_disp"]))
    r0 = rng.uniform(0.3e-3, 0.8e-3)
    R_f = math.sqrt(V / (math.pi * f.eps * f.h))
    tp = np.geomspace(1e-3, 1e5, 3000)
    Rp, _ = free_drop.front_truth(tp, r0, f.h, D_real, R_f)
    t_fin = float(tp[np.argmax(Rp >= R_f * 0.9999)]) if np.any(Rp >= R_f * 0.9999) else 1e5
    tA = np.arange(0, t_fin * 1.25, 1.0 / nz["fps_top"])
    RA, _ = free_drop.front_truth(tA, r0, f.h, D_real, R_f)
    RA_obs = RA * (1 + rng.normal(0, nz["R_bias"])) + rng.normal(0, nz["R_px_um"] * 1e-6, RA.shape)
    sel = (RA_obs > 1.5 * max(r0, f.h)) & (RA_obs < 0.9 * R_f) & (tA < t_fin)
    if sel.sum() < 8:
        sel = (RA_obs > 1.1 * max(r0, f.h)) & (RA_obs < 0.97 * R_f) & (tA < t_fin)
    r["D_A"] = free_drop.fit_D(tA[sel], RA_obs[sel], 0.05e-3, max(r0, f.h) * 1.5)[0] / D_real
    # ---- the needle: one pumped record
    t = np.arange(0.0, case.t_end * 1.15, 1.0 / nz["fps_side"])
    a_s_true = A_S * (1 + rng.normal(0, nz["foot_run"]))          # the true mean foot, held at the width it reads
    ae_true = case.a_eff_at(a_s_true, f.h, case.k)
    U = case.uptake(t, D_real, ae_true, lam)
    Aw = U / (f.eps * f.h)
    # the loop's wander around the set width moves the rate by the foot's share of the flow resistance
    share = np.clip(1.0 / (2 * math.pi) / case.curve.resistance(np.clip(Aw, 1e-12, None), ae_true, lam), 0, 1)
    rate = np.gradient(U, t)
    c = math.exp(-1.0 / (nz["foot_tau_s"] * nz["fps_side"]))
    w = rng.normal(0, nz["foot_fluct"], len(t))
    wander = np.empty(len(t))
    e = w[0]
    for i in range(len(t)):
        e = c * e + math.sqrt(1 - c * c) * w[i]
        wander[i] = e
    U_w = np.cumsum(rate * wander * share) / nz["fps_side"]
    evap = np.cumsum(evaporation_rate(Aw)) / nz["fps_side"]
    drift = nz["V_line_uL"] * 1e-9 * HEX["beta"] * rng.normal(0, nz["dT_line_K"]) * t / t[-1]
    U_obs = ((U + U_w + evap) * (1 + rng.normal(0, nz["pump_scale"])) + drift
             + rng.normal(0, nz["offset_uL"]) * 1e-9
             + rng.normal(0, nz["bridge_nL"] * 1e-12, len(t))
             + rng.uniform(-0.5, 0.5, len(t)) * nz["q_nL"] * 1e-12)
    # the analyst's source: a 1 mm foot, the measured height, k from the model (its error is a campaign term)
    ae_fit = case.a_eff_at(A_S, h_obs, case.k)
    r["ae_fit"], r["ae_true"] = ae_fit, ae_true
    r["t"], r["U_obs"] = t, U_obs
    # ---- C: the whole curve to its plateau, scaled by its own plateau (D and the plateau fitted)
    U_end = float(np.median(U_obs[t > case.t_end * 1.05]))
    selC = U_obs > math.pi * case.R_lo ** 2 / A_WIN * U_end

    def resid(p):
        a_use = ae_fit * math.exp(p[2]) if fit_source else ae_fit
        return (p[1] * U_end * case.curve.A_of_tau(math.exp(p[0]) * t[selC], a_use) / A_WIN - U_obs[selC]) \
            / (nz["bridge_nL"] * 1e-12)

    p0 = [math.log(case.D), 1.0] + ([0.0] if fit_source else [])
    sol = least_squares(resid, p0, x_scale=[0.05, 0.01] + ([0.1] if fit_source else []))
    r["D_C"] = math.exp(sol.x[0]) / D_real
    r["U_inf"] = sol.x[1] * U_end
    return r


def read_B(case: Case, r, eps_w, ae):
    """PR 124's reading: radius from volume with porosity and height measured, circular phase up to a 5 mm spot."""
    R2 = np.maximum(r["U_obs"], 0) / (math.pi * eps_w * r["h_obs"])
    sel = (R2 > case.R_lo ** 2) & (R2 < R_B_MAX ** 2)
    if sel.sum() < 5:
        return np.nan
    y = R2 * np.log(np.sqrt(R2) / ae) - R2 / 2 + ae ** 2 / 2
    return np.polyfit(r["t"][sel], y[sel], 1)[0] / 2 / case.D


def errors(case: Case, runs, rng, model_run, sys_kind):
    """Pore-size errors for each reading from simulated runs, with the model error and systematics applied."""
    f = case.f
    out = {m: {k: [] for k in ("D", "gap", "mean")} for m in ("A", "B", "C")}
    out["C"]["eps_oil"] = []
    out["B"]["phi_w"] = []
    for r in runs:
        eps_m = rng.normal(0, model_run)                          # the real forest's D against the model's
        dT = rng.normal(0, NOISE["T_K"])
        if sys_kind == "none":
            mu_f = g_f = rho_f = k_f = 1.0
            s_model = 0.0
        else:
            mu_f = math.exp(rng.normal(0, SYSTEMATIC["mu"]))
            g_f = 1 + rng.normal(0, SYSTEMATIC["gamma"])
            rho_f = math.exp(rng.normal(0, SYSTEMATIC["rho"]))
            k_f = math.exp(rng.normal(0, NOISE["k_rel"]))
            key = "model_after" if sys_kind == "after" else (
                "model_before_coated" if f.coat_nm > 0 else "model_before_bare")
            s_model = rng.normal(0, SYSTEMATIC[key])
        real = (g_f / mu_f) * math.exp(HEX["dlnD_dT"] * dT) * math.exp(eps_m)   # D_real / D_model
        phi_w = min(max(r["phi_w0"] / rho_f, 1e-4), 0.9)
        out["B"]["phi_w"].append(phi_w / f.phi - 1)
        ae_B = case.a_eff_at(A_S, r["h_obs"], case.k * k_f)
        # k's campaign error moves the source the analyst assumes; for C, rescale its fitted D by the same law
        dB = read_B(case, r, 1 - phi_w, ae_B)
        dC = r["D_C"]
        if k_f != 1.0:
            # C's fit with a different source: to first order D scales with the foot's share of the resistance
            share = 1.0 / (2 * math.pi) / float(case.curve.resistance(0.5 * A_WIN, case.a_eff))
            dC = dC * (ae_B / r["ae_fit"]) ** (-share)
        for m, dhat in (("A", r["D_A"]), ("B", dB), ("C", dC)):
            if not np.isfinite(dhat) or dhat <= 0:
                for k in ("D", "gap", "mean"):
                    out[m][k].append(np.nan)
                continue
            D_read = dhat * real * case.D * math.exp(s_model)
            a_h = a_from_D(D_read, phi_w, HEX["gamma"], HEX["mu"])
            g_h, m_h = gap_of(a_h, phi_w), mean_pore_of(a_h, phi_w)
            out[m]["D"].append(math.log(dhat))
            out[m]["gap"].append(math.log(g_h / case.gap) if g_h > 0 else np.nan)
            out[m]["mean"].append(math.log(m_h / case.mean_pore))
        out["C"]["eps_oil"].append(r["U_inf"] / (r["A_obs"] * r["h_obs"]) - f.eps)
    return {m: {k: np.asarray(v, float) for k, v in d.items()} for m, d in out.items()}


def _worker(args):
    key, n, seed, nz, fit_source = args
    curve = FillCurve(*load_curve())
    f = next(x for x in FORESTS if x.key == key)
    case = Case(f, curve)
    rng = np.random.default_rng(seed)
    return key, [one_run(case, rng, nz, fit_source) for _ in range(n)]


# ------------------------------------------------------------------------------------------------ main
def needle_dp(Q, L=0.051, d_in=0.108e-3):
    """Pressure drop (Pa) of hexadecane through the 2 in. 32 G needle (PS13, 0.108 mm bore) at flow Q (m3/s)."""
    return 8 * HEX["mu"] * L * Q / (math.pi * (d_in / 2) ** 4)


def solve_curves():
    """The fill curve at 0.05 mm (kept) and 0.1 mm (grid check), and two off-center cases at 0.1 mm."""
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for dx in (0.05e-3, 0.1e-3):
        t, A = solve_fill(A_S, WIN_X / 2, WIN_Y / 2, dx)
        res[dx] = FillCurve(t, A)
        if dx == 0.05e-3:
            with open(OUT / "fill_curve.csv", "w") as fh:
                fh.write("tau_m2,area_m2\n")
                for a_, b_ in zip(t, A):
                    fh.write(f"{a_:.6e},{b_:.6e}\n")
    # off center by 0.1 mm along the length: two half-windows of half-length 6.4 and 6.6 mm, each as a whole window
    off = {}
    for Lx in (6.4e-3, 6.6e-3):
        t, A = solve_fill(A_S, Lx, WIN_Y / 2, 0.1e-3)
        off[Lx] = (t, A)
    c0 = FillCurve(*solve_fill(A_S, WIN_X / 2, WIN_Y / 2, 0.1e-3))
    tau = np.linspace(0, 1.15 * c0.tau_end(A_S), 800)

    def area(tA, Lx):
        t_, A_ = tA
        cc = FillCurve(t_, A_)
        Ag = np.concatenate([np.geomspace(math.pi * A_S ** 2 * 1.001, cc.A_sw, 600), cc.Ag[1:]])
        Ag = Ag * 1.0
        tg = cc.tau_of_A(Ag, A_S)
        return np.interp(tau, tg, Ag, right=4 * Lx * WIN_Y / 2)

    A_off = 0.5 * (area(off[6.4e-3], 6.4e-3) + area(off[6.6e-3], 6.6e-3))
    from scipy.optimize import least_squares
    sel = A_off > math.pi * (1e-3) ** 2

    def resid(p):
        return (p[1] * c0.A_of_tau(math.exp(p[0]) * tau[sel], A_S) - A_off[sel]) / (1e-3 * A_WIN)

    sol = least_squares(resid, [0.0, 1.0])
    chk = dict(tau_end_dx50=res[0.05e-3].tau_end(A_S), tau_end_dx100=res[0.1e-3].tau_end(A_S),
               off_center_0p1mm_D_bias=math.exp(sol.x[0]) - 1)
    (OUT / "fill_curve_checks.json").write_text(json.dumps(chk, indent=1) + "\n")
    print(json.dumps(chk, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--solve", action="store_true", help="recompute the fill curves and stop")
    ap.add_argument("--n", type=int, default=600, help="simulated runs per forest type")
    ap.add_argument("--seed", type=int, default=20270101)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args(argv)
    if a.solve:
        solve_curves()
        return 0
    curve = FillCurve(*load_curve())
    cases = {f.key: Case(f, curve) for f in FORESTS}
    # ---- physics table
    phys = []
    for key, c in cases.items():
        f = c.f
        q_peak = c.peak_rate(max(c.R_lo, 1.0e-3))
        phys.append(dict(
            forest=key, label=f.label, wettable=f.wettable, h_um=f.h_um, phi=f.phi, eps=f.eps, a_nm=f.a * 1e9,
            gap_nm=c.gap * 1e9, mean_pore_nm=c.mean_pore * 1e9, D_m2_s=c.D, D_happel_over_dt=c.D_happel / c.D,
            k_par_over_perp=c.k, a_eff_over_foot=c.a_eff / A_S, R_2d_mm=c.R_lo * 1e3,
            t_down_s=c.t_down, t_2d_s=c.t_lo, t_long_edges_s=c.t_edge, t_90_s=c.t_90, t_end_s=c.t_end,
            U_total_uL=c.U_tot * 1e9, rate_at_R2d_nL_s=q_peak * 1e12, needle_dp_kPa=needle_dp(q_peak) / 1e3,
            evap_25C_nL=float(np.trapezoid(evaporation_rate(curve.A_of_tau(c.D * np.linspace(0, c.t_end, 400),
                                                                           c.a_eff)),
                                           np.linspace(0, c.t_end, 400))) * 1e12,
            evap_30C_nL=float(np.trapezoid(evaporation_rate(curve.A_of_tau(c.D * np.linspace(0, c.t_end, 400),
                                                                           c.a_eff), 30.0),
                                           np.linspace(0, c.t_end, 400))) * 1e12,
            thermal_0p05K_nL=NOISE["V_line_uL"] * HEX["beta"] * 0.05 * 1e3,
            thermal_0p5K_nL=NOISE["V_line_uL"] * HEX["beta"] * 0.5 * 1e3,
            pump_steps=c.U_tot * 1e9 / (NOISE["q_nL"] * 1e-3),
        ))
    # ---- Monte Carlo (the needle record and the fits), in parallel over forest types
    import multiprocessing as mp
    jobs = [(k, a.n, a.seed + i, NOISE, False) for i, k in enumerate(cases)]
    jobs += [(k, max(a.n // 3, 100), a.seed + 100 + i, dict(NOISE, foot_run=0.06), False)
             for i, k in enumerate(cases) if cases[k].f.wettable]
    jobs += [(k, max(a.n // 3, 100), a.seed + 200 + i, NOISE, True)
             for i, k in enumerate(cases) if cases[k].f.wettable]
    with mp.get_context("fork").Pool(a.jobs) as pool:
        res = pool.map(_worker, jobs)
    base = {k: runs for (k, runs), j in zip(res, jobs) if j[3] is NOISE and not j[4]}
    foot6 = {k: runs for (k, runs), j in zip(res, jobs) if j[3] is not NOISE}
    free_src = {k: runs for (k, runs), j in zip(res, jobs) if j[4]}
    rng = np.random.default_rng(a.seed + 999)
    rows = []
    for key, c in cases.items():
        kinds = dict(inst=errors(c, base[key], rng, 0.0, "none"),
                     run=errors(c, base[key], rng, NOISE["model_run"], "none"),
                     after=errors(c, base[key], rng, NOISE["model_run"], "after"),
                     before=errors(c, base[key], rng, NOISE["model_run"], "before"))
        for m in ("A", "B", "C"):
            row = dict(forest=key, label=c.f.label, wettable=c.f.wettable, reading=m, n=len(base[key]),
                       gap_nm=round(c.gap * 1e9, 1), mean_pore_nm=round(c.mean_pore * 1e9, 1))
            row["D_inst"] = robust_sd(kinds["inst"][m]["D"])
            for kind in ("inst", "run", "after", "before"):
                row[f"gap_{kind}"] = robust_sd(kinds[kind][m]["gap"])
                row[f"mean_{kind}"] = robust_sd(kinds[kind][m]["mean"])
            row["failed"] = int(np.sum(~np.isfinite(kinds["run"][m]["gap"])))
            if m == "C":
                row["eps_oil_points"] = 100 * robust_sd(kinds["inst"]["C"]["eps_oil"])
            if m == "B":
                row["phi_weigh_rel"] = robust_sd(kinds["inst"]["B"]["phi_w"])
            if c.f.wettable and m == "C":
                e6 = errors(c, foot6[key], rng, 0.0, "none")
                ef = errors(c, free_src[key], rng, 0.0, "none")
                row["D_inst_foot6"] = robust_sd(e6["C"]["D"])
                row["D_inst_free_source"] = robust_sd(ef["C"]["D"])
                row["B_D_inst_foot6"] = robust_sd(e6["B"]["D"])
            rows.append(row)
    write_outputs(phys, rows, a)
    return 0


def _f(x, nd=3):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}"


def write_outputs(phys, rows, a):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "side_view.json").write_text(json.dumps(dict(physics=phys, errors=rows, noise=NOISE, systematic=SYSTEMATIC,
                                                        n=a.n, seed=a.seed), indent=1, default=float) + "\n")
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(OUT / "side_view_errors.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    md = ["# Side view, needle kept in the drop: physics and errors (generated by `side_view.py`; do not edit)", "",
          f"Hexadecane at 25 C; {a.n} simulated runs per forest type; seed {a.seed}. CALCULATED, not measured. "
          "Errors are 1 sigma of the log (0.04 is about 4 %).", "",
          "## The test, forest by forest", "",
          "Foot held 1 mm wide in the middle of the 6 x 13 mm window. `a_eff/foot`: the effective source radius for a "
          "forest of this height (1 for a thin forest). Down: time for the liquid to reach the silicon under the foot. "
          "2D from: time after which the flow is two-dimensional (front beyond three heights). Edges: the front "
          "meets the long edges (3 mm from the center). End: 99.9 % full.", "",
          "| Forest | Solid | Gap (nm) | 4V/S (nm) | D (mm2/s) | Happel/DT | a_eff/foot | Down (s) | 2D from (s) | "
          "Edges (s) | 90 % (s) | End (min) | Uptake (uL) | Rate at 2D start (nL/s) | Needle (kPa) | "
          "Evaporated, 25 C (nL) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in phys:
        md.append(f"| {p['label']}{'' if p['wettable'] else ' (not wetted: collapses)'} | {p['phi']:.3f} | "
                  f"{p['gap_nm']:.0f} | {p['mean_pore_nm']:.0f} | {p['D_m2_s'] * 1e6:.4f} | "
                  f"{p['D_happel_over_dt']:.2f} | {p['a_eff_over_foot']:.2f} | {p['t_down_s']:.2f} | "
                  f"{p['t_2d_s']:.0f} | {p['t_long_edges_s']:.0f} | {p['t_90_s']:.0f} | {p['t_end_s'] / 60:.1f} | "
                  f"{p['U_total_uL']:.1f} | {p['rate_at_R2d_nL_s']:.0f} | {p['needle_dp_kPa']:.1f} | "
                  f"{p['evap_25C_nL']:.2f} |")
    t0 = phys[0]
    md += ["", f"Thermal expansion of the {NOISE['V_line_uL']:.0f} uL of liquid in the syringe and line: "
           f"{t0['thermal_0p05K_nL']:.1f} nL for a 0.05 K drift during a test (station held), "
           f"{t0['thermal_0p5K_nL']:.0f} nL for 0.5 K (room air). One pump step is {NOISE['q_nL']} nL.", "",
           "## Errors: three readings, one model", "",
           "A: free drop, front seen from above (this PR before; assumes the front shows). B: PR 124's reading, needle "
           "in the drop, circular phase, porosity and height measured. C: needle, whole curve scaled by its plateau. "
           "**Instrument**: no model error. **Run to run**: plus the ASSUMED 8 % model error. **After SEM**: plus the "
           "campaign's systematics with the model's constant calibrated to 10 % (ASSUMED). **Before**: uncalibrated.",
           "",
           "| Forest | Reading | D, instrument | Gap: instrument | run to run | after SEM | 4V/S: instrument | "
           "run to run | after SEM | before SEM |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['label']}{'' if r['wettable'] else ' *'} | {r['reading']} | {_f(r['D_inst'])} | "
                  f"{_f(r['gap_inst'])} | {_f(r['gap_run'])} | {_f(r['gap_after'])} | {_f(r['mean_inst'])} | "
                  f"{_f(r['mean_run'])} | {_f(r['mean_after'])} | {_f(r['mean_before'], 2)} |")
    md += ["", "\\* bare forest: listed for comparison with the earlier table only; PR 124 rules out wetting it.", "",
           "## Sensitivities of reading C (instrument only, D)", "",
           "| Forest | C as above | foot width known to 6 % | source radius fitted, not assumed | B with 6 % foot | "
           "porosity from the plateau (points) |", "|---|---|---|---|---|---|"]
    for r in rows:
        if r["reading"] == "C" and r["wettable"]:
            md.append(f"| {r['label']} | {_f(r['D_inst'])} | {_f(r.get('D_inst_foot6'))} | "
                      f"{_f(r.get('D_inst_free_source'))} | {_f(r.get('B_D_inst_foot6'))} | "
                      f"{_f(r.get('eps_oil_points'), 1)} |")
    md += ["", "Inputs: `NOISE`, `SYSTEMATIC` and `FORESTS` in [`side_view.py`](../side_view.py); the fill curve in "
           "[`fill_curve.csv`](fill_curve.csv) and its checks in [`fill_curve_checks.json`](fill_curve_checks.json)."]
    (OUT / "side_view.md").write_text("\n".join(md) + "\n")
    for r in rows:
        print(f"{r['forest']:10s} {r['reading']} D_inst={_f(r['D_inst'])} gap inst/run/after={_f(r['gap_inst'])}/"
              f"{_f(r['gap_run'])}/{_f(r['gap_after'])} mean inst/run/after={_f(r['mean_inst'])}/{_f(r['mean_run'])}/"
              f"{_f(r['mean_after'])} fail={r['failed']}")


if __name__ == "__main__":
    sys.exit(main())
