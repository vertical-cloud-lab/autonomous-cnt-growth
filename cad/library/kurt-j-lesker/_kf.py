"""ISO-KF (ISO 2861) flanges, centering rings and hinged clamps of the Kurt J. Lesker parts (reconstruction 12).

Every number was measured on Lesker's own CAD (the product-page viewer models, decoded and measured in /tmp and
never committed; kf_recon/measured.yaml and kf_recon/measure_meshes.py) and checked against Lesker's KF note
(Figure 6C), its spec tables and the Leybold catalog. Where Lesker's model is missing or broken, the value follows
a stated rule, flagged here and in each part.yaml.

Frames
  flange : axis z, sealing face at z = 0, body toward -z.
  joint  : joint plane z = 0, the two faces JOINT_GAP apart, ring and clamp centered on it.
  clamp  : joint axis z, joint plane z = 0, swing bolt and wing nut at the +y end, hinge at the -y end, the halves
           split by the plane x = 0. The swing bolt runs along +x (tangent to the ring), the nut on +x.
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4
TAPER = 15.0          # deg, flange back taper from the face plane (Figure 6C; 15.0 on every Lesker mesh)
RIM = 3.048           # 0.120 in. cylindrical rim at the flange OD (Figure 6C; every mesh)
CB_DEPTH = 2.667      # 0.105 in. counterbore for the ring lip (meshes; Figure 6C prints 0.10)
LIP_DEPTH = CB_DEPTH  # older name
PLATE_T = 5.080       # 0.200 in. plate-style flange (blank, tee and cross rings, reducer ends; Figure 6C)
GAP = 3.937           # 0.155 in. centering-ring web: the closed joint's true face-to-face gap (all four Lesker
                      # rings; Leybold h1 = 3.9). Was 4.0 before reconstruction 12.
JOINT_GAP = GAP       # face-to-face gap the subsystem models place KF joints at (standards/vacuum_flanges KF_GAP
                      # reads it; its flanges' counterbore is CB_DEPTH). The ring datums and the clamp seat use it.
                      # Was 4.0 (with a 2.0 deep counterbore) until the integration pass of PR 40 set it to GAP.
_TAN = math.tan(math.radians(TAPER))

SIZES = {
    # od, counterbore (ring-lip seat) and blank-style groove ID from the meshes (Figure 6C: 1.18/0.69, 1.57/1.04,
    # 2.16/1.63, 2.95/2.07 in.); tube = Lesker's tube for that size (OD, ID)
    "KF16": dict(od=29.972, cb=17.399, groove_id=11.176, tube_od=19.050, tube_id=15.875),
    "KF25": dict(od=39.878, cb=26.416, groove_id=20.066, tube_od=25.400, tube_id=22.225),
    "KF40": dict(od=54.991, cb=41.402, groove_id=35.052, tube_od=38.100, tube_id=34.798),
    "KF50": dict(od=74.930, cb=52.451, groove_id=46.075, tube_od=50.800, tube_id=47.498),
}
for _s in SIZES.values():
    _s["hub_r"] = _s["tube_od"] / 2

# Lesker's plate rings (sections of the meshes, mm):
#   ring style (P0001506 KF40, P0001514 KF50; cross, tee, QF50XQF40's KF40 end): bore b for 1.143 behind the
#     counterbore, then a socket (d, 1.270 deep) in the back face that the tube end sits in.
#   lip style (the reducers' larger ends): a socket 2.032 deep in the back face, then a thin weld lip that rises
#     inside the counterbore to the face plane.
RING_STYLE = {"KF40": dict(bore=36.449, bore_len=1.143, socket=38.354, socket_depth=1.270),
              "KF50": dict(bore=49.276, bore_len=1.143, socket=51.054, socket_depth=1.270)}
LIP_STYLE = {  # socket d, weld-lip bore d, weld-lip OD (QF25XQF16, QF40XQF25, QF50XQF40 sections)
    "KF25": dict(socket=19.304, lip_id=18.288, lip_od=20.066),
    "KF40": dict(socket=25.652, lip_id=23.876, lip_od=35.050),
    "KF50": dict(socket=38.354, lip_id=34.925, lip_od=46.075),
}
LIP_SOCKET_DEPTH = 2.032


def _clean(pts, tol=1e-6):
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > tol:
            out.append((float(p[0]), float(p[1])))
    if len(out) > 1 and math.dist(out[0], out[-1]) <= tol:
        out = out[:-1]
    return out


def _rev(pts):
    """Solid of revolution about z of a closed (r, z) polygon."""
    return cq.Workplane("XZ").polyline(_clean(pts)).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _arc(cx, cy, r, a0, a1, n=8):
    """Points of an arc (degrees), both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _tube(ro, ri, z0, z1):
    lo, hi = min(z0, z1), max(z0, z1)
    w = cq.Workplane("XY").workplane(offset=lo).circle(ro)
    if ri > 0:
        w = w.circle(ri)
    return w.extrude(hi - lo)


