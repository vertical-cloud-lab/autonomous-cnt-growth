"""NETZSCH TMA 512 Hyperion Supreme: the reconstruction's numbers, shared by build.py and fit/.

Pure Python and numpy (no CadQuery), so the camera fits run fast. Units: mm and degrees.

Frame (part.yaml `frame`): x to the instrument's right seen from the front, y from the front face of the
body toward the back, z up from the bench. Origin: on the bench, at the body's left-right center, in the
plane of the white front panels (the display bezel stands proud of it, at y < 0).

Every number in P is either published by NETZSCH (W, D, H) or fitted to NETZSCH's own renders and video
by fit/fit.py; part.yaml says which, with the uncertainty. `landmarks()`, `lines()` and `limbs()` name the
3D features whose image positions were measured in fit/landmarks.yaml.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

import numpy as np


@dataclass
class P:
    # ---- published (NETZSCH Japan, TMA brochure 2026-07, p.25): W x D x H = 600 x 600 x 650 mm, 86 kg
    W: float = 600.0            # body width
    D: float = 600.0            # body depth
    H_pub: float = 650.0        # published height (furnace closed); a check, not a modeling input
    # ---- body (fitted)
    h_foot: float = 27.1        # bench to the plinth's underside (leveling feet)
    z_plinth_top: float = 75.8  # dark plinth band, top edge = bottom of the white front panels
    Hb: float = 284.8           # top of the front face (top of the light bar) = deck front edge
    deck_drop_back: float = -3.7 # the top cover's back edge sits this much lower than its front edge
    plinth_inset: float = 4.0   # the plinth is set back from the body faces
    bar_h: float = 8.5          # LED light bar height (the teal strip along the top front edge)
    seam_z: tuple = (232.4, 180.6)  # horizontal joints between the three front panels
    corner_r: float = 6.0       # vertical edge radius of the body
    foot_d: float = 42.0        # leveling foot pad diameter
    foot_dx: float = 37.1       # foot center inset from the body's side faces
    foot_dy: float = 50.3       # foot center inset from the front and back faces
    # ---- display bezel (dark, trapezoidal, stands proud of the front panels)
    bz_w_top: float = 292.0
    bz_w_bot: float = 292.4
    bz_z_top: float = 295.0     # it rises above the deck front edge (the light bar steps up around it)
    bz_z_bot: float = 135.4
    bz_prot: float = 4.3       # how far its face stands in front of the panels (y = -bz_prot)
    bz_r: float = 14.0          # its lower corner radius
    scr_w: float = 159.9        # visible screen window (a 7 in. 16:9 panel is 155 x 87 active)
    scr_h: float = 88.6
    scr_z_top: float = 268.6
    scr_x: float = 0.0
    scr_tilt: float = 15.7      # the screen leans back in the bezel's recess (top edge deeper), degrees
    scr_recess: float = 6.5     # depth of the screen's bottom edge behind the bezel face
    # ---- stainless deck plate (inset in the white top cover, around the measuring position)
    dp_x0: float = -215.0
    dp_x1: float = 90.0
    dp_y0: float = 40.0
    dp_y1: float = 420.0
    # ---- measuring position: (xs, ys) is the active furnace housing's axis; the sample (bore) axis is mh_dx
    # to its right (the measuring head and the SiC cap both sit there; build.sample_axis)
    xs: float = -96.5
    ys: float = 253.9
    # measuring head (dark round housing on the deck, under the active furnace) and furnace flange
    mh_d: float = 118.3
    mh_h: float = 34.0          # stainless flange collar starts this far above the deck
    mh_dx: float = 9.3          # sample (bore) axis and measuring head: x offset from the housing axis (S1 p.1)
    # ---- active furnace F1 (SiC in the brochure render; the parameters are the furnace body's)
    f_d_ring: float = 158.2     # white end rings
    f_d_band: float = 148.1     # dark middle band
    f_z_bot: float = 336.6      # underside of the furnace (closed)
    f_h_ring_bot: float = 75.2
    f_h_band: float = 118.9
    f_h_ring_top: float = 71.6
    sic_cap_d: float = 111.6    # SiC furnace: finned top (cooling)
    sic_cap_h: float = 79.3
    sic_cap_dx: float = 9.5     # the finned cap sits right of the furnace axis in S1's render
    # the caps on the unit in NETZSCH's videos (config 'video'; fit/caps_video.py): slotted stainless cylinders without
    # the render's dark lid. SiC furnace: a dark knob on top (S5 7:50, S10 27:07); second housing: narrower, no knob (V9)
    vid_cap1_d: float = 95.3    # +/- 1.4 (S5 7:50, S10 27:07, V9)
    vid_cap1_h: float = 57.0    # +/- 2.0, without the knob (S5 7:50, V9)
    vid_knob_d: float = 28.2    # +/- 3 (S5 7:50)
    vid_knob_h: float = 11.5    # +/- 3
    vid_cap2_d: float = 75.3    # +/- 5.0 (V9)
    vid_cap2_h: float = 63.7    # +/- 4.0 (V9)
    # ---- parked furnace F2 (steel furnace with a top valve, in the render)
    f2_dx: float = 178.5        # its axis relative to the sample axis, in x and y
    f2_dy: float = 136.0
    f2_d_ring: float = 160.0
    f2_d_band: float = 154.0
    f2_z_bot: float = 338.6
    f2_h_ring_bot: float = 61.4
    f2_h_band: float = 105.5
    f2_h_ring_top: float = 64.5
    # ---- H2Secure option: gray gas-line column at the left rear (S1 p.9), not part of the hoist
    col_dx: float = -135.2       # column axis relative to the sample axis
    col_dy: float = 150.0
    col_d: float = 61.2
    # ---- H2Secure Box (S1 p.9; fit/v2_h2box.py, V2's camera): black controller with a touch screen on feet, a ZIROX
    # H2/O2 sensor box on top, and a tube from the sensor box to the left-side port. Placed as in the render, which is
    # an illustration, not a site plan: the sizes are the evidence
    h2b_x0: float = -692.0      # front-left-bottom corner of the controller housing
    h2b_y0: float = 111.6
    h2b_yaw: float = 2.0        # deg, +/- 0.4
    h2b_w: float = 269.2        # +/- 1.9
    h2b_d: float = 296.1        # +/- 10.6
    h2b_h: float = 209.4        # housing, +/- 1.6
    h2b_feet: float = 12.0      # +/- 4 (7 px in the render)
    zx_x0: float = -655.7       # sensor box, front-left-bottom corner (on the controller's top)
    zx_y0: float = 163.4
    zx_yaw: float = -0.1
    zx_w: float = 158.3         # +/- 1.8
    zx_d: float = 276.0         # +/- 17.7
    zx_h: float = 121.0         # +/- 1.6
    # ---- furnace hoist (vyrlophdTXE 7:45-7:54): a white carrier tower behind and left of the active furnace
    # lifts the furnace(s) on a dark column and swivels about it; dark cap on top; on the Select a dark arm
    # runs forward from the cap over the furnace's finned cap (S1 p.9, S6 1:50.5). Dark base block on the deck.
    tw_dx: float = -13.9        # tower center relative to the sample axis
    tw_dy: float = 259.0
    tw_w: float = 88.0          # tower width (x; upper bound: hidden behind the cap in S1 p.1) and depth (y)
    tw_d: float = 162.1
    tw_h_above_deck: float = 398.9   # top of the dark cap / arm
    tw_cap_t: float = 30.1      # dark cap and arm thickness
    tb_h: float = 44.4          # dark base block height (white tower starts on it)
    tb_ext: float = 25.0        # base block runs this far right of the tower (hidden under the furnace in S1 p.1)
    arm_dy0: float = -55.0      # Select: arm front end, relative to the sample axis
    sel_dh: float = 16.8         # Select's SiC furnace (S1 p.9, S6): lower ring reaches this much lower
    hoist_travel: float = 200.9 # lift seen with the carrier turned (S5 0:09, fit/v9_hoist.py), +/- 3.2
    travel_min_full: float = 214.0  # full travel is at least this, +/- 10 (S5 13:47.9-13:56.3, fit/lift_track.json)
    travel_plan: float = 250.0  # clearance planning value: the TMA 402 opens 650 -> 900 mm (S4)
    piv_x: float = -99.6        # swivel (lift column) axis, +/- 9 (S5 0:09: column x and the parked SiC furnace)
    piv_y: float = 442.6        # +/- 11; the build snaps it onto the bisector that lands the steel furnace's bore
    lc_d: float = 106.5         # lift column diameter, +/- 6 (S5 0:09, limbs under the raised carrier)
    # ---- sample holder and furnace neck (S5 7:50 close-up, scaled by the SiC lower ring's 158.2 mm)
    sh_d: float = 15.0          # fused-silica holder tube, +/- 1.5
    sh_below_raised: float = 40.0   # its rim below the raised furnace's underside, +/- 3 (lift there taken as at 0:09)
    pr_tip: float = 6.0         # pushrod's dark tip above the rim
    stub_d: float = 28.2        # stainless neck under each furnace's bore, +/- 1
    stub_h: float = 25.4        # its length below the lower ring, +/- 1
    # ---- teal wire guard around the active furnace's lower ring
    gd_d: float = 174.6
    gd_z: float = 382.0
    gd_wire: float = 6.0
    # ---- vacuum port on the left side panel (KF flange with clamp)
    kf_y: float = 350.0
    kf_z: float = 261.1
    kf_d: float = 54.8          # clamp ring outer diameter, +/- 1.3 (V7, fit/v7_port.py): a KF25 clamp around a blank

    def d(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------------------------------------------
def f1_levels(p: P):
    z0 = p.f_z_bot
    z1 = z0 + p.f_h_ring_bot
    z2 = z1 + p.f_h_band
    z3 = z2 + p.f_h_ring_top
    return z0, z1, z2, z3, z3 + p.sic_cap_h


def f2_levels(p: P):
    z0 = p.f2_z_bot
    z1 = z0 + p.f2_h_ring_bot
    z2 = z1 + p.f2_h_band
    z3 = z2 + p.f2_h_ring_top
    return z0, z1, z2, z3


def screen_corners(p: P):
    """(TL, TR, BL, BR) of the visible screen window: a plane leaning back by scr_tilt."""
    t = math.radians(p.scr_tilt)
    zt = p.scr_z_top
    zb = zt - p.scr_h * math.cos(t)
    yb = -p.bz_prot + p.scr_recess
    yt = yb + p.scr_h * math.sin(t)
    x0, x1 = p.scr_x - p.scr_w / 2, p.scr_x + p.scr_w / 2
    return (x0, yt, zt), (x1, yt, zt), (x0, yb, zb), (x1, yb, zb)


def landmarks(p: P) -> dict:
    """Named 3D points (mm, part frame)."""
    W2 = p.W / 2
    L = {}
    L["body_ff_top_L"] = (-W2, 0.0, p.Hb)
    L["body_ff_top_R"] = (W2, 0.0, p.Hb)
    L["body_ff_bot_L"] = (-W2, 0.0, p.z_plinth_top)
    L["body_ff_bot_R"] = (W2, 0.0, p.z_plinth_top)
    L["body_back_top_L"] = (-W2, p.D, p.Hb - p.deck_drop_back)
    L["body_back_top_R"] = (W2, p.D, p.Hb - p.deck_drop_back)
    L["body_back_bot_L"] = (-W2, p.D, p.z_plinth_top)
    L["plinth_bot_L"] = (-W2 + p.plinth_inset, p.plinth_inset, p.h_foot)
    L["plinth_bot_R"] = (W2 - p.plinth_inset, p.plinth_inset, p.h_foot)
    for s, sx in (("L", -1), ("R", 1)):
        L[f"foot_front_{s}"] = (sx * (W2 - p.foot_dx), p.foot_dy, 0.0)
        L[f"foot_back_{s}"] = (sx * (W2 - p.foot_dx), p.D - p.foot_dy, 0.0)
    yb = -p.bz_prot
    L["bz_top_L"] = (-p.bz_w_top / 2, yb, p.bz_z_top)
    L["bz_top_R"] = (p.bz_w_top / 2, yb, p.bz_z_top)
    L["bz_bot_L"] = (-p.bz_w_bot / 2, yb, p.bz_z_bot)
    L["bz_bot_R"] = (p.bz_w_bot / 2, yb, p.bz_z_bot)
    L["bz_bot_C"] = (0.0, yb, p.bz_z_bot)
    L["bz_top_C"] = (0.0, yb, p.bz_z_top)
    L["scr_TL"], L["scr_TR"], L["scr_BL"], L["scr_BR"] = screen_corners(p)
    z0, z1, z2, z3, z4 = f1_levels(p)
    r_ring, r_band = p.f_d_ring / 2, p.f_d_band / 2
    L["f1_front_bot"] = (p.xs, p.ys - r_ring, z0)
    L["f1_front_b1"] = (p.xs, p.ys - r_band, z1)
    L["f1_front_b2"] = (p.xs, p.ys - r_band, z2)
    L["f1_cap_top_front"] = (p.xs + p.sic_cap_dx, p.ys - p.sic_cap_d / 2, z4)
    L["f1_cap_top_back"] = (p.xs + p.sic_cap_dx, p.ys + p.sic_cap_d / 2, z4)
    L["f1_cap_bottom_front"] = (p.xs + p.sic_cap_dx, p.ys - p.sic_cap_d / 2, z3)
    w0, w1, w2, w3 = f2_levels(p)
    x2, y2 = p.xs + p.f2_dx, p.ys + p.f2_dy
    L["f2_front_bot"] = (x2, y2 - p.f2_d_ring / 2, w0)
    L["f2_front_b1"] = (x2, y2 - p.f2_d_band / 2, w1)
    L["f2_front_b2"] = (x2, y2 - p.f2_d_band / 2, w2)
    L["f2_top_back"] = (x2, y2 + p.f2_d_ring / 2, w3)
    L["kf_center"] = (-W2, p.kf_y, p.kf_z)
    x0, x1, y0, y1, z_b, z_wt, z_top = tower_box(p)
    L["tw_top_FL"] = (x0, y0, z_top)
    L["tw_top_FR"] = (x1, y0, z_top)
    L["tw_top_BL"] = (x0, y1, z_top)
    L["tw_top_BR"] = (x1, y1, z_top)
    return {k: np.array(v, float) for k, v in L.items()}


def tower_box(p: P):
    """(x0, x1, y0, y1, base top z, white tower top z, cap top z) of the hoist tower."""
    x0 = p.xs + p.tw_dx - p.tw_w / 2
    y0 = p.ys + p.tw_dy - p.tw_d / 2
    z_top = p.Hb + p.tw_h_above_deck
    return x0, x0 + p.tw_w, y0, y0 + p.tw_d, p.Hb + p.tb_h, z_top - p.tw_cap_t, z_top


def lines(p: P) -> dict:
    """Named 3D lines (two points each); an observation anywhere on the line's image counts."""
    W2 = p.W / 2
    Ls = {
        "ff_top": ((-W2, 0, p.Hb), (W2, 0, p.Hb)),
        "ff_bar_bottom": ((-W2, 0, p.Hb - p.bar_h), (W2, 0, p.Hb - p.bar_h)),
        "ff_bottom": ((-W2, 0, p.z_plinth_top), (W2, 0, p.z_plinth_top)),
        "ff_seam1": ((-W2, 0, p.seam_z[0]), (W2, 0, p.seam_z[0])),
        "ff_seam2": ((-W2, 0, p.seam_z[1]), (W2, 0, p.seam_z[1])),
        "plinth_bottom": ((-W2, p.plinth_inset, p.h_foot), (W2, p.plinth_inset, p.h_foot)),
        "ff_left": ((-W2, 0, p.z_plinth_top), (-W2, 0, p.Hb)),
        "ff_right": ((W2, 0, p.z_plinth_top), (W2, 0, p.Hb)),
        "back_top": ((-W2, p.D, p.Hb - p.deck_drop_back), (W2, p.D, p.Hb - p.deck_drop_back)),
        "top_left_edge": ((-W2, 0, p.Hb), (-W2, p.D, p.Hb - p.deck_drop_back)),
        "top_right_edge": ((W2, 0, p.Hb), (W2, p.D, p.Hb - p.deck_drop_back)),
        "side_L_back_vert": ((-W2, p.D, p.z_plinth_top), (-W2, p.D, p.Hb - p.deck_drop_back)),
        "side_L_bottom": ((-W2, 0, p.z_plinth_top), (-W2, p.D, p.z_plinth_top)),
        "bz_left": ((-p.bz_w_bot / 2, -p.bz_prot, p.bz_z_bot), (-p.bz_w_top / 2, -p.bz_prot, p.bz_z_top)),
        "bz_right": ((p.bz_w_bot / 2, -p.bz_prot, p.bz_z_bot), (p.bz_w_top / 2, -p.bz_prot, p.bz_z_top)),
        "bz_bottom": ((-p.bz_w_bot / 2, -p.bz_prot, p.bz_z_bot), (p.bz_w_bot / 2, -p.bz_prot, p.bz_z_bot)),
        "bz_top": ((-p.bz_w_top / 2, -p.bz_prot, p.bz_z_top), (p.bz_w_top / 2, -p.bz_prot, p.bz_z_top)),
        "scr_left": (screen_corners(p)[0], screen_corners(p)[2]),
        "scr_right": (screen_corners(p)[1], screen_corners(p)[3]),
        "scr_top": (screen_corners(p)[0], screen_corners(p)[1]),
        "scr_bottom": (screen_corners(p)[2], screen_corners(p)[3]),
    }
    x0, x1, y0, y1, z_b, z_wt, z_top = tower_box(p)
    xb1 = x1 + p.tb_ext
    ya0 = p.ys + p.arm_dy0
    Ls.update({
        "tw_BL_vert": ((x0, y1, z_b), (x0, y1, z_wt)),        # leftmost silhouette from the front left
        "tw_FL_vert": ((x0, y0, z_b), (x0, y0, z_wt)),
        "tw_left_bottom": ((x0, y0, z_b), (x0, y1, z_b)),     # = base block top edge on the (flush) left face
        "tw_left_top": ((x0, y0, z_wt), (x0, y1, z_wt)),      # cap / arm underside on the left face
        "cap_top_back": ((x0, y1, z_top), (x1, y1, z_top)),
        "cap_top_left": ((x0, y0, z_top), (x0, y1, z_top)),
        "arm_top_left": ((x0, ya0, z_top), (x0, y1, z_top)),  # Select: the arm continues forward
        "arm_FR_vert": ((x1, ya0, z_wt), (x1, ya0, z_top)),
        "tw_top_front": ((x0, y0, z_top), (x1, y0, z_top)),
        "base_left_bottom": ((x0, y0, p.Hb), (x0, y1, p.Hb)),
        "base_BL_vert": ((x0, y1, p.Hb), (x0, y1, z_b)),
        "base_FL_vert": ((x0, y0, p.Hb), (x0, y0, z_b)),
        "base_front_bottom": ((x0, y0, p.Hb), (xb1, y0, p.Hb)),
        "base_front_top": ((x0, y0, z_b), (xb1, y0, z_b)),
    })
    return {k: (np.array(a, float), np.array(b, float)) for k, (a, b) in Ls.items()}


