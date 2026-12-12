"""The CNT twin's property truth: how a grown forest responds to the at-line indenter.

The counterpart of the strength, ductility and corrosion parts of byu-vcl's ``truth_al.py`` and ``truth_cu.py``.
Input is the forest the growth truth made (``twin/truth_growth.py``: height, mean density, density profile, Hermans
alignment, tube diameter); output is what it truly does under a flat punch (DEC-524's custom at-line station, punches
0.1 to 2 mm, REQ-504) and under cyclic loading (REQ-506). The measurement noise is added in ``twin/noise.py``.

Forms (run 6, ``simulation/forest-mechanics`` on ``claude/simulation-wave``, and Run 10's mechanics datasets):

  axial modulus    E_z = E0 (rho / 0.048)^n_E * K_w(w) / K_w(w_ref) * (d_o / 9 nm)^m_d: open-cell foam scaling
                   (Brieland-Shoultz 2014: 13.9 MPa at 0.048 g/cm^3 as grown), the waviness knock-down of a wavy
                   tube with the waviness w from the Hermans alignment (Stein 2015: w = 0.20 at 1 vol. % to 0.10 at
                   20 %), and the tube size at fixed density (Yaglioglu 2012's three recipes).
  flat punch       the column-equivalent modulus a punch of radius a reads on a forest of height H, k H / (pi a^2),
                   with k from run 6's Pasternak layer (column under the punch plus the shear drag of the forest
                   around it): what Abadi 2012 and the at-line station report. Transverse and shear moduli are
                   fractions r_t, r_g of the axial one (run 6's classes; Run 10's anisotropy set).
  buckling stress  sigma_b = sb0 (rho / 0.048)^n_sb (Brieland-Shoultz 2014: strength ~ rho^2.9), at the low-density
                   base where the forest buckles first (run 6), so a forest that ended with a thin base is weaker.
  recovery         share of the imposed strain recovered on unloading, a logistic in ln(d_o), alignment, density and
                   strain: thin, fixed-catalyst tubes keep their folds (run 6 class S: 5 % after 84 %), LPCVD forests
                   recover 40 % after 13 % (class L; Abadi 2012: 13 to 55 %), thick floating-catalyst tubes 81 to 85 %
                   after 80 % (classes M and D).
  dissipation      first-cycle loss coefficient (dissipated over input work): 0.88 (S), 0.74 (L), 0.60 (M),
                   0.57 (D); later cycles dissipate less and the peak stress settles to a plateau (Cao et al. 2005,
                   Science 310, 1307; Pathak 2013 SI Fig. S9). Run 6 calls cyclic recovery and damping not
                   validated; the cyclic forms here are assumed and say so.

Hidden (what no model sees): a smooth random field over (log density, alignment, log diameter) moves the modulus
and the buckling stress by about 8 % and the recovery logit by 0.25, fixed by the seed; and amorphous carbon
deposited by the preheat products stiffens the forest and lowers its recovery (Plata 2009 and Nessim 2011 report the
tar; the size of the effect is assumed).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.special import k0e, k1e

from twin import physics as ph
from twin.truth_growth import RandomField

HERE = Path(__file__).resolve().parent
PARAMS_FILE = HERE / "data" / "truth_mech_params.json"

PRIOR = dict(
    E0=(14.0, 0.7, "log", "MPa, axial modulus at 0.048 g/cm^3 and the reference waviness (Brieland-Shoultz 2014)"),
    n_E=(2.0, 0.8, "lin", "density exponent (Brieland-Shoultz 2014: 2.8 over coated pillars; foam bending: 2)"),
    m_d=(0.0, 0.6, "lin", "tube-diameter exponent at fixed density (assumed prior)"),
    w_ref=(0.17, 0.0, "lin", "reference waviness (Stein 2015 near 2 vol. %)"),
    r_t=(0.10, 1.0, "log", "transverse / axial modulus (run 6: EA_t / EA_z near 0.1)"),
    r_g=(0.10, 1.0, "log", "shear / axial modulus (run 6: GA / EA_z near 0.1)"),
    sb0=(0.30, 0.8, "log", "MPa, buckling stress at 0.048 g/cm^3 (run 6 class S: 0.18 MPa peak at 0.11 g/cm^3 with "
                           "a 3.6x density gradient)"),
    n_sb=(2.0, 0.6, "lin", "density exponent of the buckling stress (Brieland-Shoultz 2014: 2.9)"),
    r0=(-0.4, 1.0, "lin", "recovery logit at 9 nm, Hermans 0.45, 0.05 g/cm^3, 50 % strain"),
    r_d=(2.0, 1.0, "lin", "recovery logit per ln(d_o / 9 nm)"),
    r_S=(4.0, 2.0, "lin", "recovery logit per unit Hermans (better-aligned forests spring back)"),
    r_rho=(0.0, 0.8, "lin", "recovery logit per ln(rho / 0.05)"),
    r_e=(3.0, 1.5, "lin", "recovery logit lost per unit of imposed strain"),
    e0=(1.0, 1.0, "lin", "first-cycle loss logit at 9 nm"),
    e_d=(-0.8, 0.8, "lin", "loss logit per ln(d_o / 9 nm) (thicker tubes return more work)"),
    D_inf=(0.30, 0.5, "log", "fraction of the first-cycle peak stress lost by the plateau (Cao 2005; assumed)"),
    p_cyc=(0.6, 0.5, "log", "how fast the plateau is reached, (1 - n^-p) (assumed)"),
    eta_ratio=(0.6, 0.4, "log", "loss coefficient of later cycles relative to the first (Pathak 2013 order; assumed)"),
    c_res=(0.15, 0.6, "log", "residual-strain growth per ln(cycle) (assumed)"),
    c_ac=(1.5, 0.0, "lin", "modulus gain per unit preheat conversion x growth time / 10 min (amorphous carbon; assumed)"),
)
DEFAULTS = {k: v[0] for k, v in PRIOR.items()}
HIDDEN = dict(field_E=0.08, field_sb=0.08, field_R=0.25, field_scale=0.6, field_n=24)


def load_params(path: Path = PARAMS_FILE) -> dict:
    P = dict(DEFAULTS)
    if path.exists():
        P.update({k: float(v) for k, v in json.loads(path.read_text()).get("params", {}).items() if k in P})
    return P


# ------------------------------------------------------------------ closed forms on arrays
def axial_modulus(P, rho, S, d_o):
    """E_z in MPa from mean density (g/cm^3), Hermans S and outer diameter (nm)."""
    w = ph.waviness_from_hermans(np.clip(S, 0.0, 0.999))
    kw = ph.waviness_knockdown(w) / ph.waviness_knockdown(P["w_ref"])
    return P["E0"] * (np.asarray(rho, float) / 0.048) ** P["n_E"] * kw * (np.asarray(d_o, float) / 9.0) ** P["m_d"]


def punch_modulus(P, E_z, H_um, a_mm, shear_fraction=False):
    """Column-equivalent modulus (MPa) a flat punch of radius a reads on a forest of height H: k H / (pi a^2), with
    k from run 6's Pasternak layer, k = pi a^2 E_z / H + 2 pi a sqrt(G E_z) K1(a/l) / K0(a/l), l = H sqrt(G / E_z).
    It grows with H once the punch is narrower than the forest is tall (the shear term spreads the load), so the
    at-line analysis inverts k for E_z with the measured H instead of reporting it; shear_fraction=True also returns
    the shear term's share of k, which sets how much an error in the assumed G / E_z moves that inversion."""
    E_z = np.asarray(E_z, float)
    H = np.maximum(np.asarray(H_um, float), 1e-3) * 1e-3          # mm
    a = np.asarray(a_mm, float)
    G = P["r_g"] * E_z
    ell = H * np.sqrt(G / E_z)
    x = a / ell
    shear = 2.0 * math.pi * a * np.sqrt(G * E_z) * k1e(x) / k0e(x)   # scaled Bessel ratio (exp factors cancel)
    k = math.pi * a ** 2 * E_z / H + shear
    E_col = k * H / (math.pi * a ** 2)
    return (E_col, shear / k) if shear_fraction else E_col


