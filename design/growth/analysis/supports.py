#!/usr/bin/env python3
"""How the reaction cross and the quartz parts are held: degrees of freedom, stability at every build step, contact
stress, thermal growth and the quartz tube's alignment budget.

Answers Sterling's notes on the v4 status video (issue 84, child 2):
- 1:58 "is this going to be fairly stable resting on it? Do we need a bit better of grooving or is that the right
  amount so that we don't overconstrain the system, potentially cracking a quartz tube somewhere."
- 2:21 "that pneumatic gate valve being added would certainly tip it over if not supported by hand by someone."

Every mass and center of gravity comes from the growth model's own parts (design/growth/cad/model.py build()), with the
maker's stated mass where the model draws an envelope. The support geometry is groups/frame.py's (FrameParams).

    python design/growth/analysis/supports.py            # build the growth model (about 60 s), compute, write out/
    python design/growth/analysis/supports.py --reuse    # reuse out/supports_massprops.json, no CAD build

Writes out/supports.md, out/supports.json and out/supports_massprops.json; with --figure, also
out/supports_roll.png. Exit 1 if any check fails.
Units: mm, N, N mm and MPa unless a name says otherwise.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
G = 9.81

# ------------------------------------------------------------------------------------------------ materials (sources)
MAT = {
    # fused quartz: E, nu, alpha as simulation/coupled-cht/precice/solid.py; strength and design stress from Momentive
    "quartz": dict(E=72e3, nu=0.17, alpha=0.55e-6, tensile_design=48.0, allowable=6.8,
                   src="Momentive, fused quartz mechanical properties (momentivetech.com, read 2026-12-15): design "
                       "tensile strength 4.8e7 Pa with good surface quality; 'a design stress of 0.68 x 10^7 Pa "
                       "(1,000 psi) is typically recommended for practical applications'; E 7.2e10 Pa, nu 0.17"),
    "stainless 304": dict(E=193e3, nu=0.29, alpha=17.3e-6, yield_=205.0,
                          src="ASTM A240 minimum yield 205 MPa; E and alpha: ASM handbook values for 304"),
    "aluminum 6061-T6": dict(E=68.9e3, nu=0.33, alpha=23.6e-6, yield_=240.0,
                             src="ASTM B221 minimum yield 240 MPa for 6061-T6 bar; E and alpha: ASM values"),
    "alumina": dict(E=370e3, nu=0.22, alpha=8.1e-6, src="96 % alumina, typical (CoorsTek AD-96 class)"),
    "PEEK": dict(E=3.6e3, nu=0.40, alpha=47e-6, src="as simulation/coupled-cht/precice/solid.py"),
}
TUBE_OD_MAX = 25.4   # accept 25.0 to 25.4 mm at the coupling end: QF40XVC100 is a 1 in. port; MTI sells TQ25D1000 at +-0.5 mm
TUBE_CHECKS: list = []
SF_QUARTZ = MAT["quartz"]["tensile_design"] / MAT["quartz"]["allowable"]      # 7.1, Momentive's own ratio
HOLD_N = 200.0       # spring hold-down on the inlet flange pair (stand A), design preload: two springs at 100 N each
MU = 0.30            # dry friction, stainless flange on bare 6061: a cautious low value (handbooks give 0.3 to 0.6)

# ------------------------------------------------------------------------------------------------ mass overrides
# The model's DENSITY x volume is right for solid parts; these parts are envelopes or hollow, so the maker's mass is
# used and spread over the envelope (its center of gravity stays the envelope's).
MASS_KG = {
    "gate_valve": (4.80, "Lesker AGV0250PVIF: 5.00 kg (cad/library/kurt-j-lesker/AGV0250PVIF/part.yaml), less the gate"),
    "gate_valve_gate": (0.20, "the gate and its carrier, part of the 5.00 kg (estimate)"),
    "pressure_gauge": (0.136, "Lesker KJL275808: 136 g (library part.yaml)"),
    "pump_valve": (1.30, "Lesker C41411000: 1.45 kg with its solenoid (library part.yaml)"),
    "pump_valve_solenoid": (0.15, "part of C41411000's 1.45 kg (estimate)"),
    "vent_check_valve": (0.75, "Lesker CV0150SVQF: 0.75 kg (library part.yaml)"),
    "vent_valve": (0.50, "KF25 solenoid vent valve: estimate (the model draws a solid stainless envelope, 5.9 kg)"),
    "hygrometer": (0.30, "Vaisala DMT153 with cable gland: estimate"),
    "hygrometer_flange": (0.10, "NW40 flange, 316: estimate"),
    "viewport_glass": (0.03, "Kodial disc, 11.5 cm3 at 2.23 g/cm3"),
    "heater_body": (0.010, "alumina button, 3.9 cm3"),
    "stage_connector": (0.012, "PEEK, 8.5 cm3"),
    "exhaust_line": (0.16, "half of the bellows' 0.33 kg rests on the exhaust; the pump carries the rest"),
}

# ------------------------------------------------------------------------------------------------ build order
# The new order (design/growth/build/ASSEMBLY.md, chamber clip): each step adds parts to the body that rests on the
# stands, or changes the supports. 'fixture' names a temporary support; 'load' an outside force (N, at mm).
STEPS = [
    dict(n=1, title="Cross into the two V-grooves", add=["cell_cross"], locator=False),
    dict(n=2, title="Set the four locator jack screws 0.15 mm off the bottom flange", add=[], locator=True),
    dict(n=3, title="Heater stage into the bottom port", add=["STAGE", "hw_stage"], locator=True),
    dict(n=4, title="Viewport on the back port", add=["viewport_flange", "viewport_glass"], locator=True),
    dict(n=5, title="Reducer, nipple and blank on the top port", add=["top_reducer", "top_nipple", "top_blank", "hw_top"],
         locator=True),
    dict(n=6, title="Inlet and exhaust adapters", add=["inlet_adapter", "exhaust_adapter", "hw_ports"], locator=True),
    dict(n=7, title="Cooling coil, one tube, filled with water", add=["cooling_coil", "WATER"], locator=True),
    dict(n=8, title="First carrier on the heater", add=["carrier", "substrate"], locator=True),
    dict(n=9, title="Gate nipple and centering ring", add=["gate_adapter", "hw_gate", "gate_ring"], locator=True),
    dict(n=10, title="Gate valve on its rest, then the claws", add=["gate_valve", "gate_valve_gate", "gate_claws"],
         locator=True, fixture="valve rest"),
    dict(n=11, title="Valve rest out: the locator holds the valve", add=[], locator=True),
    dict(n=12, title="Tube coupling on the inlet adapter", add=["hw_inlet_kf", "tube_seal"], locator=True),
    dict(n=13, title="Quartz tube in (the furnace carries most of it)", add=["TUBE_SHARE"], locator=True),
    dict(n=14, hold=True, title="Hold-down, then exhaust cross, gauge, blank, hygrometer",
         add=["exhaust_cross", "pressure_gauge", "exhaust_blank", "hygrometer_flange", "hygrometer", "hw_exhaust_kf"],
         locator=True),
    dict(n=15, hold=True, title="Vent branch", add=["vent_reducer", "vent_valve", "vent_reducer_2", "vent_check_valve",
                                         "hw_vent_kf"], locator=True),
    dict(n=16, hold=True, title="Pump valve and bellows to the pump",
         add=["pump_valve", "drop_reducer", "BELLOWS_HALF", "hw_drop_kf"],
         locator=True),
    dict(n=17, hold=True, title="Leak check: the pumped bellows pulls the exhaust down", add=[], locator=True, vacuum=True),
]
ABOVE_DECK_ONLY = {"hw_drop_kf"}   # its KF16 and KF25 joints at the pump inlet rest on the pump, not on the exhaust
STAGE_NAMES = ["stage_flange", "stage_feedthrough_pins", "stage_connector", "stage_contacts", "stage_post_studs",
               "stage_posts", "stage_plate", "stage_shield_lower", "stage_shield_upper", "stage_clamp_px",
               "stage_clamp_mx", "stage_screws", "heater_body", "heater_element", "heater_leads", "heater_tc",
               "heater_tc_wires", "heater_inline_connectors", "heater_power_wires", "heater_tc_extension",
               "heater_beads"]


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=ROOT, check=True).stdout.strip()
    except Exception:
        return "unknown"


# ------------------------------------------------------------------------------------------------ mass properties
def massprops_from_model() -> dict:
    """Mass (kg) and center of gravity (mm) of every growth-model part, plus the geometry the checks need."""
    sys.path.insert(0, str(ROOT / "design" / "growth" / "cad"))
    import cadquery as cq
    import model as M
    p = M.Params()
    P = M.build(p)
    out = {}
    for n, d in P.items():
        sols = d["shape"].vals()
        shape = sols[0] if len(sols) == 1 else cq.Compound.makeCompound(sols)
        v = shape.Volume() / 1000.0                                         # cm3
        c = cq.Shape.centerOfMass(shape).toTuple()
        rho = M.DENSITY.get(d["material"])
        if n in MASS_KG:
            m, src = MASS_KG[n]
        elif d.get("mass_g"):
            m, src = d["mass_g"] / 1000.0, "model's stated mass"
        elif rho:
            m, src = v * rho / 1000.0, f"model volume x {rho} g/cm3"
        else:
            m, src = 0.0, "envelope, not counted"
        out[n] = dict(m=round(m, 4), c=[round(x, 2) for x in c], src=src)
        if n in ABOVE_DECK_ONLY and rho:                     # keep the solids that hang on the exhaust, not the pump's
            keep = [x for x in sols if cq.Shape.centerOfMass(x).z > p.z_deck]
            vk = sum(x.Volume() for x in keep) / 1000.0
            ck = cq.Shape.centerOfMass(cq.Compound.makeCompound(keep)).toTuple() if keep else c
            out[n] = dict(m=round(vk * rho / 1000.0, 4), c=[round(x, 2) for x in ck],
                          src=f"model volume x {rho} g/cm3, the {len(keep)} of {len(sols)} solids above the deck")
    cell = M.load_group("cell")
    _, ci = cell.build(p, "run")
    _, ei = M.load_group("exhaust").build(p, ci)
    from libload import get                                                  # noqa: E402 (set by groups/cell.py)
    cpl = get("kurt-j-lesker", "QF40XVC100")
    fm = M.load_lib("mti/OTF-1200X-S/build.py", "growth_lib_mti_furnace")
    xf = M.furnace_x(p, ci["x_seal0"])
    xe = fm.DATUMS["tube_port_right"]["point"][0]
    endcap_t = fm.P().endcap_t
    geo = dict(
        cross_c2f=p.cross_c2f, cf45_od=p.cf45_od, cf45_t=p.cf45_t,
        x_seal0=ci["x_seal0"], seal_bore=cpl.BORE, tube_od=p.tube_od, tube_id=p.tube_id, tube_len=p.tube_len,
        x_tube_start=-p.carrier_wx / 2 - p.tube_gap_to_carrier - p.tube_len,
        x_furnace_cellside_liner_end=xf + xe - endcap_t, x_furnace_upstream_liner_end=xf - xe + endcap_t,
        x_furnace_cellside_cap=xf + xe, furnace_heated=(xf - fm.DATUMS["heated_zone"]["x"][1], xf + fm.DATUMS["heated_zone"]["x"][1]),
        liner_channel_d=fm.DATUMS["tube_port_right"]["liner_channel_d"], endcap_bore_d=fm.DATUMS["tube_port_right"]["bore_d"],
        bellows_top=[float(v) for v in (ei["x_drop"], 0.0, 0.0)],
        bellows=ei["bellows"], z_platen=p.z_platen, carrier=(p.carrier_wx, p.carrier_wy, p.carrier_t),
        sub=(p.sub_w, p.sub_t),
    )
    geo["bellows_top"][2] = round(P["exhaust_line"]["shape"].val().BoundingBox().zmax, 2)   # its upper KF25 face
    return dict(parts=out, geo=geo, commit=git_commit())


# ------------------------------------------------------------------------------------------------ constraint algebra
def wrench(force, point) -> np.ndarray:
    f = np.asarray(force, float)
    f = f / np.linalg.norm(f)
    r = np.asarray(point, float)
    return np.concatenate([f, np.cross(r, f)])


def dof_count(rows: list[np.ndarray], scale: float = 100.0) -> dict:
    """Constrained and free degrees of freedom of a rigid body, and redundant (over-) constraints, from the rank of
    its constraint wrenches (moments scaled by a body length so forces and moments weigh alike)."""
    A = np.array(rows, float)
    A[:, 3:] /= scale
    s = np.linalg.svd(A, compute_uv=False)
    rank = int((s > 1e-9 * s.max()).sum())
    return dict(constraints=len(rows), rank=rank, free=6 - rank, redundant=len(rows) - rank)


# ------------------------------------------------------------------------------------------------ the supports
def cross_supports(g: dict, scheme: str, locator: bool = True):
    """Constraint wrenches (unit force, point) and a label per row, for the cross on its two stands.
    'old': round cradles 0.5 mm over the flange radius (groups/frame.py before this change): each holds the flange
    at its lowest point (Z) and, through the cradle's curve, sideways (Y).
    'new': a 90 deg V-groove under each +-X flange (two faces, each pushing toward the axis) and, once set, four
    locator jack screws around the -Z port's flange: two in X (one constraint, play 0.15 mm each side) and two in Y (one
    constraint, roll)."""
    c, R = g["cross_c2f"], g["cf45_od"] / 2
    rows = []
    if scheme == "old":
        for sx, lab in ((-1, "A"), (1, "B")):
            rows.append(((0, 0, 1), (sx * c, 0, -R), f"cradle {lab}: up"))
            rows.append(((0, 1, 0), (sx * c, 0, 0), f"cradle {lab}: sideways (gravity in the curve)"))
        return rows
    s = math.sqrt(0.5)
    for sx, lab in ((-1, "A"), (1, "B")):
        rows.append(((0, s, s), (sx * c, -R * s, -R * s), f"V-groove {lab}, -Y face"))
        rows.append(((0, -s, s), (sx * c, R * s, -R * s), f"V-groove {lab}, +Y face"))
    if locator:
        zl = -(c - 19.05 / 2)                                  # mid-height of the -Z port's rotatable ring (19.05 mm)
        rows.append(((1, 0, 0), (-R, 0, zl), "locator X jack screws (two-sided)"))
        rows.append(((0, 1, 0), (0, -R, zl), "locator Y jack screws (two-sided, roll)"))
    return rows


def body(parts: dict, names: list[str], g: dict) -> tuple[float, np.ndarray]:
    """Total mass (kg) and center of gravity (mm) of the parts resting on the stands."""
    m_tot, mc = 0.0, np.zeros(3)
    for n in names:
        if n == "STAGE":
            for s in STAGE_NAMES:
                if s in parts:
                    m_tot += parts[s]["m"]
                    mc += parts[s]["m"] * np.array(parts[s]["c"])
            continue
        if n == "WATER":                                       # water in the coil (groups/water.py: length, bore)
            m = coil_water_kg()
            m_tot += m
            mc += m * np.array(parts["cooling_coil"]["c"])
            continue
        if n == "BELLOWS_HALF":                                # half the bellows' weight, at its upper KF25 face
            m = MASS_KG["exhaust_line"][0]
            m_tot += m
            mc += m * np.array(g["bellows_top"])
            continue
        if n == "TUBE_SHARE":                                  # the coupling's share of the quartz tube and inlet cap
            m, x = tube_share(parts, g)
            m_tot += m
            mc += m * np.array([x, 0, 0])
            continue
        d = parts[n]
        m_tot += d["m"]
        mc += d["m"] * np.array(d["c"])
    return m_tot, (mc / m_tot if m_tot else mc)


def coil_water_kg(length_m: float = 3.56, bore_mm: float = 4.83) -> float:
    """Water in the coil: 3.56 m of 1/4 in. x 0.030 in. wall copper (bore 4.83 mm), from groups/water.py's route
    (water.py --check prints the length). The under-deck fittings, flow switch and hoses are clamped to the deck
    (BOM G50f), so their weight and the hoses' pull go into the deck, not into the coil."""
    return math.pi / 4 * (bore_mm / 1000) ** 2 * length_m * 1000.0


