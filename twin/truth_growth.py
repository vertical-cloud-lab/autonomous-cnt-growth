"""The CNT twin's growth truth: what a recipe actually grows, from catalyst film to forest.

The CNT counterpart of byu-vcl's ``vertical-lab/twin/truth_al.py`` and ``truth_cu.py``. As there, the truth is
physics with its gaps left in on purpose. Each node is a closed form (``twin/physics.py``) with parameters
calibrated on the literature (Run 10's datasets, ``twin/calibrate_truth.py``), plus three things no model the
campaign fits can see, because the real lab cannot either until it measures:

1. **Unmodeled chemistry.** A smooth random field over the recipe (random Fourier features, fixed by the seed)
   moves the growth rate, the catalyst lifetime and the tube density by a few percent (6, 8 and 10 % at one
   standard deviation), so no policy can recover the truth by fitting the closed forms. It stands for what the
   forms leave out: support restructuring and Fe loss into the Al2O3, gas-phase species past the first-order
   preheat model, tube-wall deposits.
2. **The coupon's temperature map.** The three 4 mm catalyst stripes sit at different temperatures. Ping J's
   coupled heat-flow model (``simulation/coupled-cht``, OpenFOAM chtMultiRegionSimpleFoam) gives the map; the
   stripe offsets come from it through ``CouponMap`` when its outputs are present, and are zero otherwise (the
   hook). The campaign sees only the set point.
3. **Reactor seasoning.** A freshly cleaned tube and carrier grow slower forests for the first few runs, and the
   rate recovers as carbon coats the walls (Meshot et al. 2020's five serial wafer runs: the height rate rose
   from 2.46 to 3.78 um/min, CV 17 %, while the mass rate held
   and the tube density fell by a quarter). The facility passes the run count since the last
   clean; with none, the reactor is seasoned (the oracle's state).

Forms (each from the simulation wave or the campaign run on PR 70, with the published source):

  growth curve   H(t) = v0 int_0^min(t, t_c) exp(-(s/(R_v tau))^k) ds (run 5's stretched exponential for the live
                 tubes' rate; the live-tube count falls as exp(-(t/tau)^k) and growth stops when it reaches f_c, run
                 9's collective stop; Bedewy 2009: the rate holds while the density decays, then stops abruptly).
  growth rate    v0 = v_ref * Arrhenius(E_v) * Langmuir(carbon supply) * Fe optimum (Moulton 2010) * water
                 (Li 2016) * H2, times the crowding factor (a mat, not a forest, below N_crit).
  carbon supply  p_eff = p_C2H4 (1 + G_a phi(a)), a the C2H4 conversion in the preheater (first order, rate from
                 Norinaga 2007/2008's pyrolysis at 1073 to 1373 K; residence 0.66 s at 1200 sccm in this cell).
  lifetime       tau = tau_ref * Arrhenius(-E_tau) * Fe and Al2O3 losses * water (gain near 1 water per 1000 C2H4,
                 Futaba 2005; kill at high ratios) * H2 * carbon cliff (Einarsson 2008, run 5) * tar (Meshot 2009,
                 Plata 2009: preheat raises the rate and shortens growth).
  tubes          outer diameter from the Fe film; number density from dewetting (volume conservation), an active
                 fraction set by temperature, H2 and Al2O3 (Bedewy 2009: 1.6e10 cm^-2 on 1/10 nm Fe/Al2O3).
  density        new slices hold only live tubes, rho(slice) = rho0 f(t), f(t) = exp(-(t/tau)^k) (run 9's M4;
                 Bedewy 2009 Fig. 3, Li 2016 Fig. 8d).
  alignment      Hermans S of a slice rises with the local tube density and is lower in the first-grown crust
                 (Bedewy 2009 Figs. 2c and 4; Meshot 2008 Fig. 5).

Inputs are the campaign's 10 (``DIMS``, the same names, units and bounds as ``simulation/campaign/virtual_lab.py``).
Every coefficient that is ours says "assumed"; the calibrated ones live in ``twin/data/truth_growth_params.json``
with their standard errors.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from twin import physics as ph

HERE = Path(__file__).resolve().parent
PARAMS_FILE = HERE / "data" / "truth_growth_params.json"
COUPON_DIR = HERE.parent / "simulation" / "coupled-cht" / "out" / "cht"

# name, label, unit, low, high, scale (identical to simulation/campaign/virtual_lab.py DIMS)
DIMS = [
    ("T_s", "substrate temperature", "°C", 650.0, 850.0, "lin"),
    ("Fe", "Fe thickness (middle stripe)", "nm", 0.3, 6.0, "log"),
    ("AlOx", "Al₂O₃ thickness", "nm", 3.0, 40.0, "log"),
    ("x_C2H4", "C₂H₄ mole fraction", "-", 0.02, 0.70, "log"),
    ("s_H2", "H₂ share of the rest (at most 60 % H₂)", "-", 0.0, 1.0, "lin"),
    ("f_He", "He share of the inert balance (rest Ar)", "-", 0.0, 1.0, "lin"),
    ("water", "water", "ppm", 1.0, 1000.0, "log"),
    ("Q", "total flow", "sccm", 200.0, 2000.0, "log"),
    ("T_p", "preheat set point (25 = off)", "°C", 25.0, 1000.0, "lin"),
    ("t_g", "growth time (gas on)", "min", 1.0, 45.0, "log"),
]
NAMES = [d[0] for d in DIMS]
D = len(DIMS)
I_TS, I_FE, I_AL, I_XC, I_SH, I_FHE, I_W, I_Q, I_TP, I_TG = range(D)

# Parameters: value, prior SD, space ("log": SD of ln; "lin": SD), source. The values are the starting point
# (simulation/campaign/virtual_lab.py TRUTH, the run 10 numbers it cites, and Norinaga's pyrolysis rates);
# calibrate_truth.py fits the ones in FIT and writes them to PARAMS_FILE.
PRIOR = dict(
    v_ref=(5.4, 1.0, "log", "um/min at 750 C, 10 kPa C2H4, no preheat, no water, Fe at its optimum, no H2"),
    E_v=(1.35, 0.30, "lin", "eV; literature 1.0 to 2.8 eV (Run 10 growth_kinetics_vs_T_compiled.csv: Hart 1.4, "
                            "Einarsson 1.5, Bronikowski 2.0)"),
    p_sat=(100.0, 1.0, "log", "kPa, Langmuir saturation of the carbon supply (assumed; high, so the preheat products can\n"
                                  "raise the rate up to 20x as in Meshot 2009)"),
    Fe_opt_v=(2.5, 0.4, "log", "nm, fastest per-forest rate (Moulton 2010: 3 nm on 30 nm Al2O3)"),
    s_Fe_v=(1.0, 0.4, "log", "width of that optimum in ln(Fe) (assumed)"),
    w_amp=(1.6, 0.5, "log", "rate gain from water at saturation (Li 2016: 52 to 78 um/min, 14 to 450 ppm)"),
    w_half=(20.0, 0.7, "log", "ppm, water for half that gain (assumed)"),
    tau_ref=(17.0, 1.0, "log", "min, lifetime scale at 750 C"),
    E_tau=(1.0, 0.5, "lin", "eV, lifetime falls with temperature (run 5's fit gave 1.5 on Einarsson 2008)"),
    p_c=(80.0, 0.7, "log", "kPa, carbon-supply cliff at 750 C (run 5)"),
    E_c=(1.8, 0.6, "lin", "eV, the cliff moves up with temperature (assumed)"),
    n_c=(4.0, 0.0, "lin", "sharpness of the cliff (assumed)"),
    G_w=(3.0, 0.5, "log", "lifetime gain at the best water ratio (Futaba 2005; Li 2016)"),
    r_opt=(0.8, 0.8, "log", "best water per C2H4, parts per thousand (Futaba 2006's 1:1000 order)"),
    s_w=(0.9, 0.4, "log", "width of the water optimum in ln(ratio) (assumed)"),
    r_kill=(6.0, 0.7, "log", "water per C2H4 (per mille) where oxidation kills the catalyst (assumed)"),
    k_ref=(0.65, 0.10, "lin", "stretched-exponential shape at 750 C (run 5: 0.44 to 0.97, median 0.67)"),
    k_T=(0.0032, 0.002, "lin", "1/C, shape change with temperature (run 5)"),
    f_c=(0.12, 0.4, "log", "live fraction at the collective stop (Bedewy 2009 order; run 9)"),
    R_v=(2.0, 1.0, "log", "per-tube rate decays R_v times slower than the live-tube count (Bedewy 2009: the height "
                          "rate holds while the density falls tenfold)"),
    k_p1173=(0.70, 0.5, "log", "1/s, C2H4 pyrolysis rate at 1173 K and 8 kPa (Norinaga 2008: 70.5 % left at 0.5 s)"),
    E_p=(1.73, 0.30, "lin", "eV, apparent activation energy of C2H4 pyrolysis, 1123 to 1273 K (Norinaga 2008)"),
    n_p=(0.30, 0.0, "lin", "pressure order of the pyrolysis rate, 2 to 15 kPa at 1173 K (Norinaga 2007)"),
    G_a=(30.0, 1.0, "log", "rate gain from preheat products at full effect (Meshot 2009: up to 20x)"),
    a_half=(0.30, 1.0, "log", "conversion for half that gain (assumed)"),
    m_a=(2.0, 0.4, "log", "shape of the gain against conversion (assumed)"),
    a_pah=(0.25, 0.7, "log", "conversion at which tar starts to kill the catalyst (Plata 2009; Meshot 2009)"),
    n_pah=(2.0, 0.3, "log", "sharpness of the tar effect (assumed)"),
    f_act=(0.02, 0.7, "log", "active fraction of Fe particles at full activation (Bedewy 2009's 1.6e10 cm^-2)"),
    N_crit=(3e9, 0.7, "log", "cm^-2, crowding needed for a vertical forest (assumed)"),
    d_a=(2.5, 0.3, "log", "nm, outer diameter d_o = d_a + d_b Fe^d_e (Hart 2006: 8 nm on 1 nm Fe)"),
    d_b=(5.0, 0.3, "log", "nm (Roberts 2023: 7.5 nm on 2 nm; Kane 2018: 8 to 15 nm on 4 nm Fe)"),
    d_e=(0.45, 0.3, "lin", "exponent (assumed prior; fitted)"),
    S_max=(0.80, 0.0, "lin", "Hermans of the best-aligned slice (assumed)"),
    N_S=(8e9, 0.7, "log", "cm^-2, tube density for half the best alignment (Bedewy 2009; Meshot 2008)"),
    w_S=(0.8, 0.0, "lin", "width of that step in ln(N) (assumed)"),
    f_h=(0.20, 0.4, "log", "live fraction at which a slice keeps half its alignment (Bedewy 2009 Fig. 2c)"),
    q_S=(2.0, 0.0, "lin", "sharpness (assumed)"),
    c_crust=(0.40, 0.5, "log", "alignment deficit of the first-grown crust (Bedewy 2009: 0.32 against 0.54)"),
    t_org=(0.7, 0.7, "log", "min, time for the crust to organize (assumed)"),
    cool=(0.02, 0.0, "lin", "coupon cooling coefficient of this cell (virtual_lab, assumed)"),
)
DEFAULTS = {k: v[0] for k, v in PRIOR.items()}
# hidden-effect amplitudes (log SD of the random field) and the seasoning curve
HIDDEN = dict(field_lv=0.06, field_lt=0.08, field_ln=0.10, field_scale=0.35, field_n=32,
              season_amp=0.35, season_runs=2.5)


def load_params(path: Path = PARAMS_FILE) -> dict:
    """Calibrated parameters if calibrate_truth.py has run, else the prior values."""
    P = dict(DEFAULTS)
    if path.exists():
        d = json.loads(path.read_text())
        P.update({k: float(v) for k, v in d.get("params", {}).items() if k in P})
    return P


# ------------------------------------------------------------------ input mapping (as virtual_lab)
def lows_highs():
    return np.array([d[3] for d in DIMS]), np.array([d[4] for d in DIMS])


def from_unit(u):
    """Unit cube (n, 10) -> physical recipes (n, 10)."""
    u = np.atleast_2d(np.asarray(u, float))
    x = np.empty_like(u)
    for j, (_, _, _, lo, hi, sc) in enumerate(DIMS):
        x[:, j] = (np.exp(math.log(lo) + u[:, j] * (math.log(hi) - math.log(lo))) if sc == "log"
                   else lo + u[:, j] * (hi - lo))
    return x


def to_unit(x):
    x = np.atleast_2d(np.asarray(x, float))
    u = np.empty_like(x)
    for j, (_, _, _, lo, hi, sc) in enumerate(DIMS):
        u[:, j] = ((np.log(x[:, j]) - math.log(lo)) / (math.log(hi) - math.log(lo)) if sc == "log"
                   else (x[:, j] - lo) / (hi - lo))
    return u


# ------------------------------------------------------------------ hidden pieces
class RandomField:
    """A smooth random function on the unit cube (random Fourier features), fixed by the seed (byu-vcl's
    truth_al.RandomField). Unit variance on average; the caller scales it."""

    def __init__(self, seed: int, dim: int, n: int = 32, scale: float = 0.35):
        r = np.random.default_rng(seed)
        self.W = r.normal(0.0, 1.0 / scale, (n, dim))
        self.b = r.uniform(0.0, 2.0 * math.pi, n)
        self.a = r.normal(0.0, 1.0, n) / math.sqrt(n / 2.0)

    def __call__(self, u):
        u = np.atleast_2d(np.asarray(u, float))
        return np.cos(u @ self.W.T + self.b) @ self.a


@dataclass
class CouponMap:
    """Within-coupon temperature offsets of the three catalyst stripes, from ping J's coupled heat-flow model.

    Layout (DEC-201): a 15 x 15 mm coupon whose 13 x 13 mm catalyst square carries three 4 mm stripes, 0.5 mm
    apart, centered at x = -4.5, 0 and +4.5 mm. The offset of each stripe is its area-mean temperature minus the
    coupon center's (where the set point is calibrated), from the steady map of one case
    (``simulation/coupled-cht/out/cht/<case>_coupon.npz``, coupon top face, 80 x 80 cells over 20 x 20 mm). The
    within-stripe standard deviation is kept for the measurement model (where on the stripe a reading lands).
    """
    case: str = "byua_950_coarse_bare"
    offsets_K: np.ndarray = field(default_factory=lambda: np.zeros(3))
    within_sd_K: np.ndarray = field(default_factory=lambda: np.zeros(3))
    source: str = "none (hook: no coupled-model output found)"

    @classmethod
    def load(cls, case: str = "byua_950_coarse_bare", directory: Path = COUPON_DIR) -> "CouponMap":
        f = Path(directory) / f"{case}_coupon.npz"
        if not f.exists():
            return cls(case=case)
        d = np.load(f)
        gx, gy, T = d["gx"] * 1e3, d["gy"] * 1e3, d["T"]          # mm, mm, K; T indexed [iy, ix]
        X, Y = np.meshgrid(gx, gy)
        c = T[np.argmin(np.abs(gy)), np.argmin(np.abs(gx))]
        cen = np.abs(Y) < 1.0
        c = float(T[cen & (np.abs(X) < 1.0)].mean()) if (cen & (np.abs(X) < 1.0)).any() else float(c)
        offs, sds = [], []
        for xc in (-4.5, 0.0, 4.5):
            m = (np.abs(X - xc) <= 2.0) & (np.abs(Y) <= 6.5)
            offs.append(float(T[m].mean() - c))
            sds.append(float(T[m].std()))
        return cls(case=case, offsets_K=np.array(offs), within_sd_K=np.array(sds),
                   source=f"simulation/coupled-cht/out/cht/{case}_coupon.npz")


# ------------------------------------------------------------------ the physics on arrays
def kinetics(P: dict, Ts, Fe, Al, xc, xh, xhe, water, Q, Tp, t_res=None, cell=True, dT=0.0,
             lv=0.0, lt=0.0, ln=0.0) -> dict:
    """Every hidden growth quantity for arrays of physical conditions.

    Ts: set point (cell) or measured substrate temperature (literature), C. xc, xh, xhe: C2H4, H2 and He mole
    fractions (the rest Ar). Tp: gas preheat temperature, C (25 = none). t_res: preheat residence time, s (None:
    this cell's preheat tube). cell: apply this cell's coupon cooling (False for literature reactors, whose
    substrate temperature was measured). dT: extra coupon temperature (the stripe map), K. lv, lt, ln: log
    multipliers on rate, lifetime and active tube density (hidden field, seasoning, run-to-run scatter)."""
    Ts, Fe, Al, xc, xh, xhe, water, Q, Tp = (np.asarray(v, float) for v in (Ts, Fe, Al, xc, xh, xhe, water, Q, Tp))
    x_inert = np.clip(1.0 - xc - xh, 0.0, 1.0)
    f_he = np.where(x_inert > 0, xhe / np.maximum(x_inert, 1e-12), 0.0)
    Tc = ph.coupon_temperature(Ts, Q, f_he, x_inert, Tp, P["cool"]) if cell else Ts
    Tc = Tc + dT
    TcK = Tc + 273.15
    # preheat conversion of C2H4 (first order; Norinaga's rate, pressure order n_p about 8 kPa)
    if t_res is None:
        t_res = ph.residence_time_cell(Q, Tp)
    p_c2h4 = ph.P_ATM_KPA * xc
    kp0 = P["k_p1173"] * math.exp(P["E_p"] / (ph.KB * 1173.0))
    kp0_eff = kp0 * (np.maximum(p_c2h4, 1e-6) / 8.0) ** P["n_p"]
    a = np.where(Tp > 300.0, ph.preheat_conversion(Tp, t_res, kp0_eff, P["E_p"]), 0.0)
    phi = (a / P["a_half"]) ** P["m_a"]
    boost = 1.0 + P["G_a"] * phi / (1.0 + phi)
    p_eff = p_c2h4 * boost
    it = 1.0 / TcK - 1.0 / ph.T_REF_K
    # growth rate (um/min)
    S = (p_eff / 10.0) / (1.0 + p_eff / P["p_sat"]) * (1.0 + 10.0 / P["p_sat"])
    h_rate = np.exp(1.2 * xh - 2.5 * xh ** 2)
    w_rate = 1.0 + P["w_amp"] * (1.0 - np.exp(-water / P["w_half"]))
    fe_rate = ph.gauss_log(Fe, P["Fe_opt_v"], P["s_Fe_v"])
    v0 = P["v_ref"] * np.exp(-P["E_v"] / ph.KB * it) * S * h_rate * w_rate * fe_rate * np.exp(lv)
    # catalyst lifetime (min)
    L_Fe = np.exp(0.7 * np.log(Fe / 3.0) - np.log1p((Fe / 6.0) ** 2) + math.log(1.25))
    L_Al = 1.0 - 0.85 * np.exp(-(Al / 6.0) ** 1.5)
    r = water / np.maximum(xc * 1e6, 1e-9) * 1e3                 # water per C2H4, parts per thousand
    L_w_gain = 1.0 + P["G_w"] * ph.gauss_log(np.maximum(r, 1e-9), P["r_opt"], P["s_w"])
    L_w_kill = 1.0 / (1.0 + (r / P["r_kill"]) ** 3)
    L_H2 = 1.0 + 1.2 * xh - 1.6 * xh ** 2
    p_c = P["p_c"] * np.exp(-P["E_c"] / ph.KB * it)
    L_sup = 1.0 / (1.0 + (p_eff / p_c) ** P["n_c"])
    L_pah = 1.0 / (1.0 + (a / P["a_pah"]) ** P["n_pah"])
    tau = (P["tau_ref"] * np.exp(P["E_tau"] / ph.KB * it) * L_Fe * L_Al * L_w_gain * L_w_kill * L_H2 * L_sup
           * L_pah * np.exp(lt))
    k = np.clip(P["k_ref"] + P["k_T"] * (Tc - ph.T_REF_C), 0.35, 1.6)
    # tubes: diameter, number density, crowding
    d_o = P["d_a"] + P["d_b"] * Fe ** P["d_e"]
    d_p = 0.8 * d_o
    N_p = ph.particle_areal_density(Fe, d_p)
    f_T = ph.sig((TcK - 963.0) / 18.0)
    f_H = 0.35 + 0.65 * ph.sig((xh - 0.04) / 0.02)
    f_Al = 1.0 - 0.8 * np.exp(-Al / 5.0)
    N_a = P["f_act"] * N_p * f_T * f_H * f_Al * np.exp(ln)
    g_crowd = ph.crowding(N_a, P["N_crit"])
    lam = ph.linear_mass_g_per_cm(d_o)
    rho0 = N_a * lam                                               # g/cm^3, first-grown slice
    t_c = ph.collective_stop(tau, k, P["f_c"])
    tau_v = P["R_v"] * tau                                         # per-tube rate decay
    S_hi = P["S_max"] * ph.sig((np.log(N_a) - math.log(P["N_S"])) / P["w_S"])
    return dict(Tc=Tc, a=a, p_eff=p_eff, v0=v0, tau=tau, tau_v=tau_v, R_v=P["R_v"] + 0.0 * tau, k=k, t_c=t_c, d_o=d_o, N_a=N_a, g_crowd=g_crowd,
                rho0=rho0, lam=lam, S_hi=S_hi, r_w=r, L_sup=L_sup, L_w_kill=L_w_kill, L_pah=L_pah)


# ------------------------------------------------------------------ curves and profiles of a state
def height(st, t):
    """Forest height (um) at time t (min): the live tubes' rate v0 g(t), up to the collective stop."""
    return st["v0"] * st["g_crowd"] * ph.weib_int(np.minimum(t, st["t_c"]), st["tau_v"], st["k"])


def growth_rate(st, t):
    """Instantaneous growth rate (um/min); zero after the collective stop."""
    return np.where(t < st["t_c"], st["v0"] * st["g_crowd"] * ph.live_fraction(t, st["tau_v"], st["k"]), 0.0)


def areal_mass(st, t):
    """Areal mass (g/cm^2) at time t: int rho0 f(s) v0 g(s) ds."""
    te = np.minimum(t, st["t_c"])
    return st["rho0"] * st["v0"] * st["g_crowd"] * 1e-4 * ph.mass_integral(te, st["tau"], st["k"], st["R_v"])


def mean_density(st, t):
    """Mean density (g/cm^3) of the forest grown by time t."""
    return st["rho0"] * ph.mean_density_ratio(t, st["tau"], st["k"], st["t_c"], st["R_v"])


def slice_hermans(P, st, ts):
    """Hermans orientation of the slice grown at time ts (min)."""
    f = ph.live_fraction(np.minimum(ts, st["t_c"]), st["tau"], st["k"])
    g = (1.0 + P["f_h"] ** P["q_S"]) * f ** P["q_S"] / (f ** P["q_S"] + P["f_h"] ** P["q_S"])
    crust = 1.0 - P["c_crust"] * np.exp(-ts / P["t_org"])
    return st["S_hi"] * g * crust


def mean_hermans(P, st, t, n=64):
    """Height-weighted mean Hermans orientation of the forest at time t (what an SEM or SAXS map averages)."""
    te = np.maximum(np.minimum(np.asarray(t, float), st["t_c"]), 1e-6)
    s = np.linspace(0.0, 1.0, n + 1)[None, :] * np.atleast_1d(te)[..., None]
    stb = {k: np.atleast_1d(v)[..., None] for k, v in st.items()}
    w = ph.live_fraction(s, stb["tau_v"], stb["k"])            # slice thickness ~ the live tubes' rate
    S = slice_hermans(P, stb, s)
    return np.trapezoid(S * w, s, axis=-1) / np.maximum(np.trapezoid(w, s, axis=-1), 1e-12)


def profile(P, st, t, n=50):
    """Depth profiles of the forest at time t (one state): depth from the top (um), density (g/cm^3),
    Hermans and live fraction of each slice. The top is the first-grown crust."""
    te = float(min(t, st["t_c"]))
    s = np.linspace(0.0, te, n)
    z_top = height(st, te) - height(st, s)                      # slice grown at s sits this far below the top
    f = ph.live_fraction(s, st["tau"], st["k"])
    return dict(depth_um=z_top, rho=st["rho0"] * f, hermans=slice_hermans(P, st, s), live=f, t_slice=s)


# ------------------------------------------------------------------ the truth
class GrowthTruth:
    """The hidden growth truth of one campaign (seeded). Policies never get this object; they get observations
    (``twin/truth.py``)."""

    def __init__(self, seed: int = 0, params: dict | None = None, hidden: dict | None = None,
                 coupon_map: CouponMap | None | str = "auto"):
        self.seed = int(seed)
        self.p = load_params() if params is None else dict(DEFAULTS, **params)
        self.h = dict(HIDDEN, **(hidden or {}))
        d_recipe = D - 1                                             # the field ignores the growth time
        self.f_lv = RandomField(self.seed * 7919 + 11, d_recipe, self.h["field_n"], self.h["field_scale"])
        self.f_lt = RandomField(self.seed * 7919 + 12, d_recipe, self.h["field_n"], self.h["field_scale"])
        self.f_ln = RandomField(self.seed * 7919 + 13, d_recipe, self.h["field_n"], self.h["field_scale"])
        self.coupon = CouponMap.load() if coupon_map == "auto" else (coupon_map or CouponMap())

    # the hidden multipliers at a recipe
    def hidden_logs(self, x, season_runs=None):
        u = to_unit(np.clip(np.atleast_2d(x), *lows_highs()))[:, :D - 1]
        lv = self.h["field_lv"] * self.f_lv(u)
        lt = self.h["field_lt"] * self.f_lt(u)
        ln = self.h["field_ln"] * self.f_ln(u)
        if season_runs is not None:
            s = np.log1p(-self.h["season_amp"] * np.exp(-np.asarray(season_runs, float) / self.h["season_runs"]))
            lv = lv + s
            ln = ln - 0.75 * s            # Meshot 2020: the mass rate held while the height rate rose
        return lv, lt, ln

    def state(self, x, extra=None, stripe=None, season_runs=None):
        """Every hidden quantity at physical recipes x (n, 10).

        extra: dict of log multipliers (lv, lt, ln) on rate, lifetime and tube density (run-to-run scatter).
        stripe: index 0, 1, 2 (or an array) of the catalyst stripe, for its temperature offset; None = center.
        season_runs: runs since the last clean (None = seasoned)."""
        x = np.atleast_2d(np.asarray(x, float))
        Ts, Fe, Al = x[:, I_TS], x[:, I_FE], x[:, I_AL]
        xc, xh, xhe, _ = ph.gas_fractions(x[:, I_XC], x[:, I_SH], x[:, I_FHE])
        lv, lt, ln = self.hidden_logs(x, season_runs)
        if extra is not None:
            lv, lt, ln = lv + extra.get("lv", 0.0), lt + extra.get("lt", 0.0), ln + extra.get("ln", 0.0)
        dT = 0.0 if stripe is None else self.coupon.offsets_K[np.asarray(stripe)]
        st = kinetics(self.p, Ts, Fe, Al, xc, xh, xhe, x[:, I_W], x[:, I_Q], x[:, I_TP], dT=dT, lv=lv, lt=lt, ln=ln)
        st["tg"] = x[:, I_TG]
        return st

    def height(self, st, t):
        return height(st, t)

    def targets(self, x, season_runs=None):
        """Noise-free growth outcomes at physical recipes (n, 10), at each recipe's own growth time."""
        x = np.atleast_2d(np.asarray(x, float))
        st = self.state(x, season_runs=season_runs)
        tg = x[:, I_TG]
        H = height(st, tg)
        H_term = height(st, st["t_c"])
        rho = mean_density(st, tg)
        S = mean_hermans(self.p, st, tg)
        return dict(H=H, logH=np.log(H + 1.0), H_term=H_term, t_c=st["t_c"], tau=st["tau"], k=st["k"],
                    v0=st["v0"] * st["g_crowd"], rho=rho, logrho=np.log(rho), S=S, d_o=st["d_o"], N_a=st["N_a"],
                    g_crowd=st["g_crowd"], stopped=tg >= st["t_c"], areal_mass=areal_mass(st, tg),
                    Tc=st["Tc"], conversion=st["a"])


def byu_baseline():
    """BYU's hot-wall recipe in this cell's terms (virtual_lab.byu_baseline): 750 C, H2/C2H4 400/700 sccm,
    Fe 3 nm on 30 nm Al2O3 (Song 2011, Moulton 2010), 5 min, 10 ppm water assumed, preheat off."""
    xc, xh = 700 / 1100, 400 / 1100
    return np.array([[750.0, 3.0, 30.0, xc, xh / min(0.6, 1 - xc), 0.0, 10.0, 1100.0, 25.0, 5.0]])