def depth(size: str, tube_od: float | None = None) -> float:
    """Face to where the 15 deg taper meets a tube of tube_od (integral-style flange)."""
    s = SIZES[size]
    t = s["tube_od"] if tube_od is None else tube_od
    return RIM + (s["od"] / 2 - t / 2) * _TAN


def flange(size: str, bore: float, neck_r: float | None = None, neck_len: float = 0.0, blank: bool = False,
           tube_od: float | None = None):
    """Integral-style KF flange (face z = 0, body toward -z): ring-lip counterbore, rim, 15 deg taper down to the
    tube (radius neck_r, or tube_od / 2, or Lesker's tube for the size), then neck_len of tube."""
    s = SIZES[size]
    R, cb = s["od"] / 2, s["cb"] / 2
    tr = neck_r if neck_r is not None else (tube_od if tube_od is not None else s["tube_od"]) / 2
    d = RIM + (R - tr) * _TAN
    zb = -d - max(neck_len, 0.0)
    outer = [(R, 0), (R, -RIM), (tr, -d)] + ([(tr, zb)] if neck_len > 0 else [])
    if blank:
        gi = s["groove_id"] / 2
        inner = [(0, zb), (0, 0), (gi, 0), (gi, -CB_DEPTH), (cb, -CB_DEPTH), (cb, 0)]
    elif bore / 2 < cb:
        inner = [(bore / 2, zb), (bore / 2, -CB_DEPTH), (cb, -CB_DEPTH), (cb, 0)]
    else:
        inner = [(bore / 2, zb), (bore / 2, 0)]
    return _rev(outer + inner)


def _plate_outer(size):
    s = SIZES[size]
    R = s["od"] / 2
    return [(R, 0), (R, -RIM), (R - (PLATE_T - RIM) / _TAN, -PLATE_T)]


def ring_style(size: str):
    """Plate ring (PLATE_T thick) that a tube is welded into: face z = 0, socket in the back face."""
    s, g = SIZES[size], RING_STYLE[size]
    zs = -PLATE_T + g["socket_depth"]
    inner = [(g["socket"] / 2, -PLATE_T), (g["socket"] / 2, zs), (g["bore"] / 2, zs),
             (g["bore"] / 2, -CB_DEPTH), (s["cb"] / 2, -CB_DEPTH), (s["cb"] / 2, 0)]
    return _rev(_plate_outer(size) + inner)


def lip_style(size: str):
    """Reducer end plate: socket 2.032 deep in the back face, a weld lip rising inside the counterbore."""
    s, g = SIZES[size], LIP_STYLE[size]
    zs = -PLATE_T + LIP_SOCKET_DEPTH
    inner = [(g["socket"] / 2, -PLATE_T), (g["socket"] / 2, zs), (g["lip_id"] / 2, zs), (g["lip_id"] / 2, 0),
             (g["lip_od"] / 2, 0), (g["lip_od"] / 2, -CB_DEPTH), (s["cb"] / 2, -CB_DEPTH), (s["cb"] / 2, 0)]
    return _rev(_plate_outer(size) + inner)


def blank_plate(size: str):
    """Lesker's blank (QFxx-SB): PLATE_T thick, face groove for the ring lip (groove_id to cb, CB_DEPTH deep)."""
    s = SIZES[size]
    inner = [(0, -PLATE_T), (0, 0), (s["groove_id"] / 2, 0), (s["groove_id"] / 2, -CB_DEPTH),
             (s["cb"] / 2, -CB_DEPTH), (s["cb"] / 2, 0)]
    return _rev(_plate_outer(size) + inner)