def tube_share(parts: dict, g: dict) -> tuple[float, float]:
    """Load the quartz tube and its inlet cap put on the cell's coupling. The furnace liner carries the tube over
    its length (a long support); the coupling's O-ring is the second support. Statics of a beam on two supports
    (the liner's cell-side end and the O-ring), with the upstream part resting in the liner: the coupling carries the
    tube's overhang beyond the liner only."""
    x_o = g["x_seal0"] + 10.0                               # O-ring plane, 10 mm inside the coupling's tube end
    x_l = g["x_furnace_cellside_liner_end"]
    t = parts["preheat_tube"]
    lin = t["m"] / g["tube_len"]                            # kg/mm
    x0, x1 = g["x_tube_start"], g["x_tube_start"] + g["tube_len"]
    # tube between the liner end and its downstream end: span x_l..x_o plus the cantilever x_o..x1
    seg_m = lin * (x1 - x_l)
    seg_x = (x1 + x_l) / 2
    # moment about the liner end: R_o * (x_o - x_l) = seg_m * (seg_x - x_l)
    r_o = seg_m * (seg_x - x_l) / (x_o - x_l)
    return r_o, x_o


def solve_new(rows, m, cg, extra=()) -> np.ndarray:
    """Reactions (N) of the exactly constrained support (six rows) for the body's weight and extra loads
    (force N, point mm). Positive = the support pushes along its row's direction."""
    A = np.array([wrench(f, p) for f, p, _ in rows]).T        # 6 x 6
    W = np.zeros(6)
    W += wrench((0, 0, -1), cg) * m * G
    for F, P in extra:
        F = np.asarray(F, float)
        mag = np.linalg.norm(F)
        if mag:
            W += wrench(F / mag, P) * mag
    return np.linalg.solve(A, -W)


