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
    h_foot: float = 27.0        # bench to the plinth's underside (leveling feet)
    z_plinth_top: float = 76.0  # dark plinth band, top edge = bottom of the white front panels
    Hb: float = 284.0           # top of the front face (top of the light bar) = deck front edge
    deck_drop_back: float = -0.7 # the top cover's back edge sits this much lower than its front edge
    plinth_inset: float = 4.0   # the plinth is set back from the body faces
    bar_h: float = 8.4          # LED light bar height (the teal strip along the top front edge)
    seam_z: tuple = (231.9, 180.2)  # horizontal joints between the three front panels
    corner_r: float = 6.0       # vertical edge radius of the body
    foot_d: float = 42.0        # leveling foot pad diameter
    foot_dx: float = 37.2       # foot center inset from the body's side faces
    foot_dy: float = 49.3       # foot center inset from the front and back faces
    # ---- display bezel (dark, trapezoidal, stands proud of the front panels)
    bz_w_top: float = 290.8
    bz_w_bot: float = 290.9
    bz_z_top: float = 294.5     # it rises above the deck front edge (the light bar steps up around it)
    bz_z_bot: float = 135.3
    bz_prot: float = 5.3       # how far its face stands in front of the panels (y = -bz_prot)
    bz_r: float = 14.0          # its lower corner radius
    scr_w: float = 158.8        # visible screen window (a 7 in. 16:9 panel is 155 x 87 active)
    scr_h: float = 87.1
    scr_z_top: float = 267.0
    scr_x: float = 0.0
    scr_tilt: float = 16.2      # the screen leans back in the bezel's recess (top edge deeper), degrees
    scr_recess: float = 6.2     # depth of the screen's bottom edge behind the bezel face
    # ---- stainless deck plate (inset in the white top cover, around the measuring position)
    dp_x0: float = -215.0
    dp_x1: float = 90.0
    dp_y0: float = 40.0
    dp_y1: float = 420.0
    # ---- measuring position: the sample axis (vertical)
    xs: float = -96.0
    ys: float = 248.5
    # measuring head (dark round housing on the deck, under the active furnace) and furnace flange
    mh_d: float = 142.8
    mh_h: float = 34.0
    # ---- active furnace F1 (SiC in the brochure render; the parameters are the furnace body's)
    f_d_ring: float = 158.5     # white end rings
    f_d_band: float = 147.3     # dark middle band
    f_z_bot: float = 330.3      # underside of the furnace (closed)
    f_h_ring_bot: float = 80.1
    f_h_band: float = 118.3
    f_h_ring_top: float = 71.0
    sic_cap_d: float = 110.8    # SiC furnace: finned top (cooling)
    sic_cap_h: float = 74.3
    sic_cap_dx: float = 9.5     # the finned cap sits right of the furnace axis in S1's render
    # ---- parked furnace F2 (steel furnace with a top valve, in the render)
    f2_dx: float = 177.0        # its axis relative to the sample axis, in x and y
    f2_dy: float = 130.7
    f2_d_ring: float = 160.0
    f2_d_band: float = 154.0
    f2_z_bot: float = 337.1
    f2_h_ring_bot: float = 61.0
    f2_h_band: float = 104.8
    f2_h_ring_top: float = 63.2
    # ---- furnace hoist: column (the swivel axis) and tower housing behind the active furnace
    col_dx: float = -137.2       # column axis relative to the sample axis
    col_dy: float = 150.0
    col_d: float = 60.5
    tw_dx: float = -73.7        # tower housing center relative to the sample axis
    tw_dy: float = 150.0
    tw_w: float = 110.0         # tower housing
    tw_d: float = 120.0
    tw_h_above_deck: float = 377.6
    hoist_travel: float = 250.0 # furnace lift (TMA 402 platform: 650 -> 900 mm with the furnace open)
    # ---- teal wire guard around the active furnace's lower ring
    gd_d: float = 173.4
    gd_z: float = 382.0
    gd_wire: float = 6.0
    # ---- vacuum port on the left side panel (KF flange with clamp)
    kf_y: float = 313.9
    kf_z: float = 256.6
    kf_d: float = 55.0          # clamp ring outer diameter (KF25: flange 40 mm, clamp about 55 mm)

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
    tx, ty = p.xs + p.tw_dx, p.ys + p.tw_dy
    zt = p.Hb + p.tw_h_above_deck
    L["tw_top_FL"] = (tx - p.tw_w / 2, ty - p.tw_d / 2, zt)
    L["tw_top_FR"] = (tx + p.tw_w / 2, ty - p.tw_d / 2, zt)
    L["tw_top_BL"] = (tx - p.tw_w / 2, ty + p.tw_d / 2, zt)
    return {k: np.array(v, float) for k, v in L.items()}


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
        "tw_FL_vert": ((p.xs + p.tw_dx - p.tw_w / 2, p.ys + p.tw_dy - p.tw_d / 2, p.Hb),
                       (p.xs + p.tw_dx - p.tw_w / 2, p.ys + p.tw_dy - p.tw_d / 2, p.Hb + p.tw_h_above_deck)),
        "tw_BL_vert": ((p.xs + p.tw_dx - p.tw_w / 2, p.ys + p.tw_dy + p.tw_d / 2, p.Hb),
                       (p.xs + p.tw_dx - p.tw_w / 2, p.ys + p.tw_dy + p.tw_d / 2, p.Hb + p.tw_h_above_deck)),
        "tw_top_front": ((p.xs + p.tw_dx - p.tw_w / 2, p.ys + p.tw_dy - p.tw_d / 2, p.Hb + p.tw_h_above_deck),
                         (p.xs + p.tw_dx + p.tw_w / 2, p.ys + p.tw_dy - p.tw_d / 2, p.Hb + p.tw_h_above_deck)),
    }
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
        "mh": (p.xs, p.ys, p.mh_d / 2, p.Hb, p.Hb + p.mh_h),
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
