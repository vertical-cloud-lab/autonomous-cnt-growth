"""Shared numbers and small physics helpers for the shared load lock's process scripts (issue 119, 2027-01-01).

Every number carries its source or is marked "assumption" or "estimate". Agent-proposed; nothing here is measured.
Pressures in mbar, volumes in L, times in s unless a name says otherwise. Plain Python 3, no third-party packages.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
SPUTTER_OUT = ROOT / "design" / "substrate" / "sputter-module" / "out"

# --- units -----------------------------------------------------------------------------------------------------------
TORR_PER_MBAR = 0.750062
MBAR_L_S_PER_SCCM = 1013.25 / 60000.0          # 1 sccm = 1 cm3(STP)/min = 0.01689 mbar L/s
K_B = 1.380649e-23
AMU = 1.66054e-27
T_ROOM_K = 295.0                               # 22 C, as argon_transfer.py's room

# --- the lock and the chambers (CONCEPT.md, first estimates; the CAD confirms) ------------------------------------
V_LOCK = 7.5            # L: cross 4.4, lower cross 1.0, adapter and gate cavities about 2 (CONCEPT.md)
V_SPUTTER = 27.0        # L (CONCEPT.md)
A_LOCK_WALL = 3500.0    # cm2 inside the lock, lift, sleds and arm ends (estimate: argon_transfer.py used 3,000 for the
                        # 6 in. cross alone; the lower cross and the gate cavities add about 500)
V_TUBE = 2.4            # L: 44 mm bore x 1,240 mm (1.9 L, design/growth/options/params.yaml) plus the exhaust tee,
                        # reducer and lines (estimate)

# --- the room (Provo) and the gases --------------------------------------------------------------------------------
P_ROOM = 880.0          # mbar: Provo, about 1,400 m (the repo uses 88 kPa, simulation/integration xcheck item 6)
P_FILL = 900.0          # mbar: the lock filled a little above the room so air does not come in (assumption); the
                        # relief valve to the exhaust opens at about +30 mbar (agent-proposed)
ROOM_O2 = 0.2095
ROOM_H2O = 0.40 * 2.64 / 101.325               # 40 % humidity at 22 C (argon_transfer.py's ROOM_H2O_PPM, as a fraction)

# Argon as delivered: Airgas AR UHP300, 99.999 %, limits O2 1, H2O 1, THC 0.5, CO 1, CO2 1, N2 5 ppm (read 2027-01-01,
# https://www.airgas.com/product/Gases/Argon/p/AR%20UHP300). Real cylinders are often cleaner; the limit is used.
UHP = dict(o2=1.0e-6, h2o=1.0e-6, basis="Airgas AR UHP300 limits, read 2027-01-01")
# Argon through a point-of-use purifier (SP20): the Matheson Nanochem PuriFilter (inert media) states '<100 ppt H2O, O2',
# 3 slpm max, USD 2,480.63 (read 2027-01-01); Entegris GateKeeper inert 70KF '<100 ppt H2O, O2', 3 slpm max (read). At the
# lock, after valves, a diffuser and some tubing, 1 ppb is assumed (ten times the purifier's outlet).
PURIFIED = dict(o2=1.0e-9, h2o=1.0e-9, basis="assumption: 1 ppb at the lock behind a purifier rated below 100 ppt")

# --- kinetic theory: molecules striking 1 cm2 per langmuir (1 L = 1e-6 Torr s) at 295 K --------------------------


def per_langmuir(mass_amu: float, t_k: float = T_ROOM_K) -> float:
    """Molecules striking 1 cm2 during an exposure of 1 langmuir: Z = p / sqrt(2 pi m k T)."""
    p_pa = 1e-6 * 133.322
    return p_pa / math.sqrt(2 * math.pi * mass_amu * AMU * K_B * t_k) * 1e-4


Z_O2 = per_langmuir(32.0)       # about 3.6e14 cm-2 per L
Z_H2O = per_langmuir(18.0)      # about 4.8e14 cm-2 per L

# Oxygen to turn 1 nm of Fe into Fe2O3: 8.49e22 Fe/cm3 x 1e-7 cm x 1.5 O per Fe (argon_transfer.py's O2_PER_NM, in O atoms)
O_PER_NM_FE = 8.49e22 * 1e-7 * 1.5               # 1.27e16 O atoms per cm2
ML = 1.0e15                                      # one monolayer, atoms per cm2 (round number)


def langmuir(p_mbar: float, seconds: float) -> float:
    return p_mbar * TORR_PER_MBAR * seconds * 1e6


def diffusion_flux(x: float, p_mbar: float, t_k: float, delta_cm: float, d0: float) -> float:
    """Most molecules per cm2 per s that can diffuse to a film that takes up all of them, through a still layer
    delta_cm thick: J = D c / delta. d0 is the diffusion coefficient at 1 atm and 298 K (cm2/s), scaled as T^1.75 / p.
    argon_transfer.py used D = 0.2 cm2/s (O2 in Ar) and delta = 1 cm."""
    d = d0 * (t_k / 298.0) ** 1.75 * (1013.25 / p_mbar)
    c = x * p_mbar * 100.0 / (K_B * t_k) * 1e-6
    return d * c / delta_cm


D_O2_AR, D_H2O_AR = 0.20, 0.25     # cm2/s at 1 atm, 298 K (O2 as argon_transfer.py; H2O in Ar, estimate)

# --- pumps ----------------------------------------------------------------------------------------------------------


def pump_time(v_l: float, s0_l_s: float, p_ult: float, p0: float, p1: float) -> float:
    """Seconds to pump v_l from p0 to p1 with a speed curve S = S0 (1 - p_ult / p), the usual shape for a
    diaphragm pump near its ultimate pressure (assumption; replace with the maker's curve when read)."""
    if p1 <= p_ult:
        return math.inf
    return v_l / s0_l_s * math.log((p0 - p_ult) / (p1 - p_ult))


def foreline_pressure(q_mbar_l_s: float, s0_l_s: float, p_ult: float) -> float:
    """Inlet pressure of a backing pump carrying throughput q, same speed curve: q = S0 (p - p_ult)."""
    return p_ult + q_mbar_l_s / s0_l_s


def outgassing(t_s: float, q1h: float, area_cm2: float = A_LOCK_WALL) -> float:
    """Water from walls that have just seen room air, mbar L/s: q(t) = q1h x (3600 / t), the usual 1/t fall of
    unbaked stainless steel (q1h assumed 2e-9 to 2e-8 mbar L/s/cm2 at one hour)."""
    return q1h * 3600.0 / max(t_s, 30.0) * area_cm2


Q1H = (2e-9, 2e-8)      # mbar L/s/cm2 at one hour (assumption: the common range for unbaked stainless after venting)


# The bypass line from the lock's lower cross to the sputter chamber. A 3/8 in. tube (7.75 mm bore at 0.035 in. wall)
# would limit the bypass below about 1 mbar (pumps.md); agent-proposed: 3/4 in. tube (16.6 mm bore at 0.049 in. wall).
# The CAD (../cad/model.py, bypass_line, revised 2027-01-01 07:40 UTC) now draws it 3/4 in., under the gate, outside
# the sputter frame's legs, past the turbo and back under the sputter arm into the far multiport's lower 2.75 in. CF
# port: about 1.3 m with six bends (from the drawn segments).
BYPASS_LINE = (1.66, 130.0)     # (bore cm, length cm)
ETA_AIR, ETA_AR = 1.82e-5, 2.23e-5      # Pa s at 20 C (handbook values)


def line_conductance(d_cm: float, l_cm: float, p_mean_mbar: float) -> float:
    """Argon conductance of a long round tube, L/s, from laminar through molecular flow: Knudsen's formula for air at
    20 C, C = 135 d^4/l p + 12.1 d^3/l (1 + 192 d p)/(1 + 237 d p) (d, l in cm, p in mbar; Leybold, Fundamentals of
    Vacuum Technology), its laminar term scaled by the viscosity ratio and its molecular term by sqrt(28.96/39.95)."""
    lam = 135.0 * d_cm ** 4 / l_cm * p_mean_mbar * ETA_AIR / ETA_AR
    mol = 12.1 * d_cm ** 3 / l_cm * math.sqrt(28.96 / 39.95) * (1 + 192 * d_cm * p_mean_mbar) / (1 + 237 * d_cm * p_mean_mbar)
    return lam + mol


def _series_flow(s_orifice: float, p: float, line) -> float:
    """Flow (mbar L/s) from the lock at p through the orifice and then the line into the chamber (near 0 mbar). With
    no line the orifice passes s_orifice x p. With a line, the pressure between them is found so that both carry the
    same flow, treating the orifice as a plain conductance (slightly slower than a choked orifice: conservative)."""
    if line is None:
        return s_orifice * p
    d, l = line
    lo, hi = 0.0, p
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if s_orifice * (p - m) > line_conductance(d, l, m / 2) * m:
            lo = m
        else:
            hi = m
    return s_orifice * (p - m)


def bypass(v_l: float, p_start: float, p_open: float, q_lim: float, q1h: float, t_start: float,
           stages: int = 2, line=None) -> dict:
    """Pump the lock from p_start to p_open through a choked orifice into the sputter chamber's turbo.
    Stage 1's orifice is sized so the flow at p_start equals q_lim (mbar L/s); with stages=2 a second, ten times larger
    orifice opens once the pressure is a tenth of p_start, so the flow again starts at q_lim. Wall water (outgassing)
    adds to the load. line = (bore cm, length cm) puts the bypass line in series (None: a line that never limits).
    Returns seconds and the gas that went through (mbar L)."""
    s = q_lim / p_start
    p, t, gas, wall, dt = p_start, 0.0, 0.0, 0.0, 0.05
    second = False
    while p > p_open:
        if stages == 2 and not second and p <= p_start / 10:
            s, second = s * 10, True
        q_out = outgassing(t_start + t, q1h)
        q = _series_flow(s, p, line)
        p += (q_out - q) / v_l * dt
        gas += q * dt
        wall += q_out * dt
        t += dt
        if t > 3600:
            return dict(seconds=math.inf, gas_mbar_l=gas, wall_mbar_l=wall, s_stage1=q_lim / p_start)
    return dict(seconds=t, gas_mbar_l=gas, wall_mbar_l=wall, s_stage1=q_lim / p_start)


def orifice_diameter_mm(s_l_s: float, gas_mass_amu: float = 39.95) -> float:
    """Diameter of a thin orifice with molecular conductance s (argon): C = 11.6 sqrt(28.96/M) L/s per cm2 at 20 C.
    In choked viscous flow the conductance per cm2 is of the same order (about 20 L/s/cm2 for air), so this is a
    sizing estimate; a metering valve set on the bench replaces it."""
    c_per_cm2 = 11.6 * math.sqrt(28.96 / gas_mass_amu)
    area = s_l_s / c_per_cm2
    return 20.0 * math.sqrt(area / math.pi)


# --- cooling of a lumped carrier (the method of design/growth/options/cycle_time.py) --------------------------------
SIGMA = 5.670e-8


def cool_min(t0_c: float, t1_c: float, heat_cap_j_k: float, area_m2: float, h_conv: float, eps: float = 0.8,
             ta_c: float = 25.0) -> float:
    t, tk, ta, dt = 0.0, t0_c + 273.15, ta_c + 273.15, 0.25
    while tk > t1_c + 273.15:
        q = area_m2 * (eps * SIGMA * (tk ** 4 - ta ** 4) + h_conv * (tk - ta))
        tk -= q / heat_cap_j_k * dt
        t += dt
    return t / 60.0


# cycle_time.py: sled, post and carrier 45 J/K and 0.008 m2. The carrier alone on the lift's prongs (estimate):
# fused quartz 44 x 32 x 1.6 mm = 2.25 cm3, 4.96 g, about 1.0 J/g/K averaged over 25 to 750 C, plus a 15 mm coupon
# (0.25 J/K), so 5.2 J/K; both faces and the edges, 0.0031 m2.
SLED = dict(heat_cap=45.0, area=0.008)
CARRIER = dict(heat_cap=5.2, area=0.0031)
H_CONV = dict(vacuum=0.0, argon=5.0, helium=25.0)   # W/m2/K: cycle_time.py's argon 5 and helium 25


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def fmt(x: float, sig: int = 2) -> str:
    if x == 0:
        return "0"
    if math.isinf(x):
        return "never"
    if abs(x) >= 1000 or abs(x) < 0.01:
        return f"{x:.{sig - 1}e}".replace("e+0", "e").replace("e-0", "e-").replace("e+", "e")
    return f"{x:.{sig}g}" if abs(x) < 10 else f"{x:,.0f}"


def rng(lo: float, hi: float, sig: int = 2) -> str:
    a, b = fmt(lo, sig), fmt(hi, sig)
    return a if a == b else f"{a} to {b}"