# ------------------------------------------------------------------------------------------------ contact stress
def estar(a: str, b: str) -> float:
    A, B = MAT[a], MAT[b]
    return 1.0 / ((1 - A["nu"] ** 2) / A["E"] + (1 - B["nu"] ** 2) / B["E"])


def hertz_line(P_per_len: float, R: float, Es: float) -> dict:
    """Cylinder on a flat, load per unit length P' (N/mm), radius R (mm), E* (MPa)."""
    b = math.sqrt(4 * P_per_len * R / (math.pi * Es))
    p0 = 2 * P_per_len / (math.pi * b)
    return dict(half_width_mm=b, p0_MPa=p0, tau_max_MPa=0.30 * p0)


def hertz_conforming(P_per_len: float, R1: float, R2: float, Es: float) -> dict:
    """Convex cylinder R1 in a concave one R2 (> R1): effective radius R1 R2 / (R2 - R1)."""
    return hertz_line(P_per_len, R1 * R2 / (R2 - R1), Es)


# ------------------------------------------------------------------------------------------------ the analysis
def analyse(mp: dict) -> dict:
    parts, g = mp["parts"], mp["geo"]
    R = g["cf45_od"] / 2
    res = dict(commit_model=mp["commit"], checks=[])

    def check(name, ok, detail):
        res["checks"].append(dict(check=name, ok=bool(ok), detail=detail))

    # ---------------- degrees of freedom
    old = dof_count([wrench(f, p) for f, p, _ in cross_supports(g, "old")])
    new_noloc = dof_count([wrench(f, p) for f, p, _ in cross_supports(g, "new", locator=False)])
    new = dof_count([wrench(f, p) for f, p, _ in cross_supports(g, "new")])
    res["dof"] = dict(cross_old=old, cross_v_only=new_noloc, cross_new=new)
    # the quartz tube: liner (a long snug support: Y and Z at two stations) and the coupling's O-ring (Y and Z)
    xl0, xl1, xo = g["x_furnace_upstream_liner_end"], g["x_furnace_cellside_liner_end"], g["x_seal0"] + 10.0
    tube_rows = [wrench((0, 1, 0), (xl0, 0, 0)), wrench((0, 0, 1), (xl0, 0, 0)), wrench((0, 1, 0), (xl1, 0, 0)),
                 wrench((0, 0, 1), (xl1, 0, 0)), wrench((0, 1, 0), (xo, 0, 0)), wrench((0, 0, 1), (xo, 0, 0)),
                 wrench((1, 0, 0), (xo, 0, R))]                                    # axial: O-ring friction
    res["dof"]["tube"] = dof_count(tube_rows)
    res["dof"]["tube"]["note"] = ("the tube's spin about its own axis is held by O-ring friction only and doesn't "
                                  "matter; the two redundant rows are soft (O-ring and alumina-fiber liner)")
    # the quartz carrier on the button's rim: a flat on a flat ring, so it rests on three high points
    rim_r = (21.34 / 2 + 25.4 / 2) / 2
    car_rows = [wrench((0, 0, 1), (rim_r * math.cos(a), rim_r * math.sin(a), g["z_platen"]))
                for a in (math.radians(90), math.radians(210), math.radians(330))]
    res["dof"]["carrier"] = dof_count(car_rows)
    check("cross, new supports: every degree of freedom held once (rank 6, none redundant)",
          new["free"] == 0 and new["redundant"] == 0,
          f"{new['constraints']} constraints, rank {new['rank']}, {new['free']} free, {new['redundant']} redundant; "
          f"old round cradles: rank {old['rank']}, {old['free']} free (roll about the cross's axis and slide along it)")

    # ---------------- build steps
    rows_new = cross_supports(g, "new")
    rows_v = cross_supports(g, "new", locator=False)
    names, table = [], []
    bt = g["bellows_top"]
    A_eff = math.pi / 4 * ((36.0 + 26.1) / 2) ** 2            # MH-QF-B24: crest OD 36.0, root ID 26.1 (library)
    thrust = 0.101325 * A_eff                                  # N at a full atmosphere of difference
    res["bellows"] = dict(A_eff_mm2=round(A_eff, 0), thrust_N=round(thrust, 1), top=bt)
    friction_R = R
    worst_face, worst_loc = float('inf'), 0.0
    for st in STEPS:
        names = names + st["add"]
        m, cg = body(parts, names, g)
        W = m * G
        # the valve rest carries the valve's weight while the claws go on: its share comes off the cross
        mv, cv = 0.0, np.zeros(3)
        if st.get("fixture") == "valve rest":
            mv, cv = body(parts, ["gate_valve", "gate_valve_gate"], g)
        Wc = W - mv * G
        # old cradles: roll moment about the axis against friction at the two cradle lines
        M_roll = W * cg[1] - mv * G * cv[1]                   # N mm (positive rolls the top toward +Y)
        cap_old = MU * Wc * friction_R
        # V-grooves alone (before the locator is set): friction at four faces, normal sum W / cos 45
        cap_v = MU * (Wc / math.cos(math.radians(45))) * R
        extra = []
        if st.get("vacuum"):
            extra.append(((0, 0, -thrust), (bt[0], bt[1], bt[2])))
        if mv:
            extra.append(((0, 0, mv * G), tuple(cv)))
        if st.get("hold"):
            extra.append(((0, 0, -HOLD_N), (-g["cross_c2f"], 0.0, R)))
        if st["locator"]:
            r = solve_new(rows_new, m, cg, extra)
            faces = r[:4]
            loc = r[4:]
        else:
            r6 = None
            # V-grooves only: solve the four face reactions for force and pitch/yaw balance, ignoring roll and X
            A = np.array([wrench(f, p) for f, p, _ in rows_v]).T
            Wv = wrench((0, 0, -1), cg) * W
            sol, *_ = np.linalg.lstsq(A[[1, 2, 4, 5], :], -Wv[[1, 2, 4, 5]], rcond=None)
            faces, loc = sol, np.zeros(2)
        worst_face = min(worst_face, float(faces.min()))
        worst_loc = max(worst_loc, float(np.abs(loc).max()))
        table.append(dict(step=st["n"], title=st["title"], mass_kg=round(m, 2),
                          cg_mm=[round(v, 1) for v in cg], roll_Nm=round(M_roll / 1000, 2),
                          friction_old_Nm=round(cap_old / 1000, 2), rolls_on_old=bool(abs(M_roll) > cap_old),
                          friction_v_Nm=round(cap_v / 1000, 2),
                          v_faces_N=[round(float(x), 1) for x in faces], locator_N=[round(float(x), 1) for x in loc],
                          fixture=st.get("fixture", ""), vacuum=bool(st.get("vacuum"))))
    res["steps"] = table
    gv = next(t for t in table if t["title"].startswith("Valve rest out"))
    check("old round cradles would let the gate valve roll the cross (Sterling's 2:21 note)",
          gv["rolls_on_old"],
          f"step {gv['step']}: roll moment {gv['roll_Nm']:.1f} N m against {gv['friction_old_Nm']:.1f} N m of friction "
          f"(mu {MU}), {abs(gv['roll_Nm']) / gv['friction_old_Nm']:.1f} times over")
    check("new supports: every V-groove face stays pressed at every build step (no lift-off)", worst_face > 0,
          f"lowest face load {worst_face:.1f} N, at the leak check with the bellows pulling {thrust:.0f} N down")
    # how much more pull the exhaust could take before stand A's faces unload (leak-check step)
    lc = next(t for t in table if t["title"].startswith("Leak check"))
    m_lc, cg_lc = lc["mass_kg"], np.array(lc["cg_mm"])
    def liftoff(hold):
        lo, hi = 0.0, 5000.0
        for _ in range(60):
            mid = (lo + hi) / 2
            rr = solve_new(rows_new, m_lc, cg_lc, [((0, 0, -mid), tuple(bt)), ((0, 0, -hold), (-g["cross_c2f"], 0.0, R))])
            lo, hi = (mid, hi) if rr[:4].min() > 0 else (lo, mid)
        return lo
    lo = liftoff(HOLD_N)
    a_, b_ = 0.0, 2000.0
    for _ in range(50):
        mid = (a_ + b_) / 2
        a_, b_ = (a_, mid) if liftoff(mid) >= 2 * thrust else (mid, b_)
    res["liftoff_pull_N"] = round(lo, 0)
    res["liftoff_pull_no_hold_N"] = round(liftoff(0.0), 0)
    res["hold_needed_N"] = round(b_, 0)
    res["hold_design_N"] = HOLD_N
    check("new supports: the exhaust could pull at least twice the bellows' vacuum thrust before a V face unloads",
          lo >= 2 * thrust, f"with the {HOLD_N:.0f} N hold-down: lift-off at {lo:.0f} N down at the bellows' top, against "
                            f"{thrust:.0f} N ({lo / thrust:.1f} times); without it, {res['liftoff_pull_no_hold_N']:.0f} N; "
                            f"a factor 2 needs {res['hold_needed_N']:.0f} N of hold-down")

    # ---------------- contact stress
    hz = {}
    face_max = max(max(t["v_faces_N"]) for t in table)
    Es = estar("stainless 304", "aluminum 6061-T6")
    L_c = 17.272                                               # one flange's width (before the adapters go on)
    h = hertz_line(face_max / L_c, R, Es)
    hz["flange_on_V"] = dict(load_N=round(face_max, 1), length_mm=L_c, **{k: round(v, 3) for k, v in h.items()},
                             limit_MPa=MAT["aluminum 6061-T6"]["yield_"])
    # line contact yields first below the surface when p0 reaches about 1.67 x the softer part's yield (Johnson,
    # Contact Mechanics, 1985, section 4.2, Tresca); the limit keeps a factor of 2 on that onset
    onset = 1.67
    lim_v = onset * MAT["aluminum 6061-T6"]["yield_"] / 2
    check("CF flange on the 6061 V-groove: contact pressure, factor 2 on the onset of yield",
          h["p0_MPa"] < lim_v,
          f"peak {h['p0_MPa']:.0f} MPa at {face_max:.0f} N on one 17.3 mm flange; limit {lim_v:.0f} MPa "
          f"(1.67 x 6061's {MAT['aluminum 6061-T6']['yield_']:.0f} MPa yield, / 2)")
    loc_max = max(worst_loc, 1.0)
    tip = 6.0                                       # flat end of an M8 screw (about the 6.47 mm minor diameter)
    Ej = estar("stainless 304", "stainless 304")
    h = hertz_line(loc_max / tip, R, Ej)
    lim_j = onset * MAT["stainless 304"]["yield_"] / 2
    hz["flange_on_jack_screw"] = dict(load_N=round(loc_max, 1), length_mm=tip, limit_MPa=round(lim_j, 1),
                                      **{k: round(v, 3) for k, v in h.items()})
    check("bottom flange on a jack screw's flat tip: contact pressure, factor 2 on the onset of yield",
          h["p0_MPa"] < lim_j,
          f"peak {h['p0_MPa']:.0f} MPa at {loc_max:.0f} N on a 6 mm tip (the screws touch only when something pushes "
          f"the cross); limit {lim_j:.0f} MPa (1.67 x 304's {MAT['stainless 304']['yield_']:.0f} MPa yield, / 2)")
    # quartz carrier on the button's alumina rim (HeatWave 102746: rim between 21.34 mm and 25.4 mm)
    mc = parts["carrier"]["m"] + parts["substrate"]["m"]
    rim_area = math.pi / 4 * (25.4 ** 2 - 21.34 ** 2)
    hz["carrier_on_rim"] = dict(load_N=round(mc * G, 4), rim_area_mm2=round(rim_area, 1),
                                mean_pressure_kPa=round(mc * G / rim_area * 1000, 3))
    # quartz tube against the furnace's alumina-fiber liner: no stiff contact; against the coupling's metal bore: none
    # as long as the offset stays inside the bore clearance (below)

    # ---------------- the quartz tube: what the O-ring coupling can take
    tube = parts["preheat_tube"]
    ro, ri = g["tube_od"] / 2, g["tube_id"] / 2
    I = math.pi / 4 * (ro ** 4 - ri ** 4)
    Z = I / ro
    k_o = 100.0                     # N/mm, O-ring radial stiffness: estimate, from Parker ORD 5700's compression-force
                                    # curves for a 70A ring on a 1 in. tube (+-50 %, see the README)
    L_lever = (g["x_seal0"] + 10.0) - g["x_furnace_cellside_liner_end"]
    E_q = MAT["quartz"]["E"]
    k_cant = 3 * E_q * I / L_lever ** 3
    k_eq = 1 / (1 / k_o + 1 / k_cant)
    stress_per_mm = k_eq * L_lever / Z                        # MPa per mm of offset at the O-ring
    allow = MAT["quartz"]["allowable"]
    off_allow = allow / stress_per_mm
    clr = (g["seal_bore"] - TUBE_OD_MAX) / 2                   # metal bore to the largest tube accepted
    res["tube"] = dict(I_mm4=round(I, 0), lever_mm=round(L_lever, 1), k_oring_N_per_mm=k_o,
                       k_tube_cantilever_N_per_mm=round(k_cant, 0), stress_MPa_per_mm_offset=round(stress_per_mm, 2),
                       offset_allowed_mm=round(off_allow, 3), metal_clearance_mm=round(clr, 3))
    for f in (0.5, 1.5):
        k = 1 / (1 / (k_o * f) + 1 / k_cant)
        res["tube"][f"offset_allowed_mm_k_x{f}"] = round(allow / (k * L_lever / Z), 3)
    TUBE_CHECKS.append(("quartz tube at the coupling: offset allowed for 6.8 MPa is wider than the alignment budget",
                        off_allow, f"{off_allow:.2f} mm for {allow} MPa (O-ring {k_o:.0f} N/mm over a {L_lever:.0f} mm lever)"))
    # the inlet cap hangs on the tube beyond the furnace's upstream liner end
    cap = parts["inlet_cap"]
    arm_cap = g["x_furnace_upstream_liner_end"] - cap["c"][0]
    ov = g["x_furnace_upstream_liner_end"] - g["x_tube_start"]
    lin = tube["m"] / g["tube_len"]
    M_cap = cap["m"] * G * arm_cap + lin * ov * G * ov / 2
    s_cap = M_cap / Z
    res["tube"].update(inlet_cap_kg=cap["m"], inlet_cap_arm_mm=round(arm_cap, 1), overhang_mm=round(ov, 1),
                       inlet_cap_stress_MPa=round(s_cap, 2))
    check("quartz tube: bending where it leaves the furnace, under the inlet cap's weight", s_cap < allow,
          f"{s_cap:.2f} MPa against {allow} MPa ({MAT['quartz']['tensile_design'] / s_cap:.0f} times under the 48 MPa "
          f"design strength); cap {cap['m']:.2f} kg at {arm_cap:.0f} mm")

    # ---------------- thermal growth and the alignment budget at the coupling
    th = {}
    th["cross_x_between_V_mm"] = round(MAT["stainless 304"]["alpha"] * 2 * g["cross_c2f"] * 30.0, 3)
    th["stand_height_mm"] = round(MAT["aluminum 6061-T6"]["alpha"] * (300.0 - R) * 10.0, 3)
    th["furnace_axis_rise_mm"] = round(12e-6 * 282.5 * 40.0, 3)
    th["tube_heated_growth_mm"] = round(MAT["quartz"]["alpha"] * 200.0 * 730.0, 3)
    th["bottom_flange_growth_per_side_mm"] = round(MAT["stainless 304"]["alpha"] * R * 60.0, 3)
    th["carrier_slip_on_rim_mm"] = round((MAT["alumina"]["alpha"] - MAT["quartz"]["alpha"]) * 25.4 / 2 * 930.0, 3)
    th["assumptions"] = ("cross +30 K when running (water-cooled), stands +10 K, the furnace's steel base +40 K under a "
                         "750 C zone (282.5 mm tube axis above the feet, steel 12e-6/K), heated tube 200 mm at +730 K, "
                         "bottom flange +60 K (the -Z arm has no coil), button rim at 950 C")
    res["thermal"] = th
    budget = [("shim setting, 0.001 in. (0.025 mm) shim stock: half a step", 0.013),
              ("centering the tube in the coupling's bore: feeler-gauge reading, 0.02 mm leaves", 0.025),
              ("thermal: furnace axis rise less stand growth", max(0.0, th["furnace_axis_rise_mm"] - th["stand_height_mm"])),
              ("cross reseated in its V-grooves", 0.01), ("locator play at the coupling (roll 0.15 mm at 95 mm, 0 mm on the axis)", 0.0)]
    tot = sum(v for _, v in budget)
    res["alignment_budget"] = dict(items=[dict(what=w, mm=round(v, 3)) for w, v in budget], total_mm=round(tot, 3))
    for name, val, det in TUBE_CHECKS:
        check(name, val >= tot, det + f"; alignment budget {tot:.2f} mm")
    TUBE_CHECKS.clear()
    # ---------------- fused quartz in contact (Hertz). The quartz touches only soft or broad supports: the O-ring
    # (radial squeeze, no tension), the alumina-fiber liner (a fiber board that crushes long before it can press the
    # quartz to a Hertz peak) and, for the carrier, a flat on the button's flat rim. The what-if below is the one hard
    # contact the design could drift into: the tube resting on the coupling's steel bore edge.
    r_o_kg, _ = tube_share(parts, g)
    P_edge = r_o_kg * G                                          # the tube's share at the coupling, N
    L_edge = 5.0                                                 # mm of edge in contact (a short land at the bore's end)
    hq = hertz_line(P_edge / L_edge, g["tube_od"] / 2, estar("quartz", "stainless 304"))
    # the tube slides as it heats (tube heated growth, above); with friction the trailing edge of a line contact
    # carries a surface tension of 2 mu p0 (Johnson, Contact Mechanics, 1985, section 7.2)
    sig_edge = 2 * MU * hq["p0_MPa"]
    qz = MAT["quartz"]
    res["quartz_contact"] = dict(
        what_if_edge=dict(load_N=round(P_edge, 2), length_mm=L_edge, half_width_mm=round(hq["half_width_mm"], 4),
                          p0_MPa=round(hq["p0_MPa"], 1), surface_tension_MPa=round(sig_edge, 1),
                          sf_on_design_strength=round(qz["tensile_design"] / sig_edge, 1),
                          ratio_to_design_stress=round(sig_edge / qz["allowable"], 2)),
        oring="compression only (the O-ring squeezes it radially)",
        liner="a fiber board, which crushes long before it can press the quartz to a Hertz peak",
        carrier=f"a flat on a flat rim, {hz['carrier_on_rim']['mean_pressure_kPa']:.2f} kPa mean")
    check("quartz tube at the coupling: the alignment budget keeps the tube off the metal bore", clr > tot,
          f"bore clearance {clr:.2f} mm radial for a {TUBE_OD_MAX} mm tube (the largest accepted) in the "
          f"{g['seal_bore']:.2f} mm bore, against the {tot:.2f} mm budget. If it did rest on the bore's edge "
          f"({P_edge:.2f} N on {L_edge:.0f} mm), Hertz gives {hq['p0_MPa']:.0f} MPa and, sliding as it heats, "
          f"{sig_edge:.1f} MPa of surface tension: {qz['tensile_design'] / sig_edge:.1f} times under the 48 MPa design "
          f"strength but {sig_edge / qz['allowable']:.1f} times the 6.8 MPa design stress, so the tube must stay off it")
    check("alignment budget at the coupling within 0.20 mm", tot <= 0.20, f"{tot:.2f} mm (sum of {len(budget)} items)")
    check("bottom flange's thermal growth stays inside the locator play (0.15 mm a side)",
          th["bottom_flange_growth_per_side_mm"] < 0.15, f"{th['bottom_flange_growth_per_side_mm']:.3f} mm a side at +60 K")

    # ---------------- the carrier: tipping on the rim
    car_w = mc * G
    cgc = (parts["carrier"]["m"] * np.array(parts["carrier"]["c"]) + parts["substrate"]["m"] * np.array(parts["substrate"]["c"])) / mc
    r_in = 21.34 / 2
    off = math.hypot(cgc[0], cgc[1])
    x_edge = g["carrier"][0] / 2
    tip = car_w * (25.4 / 2) / (x_edge - 25.4 / 2)            # down-push at the overhanging end that lifts the far side
    res["carrier"] = dict(mass_g=round(mc * 1000, 2), cg_offset_mm=round(off, 2), rim_inner_r_mm=r_in,
                          tipping_push_at_end_N=round(tip, 3), tipping_push_g=round(tip / G * 1000, 1))
    check("carrier: its center of gravity lies well inside the rim (stable on three points)", off < r_in / 3,
          f"{off:.2f} mm from the axis against the rim's {r_in:.2f} mm inner radius")
    res["contact"] = hz
    res["sf_quartz"] = round(SF_QUARTZ, 2)
    res["mu"] = MU
    return res


