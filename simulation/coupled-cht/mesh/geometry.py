"""Copied from simulation/thermal-fea/cell/geometry.py (run 1 of the simulation wave, branch claude/simulation-wave,
commit f041611) for the coupled model. Changes, all marked "coupled-cht": the quartz tube's plug and the exhaust
tee's cap can be left out (inlet_open, outlet_open), so the gas region has an inlet (the tube bore at the coupling's
far end) and an outlet (the tee's far end); the coupon can be offset or resized and the button enlarged (design
variants for the sweep); and the forest can be left out (a bare coupon, as at the start of growth).
Run 1's original docstring follows.

Defeatured 3-D geometry of the reaction cell for the thermal FEA (gmsh OpenCASCADE, mm, the growth model's
frame: origin at the cross center, +X along the gas flow, -Y toward the gate valve and the robot, +Z up).

Every dimension comes from the growth model (design/growth/cad/model.py Params, groups/cell.py) or the library
parts it builds from (cad/library/<vendor>/<part>/part.yaml, heatwave-labs/102746/stage.py StageParams), cited
inline. What is left out or simplified, and why, is in DEFEATURING below and in the README; check_geometry.py
compares the result with the growth model's own solids.
"""
from __future__ import annotations

import math

import gmsh

# ------------------------------------------------------------------------------------------- dimensions (mm)
C = 104.775            # cross center to flange face: Lesker C6-0450 part.yaml ("center to face")
TF = 17.272            # 4.5 in. CF flange thickness: C6-0450, F0450XQF40, F0450XQF63, RF450X275, VPZL-450 part.yaml
RF = 113.538 / 2       # 4.5 in. CF flange OD 113.538 (C6-0450 part.yaml; VPZL-450 114.3, see DEFEATURING)
RO = 63.5 / 2          # cross tube OD 63.5 x 1.651 wall (C6-0450 part.yaml)
RI = RO - 1.651
# viewport VPZL-450 (part.yaml): vacuum-side bore 70.127, glass 63.477 x 3.632 with its vacuum face 4.801 behind the
# knife face, Kovar sleeve and lip (lip 0.508 thick, ID 63.523; modeled as a 1.0 mm annulus from glass rim to bore)
VP_BORE = 70.127 / 2
VP_GLASS_R, VP_GLASS_T, VP_GLASS_Z0 = 63.477 / 2, 3.632, 4.801
VP_KOVAR_T = 1.0
# -Y: F0450XQF63 nipple (109.601 CF face to ISO face; ISO63-K flange 94.996 x 11.938) and AGV0250PVIF gate valve
NIP_L, ISO_R, ISO_T = 109.601, 94.996 / 2, 11.938
ISO_GAP = 3.914        # QF63-SAVR centering ring web (groups/cell.py docstring)
GV_F2F, GV_BORE, GV_W = 60.0, 65.44 / 2, 130.15   # AGV0250PVIF part.yaml: face to face, through bore, body width
GV_ZLO, GV_ZHI = -62.31, 93.77                    # body below the bore axis (flat at y -62.31) to the bonnet seat
GV_GATE_T = 9.0                                    # gate plate (model.py Params gv_gate_t)
# +Z: RF450X275 reducer (bore 39.88), FN-0275 nipple (125.197, flanges 69.088 x 12.7, tube 38.1 x 1.651), blank
RED_BORE = 39.88 / 2
N275_L, N275_RF, N275_T, N275_RO = 125.197, 69.088 / 2, 12.7, 38.1 / 2
N275_RI = N275_RO - 1.651
# -X / +X: F0450XQF40 (49.657 CF face to KF face; tube 38.1 x 2.096, bore 33.909; KF40 flange OD 54.991)
AD_L, AD_RO, AD_RI, KF_R = 49.657, 38.1 / 2, 33.909 / 2, 54.991 / 2
KF_FL_T = 6.0          # KF40 flange collar modeled 6 mm thick (rim 3.048 + its hub; agent-proposed simplification)
KF_GAP = 3.0           # KF centering ring web between the two KF faces (agent-proposed; ISO-KF ring web about 3 mm)
KF_RING_RO = 41.402 / 2    # ring seated in the 41.402 counterbore (F0450XQF40 part.yaml)
CPL_L, CPL_R = 45.0, 22.0  # QF40XVC100 coupling: length and OD (model.py Params seal_len 45, seal_od 44)
TEE_L, TEE_RO = 130.0, 41.3 / 2  # KF40 tee run, 130 mm (model.py Params tee_len; KF-40 tube OD 41.3)
TEE_RI = TEE_RO - 1.65
# preheat tube: MTI TQ25D1000 fused quartz 25 x 20.5 (model.py Params), outlet 10 mm before the carrier
TUBE_RO, TUBE_RI, TUBE_GAP = 12.5, 10.25, 10.0
# stage: HeatWave 102746-01 on Accu-Glass 100800 (stage.py StageParams; heating surface at z = -12)
Z_FACE = -12.0
# design variant (run 1): a loose fused-silica heat-shield disc in the viewport arm, in front of the Kodial glass. A
# standard 2 in. window (50.8 mm, 3 mm thick; agent-proposed size), held by tabs (not drawn, so it floats); its
# vacuum-side face is 34.6 mm in front of the glass and its rim clears the 60.2 mm bore by 4.7 mm.
HS_R, HS_T, HS_Y0 = 25.4, 3.0, 72.0
BTN_R, BTN_T = 25.4 / 2, 0.30 * 25.4            # 1.00 in. x 0.30 in. (-01)
REC_R, REC_D = 18.3 / 2, 1.35                   # recessed field under the rim (part.yaml photo fit: 18.3 mm, 1.35 deep)
STEM_R, STEM_L = 0.25 * 25.4 / 2, 1.00 * 25.4
ELEM_DZ, ELEM_T = 1.0, 0.5                      # heater layer: 1.0 to 1.5 mm under the recess floor (agent-proposed)
Z_FL_CENTER = -C - 1.295                        # flange center face (StageParams cf_recess)
POST_R, POST_L, POST_RC = 0.25 * 25.4 / 2, 64.8, 23.0
POST_ANG = (90.0, 225.0, 315.0)
PLATE_R, PLATE_T = 27.0, 0.120 * 25.4
CLAMP = (14.0, 21.0, 8.0)
SHIELD_R, SHIELD_T_REAL, SHIELD_T = 20.0, 0.25, 1.0   # Mo foil 0.25 mm, modeled 1.0 mm (k and rho cp scaled by 0.25)
CONN = (32.0, 12.2, 12.0)                       # Accu-Glass 100970 body 1.26 x 0.48 in.; height agent-proposed
CARRIER = (44.0, 32.0, 1.6)                     # model.py Params carrier_wx, carrier_wy, carrier_t
SUB = (20.0, 20.0, 0.5)                         # Si coupon
FOREST = (16.0, 16.0, 1.0)                      # forest_w, forest_h
COIL_POS = (40.0, 48.0)                         # coil turns, mm from the center on +-X, +-Y, +Z arms (groups/cell.py)
COIL_ARMS = ("+x", "-x", "+y", "-y", "+z")
# options-B (issue 84, design/growth/options/params.yaml option_b): a second HeatWave 102746-01 button hung face down
# from a 2.75 in. CF power and thermocouple feedthrough flange on the top reducer (G18), which replaces the top nipple
# and blank. Button, recess, heater layer, stem, Mo shield, clamp and plate as the bottom stage (mirrored), with the
# shield and plate cut to 19.0 and 19.5 mm radius and the three posts on a 15 mm circle so the whole heater passes
# through the reducer's 39.88 mm bore (agent-proposed); posts run from the plate to the feedthrough flange.
TOP_FLANGE_T = 12.7                             # 2.75 in. CF flange (FN-0275 part.yaml flange thickness)
TOP_SHIELD_R, TOP_PLATE_R, TOP_POST_RC = 19.0, 19.5, 15.0

