"""Where an in-situ Raman probe can look into option C, and how much light each path collects (issue 84).

Question: through which opening can a Raman head reach the growing forest's newest material (the base of its side
wall, just above the coupon), and with what collection aperture? The aperture sets the signal; the forest's glow
scales with the same aperture, so the paths are compared on solid angle, on what they see, and on what they cost.

Geometry comes from option C's numbers (design/growth/options/params.yaml and cad/model_c.py at PR 92):
- tube frame: x along the gas flow, y toward the camera (+y) and the backlight (-y), z up; the coupon's center at the
  origin during growth;
- the coupon top at z = -5.8 (carrier top -6.0 plus the coupon's 0.2 mm above its 0.3 mm pocket); the forest's side
  faces at |y| = 6.5 and |x| = 6.5 (the 13 mm catalyst square);
- the carrier (44 x 32 mm) reaches |x| = 22 and |y| = 16 at z = -6.0;
- the polished window flats at |y| = 19.5 (inner) to 22.5 (outer), |x| <= 20, |z| <= 10.2;
- each furnace slot is 24 mm (x) by 16 mm (z), centered at z = -4, through the shell to |y| = 135;
- the backlight's face is 60 mm outside the front face (y = -195); the lens front is at y = +181.5;
- the sled's alumina post rises to z = +4 at x = 24 to 30 (downstream of the carrier), the end stop stays below the
  carrier's top.

Each path's half-angles are the smallest of: the opening's edge seen from the spot, the carrier's top edge (rays that
dip below the carrier's top before leaving it are blocked), and the head's own optic. Run:
    python design/in-situ/raman-c/placement.py     (writes out/placement.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PAR = yaml.safe_load((HERE / "params.yaml").read_text())
OPT = yaml.safe_load((REPO / "design/growth/options/params.yaml").read_text())
PC = OPT["option_c"]

# ---- option C's geometry (sources in the docstring)
CATALYST = OPT["coupon"]["catalyst_square"]           # 13.0
FACE = CATALYST / 2                                     # forest side face, |y| or |x| = 6.5
CARRIER_TOP = PC["sled"]["carrier_top_z"]               # -6.0
COUPON_TOP = CARRIER_TOP + 0.2                          # -5.8
CARRIER_HX, CARRIER_HY = OPT["carrier"]["wx"] / 2, OPT["carrier"]["wy"] / 2   # 22, 16
SLOT_X = PC["growth_furnace"]["slot_width_x"]           # 24
SLOT_H = PC["growth_furnace"]["slot_height_z"]          # 16
SLOT_ZC = PC["camera"]["axis_z"]                        # -4
SHELL_Y = 135.0                                         # model_c.py check 5: the chamber's faces at y = +-135
BACKLIGHT_FACE_Y = -195.0                               # model_c.py: 60 mm outside the front face
LENS_FRONT_Y = 181.5                                    # tube-section README: 46.5 mm outside the rear face
TUBE_ID = PC["tube"]["id"]                              # 44
INLET_VIEWPORT_X = -715.0                               # model_c.py: tube's upstream end at x = -710 (+ coupling)
INLET_CLEAR_R = 20.0                                    # KF50 bore with a viewport (agent estimate, 40 mm clear)


def spot_z() -> float:
    lf = PAR["line_focus"]
    return COUPON_TOP + lf["height_factor"] * PAR["placements_common"]["line_w_um"] * 1e-3


def side_path(optic_clear_mm: float, optic_dist_mm: float) -> dict:
    """Through a side window flat and its slot (either side; the backlight side is the proposal)."""
    z0 = spot_z()
    d_slot = SHELL_Y - FACE                              # forest face to the slot's outer end
    up_slot = (SLOT_ZC + SLOT_H / 2 - z0) / d_slot
    dn_slot = (z0 - (SLOT_ZC - SLOT_H / 2)) / d_slot
    dn_carrier = (z0 - CARRIER_TOP) / (CARRIER_HY - FACE)  # dips below the carrier's top before leaving it
    x_slot = (SLOT_X / 2) / d_slot
    x_optic = (optic_clear_mm / 2) / optic_dist_mm
    up = min(up_slot, x_optic)
    dn = min(dn_slot, dn_carrier, x_optic)
    na_z = (up + dn) / 2
    tilt = (up - dn) / 2                                 # optical axis tilted up by this much (rad)
    na_x = min(x_slot, x_optic)
    return dict(na_x=na_x, na_z=na_z, axis_tilt_up_deg=math.degrees(tilt), limits=dict(
        up_slot=up_slot, down_slot=dn_slot, down_carrier=dn_carrier, x_slot=x_slot, optic=x_optic),
        omega_sr=math.pi * na_x * na_z, spot_z=z0, working_distance_mm=optic_dist_mm)


def beside_camera_path() -> dict:
    """Not coaxial: through the strip of the camera's slot left beside the 14.2 mm telecentric bundle."""
    z0 = spot_z()
    d_slot = SHELL_Y - FACE
    strip = SLOT_X / 2 - 7.1                             # 4.9 mm each side
    na_x = (strip / 2) / d_slot
    dn_carrier = (z0 - CARRIER_TOP) / (CARRIER_HY - FACE)
    up_slot = (SLOT_ZC + SLOT_H / 2 - z0) / d_slot
    na_z = (up_slot + dn_carrier) / 2
    off_axis = math.degrees(math.atan((7.1 + strip / 2) / d_slot))
    return dict(na_x=na_x, na_z=na_z, omega_sr=math.pi * na_x * na_z, off_axis_deg=off_axis, spot_z=z0,
                note="the head would sit beside the telecentric lens at this angle; collides with the lens body "
                     "within 300 mm of the forest (lens and camera along y from 181.5 to 400 mm)")