# ------------------------------------------------------------------------------------------------ report
def write_md(res: dict, mp: dict, path: Path) -> None:
    d = res["dof"]
    L = ["# Supports for the cross and the quartz parts: check report", "",
         f"Written by `design/growth/analysis/supports.py` from the growth model at commit `{mp['commit']}`. "
         "Units: mm, N, MPa.", "",
         "## Degrees of freedom", "",
         "| Body and supports | Constraints | Rank | Free | Redundant |", "|---|---|---|---|---|"]
    for k, lab in (("cross_old", "cross on the old round cradles"), ("cross_v_only", "cross in the two V-grooves"),
                   ("cross_new", "cross in the V-grooves with the bottom locator set"),
                   ("tube", "quartz tube: furnace liner (two stations) and the coupling's O-ring"),
                   ("carrier", "quartz carrier on the button's rim")):
        x = d[k]
        L.append(f"| {lab} | {x['constraints']} | {x['rank']} | {x['free']} | {x['redundant']} |")
    L += ["", "## Every build step", "",
          f"Friction coefficient {res['mu']} (stainless on bare 6061, a cautious low value). Roll moment: the body's "
          "weight times its center of gravity's offset from the axis; positive rolls the top toward the viewport (+Y).",
          "", "| Step | What | Mass on the stands (kg) | CG x, y, z (mm) | Roll moment (N m) | Old cradles' friction (N m) | "
          "Old cradles | V-groove faces A-, A+, B-, B+ (N) | Locator X, Y (N) |", "|---|---|---|---|---|---|---|---|---|"]
    for t in res["steps"]:
        L.append(f"| {t['step']} | {t['title']}{' (valve rest in)' if t['fixture'] else ''} | {t['mass_kg']:.2f} | "
                 f"{t['cg_mm'][0]:.0f}, {t['cg_mm'][1]:.0f}, {t['cg_mm'][2]:.0f} | {t['roll_Nm']:.2f} | "
                 f"{t['friction_old_Nm']:.2f} | {'rolls' if t['rolls_on_old'] else 'holds'} | "
                 f"{', '.join(f'{v:.0f}' for v in t['v_faces_N'])} | {', '.join(f'{v:.0f}' for v in t['locator_N'])} |")
    b = res["bellows"]
    L += ["", f"Bellows (MH-QF-B24): effective area {b['A_eff_mm2']:.0f} mm2, so {b['thrust_N']:.0f} N pulls its top "
              f"end down once the line is pumped. The V faces lift off only at {res['liftoff_pull_N']:.0f} N.", "",
          "## Quartz tube", ""]
    t = res["tube"]
    L += [f"- Section: I = {t['I_mm4']:.0f} mm4 (25 x 20.5 mm). Lever from the furnace liner's cell-side end to the "
          f"coupling's O-ring: {t['lever_mm']:.0f} mm.",
          f"- O-ring radial stiffness {t['k_oring_N_per_mm']:.0f} N/mm (estimate) in series with the tube's cantilever "
          f"stiffness {t['k_tube_cantilever_N_per_mm']:.0f} N/mm: {t['stress_MPa_per_mm_offset']:.1f} MPa of bending "
          f"per mm of offset at the O-ring.",
          f"- Offset allowed for the 6.8 MPa design stress: {t['offset_allowed_mm']:.2f} mm "
          f"({t['offset_allowed_mm_k_x1.5']:.2f} mm if the O-ring is 1.5 times stiffer, "
          f"{t['offset_allowed_mm_k_x0.5']:.2f} mm if half as stiff). Metal bore clearance: {t['metal_clearance_mm']:.2f} mm.",
          f"- Inlet cap ({t['inlet_cap_kg']:.2f} kg at {t['inlet_cap_arm_mm']:.0f} mm past the liner's upstream end, "
          f"tube overhang {t['overhang_mm']:.0f} mm): {t['inlet_cap_stress_MPa']:.2f} MPa.", "",
          "Alignment budget at the coupling:", "", "| Item | mm |", "|---|---|"]
    for it in res["alignment_budget"]["items"]:
        L.append(f"| {it['what']} | {it['mm']:.3f} |")
    L.append(f"| total | {res['alignment_budget']['total_mm']:.3f} |")
    L += ["", "## Thermal growth", "", "| Item | mm |", "|---|---|"]
    for k, v in res["thermal"].items():
        if k != "assumptions":
            L.append(f"| {k.replace('_mm', '').replace('_', ' ')} | {v:.3f} |")
    L += ["", f"Assumptions: {res['thermal']['assumptions']}.", "", "## Contact", ""]
    for k, v in res["contact"].items():
        L.append(f"- {k.replace('_', ' ')}: " + ", ".join(f"{a} {b}" for a, b in v.items()))
    q = res["quartz_contact"]
    w = q["what_if_edge"]
    L += ["", "## Fused quartz in contact", "",
          f"Design stress {MAT['quartz']['allowable']} MPa: Momentive's practical figure, a safety factor of "
          f"{res['sf_quartz']:.1f} on its {MAT['quartz']['tensile_design']:.0f} MPa design tensile strength. The quartz "
          "parts rest only on soft or broad supports, so no Hertz peak forms in normal use:", "",
          f"- tube in the coupling's O-ring: {q['oring']};",
          f"- tube in the furnace's alumina-fiber liner: {q['liner']};",
          f"- carrier on the button heater's alumina rim: {q['carrier']}.", "",
          f"What-if, the tube on the coupling's steel bore edge ({w['load_N']:.2f} N, its share at the coupling, on "
          f"{w['length_mm']:.0f} mm of edge): Hertz line contact gives {w['p0_MPa']:.0f} MPa of compression (contact "
          f"half-width {w['half_width_mm'] * 1000:.0f} um). Sliding as it heats (friction {res['mu']}) puts "
          f"{w['surface_tension_MPa']:.1f} MPa of tension at the contact's trailing edge (2 mu p0; Johnson, 1985, "
          f"section 7.2): {w['sf_on_design_strength']:.1f} times under the design strength, but "
          f"{w['ratio_to_design_stress']:.1f} times the design stress. So the tube must never rest on the bore: the "
          "alignment budget (Quartz tube, above) keeps it clear, and the build centers it by feeler gauge."]
    c = res["carrier"]
    L += ["", "## Carrier", "", f"{c['mass_g']:.1f} g; its center of gravity is {c['cg_offset_mm']:.2f} mm off the "
          f"axis against the rim's {c['rim_inner_r_mm']:.2f} mm inner radius. A push of {c['tipping_push_g']:.0f} g at "
          "the end of its 44 mm length would tip it.", "",
          "## Checks", "", "| Check | Result | Detail |", "|---|---|---|"]
    for ch in res["checks"]:
        L.append(f"| {ch['check']} | {'pass' if ch['ok'] else 'FAIL'} | {ch['detail']} |")
    path.write_text("\n".join(L) + "\n")