# ---------------------------------------------------------------------------------------------------------------
# Centering rings (QFxx-SRV): metal ring = lip (8.0 long) + web (GAP thick) with an O-ring groove in its OD.
RING = {
    #        lip ID   lip OD   web OD   AS568 free ID (in.) and part
    "KF16": (16.128, 17.019, 19.836, 0.725),     # O-V314
    "KF25": (23.494, 26.036, 30.028, 1.100),     # O-V320
    "KF40": (38.352, 40.895, 42.386, 1.600),     # O-V326
    "KF50": (49.401, 51.945, 56.013, 2.100),     # O-V330
}
RING_LIP_LEN = 8.000          # 0.315 in. = 8.001 on all four meshes (Leybold h = 8); drawn 8.000 so the lip end
                              # just meets a 2.0 deep counterbore at the models' 4.0 gap
RING_LIP_ROUND = 0.254        # lip-end edge breaks (meshes)
RING_FILLET = 0.10            # lip-to-web fillet; the meshes show 0.38, which would cut into the flange's counterbore
                              # edge (lip OD + fillet must stay inside the counterbore radius): rule. 0.10, not 0.15,
                              # so the KF40 ring also clears CV0150SVQF's 41.1 mm inlet counterbore once the faces
                              # close to the 3.937 web (JOINT_GAP = GAP; PR 40 integration pass)
RING_WEB_ROUND = 0.25
RING_GROOVE = (0.572, 2.41)   # web-OD O-ring groove: depth, radius (QF25 and QF50 meshes; applied to all sizes)
ORING_CS = 0.210 * IN         # 5.334 mm AS568 -3xx cord
ORING_SQUEEZE_H = GAP - 0.04  # installed O-ring height (between faces >= GAP apart)
LIP_OD_MAX = {k: v[1] for k, v in RING.items()}


def _ring_metal_profile(size):
    li, lo, wo, _ = RING[size]
    ri, ro, rw = li / 2, lo / 2, wo / 2
    h, t = RING_LIP_LEN / 2, GAP / 2
    gd, gr = RING_GROOVE
    k, f, c = RING_LIP_ROUND, RING_FILLET, RING_WEB_ROUND
    hw = math.sqrt(gr ** 2 - (gr - gd) ** 2)               # groove half-width at the web OD (1.557)
    gcx = rw - gd + gr                                     # groove center radius (outside the web)
    a_edge = math.degrees(math.asin(hw / gr))
    pts = [(ri, -h + k), (ri + k, -h), (ro - k, -h), (ro, -h + k)]
    pts += _arc(ro + f, -t - f, f, 180, 90, 4)             # lip-to-web fillet (material in the corner)
    pts += [(rw - c, -t), (rw, -t + c)]
    pts += _arc(gcx, 0.0, gr, 180 + a_edge, 180 - a_edge, 12)   # groove, from -hw to +hw through r = rw - gd
    pts += [(rw, t - c), (rw - c, t)]
    pts += _arc(ro + f, t + f, f, 270, 180, 4)
    pts += [(ro, h - k), (ro - k, h), (ri + k, h), (ri, h - k)]
    return pts


def oring_installed(size: str, height: float = ORING_SQUEEZE_H):
    """The O-ring squeezed between the faces: a stadium section `height` tall whose inner end sits on the groove
    bottom; its area equals the free cord's (incompressible)."""
    rw = RING[size][2] / 2
    a = math.pi * (ORING_CS / 2) ** 2
    hh = height / 2
    flat = (a - math.pi * hh ** 2) / height                 # length of the flat top and bottom
    r1 = rw - RING_GROOVE[0] + hh
    r2 = r1 + flat
    pts = _arc(r1, 0, hh, 90, 270, 12) + _arc(r2, 0, hh, -90, 90, 12)
    return _rev(pts)


def oring_free(size: str, free_id: bool = False):
    """The O-ring as sold, stretched onto the groove (round cord). free_id: at the AS568 ring's free ID instead,
    overlapping the groove, the way Lesker's QF16, QF40 and QF50 centering-ring STEPs draw it (comparison only)."""
    rw = RING[size][2] / 2
    rc = (RING[size][3] * IN / 2 if free_id else rw - RING_GROOVE[0]) + ORING_CS / 2
    return cq.Workplane("XY").newObject([cq.Solid.makeTorus(rc, ORING_CS / 2, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))])


def ring(size: str, installed: bool = True, free_id: bool = False):
    """(metal, oring) of the centering ring on the joint plane z = 0. installed=True: the O-ring squeezed to the
    joint (what assemblies use); False: the free cord, as sold (overlaps the faces of a closed joint); free_id: the
    free cord at its free ID (see oring_free)."""
    metal = _rev(_ring_metal_profile(size))
    return metal, (oring_installed(size) if installed else oring_free(size, free_id))