def indentation_modulus_half_space(P, E_z):
    """Delafargue and Ulm's M3 for a deep forest (punch much smaller than the height)."""
    E_z = np.asarray(E_z, float)
    return ph.indentation_modulus_M3(P["r_t"] * E_z, E_z, P["r_g"] * E_z)


def buckling_stress(P, rho_base, S):
    """MPa; set by the weakest (base) slice."""
    w = ph.waviness_from_hermans(np.clip(S, 0.0, 0.999))
    kw = ph.waviness_knockdown(w) / ph.waviness_knockdown(P["w_ref"])
    return P["sb0"] * (np.asarray(rho_base, float) / 0.048) ** P["n_sb"] * kw


def recovery(P, d_o, S, rho, strain):
    z = (P["r0"] + P["r_d"] * np.log(np.asarray(d_o, float) / 9.0) + P["r_S"] * (np.asarray(S, float) - 0.45)
         + P["r_rho"] * np.log(np.asarray(rho, float) / 0.05) - P["r_e"] * (np.asarray(strain, float) - 0.5))
    return ph.sig(z)


def loss_coefficient(P, d_o):
    return ph.sig(P["e0"] + P["e_d"] * np.log(np.asarray(d_o, float) / 9.0))


# ------------------------------------------------------------------ the truth
class MechTruth:
    """Hidden property truth of one campaign (seeded). Takes the growth truth's forest, gives true properties."""

    def __init__(self, seed: int = 0, params: dict | None = None, hidden: dict | None = None):
        self.seed = int(seed)
        self.p = load_params() if params is None else dict(DEFAULTS, **params)
        self.h = dict(HIDDEN, **(hidden or {}))
        self.f_E = RandomField(self.seed * 7919 + 21, 3, self.h["field_n"], self.h["field_scale"])
        self.f_sb = RandomField(self.seed * 7919 + 22, 3, self.h["field_n"], self.h["field_scale"])
        self.f_R = RandomField(self.seed * 7919 + 23, 3, self.h["field_n"], self.h["field_scale"])

    def _u(self, rho, S, d_o):
        """Coordinates of the hidden field: log density, alignment, log diameter, each scaled to about [0, 1]."""
        return np.c_[(np.log(np.asarray(rho, float)) - math.log(1e-3)) / math.log(300.0), np.asarray(S, float),
                     (np.log(np.asarray(d_o, float)) - math.log(2.0)) / math.log(15.0)]

    def properties(self, forest: dict, a_mm: float = 0.25, strain: float = 0.5, conversion=0.0, t_g=10.0) -> dict:
        """True properties of forests. forest: arrays H_um, rho (mean, g/cm^3), rho_base (g/cm^3), S (Hermans),
        d_o (nm). conversion, t_g: the recipe's preheat conversion and growth time (amorphous carbon)."""
        P = self.p
        H, rho, S, d_o = (np.asarray(forest[k], float) for k in ("H_um", "rho", "S", "d_o"))
        rho_b = np.asarray(forest.get("rho_base", rho), float)
        u = self._u(rho, S, d_o)
        ac = 1.0 + P["c_ac"] * np.asarray(conversion, float) * np.asarray(t_g, float) / 10.0
        E_z = axial_modulus(P, rho, S, d_o) * ac * np.exp(self.h["field_E"] * self.f_E(u))
        E_col, phi_s = punch_modulus(P, E_z, H, a_mm, shear_fraction=True)
        M3 = indentation_modulus_half_space(P, E_z)
        sb = buckling_stress(P, rho_b, S) * ac * np.exp(self.h["field_sb"] * self.f_sb(u))
        zR = np.log(recovery(P, d_o, S, rho, strain)) - np.log1p(-recovery(P, d_o, S, rho, strain))
        R = ph.sig(zR + self.h["field_R"] * self.f_R(u) - 0.8 * (ac - 1.0))
        eta = loss_coefficient(P, d_o)
        return dict(E_z_MPa=E_z, E_col_MPa=E_col, shear_frac=phi_s, M3_MPa=M3, sigma_b_MPa=sb, recovery=R, loss_coeff=eta,
                    strain=np.full_like(E_z, strain), a_mm=np.full_like(E_z, a_mm))

    def cyclic(self, props: dict, n_cycles: int = 10) -> dict:
        """True cyclic response to n_cycles to the same strain: per cycle, the peak stress relative to the first,
        the loss coefficient and the residual strain (assumed forms; run 6 calls cyclic response unvalidated)."""
        P = self.p
        n = np.arange(1, n_cycles + 1)[None, :]
        peak = 1.0 - P["D_inf"] * (1.0 - n ** (-P["p_cyc"]))
        eta1 = np.asarray(props["loss_coeff"], float)[:, None]
        eta = np.where(n == 1, eta1, eta1 * P["eta_ratio"])
        res1 = (1.0 - np.asarray(props["recovery"], float)[:, None]) * np.asarray(props["strain"], float)[:, None]
        res = np.minimum(res1 * (1.0 + P["c_res"] * np.log(n)), np.asarray(props["strain"], float)[:, None])
        sb = np.asarray(props["sigma_b_MPa"], float)[:, None]
        return dict(cycle=np.repeat(n, eta1.shape[0], 0), peak_stress_MPa=sb * peak, loss_coeff=eta,
                    residual_strain=res)


def forest_from_growth(gtruth, x, t=None, season_runs=None, stripe=None, extra=None):
    """The forest the growth truth grows at recipes x (n, 10), as MechTruth.properties wants it."""
    from twin import truth_growth as G
    x = np.atleast_2d(np.asarray(x, float))
    st = gtruth.state(x, extra=extra, stripe=stripe, season_runs=season_runs)
    t = x[:, G.I_TG] if t is None else np.asarray(t, float)
    te = np.minimum(t, st["t_c"])
    H = G.height(st, t)
    return dict(H_um=H, rho=G.mean_density(st, t), rho_base=st["rho0"] * ph.live_fraction(te, st["tau"], st["k"]),
                S=G.mean_hermans(gtruth.p, st, t), d_o=st["d_o"], conversion=st["a"], t_g=t, state=st)