def end_on_path() -> dict:
    """Along the tube's axis from a viewport at the inlet (the sled's post blocks the downstream side)."""
    z0 = spot_z()
    L = abs(INLET_VIEWPORT_X) - FACE                     # to the forest's upstream face (x = -6.5)
    na_y = INLET_CLEAR_R / L
    up = (TUBE_ID / 2 - z0) / L
    up = min(up, INLET_CLEAR_R / L)
    dn_carrier = (z0 - CARRIER_TOP) / (CARRIER_HX - FACE)
    na_z = (up + dn_carrier) / 2
    return dict(na_x=na_y, na_z=na_z, omega_sr=math.pi * na_y * na_z, distance_mm=L, spot_z=z0,
                downstream_blocked_by="sled post to z = +4 at x = 24 to 30 (model_c.py sled_solids)",
                schlieren_um="43 to 130 (tube-section study, end-on image motion through the hot gas)")


def top_path(optic_clear_mm: float) -> dict:
    """A third window and slot above the coupon (through the furnace lid), looking down at the forest's top."""
    d = PAR["placements_common"]["top_distance_mm"]
    na = min((optic_clear_mm / 2) / d, (SLOT_H / 2) / d)
    return dict(na_x=na, na_z=na, omega_sr=math.pi * na * na, distance_mm=d,
                sees="the forest's top: the first material grown, then the crust; optically thick after a few um")


def main() -> int:
    pc = PAR["placements_common"]
    out = {}
    side1 = side_path(pc["optic_1in_clear_mm"], pc["side_optic_distance_mm"])
    side2 = side_path(pc["optic_2in_clear_mm"], pc["side_optic_distance_mm"])
    out["backlight_side_1in"] = dict(side1, label="backlight-side flat, 1 in. optics behind a dichroic (proposed)",
                                     changes="a short-pass dichroic in the 60 mm gap in front of the backlight (the head's FESH0650 cuts the red and infrared glow); "
                                             "no change to the tube, the furnace or the camera path")
    out["backlight_side_2in"] = dict(side2, label="backlight-side flat, 2 in. optics behind a dichroic",
                                     changes="as above with 2 in. optics; the slot then limits the aperture along x")
    out["camera_side_coaxial"] = dict(side1, label="camera-side flat, coaxial with the camera through a dichroic",
                                      changes="a tilted dichroic in the telecentric lens's 46.5 mm gap (adds "
                                              "astigmatism and offset to the height images)")
    out["beside_camera"] = dict(beside_camera_path(), label="camera-side slot, beside the camera's bundle")
    out["end_on"] = dict(end_on_path(), label="end-on from an inlet viewport")
    out["top_third_window"] = dict(top_path(pc["optic_1in_clear_mm"]),
                                   label="third window and slot on top (through the furnace lid)",
                                   changes="a third fused flat on the tube's top, a slot through the lid's insulation "
                                           "over the coupon")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "placement.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(f"{k:22s} NA_x {v['na_x']:.4f}  NA_z {v['na_z']:.4f}  solid angle {v['omega_sr']:.5f} sr")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