def oring_stretch(size: str) -> float:
    """Installed stretch of the AS568 ring's ID on the groove bottom (fraction)."""
    rw = RING[size][2] / 2
    return 2 * (rw - RING_GROOVE[0]) / (RING[size][3] * IN) - 1.0


# ---------------------------------------------------------------------------------------------------------------
# Hinged clamps. Built in Lesker's QF16/QF50 frame (split plane y = 0, hinge on +x, swing bolt on -x, bolt axis
# along y, wing nut on +y), then turned -90 deg about z into the clamp frame: (x, y) -> (y, -x).
FLANK_DEG = 14.5      # groove flank slope 0.2586 on both QF16 and QF50 meshes (the flange taper is 15 deg)
SEAT_GAP = JOINT_GAP  # the flank's inner edge bears on the flange taper at this face gap; smaller gaps clear

CLAMP = {
    "KF16": dict(  # Lesker QF16-075-C model (detailed); M5 swing bolt
        # issue 48: link width, bolt neck and thread take the round values of Lesker's STEP (9.0, 4.3, 5.0; the
        # 3D-viewer mesh read 8.90, 4.25, 4.95), and KF25 follows QF16 as before
        od=42.40, w=16.0, lip_r=11.20, bot_r=16.20, split=2.0, ro_round=1.0, ri_round=0.5,
        ear_top=(13.0, 13.0), hinge=dict(x=24.30, y=7.00, end="round", end_r=6.0, end_c=(24.30, 7.0)),
        bolt_ear=dict(x_end=-32.70, r_top=1.5, r_bot=1.5), slot_h=(1.725, 19.35), slot_b=(3.40, -18.70),
        pin_d=3.24, hole_d=3.40, pin_len=15.3, link=dict(w=9.00, t=3.00),
        pivot=(-26.70, -7.00),
        bolt=dict(eye_w=6.16, eye_t=6.13, ball=(3.08, -9.20), eye_top=-2.637, neck_d=4.30, neck_y=(-0.301, 3.70),
                  thread_d=5.00, end_y=32.70, chamfer=0.5),
        washer=dict(od=10.0, id=5.5, t=1.0),
        nut=dict(hub=(10.95, 8.95), hub_h=10.0, top=23.5, inner=4.50, top_r=1.0, t=3.5, web_t=1.5, twist=0.0,
                 outer=[(5.27, 1.99), (8.44, 4.97), (11.19, 8.73), (13.23, 13.13), (14.36, 17.96), (14.50, 22.5)])),
    "KF25": dict(  # Lesker's QF25-100-C model is an envelope (ring, ears, bolt line, block nut, inches): the ring
        # OD, width, lip, split, ear height and pin and bolt lines are from it; the groove bottom, link, swing bolt,
        # washer and wing nut follow QF16 (rule)
        od=52.00, w=16.0, lip_r=15.90, bot_r=21.35, split=1.5, ro_round=1.0, ri_round=0.5,
        ear_top=(12.3, 12.3), hinge=dict(x=30.00, y=7.00, end="round", end_r=5.3, end_c=(30.00, 7.0)),
        bolt_ear=dict(x_end=-38.00, r_top=1.5, r_bot=1.5), slot_h=(1.725, 25.05), slot_b=(3.40, -24.00),
        pin_d=3.24, hole_d=3.40, pin_len=15.3, link=dict(w=9.00, t=3.00),
        pivot=(-34.00, -7.00),
        bolt=dict(eye_w=6.16, eye_t=6.13, ball=(3.08, -9.20), eye_top=-2.637, neck_d=4.30, neck_y=(-0.301, 3.70),
                  thread_d=5.00, end_y=32.00, chamfer=0.5),
        washer=dict(od=10.0, id=5.5, t=1.0),
        nut=dict(hub=(10.95, 8.95), hub_h=10.0, top=23.5, inner=4.50, top_r=1.0, t=3.5, web_t=1.5, twist=0.0,
                 outer=[(5.27, 1.99), (8.44, 4.97), (11.19, 8.73), (13.23, 13.13), (14.36, 17.96), (14.50, 22.5)])),
    "KF40": dict(  # Lesker QF40-150-C model (another maker's casting, mirrored here so the hinge is on +x; its
        # groove is two broken shells, so the groove follows the QF16/QF50 rule); 3/16 in. swing bolt
        od=69.80, w=16.434, lip_r=22.779, bot_r=29.188, split=1.930, ro_round=0.4, ri_round=0.3,
        ear_top=(14.935, 13.081), hinge=dict(x=35.765, y=6.54, end="rect", end_x=41.890, end_r=3.175),
        bolt_ear=dict(x_end=-46.969, r_top=1.524, r_bot=1.524), slot_h=(1.60, 28.40), slot_b=(3.289, -33.00),
        pin_d=3.23, hole_d=3.30, pin_len=16.0, link=dict(w=9.145, t=3.048),
        pivot=(-40.619, -7.020),
        bolt=dict(eye_w=6.32, eye_t=6.35, ball=None, eye_bottom=-10.326, eye_top=-3.20, neck_d=None, neck_y=None,
                  thread_d=4.762, end_y=37.427, chamfer=0.254),
        washer=dict(od=12.88, id=5.18, t=1.015),
        nut=dict(hub=(10.61, 10.61), hub_h=10.033, top=22.984, inner=6.33, top_r=1.52, t=1.524, web_t=None, twist=0.0,
                 outer=[(6.80, 0.50), (10.59, 6.00), (13.47, 12.54), (14.60, 16.88), (14.60, 21.46)])),
    "KF50": dict(  # Lesker QF50-200-C model (detailed); M6 swing bolt. Issue 48: OD, pin holes, bolt neck and
        # thread and washer take the round values of Lesker's STEP (92.0, 3.4, 5.2, 6.0, 13.0 x 6.4; the 3D-viewer
        # mesh read 91.97, 3.48, 5.17, 5.97, 12.95 x 6.36)
        od=92.00, w=20.0, lip_r=31.00, bot_r=40.00, split=2.0, ro_round=0.5, ri_round=0.3,
        ear_top=(17.0, 17.0), hinge=dict(x=48.30, y=8.50, end="round", end_r=8.0, end_c=(47.30, 9.0)),
        bolt_ear=dict(x_end=-57.70, r_top=3.0, r_bot=0.0), slot_h=(1.60, 41.594), slot_b=(3.20, -43.701),
        pin_d=3.24, hole_d=3.40, pin_len=19.8, link=dict(w=9.50, t=3.00),
        pivot=(-50.70, -8.50),
        bolt=dict(eye_w=6.20, eye_t=6.20, ball=(3.10, -11.50), eye_top=-3.167, neck_d=5.20, neck_y=(-2.301, 6.199),
                  thread_d=6.00, end_y=41.20, chamfer=0.4),
        washer=dict(od=13.00, id=6.40, t=1.0),
        nut=dict(hub=(10.93, 8.71), hub_h=10.0, top=23.5, inner=4.584, top_r=2.0, t=4.5, web_t=None, twist=8.0,
                 outer=[(5.36, 2.00), (8.95, 6.04), (11.90, 11.00), (13.98, 16.63), (14.60, 21.36)])),
}
# measured on the meshes, for the report: where Lesker's (fully closed) clamp puts the flank at the lip radius
LESKER_LIP_FLANK_Z = {"KF16": 5.893, "KF50": 6.627}