DEFEATURING = [
    "CF joints: the two flanges' faces in full contact over the flange annulus; the copper gasket is not drawn (its "
    "temperature is read on the joint plane between the bore and r = 41.3 mm), bolts and bolt holes left out.",
    "Flanges are plain discs: knife edges, recesses, leak-check grooves and the 0.38 mm OD step of the VPZL-450 (114.3) "
    "against the cross's 113.538 are left out.",
    "Viewport: Kodial disc held by a 1.0 mm Kovar annulus from its rim to the 70.127 mm bore at its vacuum face (the "
    "real sleeve has a 0.508 mm lip, a neck and a sleeve along the air-side bore, welded at the air side).",
    "Gate valve: an aluminum block 130.15 wide from 62.31 below to 93.77 above the axis, 60 face to face, the 65.44 "
    "bore closed at mid-thickness by a 9 mm aluminum gate in full contact with the bore (the seat seal); the bonnet's "
    "actuator, switches and the robot side's open bore beyond the gate are outside air.",
    "KF joints: aluminum centering rings 3 mm thick (Viton O-ring not drawn; its temperature is the ring's); clamps "
    "left out. The coupling QF40XVC100 is a 304 cylinder, 44 OD x 45 long, in contact with the quartz tube over its "
    "length; its O-ring is read at the far 10 mm.",
    "Exhaust tee: a 130 mm KF40 tube capped at its end; the side branch, gauge and exhaust line are left out.",
    "Stage flange 100800: a plain 304 disc with its center face 1.295 mm below the sealing face; the D-type insert and "
    "pins are 304; the 100970 connector is a PEEK block 32 x 12.2 x 12 mm on the center face.",
    "Stage: posts (square bars of the 1/4 in. rod's area), plate, clamp (bonded to the stem), the upper Mo shield (1.0 mm thick with k and rho cp scaled by "
    "0.25 so that its in-plane conductance and heat capacity are the 0.25 mm foil's), stem and button. The lower "
    "shield, which lies on the plate under the clamp, becomes the plate's top-face emissivity inside r = 20 mm. "
    "Screws, studs, leads, beads, connectors and the thermocouple are left out.",
    "The heater element is a 0.5 mm alumina layer 1.0 mm under the recess floor (r < 9.15 mm), held at the "
    "set point: the thermocouple's tip sits 2.0 mm under the rim (part.yaml tc_bore), at this depth on the axis.",
    "Contacts (carrier on the rim, coupon on the carrier, posts on the flange, joints) are perfect.",
    "The quartz tube ends 10 mm before the carrier and is cut at the coupling's far end (adiabatic); a quartz plug "
    "2 mm thick closes its bore there and takes part in the cavity radiation; the cut faces of the tube and plug are adiabatic (preheater off; light piped down the tube from a hot preheater is not modeled).",
]


