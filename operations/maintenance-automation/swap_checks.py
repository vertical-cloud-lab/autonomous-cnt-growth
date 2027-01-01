"""Checks behind the quartz tube swap in README.md (maintenance study, issue 119; agent-proposed, exploratory).

Writes out/swap_checks.md and out/swap_checks.json. Plain Python, no CAD. Three checks:

1. Does the growth furnace's lid, hinged at the rear, sweep through the side camera's lens when it opens?
   Lid and hinge from cad/library/mti/OTF-1200X-S/build.py (chamber 270 deep, 117.5 above the split, hinge axis
   5 mm behind the chamber's rear face at the split plane, lid rest 90 to 104 deg from part.yaml's fit table);
   lens from cad/library/edmund-optics/62-932/part.yaml (50.00 mm front diameter for 30.72 mm, then a flare to the
   33.5 mm body, 174.86 mm long) placed as design/growth/options/cad/model_c.py places it (axis at z = -4 mm, front
   at y = 181.5 mm: cad/out/info_c.json check "lens front 15 mm or more outside the furnace").
2. Leak check after the swap: what a vacuum rate-of-rise and an argon pressure-decay test can each resolve on the
   tube side (volumes from model_c.py's stack-up and CONCEPT.md; every other input is marked as an estimate).
3. How long a fault at a random hour waits for a person on the operations model's staffed calendar
   (8 am to 5 pm on weekdays, operations/model/staffing.py).

Run: python3 operations/maintenance-automation/swap_checks.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# ---------------------------------------------------------------- 1. lid sweep against the lens (y-z plane, mm)
CH_D = 270.0            # chamber front to back (MTI module drawing; build.py ch_D)
LID_H = 117.5           # chamber top above the split (build.py: ch_H 223.0 - ch_split 105.5)
HINGE_Y = CH_D / 2 + 5.0   # knuckle axis 5 mm behind the chamber's rear face (build.py hinge_axis_back)
HINGE_Z = 0.0           # at the split plane (build.py hinge_axis_up, +-3 mm)
LID_REST = (90.0, 104.0)   # part.yaml fit table: MTI's open dimensions fit 90 deg, the open photo 104 deg
LENS_AXIS_Z = -4.0      # model_c.py slot_zc (camera axis through the slot centers)
LENS_FRONT_Y = 181.5    # cad/out/info_c.json
# Edmund 62-932 segments from the front: 30.72 mm at r 25.0, a 25.97 mm flare to r 16.75, then r 16.75
LENS_SEG = [(30.72, 25.0, 25.0), (25.97, 25.0, 16.75), (35.01 + 12.60 + 68.56, 16.75, 16.75)]
CAMERA_BODY = (40.0, 14.5)   # Alvium 1800 U behind the C-mount: about 29 mm square (half 14.5), 40 mm long (estimate)


def lens_profile(front_y: float, dy: float = 1.0) -> list[tuple[float, float]]:
    """(y, top z) along the lens and camera, front to back."""
    pts, y = [], front_y
    for length, r0, r1 in LENS_SEG + [(CAMERA_BODY[0], CAMERA_BODY[1], CAMERA_BODY[1])]:
        n = max(2, int(length / dy))
        for i in range(n + 1):
            t = i / n
            pts.append((y + t * length, LENS_AXIS_Z + r0 + (r1 - r0) * t))
        y += length
    return pts


def lid_polygon(theta_deg: float) -> list[tuple[float, float]]:
    """Lid cross-section (chamber's upper half) rotated up and back about the rear hinge by theta."""
    th = math.radians(theta_deg)
    corners = [(-CH_D / 2, 0.0), (CH_D / 2, 0.0), (CH_D / 2, LID_H), (-CH_D / 2, LID_H)]
    out = []
    for y, z in corners:
        dy, dz = y - HINGE_Y, z - HINGE_Z
        out.append((HINGE_Y + dy * math.cos(th) + dz * math.sin(th), HINGE_Z - dy * math.sin(th) + dz * math.cos(th)))
    return out


def inside(poly, p) -> bool:
    """Point in a convex polygon (either winding)."""
    sgn = 0
    for i in range(len(poly)):
        (y0, z0), (y1, z1) = poly[i], poly[(i + 1) % len(poly)]
        c = (y1 - y0) * (p[1] - z0) - (z1 - z0) * (p[0] - y0)
        if abs(c) < 1e-9:
            continue
        s = 1 if c > 0 else -1
        if sgn == 0:
            sgn = s
        elif s != sgn:
            return False
    return True


def lid_check(front_y: float) -> dict:
    prof = lens_profile(front_y)
    # the lens is a solid of revolution: test points on its upper outline and on its axis line
    pts = prof + [(y, LENS_AXIS_Z) for y, _ in prof]
    first = None
    for th10 in range(0, int(LID_REST[1] * 10) + 1):
        th = th10 / 10
        poly = lid_polygon(th)
        if any(inside(poly, p) for p in pts):
            first = th
            break
    return {"lens_front_y_mm": front_y, "first_contact_deg": first}


def retraction_needed(margin: float = 10.0) -> float:
    """Smallest move of the camera along +y (mm) that clears the lid at every angle to LID_REST[1], plus margin."""
    for move in range(0, 400):
        if lid_check(LENS_FRONT_Y + move)["first_contact_deg"] is None:
            return move + margin
    return float("nan")


# ---------------------------------------------------------------- 2. leak-check sensitivity
def tube_side_volume() -> dict:
    """Liters on the tube side of the inner gate, up to the exhaust check valve CV-E1 (estimates except the tube)."""
    r_tube = 0.22                                        # dm: 44 mm bore (params.yaml option_c.tube)
    v = {
        "quartz tube, 44 mm bore x 1,010 mm (model_c.py x_in -710 to x_out 300)": math.pi * r_tube ** 2 * 10.10,
        "two couplings beyond the tube ends, 25 mm of KF50 bore each (estimate)": 2 * math.pi * 0.2375 ** 2 * 0.25,
        "KF50 tee QF50-200-T, 140 mm run and 70 mm branch at 47.5 mm bore": math.pi * 0.2375 ** 2 * (1.402 + 0.70),
        "KF50 to ISO100 reducer, 70 mm conical (estimate)": 0.35,
        "exhaust cross G22, reducer GE01, screen GE02, sensing and relief tees (estimate)": 0.30,
        "soot and tar trap GE03 housing (estimate)": 0.80,
        "inner gate bore on the tube side, half of 102 mm x 68 mm (estimate)": 0.5 * math.pi * 0.51 ** 2 * 0.68,
    }
    return {"parts_L": {k: round(x, 3) for k, x in v.items()}, "total_L": round(sum(v.values()), 2)}


LOCK_L = 7.5            # CONCEPT.md: cross 4.4, lower cross 1.0, adapter and gate cavities about 2 L (first estimate)
P_ATM_KPA = 85.6        # BYU's atmospheric pressure used by design/growth/gas-ends (exhaust dilution basis)
LIMIT = 1.0e-4          # mbar L/s: REQ-306's number (about 1e-4 mbar L/s), proposed here as the tube side's pass limit
CV_E1_CRACK_KPA = 0.70  # check valve CV-E1 (G112) opens at 7 mbar (gas-ends README)
DECAY_TEST_KPA = 0.5    # the highest argon test pressure that stays under CV-E1's cracking pressure with margin
FLOW_SCCM = 1500.0      # DEC-341's starting flow


def leak_numbers() -> dict:
    vt = tube_side_volume()["total_L"]
    # vacuum rate-of-rise on the tube side alone (gate closed, tube-side gauge) and through the lock (gate open)
    rise_tube = LIMIT / vt * 600            # mbar in 10 min
    rise_lock = LIMIT / (vt + LOCK_L) * 600
    # lock wall outgassing after a lid opening: 3,000 cm2 of unbaked stainless (estimate) at 1e-7 mbar L/(s cm2)
    # after about an hour of pumping and about 6e-7 after 10 min (unbaked stainless, water-dominated, falls about
    # as 1/t; handbook order of magnitude, estimate)
    og_1h = 3000 * 1.0e-7
    og_10min = 3000 * 6.0e-7
    # the tube side outgasses too after a swap: its walls at the same rates (areas below; the trap element's soot,
    # with far more surface, is not counted and can only add to it)
    tube_area = {"quartz bore, 44 mm x 1,010 mm": math.pi * 4.4 * 101.0,
                 "two couplings beyond the tube ends, 25 mm of KF50 bore each": 2 * math.pi * 4.75 * 2.5,
                 "KF50 tee, 140 mm run and 70 mm branch": math.pi * 4.75 * 21.0,
                 "KF50 to ISO100 reducer (estimate)": 165.0,
                 "exhaust cross, reducer, screen and tees (estimate)": 400.0,
                 "trap housing, element not counted (estimate)": 300.0,
                 "inner gate, tube-side half (estimate)": 100.0}
    tube_cm2 = sum(tube_area.values())
    og_tube_10min = tube_cm2 * 6.0e-7
    og_tube_1h = tube_cm2 * 1.0e-7
    # argon pressure decay at 0.5 kPa gauge: a 0.1 K change of the gas moves the absolute pressure by
    dp_temp_pa = (P_ATM_KPA + DECAY_TEST_KPA) * 1000 * 0.1 / 293.15
    resolvable_pa = 30.0                    # drift-limited reading over 15 min (estimate: 0.1 K plus weather)
    q_decay = vt * (resolvable_pa / 100.0) / 900.0        # mbar L/s at a 5 mbar differential
    q_decay_atm = q_decay * (P_ATM_KPA / DECAY_TEST_KPA)  # the same opening at a full atmosphere if flow ~ dP (molecular)
    # viscous (capillary) flow goes as P1^2 - P2^2 instead: a smaller factor
    visc = P_ATM_KPA ** 2 / ((P_ATM_KPA + DECAY_TEST_KPA) ** 2 - P_ATM_KPA ** 2)
    q_decay_atm_visc = q_decay * visc
    # what the limit means for the gas: air in at a full atmosphere's differential (worst case)
    air_sccm = LIMIT * 60 * 0.987           # 1 mbar L is about 0.987 std cm3
    ppm_air = air_sccm / FLOW_SCCM * 1e6
    return {
        "tube_side_L": vt, "lock_L": LOCK_L, "limit_mbar_L_s": LIMIT,
        "rise_10min_tube_side_alone_mbar": rise_tube, "rise_10min_through_lock_mbar": rise_lock,
        "lock_outgassing_after_1h_mbar_L_s": og_1h, "lock_outgassing_after_10min_mbar_L_s": og_10min,
        "tube_side_area_cm2": tube_cm2, "tube_side_outgassing_after_10min_mbar_L_s": og_tube_10min,
        "tube_side_outgassing_after_1h_mbar_L_s": og_tube_1h,
        "decay_test_kPa": DECAY_TEST_KPA, "decay_temp_drift_Pa_per_0p1K": dp_temp_pa,
        "decay_resolvable_mbar_L_s_at_test": q_decay, "decay_resolvable_equiv_at_1atm_mbar_L_s": q_decay_atm,
        "decay_vs_vacuum_factor": q_decay_atm / LIMIT,
        "decay_resolvable_equiv_at_1atm_viscous_mbar_L_s": q_decay_atm_visc,
        "decay_vs_vacuum_factor_viscous": q_decay_atm_visc / LIMIT,
        "limit_worst_case_air_ppm_at_1500sccm": ppm_air, "limit_worst_case_O2_ppm": ppm_air * 0.209,
    }


# ---------------------------------------------------------------- 3. mean wait for a person
def mean_wait_h() -> dict:
    """A fault at a random hour of the week waits for 8 am on the next staffed day (holidays ignored)."""
    gaps = [15.0] * 4 + [63.0]              # Mon-Thu nights 5 pm to 8 am; Friday 5 pm to Monday 8 am
    week = 168.0
    mean = sum(g * g / 2 for g in gaps) / week
    unstaffed = sum(gaps) / week
    return {"mean_wait_h": mean, "unstaffed_share": unstaffed,
            "mean_wait_if_unstaffed_h": mean / unstaffed}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    as_drawn = lid_check(LENS_FRONT_Y)
    need = retraction_needed()
    leak = leak_numbers()
    wait = mean_wait_h()
    vol = tube_side_volume()
    res = {"lid_vs_lens": {**as_drawn, "hinge_y_mm": HINGE_Y, "lid_rest_deg": LID_REST,
                           "camera_move_back_needed_mm": need},
           "tube_side_volume": vol, "leak_check": leak, "wait_for_person": wait}
    (OUT / "swap_checks.json").write_text(json.dumps(res, indent=1))
    L = ["# Checks behind the tube swap (generated by swap_checks.py)", "",
         "Agent-proposed, exploratory (Sterling's maintenance idea, issue 119). Inputs and their sources are in the script's header.", "",
         "## 1. The growth furnace's lid against the side camera", "",
         f"- Hinge axis at y = {HINGE_Y:.0f} mm, z = {HINGE_Z:.0f} mm (5 mm behind the chamber's rear face, at the split plane); the lid rests open at {LID_REST[0]:.0f} to {LID_REST[1]:.0f} deg.",
         f"- Lens front at y = {LENS_FRONT_Y} mm on the slot axis (z = {LENS_AXIS_Z} mm), 50 mm across at the front.",
         f"- **The lid reaches the lens at {as_drawn['first_contact_deg']} deg of opening**, well before it is open far enough to lift the tube out. "
         f"The camera has to move back about {need:.0f} mm along +y (10 mm margin included), or come off, before the lid opens.",
         "- The backlight stands in front of the furnace (-y); the lid opens away from it.", "",
         "## 2. Leak check after the swap", "",
         f"Tube side of the inner gate, up to the exhaust check valve CV-E1: **{vol['total_L']} L** (estimate; parts below). The lock adds about {LOCK_L} L (CONCEPT.md).", "",
         "| Part | L |", "|---|---|"]
    L += [f"| {k} | {x} |" for k, x in vol["parts_L"].items()]
    L += ["",
          f"- Pass limit proposed: {LIMIT:.0e} mbar L/s (REQ-306's number). In the worst case, with air driven in across a full atmosphere, that is "
          f"{leak['limit_worst_case_air_ppm_at_1500sccm']:.1f} ppm of air ({leak['limit_worst_case_O2_ppm']:.2f} ppm O2) in 1,500 sccm; at the tube's normal 1.2 kPa overpressure gas leaves rather than enters.",
          f"- **Vacuum rate-of-rise, tube side alone** (pumped through G39, the gas-ends design's leak-check valve, or through the lock, then closed off; a gauge on the tube side): a leak at the limit raises the pressure {leak['rise_10min_tube_side_alone_mbar']*1000:.1f} ubar in 10 min "
          f"({leak['rise_10min_tube_side_alone_mbar']*100*0.750062:.1f} mTorr/min), easy to read near 0.1 to 1 mbar. "
          f"But the freshly vented tube side outgasses as well: about {leak['tube_side_area_cm2']:,.0f} cm2 of wall (estimate) gives about "
          f"{leak['tube_side_outgassing_after_10min_mbar_L_s']:.0e} mbar L/s after 10 min of pumping and {leak['tube_side_outgassing_after_1h_mbar_L_s']:.0e} after an hour (estimate), "
          "more than the limit, and the trap element's soot adds an unknown amount. Outgassing falls with pumping time and levels off in a closed volume, "
          "a leak keeps a steady slope, so the check uses two holds some minutes apart and compares slopes. The hold and pump times are for commissioning to set.",
          f"- **Vacuum rate-of-rise through the lock, inner gate open** (the lock's gauge only): the same leak gives {leak['rise_10min_through_lock_mbar']*1000:.1f} ubar in 10 min, but the lock's own wall outgassing after a lid opening is about "
          f"{leak['lock_outgassing_after_10min_mbar_L_s']:.0e} mbar L/s after 10 min of pumping and {leak['lock_outgassing_after_1h_mbar_L_s']:.0e} after an hour (estimate), "
          "3 to 18 times the limit, so the tube's share has to be found by subtracting lock-alone readings taken before and after (bracketing).",
          f"- **Argon pressure decay**: the test pressure has to stay under CV-E1's {CV_E1_CRACK_KPA} kPa cracking pressure, so {DECAY_TEST_KPA} kPa gauge at most. "
          f"A 0.1 K change of the gas moves the pressure {leak['decay_temp_drift_Pa_per_0p1K']:.0f} Pa, so about 30 Pa in 15 min is the reading's floor (estimate). "
          f"That resolves {leak['decay_resolvable_mbar_L_s_at_test']:.1e} mbar L/s at the test's 5 mbar, the same opening as about {leak['decay_resolvable_equiv_at_1atm_viscous_mbar_L_s']:.2f} to {leak['decay_resolvable_equiv_at_1atm_mbar_L_s']:.2f} mbar L/s across an atmosphere "
          f"(viscous to molecular flow through the leak): "
          f"about {leak['decay_vs_vacuum_factor_viscous']:,.0f} to {leak['decay_vs_vacuum_factor']:,.0f} times coarser than the vacuum test. It finds a loose coupling, not a slow leak, and CV-E1's seat so close to its cracking pressure is itself a leak path.", "",
          "## 3. How long a fault waits for a person", "",
          f"On the staffed calendar (8 am to 5 pm, Monday to Friday) {wait['unstaffed_share']*100:.0f} % of the week has no one there. A fault at a random hour waits **{wait['mean_wait_h']:.1f} h** on average "
          f"({wait['mean_wait_if_unstaffed_h']:.1f} h if it happens outside staffed hours), because the weekend gap dominates. Holidays make it longer.", ""]
    (OUT / "swap_checks.md").write_text("\n".join(L))
    print(json.dumps({"first_contact_deg": as_drawn["first_contact_deg"], "move_back_mm": need,
                      "tube_side_L": vol["total_L"], "decay_factor": round(leak["decay_vs_vacuum_factor"]),
                      "decay_factor_viscous": round(leak["decay_vs_vacuum_factor_viscous"]),
                      "mean_wait_h": round(wait["mean_wait_h"], 1)}))


if __name__ == "__main__":
    main()