def flank(size: str, gap: float = SEAT_GAP):
    """(z at the lip radius, z at the groove bottom radius) of the groove flank: slope FLANK_DEG, its inner edge on
    the flange's 15 deg taper for faces `gap` apart (the flank is shallower than the taper, so that is where it
    bears; it clears the flange's outer corner by (R - lip_r) * (tan 15 - tan 14.5))."""
    c = CLAMP[size]
    R = SIZES[size]["od"] / 2
    z_lip = gap / 2 + RIM + (R - c["lip_r"]) * _TAN
    return z_lip, z_lip - (c["bot_r"] - c["lip_r"]) * math.tan(math.radians(FLANK_DEG))


def _band(size, gap):
    c = CLAMP[size]
    w2, R, rl, rb = c["w"] / 2, c["od"] / 2, c["lip_r"], c["bot_r"]
    zl, zb = flank(size, gap)
    k, ro = c["ri_round"], c["ro_round"]
    pts = [(rl, zl), (rl, w2 - k), (rl + k, w2), (R - ro, w2)] + _arc(R - ro, w2 - ro, ro, 90, 0, 4) + \
          [(R, -w2 + ro)] + _arc(R - ro, -w2 + ro, ro, 0, -90, 4)[1:] + \
          [(rl + k, -w2), (rl, -w2 + k), (rl, -zl), (rb, -zb), (rb, zb)]
    inside = [(0, -w2 - 1), (rl + k + 1, -w2 - 1), (rl, -w2 + k), (rl, -zl), (rb, -zb), (rb, zb), (rl, zl),
              (rl, w2 - k), (rl + k + 1, w2 + 1), (0, w2 + 1)]
    return _rev(pts), _rev(inside)


