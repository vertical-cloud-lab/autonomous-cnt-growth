"""Shared physics for the CNT twin's truths: closed forms with their sources.

The CNT counterpart of byu-vcl's ``vertical-lab/twin/physics.py`` (atomizer, melt pools). The truths
(``twin/truth_growth.py``, ``twin/truth_mech.py``) build on these. Every form here comes from this
repository's simulation wave (PR 42, branch ``claude/simulation-wave``) or the campaign run on PR 70
(``simulation/campaign/virtual_lab.py``), with the published source it rests on. Constants that are ours
say "assumed".

Growth
  * Catalyst death as a stretched exponential, live fraction f(t) = exp(-(t/tau)^k), height
    H(t) = v0 * int_0^min(t, t_c) f(s) ds (run 5, ``simulation/growth-kinetics/kinetics.py``: k = 0.44 to
    0.97 on Einarsson et al. 2008, arXiv:0708.1682). With k = 1 this is the exponential-decay model of
    Futaba et al. 2005 (PRL 95, 056104).
  * Collective stop: growth ends when the live fraction falls below f_c, because the remaining tubes can
    no longer lift the crust (run 9, ``simulation/mesoscale/termination/models.py`` M2/M4; Bedewy et al.
    2009, JPCC 113, 20576, doi:10.1021/jp904152v).
  * Areal mass: new slices hold only live tubes, so dm/dt = rho0 * v0 * f(t) g(t), with g the per-tube
    rate (run 9's M4 has g = f), and the mean density falls as the forest ages (Bedewy 2009, Fig. 3). The
    truth lets the live tubes keep most of their rate while their number falls (g decays R_v times slower than
    f), as Bedewy 2009 observed: the height rate holds while the density decays, then growth stops abruptly.
  * Tubes: outer diameter from the Fe film (an assumed power law through Bedewy 2009's 11 nm at 1 nm Fe
    after ripening, and Kane 2018's 14.8 nm at 4 nm Fe), wall count from the 0.34 nm interlayer spacing
    with an inner diameter near half the outer one, linear mass from the wall density 2.2 g/cm^3
    (Bedewy 2009, Eq. 4).
  * Preheat: first-order C2H4 conversion in the preheat tube, a = 1 - exp(-k_p(T_p) t_res), with
    k_p = kp0 exp(-E_p / k_B T_p) (run 3, gas chemistry; Norinaga et al. 2006 to 2008 for the rates).
Mechanics
  * Open-cell foam scaling E = E_ref (rho / rho_ref)^n (Gibson and Ashby; n = 2.8 for as-grown and
    ALD-coated forest micropillars, Brieland-Shoultz et al. 2014, Adv. Funct. Mater. 24, 5728).
  * Waviness knock-down of the axial modulus (Cebeci et al. 2009, Compos. Sci. Technol. 69, 2649;
    Run 10's ``forest_waviness_vs_volume_fraction.csv``).
  * Flat punch on a transversely isotropic half-space, P = 2 a M3 delta (Sneddon 1965; Delafargue and
    Ulm 2004, Int. J. Solids Struct. 41, 7351), from run 6's ``forestfe/analytic.py``.

All arrays broadcast. Temperatures in degrees C unless a name ends in ``_K``.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import special

KB = 8.617333262e-5           # eV/K
T_REF_C = 750.0               # BYU's growth temperature (Song 2011, Moulton 2010)
T_REF_K = T_REF_C + 273.15
P_ATM_KPA = 101.325
RHO_WALL = 2.2                # g/cm^3, graphitic wall density (Bedewy 2009, Eq. 4)
INTERLAYER_NM = 0.34          # graphite interlayer spacing


# ------------------------------------------------------------------ small helpers
def sig(z):
    return 1.0 / (1.0 + np.exp(-np.asarray(z, float)))


def arrhenius(E_eV, T_C, T_ref_C=T_REF_C):
    """exp(-E/k_B (1/T - 1/T_ref)): the factor by which a rate with activation energy E changes from
    T_ref to T."""
    T_K = np.asarray(T_C, float) + 273.15
    return np.exp(-np.asarray(E_eV) / KB * (1.0 / T_K - 1.0 / (T_ref_C + 273.15)))


def gauss_log(x, x_opt, width):
    """A bump in ln(x): exp(-(ln(x/x_opt))^2 / (2 width^2))."""
    return np.exp(-np.log(np.asarray(x, float) / x_opt) ** 2 / (2.0 * width ** 2))


# ------------------------------------------------------------------ catalyst lifetime and growth curves
def live_fraction(t, tau, k):
    return np.exp(-(np.clip(t, 0.0, None) / tau) ** k)


def weib_int(t, tau, k):
    """int_0^t exp(-(s/tau)^k) ds (closed form through the regularized lower incomplete gamma)."""
    a = 1.0 / np.asarray(k, float)
    t = np.clip(np.asarray(t, float), 0.0, None)
    return tau / k * special.gamma(a) * special.gammainc(a, (t / tau) ** k)


def weib2_int(t, tau, k):
    """int_0^t exp(-2 (s/tau)^k) ds."""
    return weib_int(t, tau / 2.0 ** (1.0 / np.asarray(k, float)), k)


def collective_stop(tau, k, f_c):
    """Time at which the live fraction reaches f_c (growth stops there, run 9)."""
    return tau * (-math.log(f_c)) ** (1.0 / np.asarray(k, float))


def height_curve(t, v0, tau, k, t_c):
    """Forest height at time t (same length unit as v0 * time) for the stretched-exponential model with a
    collective stop at t_c."""
    return v0 * weib_int(np.minimum(t, t_c), tau, k)


def terminal_height(v0, tau, k, t_c):
    return v0 * weib_int(t_c, tau, k)


def mean_density_ratio(t, tau, k, t_c, R_v=1.0):
    """Mean density of the forest at time t relative to the first-grown slice. A slice grown at s holds the live
    tubes, density ~ f(s) = exp(-(s/tau)^k), and is v0 g(s) ds thick, g(s) = exp(-(s/(R_v tau))^k) the
    per-tube rate (R_v = 1 is run 9's M4, where both decay together)."""
    te = np.maximum(np.minimum(t, t_c), 1e-9)
    return mass_integral(te, tau, k, R_v) / weib_int(te, R_v * tau, k)


def mass_integral(t, tau, k, R_v=1.0):
    """int_0^t f(s) g(s) ds = int exp(-(s/tau)^k (1 + R_v^-k)) ds (areal mass per rho0 v0)."""
    k = np.asarray(k, float)
    return weib_int(t, tau / (1.0 + np.asarray(R_v, float) ** (-k)) ** (1.0 / k), k)


def base_density_ratio(t, tau, k, t_c):
    """Density of the slice grown at time t relative to the first slice: f(t) (M4). The base of a forest
    that stopped at t_c has f_c of the crust's density, which is where it buckles first (run 6)."""
    return live_fraction(np.minimum(t, t_c), tau, k)


# ------------------------------------------------------------------ gas and preheat
def gas_fractions(x_c2h4, s_h2, f_he, h2_cap=0.6):
    """Mole fractions (C2H4, H2, He, Ar) from the campaign's inputs: C2H4 fraction, the H2 share of the
    rest (capped at 60 % H2 overall) and the He share of the inert balance (virtual_lab.gas)."""
    xc = np.asarray(x_c2h4, float)
    xh = np.asarray(s_h2, float) * np.minimum(h2_cap, 1.0 - xc)
    xi = 1.0 - xc - xh
    return xc, xh, np.asarray(f_he, float) * xi, (1.0 - np.asarray(f_he, float)) * xi


def residence_time_cell(Q_sccm, Tp_C):
    """Gas residence time (s) in this cell's preheat tube: 0.66 s at 1200 sccm and 750 C (ping C's
    preheat_residence figure, from runs 2 and 3), inversely with flow and with the gas temperature."""
    TpK = np.asarray(Tp_C, float) + 273.15
    return 0.66 * (1200.0 / np.asarray(Q_sccm, float)) * (T_REF_K / TpK)


def preheat_conversion(Tp_C, t_res_s, kp0, E_p):
    """First-order conversion of C2H4 in the preheater."""
    TpK = np.asarray(Tp_C, float) + 273.15
    return 1.0 - np.exp(-kp0 * np.exp(-E_p / (KB * TpK)) * np.asarray(t_res_s, float))


def coupon_temperature(Ts_C, Q_sccm, f_he, x_inert, Tp_C, cool):
    """The coupon runs cooler with more flow and more He and warmer with preheated gas. Calibrated so the
    coupon sits at the set point at 1000 sccm, no He, preheat off (virtual_lab; the worry behind ping J's
    coupled model, ``simulation/coupled-cht``)."""
    Ts = np.asarray(Ts_C, float)
    Tgas = 25.0 + 0.6 * np.clip(np.asarray(Tp_C, float) - 25.0, 0.0, None)
    return Ts - cool * ((Ts - Tgas) * np.sqrt(np.asarray(Q_sccm, float) / 1000.0)
                        * (1.0 + 1.5 * np.asarray(f_he, float) * x_inert) - (Ts - 25.0))


# ------------------------------------------------------------------ tubes
def outer_diameter_nm(Fe_nm):
    """Mean outer diameter after ripening (assumed power law; 5.7 nm at 1 nm Fe, about 15 nm at 4 nm,
    bracketing Bedewy 2009's 11 nm on 1 nm Fe and Kane 2018's 14.8 nm on 4 nm Fe)."""
    return 1.2 + 4.5 * np.asarray(Fe_nm, float) ** 0.85


def wall_count(d_o_nm):
    """Walls of a tube whose inner diameter is about half its outer one, at 0.34 nm spacing."""
    return np.maximum(1.0, 0.25 * np.asarray(d_o_nm, float) / INTERLAYER_NM)


def linear_mass_g_per_cm(d_o_nm):
    """Mass per unit length of one tube (g/cm): rho_wall * pi/4 * (d_o^2 - d_i^2), d_i = d_o / 2
    (single-walled tubes as one 0.34 nm wall)."""
    d_o = np.asarray(d_o_nm, float) * 1e-7
    d_i = np.maximum(d_o - 2.0 * INTERLAYER_NM * 1e-7 * wall_count(d_o * 1e7), 0.0)
    return RHO_WALL * math.pi / 4.0 * (d_o ** 2 - d_i ** 2)


def particle_areal_density(Fe_nm, d_p_nm):
    """Particles per cm^2 when a film of thickness Fe dewets into spheres of diameter d_p (volume
    conservation)."""
    return np.asarray(Fe_nm, float) * 1e-7 / (math.pi / 6.0 * (np.asarray(d_p_nm, float) * 1e-7) ** 3)


def crowding(N_a, N_crit, width=0.5):
    """Share of a vertical forest (rather than a tangled mat): tubes need a crowding density to hold
    each other up (Bedewy 2009; Hart 2006 thesis)."""
    return sig((np.log(N_a) - math.log(N_crit)) / width)


def volume_fraction(rho_g_cm3, d_o_nm):
    """CNT volume fraction (outer envelope) from bulk density: V_f = rho / (lambda / (pi d_o^2 / 4))."""
    d_o = np.asarray(d_o_nm, float) * 1e-7
    return np.asarray(rho_g_cm3, float) * (math.pi * d_o ** 2 / 4.0) / linear_mass_g_per_cm(d_o_nm)


# ------------------------------------------------------------------ mechanics
def foam_modulus(rho, E_ref, rho_ref, n):
    """E = E_ref (rho / rho_ref)^n (open-cell foam scaling; Brieland-Shoultz 2014: n = 2.8)."""
    return E_ref * (np.asarray(rho, float) / rho_ref) ** n


def waviness_knockdown(w):
    """Axial modulus of a wavy tube relative to a straight one, for waviness ratio w = amplitude /
    wavelength: 1 / (1 + c w^2) with c = 4 pi^2 (bending of a sinusoid; Cebeci 2009's model in the
    small-amplitude limit, assumed form)."""
    return 1.0 / (1.0 + 4.0 * math.pi ** 2 * np.asarray(w, float) ** 2)


def hermans_from_waviness(w):
    """Hermans orientation <(3 cos^2 phi - 1) / 2> of a sinusoid y = A sin(2 pi x / lambda) with
    w = A / lambda (exact average over one period, numerical)."""
    w = np.atleast_1d(np.asarray(w, float))
    th = np.linspace(0.0, 2.0 * math.pi, 721)
    slope = 2.0 * math.pi * w[:, None] * np.cos(th)[None, :]
    cos2 = 1.0 / (1.0 + slope ** 2)
    ds = np.sqrt(1.0 + slope ** 2)                      # weight by arc length
    return ((1.5 * cos2 - 0.5) * ds).sum(1) / ds.sum(1)


_W_GRID = None


def waviness_from_hermans(S):
    """Inverse of hermans_from_waviness (monotone; interpolated on a grid built once)."""
    global _W_GRID
    if _W_GRID is None:
        wg = np.linspace(0.0, 1.2, 1201)
        _W_GRID = (wg, hermans_from_waviness(wg))
    wg, Sg = _W_GRID
    return np.interp(-np.asarray(S, float), -Sg, wg)


def transverse_iso_C(E_t, E_z, G_zt, nu_tt=0.0, nu_zt=0.0):
    """Stiffness constants (C11, C12, C13, C33, C44) of a transversely isotropic solid, axis 3 = z (run
    6's forestfe/analytic.py)."""
    nu_tz = nu_zt * E_t / E_z
    S = np.zeros((3, 3))
    S[0, 0] = S[1, 1] = 1.0 / E_t
    S[2, 2] = 1.0 / E_z
    S[0, 1] = S[1, 0] = -nu_tt / E_t
    S[0, 2] = S[2, 0] = -nu_tz / E_t
    S[1, 2] = S[2, 1] = -nu_tz / E_t
    C = np.linalg.inv(S)
    return C[0, 0], C[0, 1], C[0, 2], C[2, 2], G_zt


def indentation_modulus_M3(E_t, E_z, G_zt, nu_tt=0.0, nu_zt=0.0):
    """Delafargue and Ulm (2004) indentation modulus along the symmetry axis. With zero Poisson ratios
    (run 6's forest), C11 = E_t, C33 = E_z, C13 = 0, and this reduces to the closed form below."""
    if np.ndim(E_t) == 0 and np.ndim(E_z) == 0 and np.ndim(G_zt) == 0 and (nu_tt or nu_zt):
        C11, _C12, C13, C33, C44 = transverse_iso_C(E_t, E_z, G_zt, nu_tt, nu_zt)
    else:
        C11, C13, C33, C44 = np.asarray(E_t, float), 0.0, np.asarray(E_z, float), np.asarray(G_zt, float)
    return 2.0 * np.sqrt((C11 * C33 - C13 ** 2) / C11 / (1.0 / C44 + 2.0 / (np.sqrt(C11 * C33) + C13)))


def flat_punch_stiffness(a_m, M):
    """Contact stiffness (N/m) of a rigid flat punch of radius a on a half-space with indentation
    modulus M (Pa): k = 2 a M (Sneddon 1965)."""
    return 2.0 * np.asarray(a_m, float) * np.asarray(M, float)


def test_closed_forms() -> dict:
    """Known answers (simulation skill, rule 5)."""
    out = {}
    # stretched exponential with k = 1 is the exponential: int_0^t e^(-s/tau) = tau (1 - e^(-t/tau))
    t, tau = 7.0, 3.0
    out["weib_k1"] = float(abs(weib_int(t, tau, 1.0) - tau * (1 - math.exp(-t / tau))))
    # weib2 with k = 1: int e^(-2 s / tau) = tau / 2 (1 - e^(-2 t / tau))
    out["weib2_k1"] = float(abs(weib2_int(t, tau, 1.0) - tau / 2 * (1 - math.exp(-2 * t / tau))))
    # isotropic limit of M3 with nu = 0: M3 = E
    out["M3_iso"] = float(abs(indentation_modulus_M3(5.0, 5.0, 2.5) - 5.0))
    # Hermans of a straight tube is 1
    out["hermans_straight"] = float(abs(hermans_from_waviness(0.0)[0] - 1.0))
    return out