def figure(res: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    steps = [t for t in res["steps"] if not t["vacuum"]]
    lab = [f"{t['step']}" for t in steps]
    roll = [abs(t["roll_Nm"]) for t in steps]
    fric = [t["friction_old_Nm"] for t in steps]
    fig, ax = plt.subplots(figsize=(19.2, 8.4), dpi=100)
    x = np.arange(len(steps))
    ax.bar(x, roll, color="#9aa6b2", width=0.62)
    ax.plot(x, fric, color="#d1495b", lw=5, drawstyle="steps-mid")
    k = next(i for i, t in enumerate(steps) if t["title"].startswith("Valve rest out"))
    ratio = roll[k] / fric[k]
    ax.text(k - 1.4, max(roll) + 0.5, f"gate valve on, rest out: {roll[k]:.1f} N m", fontsize=30, va="bottom",
            color="#222")
    ax.set_ylim(0, max(roll) + 2.6)
    ax.text(len(steps) - 0.5, fric[-1] + 0.6, "friction the old round\ncradles can give", fontsize=26, color="#d1495b",
            ha="right", va="bottom")
    ax.set_xticks(x, lab, fontsize=24)
    ax.set_xlabel("build step (new order)", fontsize=26)
    ax.set_ylabel("roll moment on the cross (N m)", fontsize=26)
    ax.tick_params(axis="y", labelsize=24)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title(f"On round cradles the gate valve rolls the cross: {ratio:.1f} times what friction holds", fontsize=34,
                 loc="left")
    fig.text(0.01, 0.01, "SIMULATED  ·  design/growth/analysis/supports.py, growth model masses", fontsize=20, color="#888")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reuse", action="store_true", help="reuse out/supports_massprops.json instead of building the model")
    ap.add_argument("--figure", action="store_true", help="also write out/supports_roll.png")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    mpf = OUT / "supports_massprops.json"
    if a.reuse and mpf.exists():
        mp = json.loads(mpf.read_text())
    else:
        mp = massprops_from_model()
        mpf.write_text(json.dumps(mp, indent=1))
    res = analyse(mp)
    (OUT / "supports.json").write_text(json.dumps(res, indent=1))
    write_md(res, mp, OUT / "supports.md")
    if a.figure:
        figure(res, OUT / "supports_roll.png")
    for ch in res["checks"]:
        print(f"{'pass' if ch['ok'] else 'FAIL'}  {ch['check']}: {ch['detail']}")
    print(f"wrote {OUT / 'supports.md'}")
    return 0 if all(ch["ok"] for ch in res["checks"]) else 1


if __name__ == "__main__":
    sys.exit(main())