def _poly_wp(pts, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polyline(_clean(pts)).close().extrude(z1 - z0)


def _half_ring(size, gap):
    """Upper half ring (y > 0) with both ears, Lesker frame. Both halves are the same casting (both ends drilled)."""
    c = CLAMP[size]
    w2, R = c["w"] / 2, c["od"] / 2
    ys = c["split"] / 2
    band, inside = _band(size, gap)
    th, tb = c["ear_top"]
    h = c["hinge"]
    if h["end"] == "round":
        ex, ey = h["end_c"]
        er = h["end_r"]
        a0 = -math.degrees(math.asin(min(1.0, (ey - ys) / er)))
        ear_h = [(0, ys), (ex + er * math.cos(math.radians(a0)), ys)] + _arc(ex, ey, er, a0, 90, 10) + [(0, ey + er)]
    else:
        r = h["end_r"]
        ear_h = [(0, ys)] + _arc(h["end_x"] - r, ys + r, r, -90, 0, 6) + _arc(h["end_x"] - r, th - r, r, 0, 90, 6) + [(0, th)]
    be = c["bolt_ear"]
    xb, rt, rbt = be["x_end"], be["r_top"], be["r_bot"]
    ear_b = [(0, tb)] + (_arc(xb + rt, tb - rt, rt, 90, 180, 6) if rt > 0 else [(xb, tb)]) + \
            (_arc(xb + rbt, ys + rbt, rbt, 180, 270, 6) if rbt > 0 else [(xb, ys)]) + [(0, ys)]
    body = band.union(_poly_wp(ear_h, -w2, w2), clean=False).union(_poly_wp(ear_b, -w2, w2), clean=False)
    body = body.cut(inside, clean=False)
    body = body.intersect(cq.Workplane("XY").box(4 * R + 200, 2 * R + 100, 4 * w2).translate((0, ys + R + 50, 0)),
                          clean=False)
    sh, sxh = c["slot_h"]
    sb, sxb = c["slot_b"]
    body = body.cut(cq.Workplane("XY").box(200, 4 * R, 2 * sh).translate((sxh + 100, 0, 0)), clean=False)
    body = body.cut(cq.Workplane("XY").box(200, 4 * R, 2 * sb).translate((sxb - 100, 0, 0)), clean=False)
    bx, by = c["pivot"]
    for (x, y) in ((h["x"], h["y"]), (bx, -by)):
        body = body.cut(cq.Workplane("XY").workplane(offset=-w2 - 1).center(x, y).circle(c["hole_d"] / 2)
                        .extrude(2 * w2 + 2), clean=False)
    return body


def _link(size):
    c = CLAMP[size]
    h, L = c["hinge"], c["link"]
    r = L["w"] / 2
    wp = (cq.Workplane("XY").workplane(offset=-L["t"] / 2).center(h["x"], 0)
          .slot2D(2 * h["y"] + 2 * r, 2 * r, 90).extrude(L["t"]))
    for yy in (h["y"], -h["y"]):
        wp = wp.cut(cq.Workplane("XY").workplane(offset=-L["t"]).center(h["x"], yy).circle(c["hole_d"] / 2)
                    .extrude(2 * L["t"]))
    return wp


def _pin(size, x, y):
    c = CLAMP[size]
    return (cq.Workplane("XY").workplane(offset=-c["pin_len"] / 2).center(x, y).circle(c["pin_d"] / 2)
            .extrude(c["pin_len"]).faces(">Z or <Z").chamfer(0.15))


def _ycyl(r, y0, y1, x=0.0):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, 0), cq.Vector(0, 1, 0))])