def limbs(p: P) -> dict:
    """Vertical cylinders whose silhouette edges (limbs) were measured: (xc, yc, r, z0, z1)."""
    z0, z1, z2, z3, z4 = f1_levels(p)
    w0, w1, w2, w3 = f2_levels(p)
    x2, y2 = p.xs + p.f2_dx, p.ys + p.f2_dy
    cx, cy = p.xs + p.col_dx, p.ys + p.col_dy
    return {
        "f1_ring_bot": (p.xs, p.ys, p.f_d_ring / 2, z0, z1),
        "f1_band": (p.xs, p.ys, p.f_d_band / 2, z1, z2),
        "f1_ring_top": (p.xs, p.ys, p.f_d_ring / 2, z2, z3),
        "f1_cap": (p.xs + p.sic_cap_dx, p.ys, p.sic_cap_d / 2, z3, z4),
        "f2_ring_bot": (x2, y2, p.f2_d_ring / 2, w0, w1),
        "f2_band": (x2, y2, p.f2_d_band / 2, w1, w2),
        "f2_ring_top": (x2, y2, p.f2_d_ring / 2, w2, w3),
        "mh": (p.xs + p.mh_dx, p.ys, p.mh_d / 2, p.Hb, p.f_z_bot - 2.0),   # dark measuring head, up to the furnace
        "guard": (p.xs, p.ys, p.gd_d / 2, p.Hb, p.gd_z),
        "column": (cx, cy, p.col_d / 2, p.Hb, p.Hb + p.tw_h_above_deck),
    }


def limb_point(cyl, side: str, frac: float, cam_center: np.ndarray) -> np.ndarray:
    """3D point on a vertical cylinder's silhouette edge as seen from cam_center (side L or R in the
    image, frac along its height)."""
    xc, yc, r, z0, z1 = cyl
    z = z0 + frac * (z1 - z0)
    dx, dy = cam_center[0] - xc, cam_center[1] - yc
    dist = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    a = math.acos(min(1.0, r / max(dist, r + 1e-6)))
    # the two tangent points; pick the one that projects left or right
    pts = [np.array([xc + r * math.cos(base + s * a), yc + r * math.sin(base + s * a), z]) for s in (1, -1)]
    return pts, side


def for_config(p: P, config: str) -> P:
    """Dimensions as seen in a view of the given configuration ('supreme' or 'select')."""
    from dataclasses import replace
    if config == "select":
        return replace(p, f_z_bot=p.f_z_bot - p.sel_dh, f_h_ring_bot=p.f_h_ring_bot + p.sel_dh)
    return p
