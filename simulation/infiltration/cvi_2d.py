#!/usr/bin/env python3
"""Two-dimensional infiltration of a patterned forest feature: a line (planar x-z) or a unit cell
around a vapor-access hole or a post (axisymmetric r-z), with anisotropic transition-regime
diffusion along the tubes (z) and across them (x or r).

Same physics as cvi_model.py (structure, Bosanquet diffusivity, first-order deposition, optional
thermal gradient is not included here), on a 2-D finite-volume grid:

* forest cells carry tubes (tube length per volume n); "void" cells (a vapor-access hole on the
  axis, or a slot) carry none and conduct gas with the hole's own Knudsen diffusivity;
* along the tubes D_z = eps / tau_z * g_z(eps) * D_B, across them D_x = eps / tau_x * g_x(eps) * D_B,
  with g = ((eps - eps_p) / (1 - eps_p))^alpha for each direction (Tomadakis and Sotirchos form);
* the top (z = H) and, for an isolated feature, the side (x = x_max) see the gas through the
  boundary-layer conductance; the axis or centerline and the substrate carry no flux.

Validation in validate_2d(): with closed sides and no hole the 2-D solver reproduces the 1-D model
(mass history and profile), and carbon is conserved.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.integrate import solve_ivp

import cvi_model as cm
import gas_props as gp


@dataclass
class Geometry2D:
    kind: str = "planar"       # "planar" (x, z per unit length) or "axi" (r, z)
    H: float = 200e-6          # forest height, m
    x_max: float = 25e-6       # half-width of a line (planar) or unit-cell radius (axi), m
    x_hole: float = 0.0        # radius (axi) or half-width (planar) of an open hole/slot at x = 0, m
    side: str = "open"         # boundary at x = x_max: "open" or "symmetry"
    Nx: int = 40
    Nz: int = 60
    grade_z: float = 10.0      # bottom/top cell height ratio
    grade_x: float = 1.0       # inner/outer cell width ratio in the forest part (>1 refines toward x_max)


@dataclass
class Aniso:
    tau_z: float = 1.0
    tau_kz: float | None = None    # Knudsen tortuosity along the tubes (None: tau_z); Ofori-Sotirchos 1996: 0.541
    eps_p_z: float = 0.0
    alpha_z: float = 0.0
    tau_x: float = 1.0
    eps_p_x: float = 0.33      # random parallel fibers, transverse (Tomadakis and Sotirchos 1993)
    alpha_x: float = 0.707


def _graded(L0: float, L1: float, N: int, grade: float, refine_end: bool) -> np.ndarray:
    """Faces from L0 to L1 with N cells, geometric grading; refine_end=True makes the last cell
    `grade` times smaller than the first."""
    if N <= 0:
        return np.array([L0])
    if grade == 1.0 or N == 1:
        w = np.full(N, (L1 - L0) / N)
    else:
        q = grade ** (-1.0 / (N - 1))
        w = q ** np.arange(N)
        if not refine_end:
            w = w[::-1]
        w *= (L1 - L0) / w.sum()
    f = L0 + np.concatenate([[0.0], np.cumsum(w)])
    f[-1] = L1
    return f


class Model2D:
    def __init__(self, f: cm.Forest, p: cm.Process, g: Geometry2D, an: Aniso):
        self.f, self.p, self.g, self.an = f, p, g, an
        # x faces: hole part (if any) then forest part
        if g.x_hole > 0:
            nh = max(4, g.Nx // 5)
            xf_h = _graded(0.0, g.x_hole, nh, 1.0, False)
            xf_f = _graded(g.x_hole, g.x_max, g.Nx - nh, g.grade_x, g.side == "open")
            self.xf = np.concatenate([xf_h, xf_f[1:]])
            self.is_forest_x = np.concatenate([np.zeros(nh, bool), np.ones(g.Nx - nh, bool)])
        else:
            self.xf = _graded(0.0, g.x_max, g.Nx, g.grade_x, g.side == "open")
            self.is_forest_x = np.ones(g.Nx, bool)
        self.zf = _graded(0.0, g.H, g.Nz, g.grade_z, True)
        self.xc = 0.5 * (self.xf[1:] + self.xf[:-1])
        self.zc = 0.5 * (self.zf[1:] + self.zf[:-1])
        self.dx = np.diff(self.xf)
        self.dz = np.diff(self.zf)
        Nx, Nz = g.Nx, g.Nz
        self.N = Nx * Nz
        # geometric factors: cell volume, x-face areas (Nx+1 faces per row), z-face areas
        if g.kind == "axi":
            ring = math.pi * (self.xf[1:] ** 2 - self.xf[:-1] ** 2)        # (Nx,)
            self.vol = np.outer(self.dz, ring)                                # (Nz, Nx)
            self.ax = np.outer(self.dz, 2 * math.pi * self.xf)                # (Nz, Nx+1)
            self.az = np.tile(ring, (Nz + 1, 1))                              # (Nz+1, Nx)
        else:
            self.vol = np.outer(self.dz, self.dx)
            self.ax = np.outer(self.dz, np.ones(Nx + 1))
            self.az = np.tile(self.dx, (Nz + 1, 1))
        self.forest = np.tile(self.is_forest_x, (Nz, 1))                      # (Nz, Nx)
        self.rc = cm.r_closed(f)
        self.idx = np.arange(self.N).reshape(Nz, Nx)
        self.dm = {s: gp.d_mix(s, p.x, p.T, p.P) for s in cm.carbon_species(p)}
        self.ctot = gp.concentration(p.T, p.P)

    # ---------------------------------------------------------------------------------------
    def fields(self, r: np.ndarray):
        """Porosity and S_v on the grid (void cells: eps 1, S_v 0)."""
        eps, sv = cm.structure(self.f, r.ravel())
        eps = eps.reshape(r.shape)
        sv = sv.reshape(r.shape)
        eps = np.where(self.forest, eps, 1.0)
        sv = np.where(self.forest, sv, 0.0)
        return eps, sv

    def diffusivities(self, sp_name: str, eps, sv):
        p, an, g = self.p, self.an, self.g
        vbar = gp.mean_speed(sp_name, p.T)
        with np.errstate(divide="ignore", invalid="ignore"):
            dp = np.where(sv > 0, 4.0 * eps / np.maximum(sv, 1e-300), 0.0)
        # void cells: the hole's own diameter (axi) or slot width (planar)
        d_void = 2.0 * g.x_hole if g.x_hole > 0 else 1.0
        dp = np.where(self.forest, dp, d_void)
        dk = dp / 3.0 * vbar
        dm = self.dm[sp_name]
        db = np.where(dk > 0, 1.0 / (1.0 / dm + 1.0 / np.maximum(dk, 1e-300)), 0.0)
        tkz = an.tau_z if an.tau_kz is None else an.tau_kz
        dbz = np.where(dk > 0, 1.0 / (an.tau_z / dm + tkz / np.maximum(dk, 1e-300)), 0.0)

        def gfac(e, ep, al):
            gg = np.clip((e - ep) / (1.0 - ep), 0.0, 1.0)
            gg = np.where(e > ep, gg ** al if al > 0 else 1.0, 0.0)
            return gg
        Dz = np.where(self.forest, eps * gfac(eps, an.eps_p_z, an.alpha_z) * dbz, db)
        Dx = np.where(self.forest, eps / an.tau_x * gfac(eps, an.eps_p_x, an.alpha_x) * db, db)
        return np.maximum(Dx, 1e-30), np.maximum(Dz, 1e-30)

    def solve_gas(self, r: np.ndarray):
        """Quasi-steady concentrations of every carbon species; returns (c dict, eps, sv)."""
        g, p = self.g, self.p
        Nz, Nx = r.shape
        eps, sv = self.fields(r)
        out = {}
        for s in cm.carbon_species(p):
            ks = float(p.kinetics[s].k(p.T)) * p.k_scale
            Dx, Dz = self.diffusivities(s, eps, sv)
            km = self.dm[s] / p.delta_bl
            cinf = p.x[s] * self.ctot
            rows, cols, vals = [], [], []
            diag = (self.vol * sv * ks).copy()
            b = np.zeros((Nz, Nx))
            # x faces between columns i and i+1
            if Nx > 1:
                dl = self.xf[1:-1] - self.xc[:-1]
                dr = self.xc[1:] - self.xf[1:-1]
                G = self.ax[:, 1:-1] / (dl / Dx[:, :-1] + dr / Dx[:, 1:])
                P = self.idx[:, :-1].ravel(); Q = self.idx[:, 1:].ravel(); Gr = G.ravel()
                rows += [P, Q]; cols += [Q, P]; vals += [-Gr, -Gr]
                diag[:, :-1] += G
                diag[:, 1:] += G
            # z faces between rows j and j+1
            if Nz > 1:
                dl = (self.zf[1:-1] - self.zc[:-1])[:, None]
                dr = (self.zc[1:] - self.zf[1:-1])[:, None]
                G = self.az[1:-1, :] / (dl / Dz[:-1, :] + dr / Dz[1:, :])
                P = self.idx[:-1, :].ravel(); Q = self.idx[1:, :].ravel(); Gr = G.ravel()
                rows += [P, Q]; cols += [Q, P]; vals += [-Gr, -Gr]
                diag[:-1, :] += G
                diag[1:, :] += G
            # top boundary (z = H)
            Gt = self.az[-1, :] / ((g.H - self.zc[-1]) / Dz[-1, :] + 1.0 / km)
            diag[-1, :] += Gt
            b[-1, :] += Gt * cinf
            # side boundary (x = x_max)
            if g.side == "open":
                Gs = self.ax[:, -1] / ((g.x_max - self.xc[-1]) / Dx[:, -1] + 1.0 / km)
                diag[:, -1] += Gs
                b[:, -1] += Gs * cinf
            rows.append(self.idx.ravel()); cols.append(self.idx.ravel()); vals.append(diag.ravel())
            A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                              shape=(self.N, self.N))
            c = spla.spsolve(A.tocsc(), b.ravel()).reshape(Nz, Nx)
            out[s] = (np.maximum(c, 0.0), ks, cinf, Gt, (Gs if g.side == "open" else None))
        return out, eps, sv

    def velocity(self, r: np.ndarray) -> np.ndarray:
        sol, eps, sv = self.solve_gas(r)
        v = np.zeros_like(r)
        for s, (c, ks, *_rest) in sol.items():
            v += gp.SPECIES[s].nC * ks * c
        v *= self.p.M_dep / self.p.rho_pyc
        v = np.where(self.forest & (r < self.rc), v, 0.0)
        return v

    def density(self, r: np.ndarray) -> np.ndarray:
        rho = cm.density(self.f, self.p, r.ravel()).reshape(r.shape)
        return np.where(self.forest, rho, 0.0)

    def mass(self, r: np.ndarray) -> float:
        """Deposited mass in the domain (kg per m of line length for planar, kg per unit cell for axi)."""
        rho = self.density(r)
        return float(np.sum(np.where(self.forest, rho - self.f.rho_f, 0.0) * self.vol))

    def run(self, t_end: float, n_out: int = 61, rtol: float = 1e-5, max_step: float = 120.0):
        Nz, Nx = self.g.Nz, self.g.Nx
        r0 = np.full((Nz, Nx), self.f.r0)

        def rhs(t, y):
            return self.velocity(np.minimum(y.reshape(Nz, Nx), self.rc)).ravel()

        t_eval = np.linspace(0.0, t_end, n_out)
        sol = solve_ivp(rhs, (0.0, t_end), r0.ravel(), method="RK45", t_eval=t_eval, rtol=rtol,
                        atol=1e-13, max_step=max_step)
        if not sol.success:
            raise RuntimeError(sol.message)
        R = np.minimum(sol.y.T.reshape(len(sol.t), Nz, Nx), self.rc)
        return sol.t, R, int(sol.nfev)


def validate_2d() -> dict:
    """2-D with closed sides and no hole must reproduce the 1-D model; carbon must be conserved."""
    f = cm.Forest(H=300e-6, d_out=8e-9, d_in=4e-9, rho_f=20.0)
    p = cm.Process(kinetics={"C2H4": cm.Kinetics(2e-5, 0.0, 1173.15)})
    g = Geometry2D(kind="planar", H=f.H, x_max=20e-6, side="symmetry", Nx=4, Nz=60, grade_z=10.0)
    m2 = Model2D(f, p, g, Aniso(eps_p_x=0.0, alpha_x=0.0))
    t_end = 300.0
    t, R, nfev = m2.run(t_end, n_out=31, rtol=1e-7)
    mass2 = np.array([m2.mass(R[k]) for k in range(len(t))]) / g.x_max      # per unit area
    nm = cm.Numerics(N=60, grade=10.0, t_end=t_end, n_out=31, rtol=1e-7)
    res1 = cm.simulate(f, p, nm, eps_seal=-1.0)                                 # no sealing cut-off
    rel = float(np.max(np.abs(mass2[1:] - res1.m_area[1:]) / res1.m_area[1:]))
    prof2 = m2.density(R[-1])[:, 0]
    prof_rel = float(np.max(np.abs(prof2 - res1.rho[-1]) / res1.rho[-1]))
    # conservation in an open-sided axisymmetric case with a hole: mass = integral of boundary flux
    g2 = Geometry2D(kind="axi", H=100e-6, x_max=15e-6, x_hole=1.5e-6, side="symmetry", Nx=30, Nz=40)
    m3 = Model2D(f, p, g2, Aniso())
    t3, R3, _ = m3.run(120.0, n_out=241, rtol=1e-7)
    flux = []
    for k in range(len(t3)):
        sol, _, _ = m3.solve_gas(R3[k])
        tot = 0.0
        for s, (c, ks, cinf, Gt, Gs) in sol.items():
            tot += gp.SPECIES[s].nC * float(np.sum(Gt * (cinf - c[-1, :])))
            if Gs is not None:
                tot += gp.SPECIES[s].nC * float(np.sum(Gs * (cinf - c[:, -1])))
        flux.append(tot * p.M_dep)
    flux = np.array(flux)
    integ = float(np.sum(0.5 * (flux[1:] + flux[:-1]) * np.diff(t3)))
    mass3 = m3.mass(R3[-1])
    rel3 = abs(integ - mass3) / mass3
    return {"one_d_mass_max_rel_diff": rel, "one_d_profile_max_rel_diff": prof_rel,
            "axi_conservation_rel_diff": rel3, "nfev_2d": nfev,
            "pass": bool(rel < 1e-3 and prof_rel < 1e-3 and rel3 < 2e-3)}


if __name__ == "__main__":
    import json
    print(json.dumps(validate_2d(), indent=1))