def _swing_bolt(size):
    """Swing bolt along +y at the pivot's x, z = 0: eye on the pivot pin, neck, thread."""
    c = CLAMP[size]
    b = c["bolt"]
    bx, by = c["pivot"]
    ew, et = b["eye_w"], b["eye_t"]
    if b.get("ball"):
        br, byc = b["ball"]
        eye = cq.Workplane("XY").box(ew, b["eye_top"] - byc, et).translate((bx, (b["eye_top"] + byc) / 2, 0))
        ball = cq.Workplane("XY").newObject([cq.Solid.makeSphere(br, cq.Vector(bx, byc, 0))])
        eye = eye.union(ball.intersect(cq.Workplane("XY").box(ew, 2 * br + 1, et).translate((bx, byc, 0))))
    else:
        eye = (cq.Workplane("XY").box(ew, b["eye_top"] - b["eye_bottom"], et)
               .translate((bx, (b["eye_top"] + b["eye_bottom"]) / 2, 0)).edges("|Z").fillet(min(ew, et) / 2 - 0.05))
    eye = eye.cut(cq.Workplane("XY").workplane(offset=-et).center(bx, by).circle(c["hole_d"] / 2).extrude(2 * et))
    y0, out = b["eye_top"], eye
    if b.get("neck_d"):
        n0, n1 = b["neck_y"]
        out = out.union(cq.Workplane("XY").newObject([cq.Solid.makeCone(min(ew, et) / 2, b["neck_d"] / 2, n0 - y0,
                                                                        cq.Vector(bx, y0, 0), cq.Vector(0, 1, 0))]))
        out = out.union(_ycyl(b["neck_d"] / 2, n0 - 0.01, n1, bx))
        y0 = n1
    ch = b["chamfer"]
    out = out.union(_ycyl(b["thread_d"] / 2, y0 - 0.01, b["end_y"] - ch, bx))
    out = out.union(cq.Workplane("XY").newObject([cq.Solid.makeCone(b["thread_d"] / 2, b["thread_d"] / 2 - ch, ch,
                                                                    cq.Vector(bx, b["end_y"] - ch, 0),
                                                                    cq.Vector(0, 1, 0))]))
    return out


def _washer(size):
    c = CLAMP[size]
    w = c["washer"]
    bx, _ = c["pivot"]
    y0 = c["ear_top"][1]
    return _ycyl(w["od"] / 2, y0, y0 + w["t"], bx).cut(_ycyl(w["id"] / 2, y0 - 1, y0 + w["t"] + 1, bx))


def _wing_outline(n):
    """One wing's outline (u from the bolt axis, v from the nut's base) in the wing plane."""
    o, top, r = n["outer"], n["top"], n["top_r"]
    xo = o[-1][0]
    pts = [(0.0, o[0][1])] + list(o)
    pts += _arc(xo - r, top - r, r, 0, 90, 6)
    pts += _arc(n["inner"] + r, top - r, r, 90, 180, 6)
    pts += [(n["inner"], n["hub_h"]), (0.0, n["hub_h"])]
    return _clean(pts)


def _wing_nut(size):
    c = CLAMP[size]
    n, b = c["nut"], c["bolt"]
    bx, _ = c["pivot"]
    y0 = c["ear_top"][1] + c["washer"]["t"]
    d0, d1 = n["hub"]
    hub = (_ycyl(d0 / 2, 0, n["hub_h"]) if abs(d0 - d1) < 1e-6 else
           cq.Workplane("XY").newObject([cq.Solid.makeCone(d0 / 2, d1 / 2, n["hub_h"], cq.Vector(0, 0, 0),
                                                           cq.Vector(0, 1, 0))]))
    nut = hub
    for s in (1, -1):
        pts = [(s * u, v) for u, v in _wing_outline(n)]
        if s < 0:
            pts = pts[::-1]
        t = n["t"]
        wing = cq.Workplane("XY").polyline(pts).close().extrude(t / 2, both=True)
        if n.get("web_t"):
            try:   # cast wing: a 2 mm rim around a thinner web, pocketed from both faces
                d = (t - n["web_t"]) / 2
                pocket = cq.Workplane("XY").polyline(pts).close().offset2D(-2.0).extrude(d)
                wing = wing.cut(pocket.translate((0, 0, n["web_t"] / 2))).cut(pocket.translate((0, 0, -t / 2)))
            except Exception:
                pass
        nut = nut.union(wing)
    nut = nut.union(hub)
    if n["twist"]:
        nut = nut.rotate((0, 0, 0), (0, 1, 0), n["twist"])
    nut = nut.cut(_ycyl(b["thread_d"] / 2 + 0.05, -1, n["top"] + 1))
    return nut.translate((bx, y0, 0))


