"""Explicit dynamic finite elements for a homogenized CNT forest (quasi-static by slow loading).

Formulation
- Q4 elements, 2 x 2 Gauss points, axisymmetric (r, z) or plane strain (x, z); total Lagrangian
  internal forces f_a = sum P : grad_X N_a dV0 (plus the hoop term P_tt N_a / R).
- Finite strain through a corotational (Green-Naghdi) frame: the rotation R of the polar
  decomposition of F carries the material axes (nanotube axis = z in the reference state); the
  strain increment R^T sym(dF F_mid^-1) R drives the material law; Cauchy stress is rotated back.
  This is the scheme of explicit codes for anisotropic materials (for example Abaqus/Explicit with
  user materials). Under uniaxial compression with zero Poisson ratio it gives true stress against
  logarithmic strain, and true stress equals nominal stress because the area does not change.
- Central-difference time integration with a lumped (row-sum) mass, mass-proportional damping to
  reach the quasi-static state, prescribed punch displacements or penalty contact with a rigid
  frictionless indenter (flat, sphere or cone).

Material (FOREST): two networks in parallel, both with zero Poisson ratios (forests compress without
lateral expansion; Cao et al. 2005, Hutchens et al. 2011):
- A, elastic-viscoplastic, plastically compressible: yield function
  phi = sqrt(s_zz^2 + (s_rr^2 + s_tt^2)/rt^2 + s_rz^2/rs^2) <= g, associated flow, so the plastic
  Poisson ratio is zero. With rt = 1 and rs = 1/sqrt(2) this is Needleman's compressible potential
  sigma_e^2 + alpha p^2 with alpha = 4.5 (Hutchens, Needleman and Greer 2011), rescaled so that
  g is the uniaxial flow stress. The flow strength g follows a hardening-softening-hardening
  table in the plastic compaction e_v (local densification); once a point has gone past the peak,
  the peak does not return (buckles stay buckled). Overstress viscosity eta regularizes the
  softening (explicit dynamics, as in Needleman's analyses).
- B, elastic with compaction stiffening (densification), carrying the stored bending energy of the
  tubes; it drives the partial recovery on unloading and the hysteresis of cyclic tests.
- Density grading: every modulus scales with (rho(z)/rho_ref)^nE and every strength with
  (rho(z)/rho_ref)^nS, per Gauss point.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from numba import njit, prange

from .linear import GAUSS, shape_q4


# --------------------------------------------------------------------------------------------------
# geometry
def precompute(x: np.ndarray, conn: np.ndarray, axisym: bool):
    n_el = conn.shape[0]
    dNdX = np.zeros((n_el, 4, 4, 2))
    Nv = np.zeros((4, 4))
    Rg = np.zeros((n_el, 4))
    Zg = np.zeros((n_el, 4))
    dV0 = np.zeros((n_el, 4))
    xe = x[conn]
    for g, (xi, eta) in enumerate(GAUSS):
        N, dN = shape_q4(xi, eta)
        Nv[g] = N
        J = np.einsum("ai,eaj->eij", dN, xe)
        detJ = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]
        Jinv = np.empty_like(J)
        Jinv[:, 0, 0] = J[:, 1, 1] / detJ
        Jinv[:, 1, 1] = J[:, 0, 0] / detJ
        Jinv[:, 0, 1] = -J[:, 0, 1] / detJ
        Jinv[:, 1, 0] = -J[:, 1, 0] / detJ
        dNdX[:, g] = np.einsum("eij,aj->eai", Jinv, dN)
        Rg[:, g] = xe[:, :, 0] @ N
        Zg[:, g] = xe[:, :, 1] @ N
        dV0[:, g] = detJ * (2 * np.pi * Rg[:, g] if axisym else 1.0)
    return dNdX, Nv, Rg, Zg, dV0


# --------------------------------------------------------------------------------------------------
# material parameters
@dataclass
class ForestParams:
    """Reference values at rho_ref; per-point scaling by density. Units: Pa, Pa s, m."""
    EA_z: float = 10e6        # network A axial modulus
    EA_t: float = 1e6         # network A transverse modulus
    GA: float = 0.5e6         # network A shear modulus (axial-transverse)
    EB_z: float = 0.0         # network B axial modulus
    EB_t: float = 0.0
    GB: float = 0.0
    rt: float = 1.0           # transverse strength / axial strength
    rs: float = 0.7071        # shear strength / axial strength
    g_e: tuple = (0.0, 0.02, 0.10, 0.60, 0.90)          # plastic compaction breakpoints
    g_s: tuple = (0.5e5, 1.0e5, 0.8e5, 1.2e5, 1.0e6)   # flow strength at the breakpoints (Pa)
    e_peak: float = 0.02      # compaction past which the peak is gone (buckled)
    g_min_post: float = 0.8e5 # strength of buckled material below e_soft_end
    e_soft_end: float = 0.10
    Kd: float = 0.0           # densification stiffening of network B (Pa)
    cd: float = 0.6           # log compaction at which it starts
    pd: float = 2.0           # its exponent
    eta: float = 0.0          # overstress viscosity (Pa s)
    rho: float = 50.0         # mass density (kg/m3), for dynamics only
    rho_ref: float = 50.0
    nE: float = 2.0
    nS: float = 2.0
    linear: bool = False      # True: network A elastic only (verification)
    propagate: bool = True    # a buckled neighbor (above or below) removes a point's peak
    r_ten: float = 1.0        # axial tensile / compressive strength of network A: below 1, the
                              # buckled network flows back easily on unloading (recovery)

    def as_arrays(self):
        return np.array(self.g_e, float), np.array(self.g_s, float)


def point_arrays(p: ForestParams, Zg: np.ndarray, rho_of_z=None):
    """Per-point (n_el, 4, k) material arrays from a density profile rho(z) (None: uniform)."""
    if rho_of_z is None:
        rho = np.full(Zg.shape, p.rho)
    else:
        rho = rho_of_z(Zg)
    sE = (rho / p.rho_ref) ** p.nE
    sS = (rho / p.rho_ref) ** p.nS
    CA = np.stack([p.EA_t * sE, p.EA_z * sE, p.EA_t * sE, p.GA * sE], axis=-1)
    CB = np.stack([p.EB_t * sE, p.EB_z * sE, p.EB_t * sE, p.GB * sE], axis=-1)
    return rho, sE, sS, CA, CB


# --------------------------------------------------------------------------------------------------
@njit(cache=True)
def _interp(e, xs, ys):
    n = xs.shape[0]
    if e <= xs[0]:
        return ys[0]
    for i in range(n - 1):
        if e <= xs[i + 1]:
            t = (e - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    # linear extrapolation with the last slope
    t = (e - xs[n - 2]) / (xs[n - 1] - xs[n - 2])
    return ys[n - 2] + t * (ys[n - 1] - ys[n - 2])


@njit(cache=True)
def _g(e, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb):
    """Flow strength. Past its own peak, or next to a buckled neighbor (nb = 1), a point has no
    peak left: a new fold nucleates beside an existing one at the propagation (plateau) stress."""
    gv = _interp(e, ge, gs)
    if (emax > e_peak or nb > 0) and e < e_soft_end:
        gb = g_min_post
        if gb < gv:
            gv = gb
    return sS * gv


@njit(cache=True)
def _material(de, sA, eT, ev, kap, emax, CA, CB, sS, Mt, Ms, Kz, ge, gs, e_peak, g_min_post,
              e_soft_end, Kd, cd, pd, eta, dt, linear, out, nb):
    """Update one Gauss point. de: strain increment (rr, zz, tt, rz tensor). Writes stress to out.

    Returns (ev, kap, emax, tangent_max) and updates sA, eT in place.
    """
    # total strain for network B
    for i in range(3):
        eT[i] += de[i]
    eT[3] += 2.0 * de[3]          # engineering shear
    # network A trial
    tr0 = sA[0] + CA[0] * de[0]
    tr1 = sA[1] + CA[1] * de[1]
    tr2 = sA[2] + CA[2] * de[2]
    tr3 = sA[3] + CA[3] * 2.0 * de[3]
    if linear:
        sA[0], sA[1], sA[2], sA[3] = tr0, tr1, tr2, tr3
    else:
        # axial tension (reverse flow on unloading) is weighted by Kz = 1 / r_ten^2
        k1 = Kz if tr1 > 0.0 else 1.0
        phi = math.sqrt(k1 * tr1 * tr1 + Mt * (tr0 * tr0 + tr2 * tr2) + Ms * tr3 * tr3)
        g0 = _g(ev, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb)
        if phi <= g0:
            sA[0], sA[1], sA[2], sA[3] = tr0, tr1, tr2, tr3
        else:
            a0 = CA[0] * Mt
            a1 = CA[1] * k1
            a2 = CA[2] * Mt
            a3 = CA[3] * Ms
            # Newton on F(mu) = phi - g(e) - eta mu phi / dt, safeguarded by a bracket [lo, hi]
            lo = 0.0
            hi = -1.0
            mu = (phi - g0) / (phi * (eta / dt + max(a0, a1, a2, a3)))
            conv = False
            for it in range(30):
                s0 = tr0 / (1 + mu * a0)
                s1 = tr1 / (1 + mu * a1)
                s2 = tr2 / (1 + mu * a2)
                s3 = tr3 / (1 + mu * a3)
                ph = math.sqrt(k1 * s1 * s1 + Mt * (s0 * s0 + s2 * s2) + Ms * s3 * s3)
                q = Mt * s0 + k1 * s1 + Mt * s2
                dev = -mu * q
                gg = _g(ev + dev, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb)
                Fv = ph - gg - eta * mu * ph / dt
                if Fv > 0:
                    lo = mu
                else:
                    hi = mu
                if abs(Fv) < 1e-10 * (gg + 1e-30):
                    conv = True
                    break
                # derivative
                d0 = -s0 * a0 / (1 + mu * a0)
                d1 = -s1 * a1 / (1 + mu * a1)
                d2 = -s2 * a2 / (1 + mu * a2)
                d3 = -s3 * a3 / (1 + mu * a3)
                dph = (k1 * s1 * d1 + Mt * (s0 * d0 + s2 * d2) + Ms * s3 * d3) / max(ph, 1e-300)
                dde = -q - mu * (Mt * d0 + k1 * d1 + Mt * d2)
                h_e = 1e-6
                dg = (_g(ev + dev + h_e, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb) - gg) / h_e
                dF = dph - dg * dde - eta * (ph + mu * dph) / dt
                mu_new = mu - Fv / dF if dF != 0 else -1.0
                if hi > 0:
                    if not (lo < mu_new < hi):
                        mu_new = 0.5 * (lo + hi)
                elif mu_new <= lo:
                    mu_new = 2.0 * mu if mu > 0 else 1e-30
                mu = mu_new
            if not conv:
                # fall back to bisection on a guaranteed bracket
                if hi < 0:
                    hi = max(mu, 1e-30)
                    for _ in range(200):
                        s0 = tr0 / (1 + hi * a0)
                        s1 = tr1 / (1 + hi * a1)
                        s2 = tr2 / (1 + hi * a2)
                        s3 = tr3 / (1 + hi * a3)
                        ph = math.sqrt(k1 * s1 * s1 + Mt * (s0 * s0 + s2 * s2) + Ms * s3 * s3)
                        dev = -hi * (Mt * s0 + k1 * s1 + Mt * s2)
                        gg = _g(ev + dev, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb)
                        if ph - gg - eta * hi * ph / dt < 0:
                            break
                        hi *= 2.0
                for _ in range(100):
                    mid = 0.5 * (lo + hi)
                    s0 = tr0 / (1 + mid * a0)
                    s1 = tr1 / (1 + mid * a1)
                    s2 = tr2 / (1 + mid * a2)
                    s3 = tr3 / (1 + mid * a3)
                    ph = math.sqrt(k1 * s1 * s1 + Mt * (s0 * s0 + s2 * s2) + Ms * s3 * s3)
                    dev = -mid * (Mt * s0 + k1 * s1 + Mt * s2)
                    gg = _g(ev + dev, emax, sS, ge, gs, e_peak, g_min_post, e_soft_end, nb)
                    if ph - gg - eta * mid * ph / dt > 0:
                        lo = mid
                    else:
                        hi = mid
                    if hi - lo < 1e-14 * hi:
                        break
                mu = hi
            s0 = tr0 / (1 + mu * a0)
            s1 = tr1 / (1 + mu * a1)
            s2 = tr2 / (1 + mu * a2)
            s3 = tr3 / (1 + mu * a3)
            ph = math.sqrt(k1 * s1 * s1 + Mt * (s0 * s0 + s2 * s2) + Ms * s3 * s3)
            ev += -mu * (Mt * s0 + k1 * s1 + Mt * s2)
            kap += mu * ph
            sA[0], sA[1], sA[2], sA[3] = s0, s1, s2, s3
            if ev > emax:
                emax = ev
    # network B
    b0 = CB[0] * eT[0]
    b1 = CB[1] * eT[1]
    b2 = CB[2] * eT[2]
    b3 = CB[3] * eT[3]
    kt = CA[1] + CB[1]
    c = -eT[1]
    if Kd > 0.0 and c > cd:
        b1 -= sS * Kd * (c - cd) ** pd
        kt += sS * Kd * pd * (c - cd) ** (pd - 1.0)
    out[0] = sA[0] + b0
    out[1] = sA[1] + b1
    out[2] = sA[2] + b2
    out[3] = sA[3] + b3
    return ev, kap, emax, kt


@njit(parallel=True, cache=True)
def internal_forces(u, u_old, conn, dNdX, Nv, Rg, dV0, axisym, sA, eT, ev, kap, emax, sig,
                    CA, CB, sS, Mt, Ms, Kz, ge, gs, e_peak, g_min_post, e_soft_end, Kd, cd, pd, eta, dt,
                    linear, fe, ktan, work, nbf):
    n_el = conn.shape[0]
    for e in prange(n_el):
        for a in range(8):
            fe[e, a] = 0.0
        kmax = 0.0
        de = np.empty(4)
        out = np.empty(4)
        for g in range(4):
            # deformation gradients at n and n+1
            F00 = 1.0
            F01 = 0.0
            F10 = 0.0
            F11 = 1.0
            G00 = 1.0
            G01 = 0.0
            G10 = 0.0
            G11 = 1.0
            ur = 0.0
            ur0 = 0.0
            for a in range(4):
                n = conn[e, a]
                dx = dNdX[e, g, a, 0]
                dz = dNdX[e, g, a, 1]
                F00 += u[2 * n] * dx
                F01 += u[2 * n] * dz
                F10 += u[2 * n + 1] * dx
                F11 += u[2 * n + 1] * dz
                G00 += u_old[2 * n] * dx
                G01 += u_old[2 * n] * dz
                G10 += u_old[2 * n + 1] * dx
                G11 += u_old[2 * n + 1] * dz
                ur += Nv[g, a] * u[2 * n]
                ur0 += Nv[g, a] * u_old[2 * n]
            if axisym:
                Ftt = 1.0 + ur / Rg[e, g]
                Gtt = 1.0 + ur0 / Rg[e, g]
            else:
                Ftt = 1.0
                Gtt = 1.0
            # midpoint
            M00 = 0.5 * (F00 + G00)
            M01 = 0.5 * (F01 + G01)
            M10 = 0.5 * (F10 + G10)
            M11 = 0.5 * (F11 + G11)
            detM = M00 * M11 - M01 * M10
            i00 = M11 / detM
            i01 = -M01 / detM
            i10 = -M10 / detM
            i11 = M00 / detM
            d00 = F00 - G00
            d01 = F01 - G01
            d10 = F10 - G10
            d11 = F11 - G11
            L00 = d00 * i00 + d01 * i10
            L01 = d00 * i01 + d01 * i11
            L10 = d10 * i00 + d11 * i10
            L11 = d10 * i01 + d11 * i11
            D00 = L00
            D11 = L11
            D01 = 0.5 * (L01 + L10)
            Dtt = (Ftt - Gtt) / (0.5 * (Ftt + Gtt))
            # rotation at the midpoint
            aa = M00 + M11
            bb = M10 - M01
            nn = math.sqrt(aa * aa + bb * bb)
            c = aa / nn
            s = bb / nn
            # unrotated D: R^T D R
            de[0] = c * c * D00 + 2 * c * s * D01 + s * s * D11
            de[1] = s * s * D00 - 2 * c * s * D01 + c * c * D11
            de[3] = (c * c - s * s) * D01 + c * s * (D11 - D00)
            de[2] = Dtt
            sa = sA[e, g]
            et = eT[e, g]
            ev_, kap_, emax_, kt = _material(de, sa, et, ev[e, g], kap[e, g], emax[e, g], CA[e, g], CB[e, g],
                                              sS[e, g], Mt, Ms, Kz, ge, gs, e_peak, g_min_post, e_soft_end,
                                              Kd, cd, pd, eta, dt, linear, out, nbf[e])
            ev[e, g] = ev_
            kap[e, g] = kap_
            emax[e, g] = emax_
            if kt > kmax:
                kmax = kt
            # rotate the stress with R at n+1
            aa = F00 + F11
            bb = F10 - F01
            nn = math.sqrt(aa * aa + bb * bb)
            c = aa / nn
            s = bb / nn
            h00 = out[0]
            h11 = out[1]
            h01 = out[3]
            S00 = c * c * h00 - 2 * c * s * h01 + s * s * h11
            S11 = s * s * h00 + 2 * c * s * h01 + c * c * h11
            S01 = c * s * (h00 - h11) + (c * c - s * s) * h01
            Stt = out[2]
            sig[e, g, 0] = S00
            sig[e, g, 1] = S11
            sig[e, g, 2] = Stt
            sig[e, g, 3] = S01
            # first Piola-Kirchhoff P = J sigma F^-T
            detF = F00 * F11 - F01 * F10
            J = detF * Ftt
            f00 = F11 / detF
            f01 = -F10 / detF
            f10 = -F01 / detF
            f11 = F00 / detF   # f = F^-T
            P00 = J * (S00 * f00 + S01 * f10)
            P01 = J * (S00 * f01 + S01 * f11)
            P10 = J * (S01 * f00 + S11 * f10)
            P11 = J * (S01 * f01 + S11 * f11)
            Ptt = J * Stt / Ftt
            w = dV0[e, g]
            for a in range(4):
                dx = dNdX[e, g, a, 0]
                dz = dNdX[e, g, a, 1]
                fr = P00 * dx + P01 * dz
                if axisym:
                    fr += Ptt * Nv[g, a] / Rg[e, g]
                fz = P10 * dx + P11 * dz
                fe[e, 2 * a] += fr * w
                fe[e, 2 * a + 1] += fz * w
        ktan[e] = kmax


# --------------------------------------------------------------------------------------------------
@dataclass
class Indenter:
    kind: str = "flat"       # "flat" (prescribed nodes), "sphere", "cone", "flat_penalty"
    a: float = 0.5e-3        # flat punch radius
    R: float = 0.5e-3        # sphere radius
    half_angle_deg: float = 70.3  # cone half angle
    tip_flat: float = 0.0    # cone: radius of a flat at the tip
    bonded: bool = False     # flat: u_r = 0 under the punch
    beta: float = 20.0       # penalty factor

    def surface(self, r):
        """Height of the indenter's lower surface above its lowest point, at radius r (inf: none)."""
        if self.kind == "sphere":
            out = np.full_like(r, np.inf)
            m = r < self.R
            out[m] = self.R - np.sqrt(self.R ** 2 - r[m] ** 2)
            return out
        if self.kind == "cone":
            t = np.tan(np.radians(90 - self.half_angle_deg))
            return np.where(r <= self.tip_flat, 0.0, (r - self.tip_flat) * t)
        if self.kind == "flat_penalty":
            return np.where(r <= self.a, 0.0, np.inf)
        raise ValueError(self.kind)