def _cyl(occ, axis: str, a0: float, a1: float, r: float, c=(0.0, 0.0)):
    """Cylinder of radius r along axis from a0 to a1; c is the axis's offset in the other two coordinates."""
    if axis == "x":
        return occ.addCylinder(a0, c[0], c[1], a1 - a0, 0, 0, r)
    if axis == "y":
        return occ.addCylinder(c[0], a0, c[1], 0, a1 - a0, 0, r)
    return occ.addCylinder(c[0], c[1], a0, 0, 0, a1 - a0, r)


def _ring(occ, axis, a0, a1, ro, ri):
    o = _cyl(occ, axis, a0, a1, ro)
    i = _cyl(occ, axis, a0 - 1, a1 + 1, ri)
    out, _ = occ.cut([(3, o)], [(3, i)])
    return [t for d, t in out]


def _box(occ, x0, x1, y0, y1, z0, z1):
    return occ.addBox(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)


def build(with_carrier: bool = True, with_gas: bool = True, fill_recess: bool = False, heat_shield: bool = False,
          inlet_open: bool = False, outlet_open: bool = False, with_forest: bool = True, sub=None, sub_dy: float = 0.0,
          btn_r: float | None = None, rec_r: float | None = None, carrier=None, elem_r: float | None = None,
          top_heater: dict | None = None):
    """Create the solids in the current gmsh model. Returns {part name: [volume tags]} after fragmenting, so that
    every interface is shared (conformal mesh). fill_recess: design variant (run 1): the button's recessed field
    filled with the button's alumina (a flat top), so the carrier rests on solid material over the element.
    top_heater: options-B variant, e.g. {"gap": 8.0}: a second button heater face down, its face `gap` mm above the
    coupon's top, hung from a 2.75 in. CF feedthrough flange on the top reducer (no top nipple or blank). None (the
    default) builds the cell as drawn, unchanged."""
    occ = gmsh.model.occ
    parts: dict[str, list[int]] = {}
    SUBg = tuple(sub) if sub else SUB                           # coupled-cht: coupon size (x, y, t)
    CARg = tuple(carrier) if carrier else CARRIER               # coupled-cht: carrier size (x, y, t)
    BTN_Rg = btn_r or BTN_R                                     # coupled-cht: button radius (2 in. variant)
    REC_Rg = rec_r or (REC_R if not btn_r else REC_R * btn_r / BTN_R)
    ELEM_Rg = elem_r or REC_Rg                                  # coupled-cht: heated field radius (default: recess)

    def add(name, tags):
        parts.setdefault(name, []).extend(tags if isinstance(tags, list) else [tags])

    # ---------------------------------------------------------------- cross (304)
    tubes = [_cyl(occ, a, -(C - TF), C - TF, RO) for a in "xyz"]
    flanges = []
    for a in "xyz":
        flanges += [_cyl(occ, a, C - TF, C, RF), _cyl(occ, a, -C, -(C - TF), RF)]
    body, _ = occ.fuse([(3, tubes[0])], [(3, t) for t in tubes[1:] + flanges])
    bores = [_cyl(occ, a, -C - 1, C + 1, RI) for a in "xyz"]
    cross, _ = occ.cut(body, [(3, b) for b in bores])
    add("CROSS", [t for d, t in cross])

    # ---------------------------------------------------------------- +Y viewport
    add("VP_FLANGE", _ring(occ, "y", C, C + TF, RF, VP_BORE))
    add("VP_GLASS", _cyl(occ, "y", C + VP_GLASS_Z0, C + VP_GLASS_Z0 + VP_GLASS_T, VP_GLASS_R))
    add("VP_KOVAR", _ring(occ, "y", C + VP_GLASS_Z0, C + VP_GLASS_Z0 + VP_KOVAR_T, VP_BORE, VP_GLASS_R))

    # ---------------------------------------------------------------- -Y nipple, ISO ring, gate valve
    y0 = -C
    nip = [_cyl(occ, "y", y0 - TF, y0, RF), _cyl(occ, "y", y0 - NIP_L + ISO_T, y0 - TF, RO),
           _cyl(occ, "y", y0 - NIP_L, y0 - NIP_L + ISO_T, ISO_R)]
    nipf, _ = occ.fuse([(3, nip[0])], [(3, t) for t in nip[1:]])
    nipc, _ = occ.cut(nipf, [(3, _cyl(occ, "y", y0 - NIP_L - 1, y0 + 1, RI))])
    add("GV_NIPPLE", [t for d, t in nipc])
    y_iso = y0 - NIP_L
    add("GV_ISORING", _ring(occ, "y", y_iso - ISO_GAP, y_iso, ISO_R, RI))
    y_gv = y_iso - ISO_GAP                      # valve's cell-side face
    gvb = _box(occ, -GV_W / 2, GV_W / 2, y_gv - GV_F2F, y_gv, GV_ZLO, GV_ZHI)
    gvc, _ = occ.cut([(3, gvb)], [(3, _cyl(occ, "y", y_gv - GV_F2F - 1, y_gv + 1, GV_BORE))])
    add("GV_BODY", [t for d, t in gvc])
    y_gate = y_gv - GV_F2F / 2
    add("GV_GATE", _cyl(occ, "y", y_gate - GV_GATE_T / 2, y_gate + GV_GATE_T / 2, GV_BORE))

    # ---------------------------------------------------------------- +Z reducer, nipple, blank
    add("TOP_REDUCER", _ring(occ, "z", C, C + TF, RF, RED_BORE))
    z1 = C + TF
    if not top_heater:
        nz = [_cyl(occ, "z", z1, z1 + N275_T, N275_RF), _cyl(occ, "z", z1 + N275_T, z1 + N275_L - N275_T, N275_RO),
              _cyl(occ, "z", z1 + N275_L - N275_T, z1 + N275_L, N275_RF)]
        nzf, _ = occ.fuse([(3, nz[0])], [(3, t) for t in nz[1:]])
        nzc, _ = occ.cut(nzf, [(3, _cyl(occ, "z", z1 - 1, z1 + N275_L + 1, N275_RI))])
        add("TOP_NIPPLE", [t for d, t in nzc])
        add("TOP_BLANK", _cyl(occ, "z", z1 + N275_L, z1 + N275_L + N275_T, N275_RF))
    else:                                                       # options-B: feedthrough flange on the reducer
        add("TOP_FLANGE", _cyl(occ, "z", z1, z1 + TOP_FLANGE_T, N275_RF))

    # ---------------------------------------------------------------- -X inlet and +X exhaust adapters
    for side, s in (("IN", -1), ("EX", +1)):
        a = [_cyl(occ, "x", *sorted((s * C, s * (C + TF))), RF),
             _cyl(occ, "x", *sorted((s * (C + TF), s * (C + AD_L - KF_FL_T))), AD_RO),
             _cyl(occ, "x", *sorted((s * (C + AD_L - KF_FL_T), s * (C + AD_L))), KF_R)]
        af, _ = occ.fuse([(3, a[0])], [(3, t) for t in a[1:]])
        ac, _ = occ.cut(af, [(3, _cyl(occ, "x", -C - AD_L - 1 if s < 0 else C - 1, -C + 1 if s < 0 else C + AD_L + 1, AD_RI))])
        add(f"{side}_ADAPTER", [t for d, t in ac])
        xr = s * (C + AD_L)
        add(f"{side}_KFRING", _ring(occ, "x", *sorted((xr, xr + s * KF_GAP)), KF_RING_RO, AD_RI))
    # inlet coupling around the quartz tube
    xc0 = -(C + AD_L + KF_GAP)
    xc1 = xc0 - CPL_L
    add("IN_COUPLING", _ring(occ, "x", xc1, xc0, CPL_R, TUBE_RO))
    # exhaust tee
    xt0 = C + AD_L + KF_GAP
    tee = [_cyl(occ, "x", xt0, xt0 + KF_FL_T, KF_R), _cyl(occ, "x", xt0 + KF_FL_T, xt0 + TEE_L, TEE_RO)]
    teef, _ = occ.fuse([(3, tee[0])], [(3, tee[1])])
    teec, _ = occ.cut(teef, [(3, _cyl(occ, "x", xt0 - 1, xt0 + TEE_L + 1, TEE_RI))])
    add("EX_TEE", [t for d, t in teec])
    if not outlet_open:                                         # coupled-cht: open tee end is the outlet
        add("EX_CAP", _cyl(occ, "x", xt0 + TEE_L, xt0 + TEE_L + 3.0, TEE_RO))
    # quartz tube from the coupling's far end to its outlet, and the plug that closes its bore at the cut
    x_out = -CARg[0] / 2 - TUBE_GAP
    add("QUARTZ_TUBE", _ring(occ, "x", xc1, x_out, TUBE_RO, TUBE_RI))
    if not inlet_open:                                          # coupled-cht: open bore is the inlet
        add("TUBE_PLUG", _cyl(occ, "x", xc1, xc1 + 2.0, TUBE_RI))

    # ---------------------------------------------------------------- -Z stage flange and connector
    fl = _cyl(occ, "z", -C - TF, -C, RF)
    flc, _ = occ.cut([(3, fl)], [(3, _cyl(occ, "z", Z_FL_CENTER, -C + 1, RI))])
    add("STAGE_FLANGE", [t for d, t in flc])
    add("CONNECTOR", _box(occ, -CONN[0] / 2, CONN[0] / 2, -CONN[1] / 2, CONN[1] / 2, Z_FL_CENTER, Z_FL_CENTER + CONN[2]))

    # ---------------------------------------------------------------- stage
    z_post1 = Z_FL_CENTER + POST_L
    for i, ang in enumerate(POST_ANG):
        # square bar of the post's own cross-section area (same conduction; a round post needs many radiating faces)
        a = math.sqrt(math.pi) * POST_R / 2
        cx, cy = POST_RC * math.cos(math.radians(ang)), POST_RC * math.sin(math.radians(ang))
        add("POSTS", _box(occ, cx - a, cx + a, cy - a, cy + a, Z_FL_CENTER, z_post1))
    z_plate1 = z_post1 + PLATE_T
    z_clamp0 = z_plate1                          # clamp on the plate (the lower foil under it is not drawn)
    z_clamp1 = z_clamp0 + CLAMP[2]
    z_back = Z_FACE - BTN_T
    z_stem0 = z_back - STEM_L
    stem = _cyl(occ, "z", z_stem0, z_back, STEM_R)
    plate = _cyl(occ, "z", z_post1, z_plate1, PLATE_R)
    platec, _ = occ.cut([(3, plate)], [(3, _cyl(occ, "z", z_post1 - 1, z_plate1 + 1, STEM_R + 0.8))])
    add("PLATE", [t for d, t in platec])
    clamp = _box(occ, -CLAMP[0] / 2, CLAMP[0] / 2, -CLAMP[1] / 2, CLAMP[1] / 2, z_clamp0, z_clamp1)
    clampc, _ = occ.cut([(3, clamp)], [(3, _cyl(occ, "z", z_clamp0 - 1, z_clamp1 + 1, STEM_R))], removeTool=True)
    add("CLAMP", [t for d, t in clampc])
    sh = _cyl(occ, "z", z_clamp1, z_clamp1 + SHIELD_T, SHIELD_R)
    shc, _ = occ.cut([(3, sh)], [(3, _cyl(occ, "z", z_clamp1 - 1, z_clamp1 + SHIELD_T + 1, STEM_R))])
    add("SHIELD_UP", [t for d, t in shc])
    add("STEM", stem)
    btn = _cyl(occ, "z", z_back, Z_FACE, BTN_Rg)
    if fill_recess:          # variant: no recessed field, the carrier sits on a flat, solid button top
        btnc = [(3, btn)]
    else:
        btnc, _ = occ.cut([(3, btn)], [(3, _cyl(occ, "z", Z_FACE - REC_D, Z_FACE + 1, REC_Rg))])
    btn_t = [t for d, t in btnc]
    z_e1 = Z_FACE - REC_D - ELEM_DZ
    elem = _cyl(occ, "z", z_e1 - ELEM_T, z_e1, ELEM_Rg)
    btn2, _ = occ.cut([(3, t) for t in btn_t], [(3, elem)], removeTool=False)
    add("BUTTON", [t for d, t in btn2])
    add("ELEMENT", elem)
    if with_carrier:
        add("CARRIER", _box(occ, -CARg[0] / 2, CARg[0] / 2, -CARg[1] / 2, CARg[1] / 2, Z_FACE, Z_FACE + CARg[2]))
        zs = Z_FACE + CARg[2]
        add("SI", _box(occ, -SUBg[0] / 2, SUBg[0] / 2, sub_dy - SUBg[1] / 2, sub_dy + SUBg[1] / 2, zs, zs + SUBg[2]))
        if with_forest:                                         # coupled-cht: bare coupon without it
            fw = min(FOREST[0], SUBg[0] - 4.0)
            add("FOREST", _box(occ, -fw / 2, fw / 2, sub_dy - fw / 2, sub_dy + fw / 2, zs + SUBg[2], zs + SUBg[2] + FOREST[2]))

    if heat_shield:
        add("HEAT_SHIELD", _cyl(occ, "y", HS_Y0, HS_Y0 + HS_T, HS_R))

    if top_heater:                                              # options-B: the top stage, the bottom one mirrored
        zt_face = Z_FACE + CARg[2] + SUBg[2] + float(top_heater.get("gap", 8.0))
        zt_back = zt_face + BTN_T
        bt = _cyl(occ, "z", zt_face, zt_back, BTN_Rg)
        btc, _ = occ.cut([(3, bt)], [(3, _cyl(occ, "z", zt_face - 1, zt_face + REC_D, REC_Rg))])
        ze0 = zt_face + REC_D + ELEM_DZ
        elt = _cyl(occ, "z", ze0, ze0 + ELEM_T, ELEM_Rg)
        bt2, _ = occ.cut(btc, [(3, elt)], removeTool=False)
        add("BUTTON_T", [t for d, t in bt2])
        add("ELEMENT_T", elt)
        # distances behind the button's back as in the bottom stage: shield 9.602 to 10.602, clamp to 18.602, plate
        # to 21.650, stem 25.4 long
        d_sh0 = (Z_FACE - BTN_T) - (z_clamp1 + SHIELD_T)
        zs0 = zt_back + d_sh0
        zc0 = zs0 + SHIELD_T
        zc1 = zc0 + CLAMP[2]
        zp1 = zc1 + PLATE_T
        add("STEM_T", _cyl(occ, "z", zt_back, zt_back + STEM_L, STEM_R))
        sht = _cyl(occ, "z", zs0, zc0, TOP_SHIELD_R)
        shtc, _ = occ.cut([(3, sht)], [(3, _cyl(occ, "z", zs0 - 1, zc0 + 1, STEM_R))])
        add("SHIELD_T", [t for d, t in shtc])
        clt = _box(occ, -CLAMP[0] / 2, CLAMP[0] / 2, -CLAMP[1] / 2, CLAMP[1] / 2, zc0, zc1)
        cltc, _ = occ.cut([(3, clt)], [(3, _cyl(occ, "z", zc0 - 1, zc1 + 1, STEM_R))])
        add("CLAMP_T", [t for d, t in cltc])
        plt = _cyl(occ, "z", zc1, zp1, TOP_PLATE_R)
        pltc, _ = occ.cut([(3, plt)], [(3, _cyl(occ, "z", zc1 - 1, zp1 + 1, STEM_R + 0.8))])
        add("PLATE_T", [t for d, t in pltc])
        a = math.sqrt(math.pi) * POST_R / 2
        for ang in POST_ANG:
            cx, cy = TOP_POST_RC * math.cos(math.radians(ang)), TOP_POST_RC * math.sin(math.radians(ang))
            add("POSTS_T", _box(occ, cx - a, cx + a, cy - a, cy + a, zp1, z1))
        add("CONNECTOR_T", _box(occ, -CONN[0] / 2, CONN[0] / 2, -CONN[1] / 2, CONN[1] / 2, z1 - CONN[2], z1))

    occ.synchronize()
    solids = [(3, t) for v in parts.values() for t in v]
    if with_gas:
        # the gas: every bore up to its closure, minus every solid
        gas = [_cyl(occ, a, -C, C, RI) for a in "xyz"]
        gas += [_cyl(occ, "y", C, C + VP_GLASS_Z0, VP_BORE)]                              # viewport, up to the glass
        gas += [_cyl(occ, "y", y_iso - ISO_GAP, -C, RI), _cyl(occ, "y", y_gate + GV_GATE_T / 2, y_gv, GV_BORE)]
        gas += [_cyl(occ, "z", C, C + TF, RED_BORE)]
        if not top_heater:                                      # options-B: no top nipple
            gas += [_cyl(occ, "z", z1, z1 + N275_L, N275_RI)]
        gas += [_cyl(occ, "x", -(C + AD_L + KF_GAP), -C, AD_RI), _cyl(occ, "x", C, C + AD_L + KF_GAP, AD_RI),
                _cyl(occ, "x", xt0, xt0 + TEE_L, TEE_RI)]
        gas += [_cyl(occ, "x", xc1, x_out, TUBE_RI)]                                       # inside the quartz tube
        gas += [_cyl(occ, "z", Z_FL_CENTER, -C, RI)]                                        # the flange's recess
        g0, _ = occ.fuse([(3, gas[0])], [(3, t) for t in gas[1:]])
        g1, _ = occ.cut(g0, solids, removeObject=True, removeTool=False)
        parts["GAS"] = [t for d, t in g1]
    occ.synchronize()
    # fragment everything for shared interfaces; map the fragments back to the part names
    names, inputs = [], []
    for n, tags in parts.items():
        for t in tags:
            names.append(n)
            inputs.append((3, t))
    out, omap = occ.fragment(inputs[:1], inputs[1:])
    occ.synchronize()
    owner: dict[int, str] = {}
    prio = list(parts.keys())                 # earlier parts win where two overlap (they should not)
    for (d, t), frags in zip(inputs, omap):
        n = names[inputs.index((d, t))]
        for fd, ft in frags:
            if ft not in owner or prio.index(n) < prio.index(owner[ft]):
                owner[ft] = n
    result: dict[str, list[int]] = {}
    for t, n in owner.items():
        result.setdefault(n, []).append(t)
    return result


def tag_surfaces(result: dict[str, list[int]]):
    """Physical groups: one per part volume; surfaces sorted into interfaces between two parts (named 'A|B') and
    outside faces ('A|AIR'). Returns {surface tag: (part a, part b or 'AIR')}."""
    own = {}
    for n, tags in result.items():
        gmsh.model.addPhysicalGroup(3, tags, name=n)
        for t in tags:
            own[t] = n
    faces: dict[int, list[str]] = {}
    for t, n in own.items():
        for d, s in gmsh.model.getBoundary([(3, t)], oriented=False):
            faces.setdefault(s, []).append(n)
    groups: dict[str, list[int]] = {}
    for s, ns in faces.items():
        key = "|".join(sorted(set(ns))) if len(ns) > 1 else f"{ns[0]}|AIR"
        if len(ns) > 1 and len(set(ns)) == 1:
            key = f"{ns[0]}|{ns[0]}"            # internal face between two fragments of one part
        groups.setdefault(key, []).append(s)
    for key, ss in groups.items():
        gmsh.model.addPhysicalGroup(2, ss, name=key)
    return groups