def clamp_parts(size: str, gap: float = SEAT_GAP, **over) -> dict:
    """The clamp's pieces in the clamp frame: two half rings, hinge link, two hinge pins, pivot pin, swing bolt,
    washer and wing nut. `over` replaces entries of CLAMP[size] for this call only (a CAD-true variant, issue 48)."""
    if over:
        saved = CLAMP[size]
        CLAMP[size] = dict(saved, **over)
        try:
            return clamp_parts(size, gap)
        finally:
            CLAMP[size] = saved
    c = CLAMP[size]
    up = _half_ring(size, gap)
    h = c["hinge"]
    bx, by = c["pivot"]
    parts = {"half_ring_nut_side": up, "half_ring_pivot_side": up.mirror("XZ"), "hinge_link": _link(size),
             "hinge_pin_a": _pin(size, h["x"], h["y"]), "hinge_pin_b": _pin(size, h["x"], -h["y"]),
             "pivot_pin": _pin(size, bx, by), "swing_bolt": _swing_bolt(size), "washer": _washer(size),
             "wing_nut": _wing_nut(size)}
    return {k: v.rotate((0, 0, 0), (0, 0, 1), -90) for k, v in parts.items()}


def clamp(size: str, wall: float | None = None, gap: float = SEAT_GAP, **over):
    """The whole clamp as one compound in the clamp frame (`wall` is ignored; kept for older callers; `over` as in
    clamp_parts)."""
    sol = []
    for wp in clamp_parts(size, gap, **over).values():
        sol += list(wp.solids().vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(sol)])


def clamp_datums(size: str) -> dict:
    c = CLAMP[size]
    bx, _ = c["pivot"]
    y_nut = c["ear_top"][1] + c["washer"]["t"]
    return {"joint_plane": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
            "wing_nut": dict(origin=(y_nut + c["nut"]["hub_h"], -bx, 0.0), normal=(1, 0, 0),
                             note="top of the wing nut's hub on the swing-bolt axis; the bolt runs along +x"),
            "hinge": dict(origin=(0.0, -c["hinge"]["x"], 0.0), normal=(0, 0, 1), note="hinge link center, pins along z")}


def clamp_contact(size: str, gap: float = JOINT_GAP) -> dict:
    """Flank against the flange taper for faces `gap` apart (positive clearance = no overlap)."""
    c = CLAMP[size]
    R = SIZES[size]["od"] / 2
    zl, zb = flank(size)
    k = math.tan(math.radians(FLANK_DEG))
    taper = lambda r: gap / 2 + RIM + (R - r) * _TAN          # noqa: E731
    return dict(flank_deg=FLANK_DEG, seat_gap=SEAT_GAP, lip_r=c["lip_r"], bot_r=c["bot_r"], z_lip=zl, z_bot=zb,
                clear_at_lip=zl - taper(c["lip_r"]),
                clear_at_flange_corner=(zl - (R - c["lip_r"]) * k) - taper(R),
                bottom_clear_of_flange_od=c["bot_r"] - R, lesker_lip_flank_z=LESKER_LIP_FLANK_Z.get(size))


# ---------------------------------------------------------------------------------------------------------------
def tee(size: str, a: float, tube_od: float, tube_id: float):
    """Equal tee: run along z (faces at z = +/-a), branch along -y (face at y = -a); ring-style flanges with the
    tube ends in their sockets."""
    g = RING_STYLE[size]
    t_end = a - PLATE_T + g["socket_depth"]
    body = _tube(tube_od / 2, 0, -t_end, t_end).union(cq.Workplane("XZ").circle(tube_od / 2).extrude(t_end))
    body = body.cut(_tube(tube_id / 2, 0, -t_end - 1, t_end + 1)).cut(cq.Workplane("XZ").circle(tube_id / 2).extrude(t_end + 1))
    for rot in (None, 180, 90):
        f = ring_style(size).translate((0, 0, a))
        if rot is not None:
            f = f.rotate((0, 0, 0), (1, 0, 0), rot)
        body = body.union(f)
    return body


def nipple(size_a: str, size_b: str, length: float, tube_od: float, bore: float):
    """Generic straight nipple along z with integral flanges: size_a face at z = 0 (body toward +z), size_b face at
    z = length. Lesker's reducers use their measured plates in their own build.py."""
    fa = flange(size_a, bore=bore, tube_od=tube_od).rotate((0, 0, 0), (1, 0, 0), 180)
    fb = flange(size_b, bore=bore, tube_od=tube_od).translate((0, 0, length))
    da, db = depth(size_a, tube_od), depth(size_b, tube_od)
    return fa.union(fb).union(_tube(tube_od / 2, bore / 2, da - 0.01, length - db + 0.01))