@dataclass
class Result:
    t: list = field(default_factory=list)
    delta: list = field(default_factory=list)
    F: list = field(default_factory=list)
    F_base: list = field(default_factory=list)
    KE: list = field(default_factory=list)
    W_ext: list = field(default_factory=list)
    snaps: list = field(default_factory=list)


def run(mesh, params: ForestParams, history, indenter: Indenter, rho_of_z=None, n_out: int = 400,
        cfl: float = 0.6, xi: float = 0.5, snap_every: int | None = None, lateral_free: bool = True,
        T_total: float | None = None, verbose: bool = False, fixed_outer: bool = False):
    """Quasi-static explicit run.

    history: callable s -> delta (s in [0, 1] is the normalized time; delta > 0 pushes down).
    T_total: total simulated time; default 400 axial wave transits of the forest height.
    Returns a Result with force (N, compression positive) against punch displacement.
    """
    x, conn, axisym = mesh.x, mesh.conn, mesh.axisym
    n_nodes = x.shape[0]
    dNdX, Nv, Rg, Zg, dV0 = precompute(x, conn, axisym)
    rho, sE, sS, CA, CB = point_arrays(params, Zg, rho_of_z)
    # lumped mass (row sum)
    m = np.zeros(n_nodes)
    me = np.einsum("ga,eg,eg->ea", Nv, rho, dV0)
    np.add.at(m, conn, me)
    mdof = np.repeat(m, 2)
    # element sizes and wave speeds
    xe = x[conn]
    h_r = np.abs(xe[:, 1, 0] - xe[:, 0, 0])
    h_z = np.abs(xe[:, 3, 1] - xe[:, 0, 1])
    h_min = np.minimum(h_r, h_z)
    H = x[:, 1].max() - x[:, 1].min()
    c_ax = np.sqrt((CA[:, :, 1] + CB[:, :, 1]).max() / rho.min())
    if T_total is None:
        T_total = 400.0 * H / c_ax
    # boundary conditions
    fixed = np.zeros(2 * n_nodes, bool)
    bottom = mesh.sets["bottom"]
    fixed[2 * bottom] = True
    fixed[2 * bottom + 1] = True
    if axisym:
        fixed[2 * mesh.sets["axis"]] = True
    if fixed_outer:
        fixed[2 * mesh.sets["outer"]] = True
    punch_nodes = np.array([], int)
    if indenter.kind == "flat":
        punch_nodes = mesh.sets["punch"]
        fixed[2 * punch_nodes + 1] = True
        if indenter.bonded:
            fixed[2 * punch_nodes] = True
    top = mesh.sets["top"]
    # penalty stiffness per top node: beta * axial stiffness of the element column below it
    kpen = None
    if indenter.kind != "flat":
        area = np.zeros(n_nodes)
        # tributary area of top nodes from the top elements' upper edges
        topel = np.where(np.isin(conn[:, 2], top) & np.isin(conn[:, 3], top))[0]
        for e in topel:
            n2, n3 = conn[e, 2], conn[e, 3]
            r2, r3 = x[n2, 0], x[n3, 0]
            if axisym:
                A = np.pi * abs(r2 ** 2 - r3 ** 2)
            else:
                A = abs(r2 - r3)
            area[n2] += A / 2
            area[n3] += A / 2
        Etop = (CA[topel, :, 1] + CB[topel, :, 1]).mean()
        hz_top = h_z[topel].mean()
        kpen = indenter.beta * Etop * area[top] / hz_top
    # state
    n_el = conn.shape[0]
    sA = np.zeros((n_el, 4, 4))
    eT = np.zeros((n_el, 4, 4))
    ev = np.zeros((n_el, 4))
    kap = np.zeros((n_el, 4))
    emax = np.zeros((n_el, 4))
    sig = np.zeros((n_el, 4, 4))
    fe = np.zeros((n_el, 8))
    ktan = np.zeros(n_el)
    work = np.zeros(1)
    ge, gs = params.as_arrays()
    Mt = 1.0 / params.rt ** 2
    Ms = 1.0 / params.rs ** 2
    Kz = 1.0 / params.r_ten ** 2
    dofs = np.stack([2 * conn, 2 * conn + 1], axis=2).reshape(n_el, 8)
    ner = mesh.nr - 1  # elements per row (structured mesh)
    nbf = np.zeros(n_el, np.int64)
    use_nb = bool(getattr(params, "propagate", True))
    u = np.zeros(2 * n_nodes)
    v = np.zeros(2 * n_nodes)
    f_int = np.zeros(2 * n_nodes)
    # time step from the elastic wave speed (updated with the tangent stiffness)
    c_el = np.sqrt((CA[:, :, 1] + CB[:, :, 1] + CA[:, :, 0]).max(axis=1) / rho.min(axis=1))
    dt = cfl * np.min(h_min / c_el)
    if kpen is not None:
        dt = min(dt, cfl * 2.0 / np.sqrt((kpen / m[top]).max()))
    omega1 = 0.5 * np.pi * c_ax / H
    alpha = 2.0 * xi * omega1
    res = Result()
    t = 0.0
    out_every = T_total / n_out
    next_out = 0.0
    step = 0
    W = 0.0
    F_prev = 0.0
    d_prev = 0.0
    snap_t = None if snap_every is None else T_total / snap_every
    next_snap = 0.0
    while t < T_total:
        s1 = min((t + dt) / T_total, 1.0)
        d1 = history(s1)
        u_old = u.copy()
        # central difference: v at n+1/2
        a_ = (-(f_int) - alpha * mdof * v) / mdof
        v = v + dt * a_
        v[fixed] = 0.0
        u = u + dt * v
        if indenter.kind == "flat":
            u[2 * punch_nodes + 1] = -d1
        # contact (penalty) on top nodes
        fc = np.zeros(2 * n_nodes)
        Fc = 0.0
        if kpen is not None:
            zt = x[top, 1] + u[2 * top + 1]
            rt = x[top, 0] + u[2 * top]
            H0 = x[top, 1].max()
            z_ind = H0 - d1 + indenter.surface(rt)
            pen = zt - z_ind
            act = pen > 0
            fz = -kpen * np.where(act, pen, 0.0)
            fc[2 * top + 1] = fz
            Fc = -fz.sum()
        internal_forces(u, u_old, conn, dNdX, Nv, Rg, dV0, axisym, sA, eT, ev, kap, emax, sig,
                        CA, CB, sS, Mt, Ms, Kz, ge, gs, params.e_peak, params.g_min_post, params.e_soft_end,
                        params.Kd, params.cd, params.pd, params.eta * 1.0, dt, params.linear, fe, ktan, work, nbf)
        if use_nb and not params.linear:
            bk = emax.max(axis=1) > params.e_peak
            nbf[:] = 0
            nbf[ner:] |= bk[:-ner]
            nbf[:-ner] |= bk[ner:]
        if not np.isfinite(fe).all():
            bad = np.where(~np.isfinite(fe).all(axis=1))[0]
            err = FloatingPointError(f"non-finite internal force at step {step}, t={t:.3e}, delta={d1:.3e}, "
                                     f"elements {bad[:5]} (of {len(bad)}), dt={dt:.3e}")
            err.partial = res          # the curve up to the instability
            err.bad_elements = bad
            raise err
        f_int = np.zeros(2 * n_nodes)
        np.add.at(f_int, dofs.ravel(), fe.ravel())
        f_int -= fc
        t += dt
        step += 1
        if indenter.kind == "flat":
            F = -f_int[2 * punch_nodes + 1].sum()
        else:
            F = Fc
        W += 0.5 * (F + F_prev) * (d1 - d_prev)
        F_prev, d_prev = F, d1
        if t >= next_out or t >= T_total:
            Fb = f_int[2 * bottom + 1].sum()
            KE = 0.5 * np.sum(mdof * v ** 2)
            res.t.append(t)
            res.delta.append(d1)
            res.F.append(F)
            res.F_base.append(Fb)
            res.KE.append(KE)
            res.W_ext.append(W)
            next_out += out_every
            if verbose and len(res.t) % 50 == 0:
                print(f"  t={t:.3e} step={step} delta={d1:.3e} F={F:.4e} Fbase={Fb:.4e} KE/W={KE / max(abs(W), 1e-30):.2e}")
        if snap_t is not None and t >= next_snap:
            res.snaps.append({"t": t, "delta": d1, "F": F, "u": u.copy(), "ev": ev.mean(axis=1).copy(),
                              "szz": sig[:, :, 1].mean(axis=1).copy(), "srz": sig[:, :, 3].mean(axis=1).copy(),
                              "emax": emax.max(axis=1).copy()})
            next_snap += snap_t
        if step % 200 == 0:
            c_el = np.sqrt(np.maximum(ktan, 1e-30) / rho.min(axis=1))
            dt_new = cfl * np.min(h_min / c_el)
            if kpen is not None:
                dt_new = min(dt_new, cfl * 2.0 / np.sqrt((kpen / m[top]).max()))
            dt = min(dt_new, 1.5 * dt)
    res.steps = step
    res.dt_last = dt
    res.state = {"ev": ev, "kap": kap, "emax": emax, "sig": sig, "u": u}
    return res
