"""Transducer Techniques GSO-100 (100 g, about 1 N) precision gram load cell: our reconstruction.

The GSO body is one design for GSO-10 through GSO-1K (the maker's drawing), so GSO-1K/build.py loads this
file. No vendor CAD is published, so there is no vendor() model. How each number was found, with its
uncertainty, is in part.yaml and RECONSTRUCTION.md (multi-view fit to photos of nine units).

What the photos show, and the old model got wrong: the GSO is not a slotted beam. It is a housing
(top plate and two side walls, 0.080 in. thick: the drawing's ".080 TYP") closed by a 0.080 in. bottom
plate, around an internal element. At the load end the element's free end (the "inner block") sits in
the housing's window with a small gap on all four sides and carries the 6-32 load point; a 1/4 in.
U-notch through the top plate and one through the bottom plate give a stud or load stem access to it.
So the load is taken on the inner block's faces, 0.090 in. inside the top and bottom faces (the plate and
a 0.010 in. gap), never on the housing. At the cable end the element's fixed block is clamped by the
6-32 bolt-down screw and two No. 4-40 set screws in each of the top and bottom plates. The flexure between them is hidden by the side walls:
it is modeled as a binocular bar (two holes joined by a slot) whose webs are sized per capacity from
the published output, 1 mV/V at rated load (flexure_sizing()); the topology is inferred, not observed.

Frame: x along the 1.350 in. length from the cable end, y across the 0.900 in. width (centered; +y is
the "Transducer Techniques" label face, -y the capacity and serial label), z up the 0.630 in. height
(load axis) from the mounting face (the bottom plate). The cell bolts down through the counterbored hole
near the cable end (one 6-32 socket head cap screw, 7.5 to 9.5 in-lb, drawing).
"""
from __future__ import annotations

import cadquery as cq

IN = 25.4

# ---- dimensions (inches); source and confidence in part.yaml `dimensions` ----
L, W, H = 1.350, 0.900, 0.630      # drawing (published). Photo fits: L 1.348 +- 0.003 (10 views), W 0.899 +- 0.003 (10),
                                   # H 0.626 +- 0.003 (7; per-view scatter 0.005); older drawing H 0.625; caliper 0.62
T = 0.080                          # housing walls and bottom plate: drawing ".080 TYP"; fit 0.079 +- 0.003 (3 end views)
X_BOLT = 0.175                     # drawing: bolt-down hole from the cable end; fit 0.173 +- 0.002 (9 views)
X_LOAD = X_BOLT + 1.050            # drawing: 1.050 hole to hole -> 1.225 from the cable end; load hole fit 1.225 +- 0.004 (5)
CB_D, CB_DEPTH = 0.250, 0.120      # counterbore for the No. 6 SHCS head: fit 0.250 +- 0.004 (7 views);
                                   # depth scaled from the drawing's side view (low)
CLR_D = 0.1495                     # 6-32 clearance (No. 25 drill); drawing 0.15 to 0.16, photos 0.14 to 0.15
TAP_D = 0.138                      # 6-32 UNC-2B, modeled at the major diameter so studs do not read as interference
NOTCH_W = 0.250                    # U-notch width (1/4 in. end mill): drawing 0.25; fit 0.253 +- 0.003 (7 views)
X_NOTCH = X_LOAD + 0.012           # notch's round end: fit 1.236 +- 0.002; 0.012 +- 0.004 beyond the load hole (paired, 4 views)
SET_Y, SET_D, SET_DEPTH = 0.275, 0.112, 0.150   # No. 4-40 set screws at x = X_BOLT, top and bottom: fit y 0.276 +- 0.003,
                                                 # visible ring 0.118 +- 0.006 (9 views); depth guessed
SET_HEX = 0.050                    # No. 4-40 socket set screw hex key
PIN_Y, PIN_D, PIN_DEPTH = 0.250, 0.125, 0.40     # lock-up pin holes in the free block's end face: fit y 0.247 +- 0.002,
                                                 # dia 0.121 +- 0.003 (2 views); depth guessed
PIN_Z = 0.326                      # pin-hole height: fit 0.326 +- 0.003 (3 views, 3 units), 0.011 above mid-height
GAP = 0.010                        # gap between the inner block and the housing (photo: dark line under 0.4 mm), low
END_RECESS = 0.010                 # inner block's end face and the fixed block's panel sit about 0.25 mm in, low
X_FREE0 = 0.90                     # inner block starts here (hidden; inferred)
X_FIXED1 = 0.45                    # fixed block ends here (hidden; inferred)
FLEX_HOLE_D = 0.200                # binocular holes of the hidden flexure (inferred)
FLEX_PITCH = 0.210                 # their center spacing, the parallelogram's link length (inferred)
CABLE_D = 0.100                    # 4-conductor shielded cable: photos 2.5 to 2.7 mm
CABLE_Y, CABLE_Z = -0.160, 0.145   # cable exit through a notch in the fixed block's panel (photos), toward -y, just above the bottom plate
CABLE_STUB = 25.0                  # mm of cable drawn (the cable is 10 ft)
LABEL = dict(x0=0.03, x1=1.03, z0=0.145, z1=0.590, t=0.003)   # both long faces, photos (low to medium)
EDGE = 0.008                       # edge break on the housing and bottom plate (anodized, photos)

DIMENSIONS_IN = {k: v for k, v in dict(globals()).items() if k.isupper() and isinstance(v, float)}

# flexure sizing inputs (not inches): S1 gives 1 mV/V nominal from a bonded-foil full bridge; four active
# gauges with gauge factor 2.0 then see 500 microstrain at rated load. Alloy assumed 2024-T351.
E_AL_PA = 73.1e9
GAUGE_FACTOR, RO_MV_PER_V = 2.0, 1.0
CAPACITY_G = {"GSO-10": 10, "GSO-25": 25, "GSO-30": 30, "GSO-50": 50, "GSO-100": 100, "GSO-150": 150,
              "GSO-250": 250, "GSO-500": 500, "GSO-1K": 1000}
RINGING_HZ = {"GSO-100": 610, "GSO-1K": 2000}   # S1, for the check in flexure_sizing()


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box((x1 - x0) * IN, (y1 - y0) * IN, (z1 - z0) * IN, centered=False).translate(
        (x0 * IN, y0 * IN, z0 * IN))


def _cyl_z(d, z0, z1, x, y=0.0):
    return cq.Workplane("XY").circle(d * IN / 2).extrude((z1 - z0) * IN).translate((x * IN, y * IN, z0 * IN))


def _cyl_x(d, x0, x1, y, z):
    return cq.Workplane("YZ").circle(d * IN / 2).extrude((x1 - x0) * IN).translate((x0 * IN, y * IN, z * IN))


def _cyl_y(d, y0, y1, x, z):
    return cq.Workplane("XZ").circle(d * IN / 2).extrude(-(y1 - y0) * IN).translate((x * IN, y0 * IN, z * IN))


def _u_notch(z0, z1):
    """Slot NOTCH_W wide from the load end to a semicircle centered 0.012 in. beyond the load point."""
    slot = _box(X_NOTCH, L + 0.05, -NOTCH_W / 2, NOTCH_W / 2, z0, z1)
    return slot.union(_cyl_z(NOTCH_W, z0, z1, X_NOTCH))


def _hex_socket(x, y, z_face, down, across=SET_HEX, depth=0.045):
    """Hexagonal socket in a set screw's face (down=True: opens upward from z_face)."""
    r = across * IN / 2 / 0.8660254
    w = cq.Workplane("XY").polygon(6, 2 * r).extrude(depth * IN)
    z = (z_face - depth) if down else z_face
    return w.translate((x * IN, y * IN, z * IN))


def flexure_sizing(capacity: str = "GSO-100", moving_mass_g: float | None = None) -> dict:
    """Web thickness of the binocular flexure for a capacity, and what it implies (SI inside, inches out).

    Parallelogram bending: each of the four webs carries M = F a / 4 (a = FLEX_PITCH), so the gauge strain
    is eps = 1.5 F a / (E b t^2), with b the element's width. Solving for t at 500 microstrain gives the web.
    Stiffness from circular-notch hinges (Paros and Weisbord, k_theta = 2 E b t^2.5 / (9 pi R^0.5)),
    k = 4 k_theta / a^2; with a moving mass, the ringing frequency to compare with the maker's."""
    import math
    F = CAPACITY_G[capacity] * 9.80665e-3
    eps = RO_MV_PER_V * 1e-3 / GAUGE_FACTOR
    b = 2 * (W / 2 - T - GAP) * IN / 1000
    a = FLEX_PITCH * IN / 1000
    R = FLEX_HOLE_D / 2 * IN / 1000
    t = math.sqrt(1.5 * F * a / (E_AL_PA * b * eps))
    k = 4 * (2 * E_AL_PA * b * t ** 2.5 / (9 * math.pi * math.sqrt(R))) / a ** 2
    out = dict(web_in=t * 1000 / IN, bar_height_in=FLEX_HOLE_D + 2 * t * 1000 / IN, strain_at_ro=eps,
               k_n_per_mm=k / 1000, deflection_at_ro_mm=F / k * 1000)
    if moving_mass_g:
        out["ringing_hz"] = math.sqrt(k / (moving_mass_g / 1000)) / (2 * math.pi)
        out["ringing_hz_published"] = RINGING_HZ.get(capacity)
    return out


def parts(capacity: str = "GSO-100") -> dict[str, cq.Workplane]:
    """The cell as named solids (housing, bottom plate, element, set screws, labels, cable)."""
    e = EDGE * IN
    # housing: top plate and two side walls (an inverted U), the bottom plate closes it
    housing = _box(0, L, -W / 2, W / 2, T, H)
    if EDGE:
        housing = housing.edges().chamfer(e)
    housing = housing.cut(_box(-0.1, L + 0.1, -W / 2 + T, W / 2 - T, T - 0.01, H - T))
    bottom = _box(0, L, -W / 2, W / 2, 0, T)
    if EDGE:
        bottom = bottom.edges().chamfer(e)
    # element: fixed block (cable end), flexure (hidden, inferred), inner block (free end, load end)
    yi, zi0, zi1 = W / 2 - T, T, H - T
    fixed = _box(END_RECESS, X_FIXED1, -yi, yi, zi0, zi1)
    # binocular bar: two holes joined by a slot, webs sized for 1 mV/V at this capacity's rated load
    zc = (zi0 + zi1) / 2
    hf = flexure_sizing(capacity)["bar_height_in"]
    flex = _box(X_FIXED1, X_FREE0, -yi + GAP, yi - GAP, zc - hf / 2, zc + hf / 2)
    xm = (X_FIXED1 + X_FREE0) / 2
    for xc in (xm - FLEX_PITCH / 2, xm + FLEX_PITCH / 2):
        flex = flex.cut(_cyl_y(FLEX_HOLE_D, -yi - 0.1, yi + 0.1, xc, zc))
    flex = flex.cut(_box(xm - FLEX_PITCH / 2, xm + FLEX_PITCH / 2, -yi - 0.1, yi + 0.1, zc - 0.03, zc + 0.03))
    free = _box(X_FREE0, L - END_RECESS, -yi + GAP, yi - GAP, zi0 + GAP, zi1 - GAP)
    element = fixed.union(flex).union(free)
    # pin holes for the lock-up pins (handling and setup), in the inner block's end face
    for s in (-1, 1):
        element = element.cut(_cyl_x(PIN_D, L - END_RECESS - PIN_DEPTH, L + 0.01, s * PIN_Y, PIN_Z))
    # cable notch in the fixed block's panel, at the bottom, toward -y
    element = element.cut(_box(-0.01, 0.12, CABLE_Y - CABLE_D / 2 - 0.005, CABLE_Y + CABLE_D / 2 + 0.005,
                               T - 0.01, CABLE_Z + CABLE_D / 2 + 0.005))
    # U-notches (top plate and bottom plate) and the tapped load point through the inner block
    housing = housing.cut(_u_notch(H - T - 0.01, H + 0.01))
    bottom = bottom.cut(_u_notch(-0.01, T + 0.01))
    element = element.cut(_cyl_z(TAP_D, -0.1, H + 0.1, X_LOAD))
    # bolt-down: clearance through everything, counterbore from the top
    clr = _cyl_z(CLR_D, -0.1, H + 0.1, X_BOLT)
    cb = _cyl_z(CB_D, H - CB_DEPTH, H + 0.1, X_BOLT)
    housing, bottom, element = housing.cut(clr).cut(cb), bottom.cut(clr), element.cut(clr).cut(cb)
    # No. 4-40 set screws, top and bottom, into the fixed block: 0.002 in. below the top face, 0.030 in. above the bottom
    screws = None
    for s in (-1, 1):
        for top in (True, False):
            z0, z1 = (H - SET_DEPTH, H) if top else (0.0, SET_DEPTH)
            hole = _cyl_z(SET_D, z0 - 0.001, z1 + 0.001, X_BOLT, s * SET_Y)
            housing, bottom, element = housing.cut(hole), bottom.cut(hole), element.cut(hole)
            scr = _cyl_z(SET_D - 0.004, z0 + 0.03, z1 - 0.002, X_BOLT, s * SET_Y)
            scr = scr.cut(_hex_socket(X_BOLT, s * SET_Y, z1 - 0.002 if top else z0 + 0.03, down=top))
            screws = scr if screws is None else screws.union(scr)
    # labels (thin, on both long faces) and the cable stub
    lb = LABEL
    label_tt = _box(lb["x0"], lb["x1"], W / 2, W / 2 + lb["t"], lb["z0"], lb["z1"])
    label_cap = _box(lb["x0"], lb["x1"], -W / 2 - lb["t"], -W / 2, lb["z0"], lb["z1"])
    cable = _cyl_x(CABLE_D, -CABLE_STUB / IN, 0.10, CABLE_Y, CABLE_Z)
    return dict(housing=housing, bottom_plate=bottom, element=element, set_screws=screws,
                label_tt=label_tt, label_capacity=label_cap, cable=cable)


COLORS = dict(housing="#c9ccd1", bottom_plate="#bfc3c8", element="#aeb3b9", set_screws="#6d7178",
              label_tt="#1b1b1b", label_capacity="#1b1b1b", cable="#8a8d91")


def own(capacity: str = "GSO-100"):
    """The cell as one solid (all parts fused), in the part frame, millimeters."""
    p = parts(capacity)
    body = p["housing"]
    for k in ("bottom_plate", "element", "set_screws", "label_tt", "label_capacity", "cable"):
        body = body.union(p[k])
    return body


def vendor():
    return None      # no vendor CAD published (product, support and download pages checked 2026-12-10)


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    if source in ("auto", "vendor"):
        v = vendor()
        if v is not None:
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


def keypoints() -> dict[str, tuple[float, float, float]]:
    """Named points (mm, part frame) used to fit cameras to photos: corners and feature centers."""
    k = {}
    for xn, x in (("x0", 0.0), ("x1", L)):
        for yn, y in (("ym", -W / 2), ("yp", W / 2)):
            for zn, z in (("z0", 0.0), ("z1", H)):
                k[xn + yn + zn] = (x * IN, y * IN, z * IN)
    k.update({
        "cb_top": (X_BOLT * IN, 0.0, H * IN), "bolt_bottom": (X_BOLT * IN, 0.0, 0.0),
        "set_top_ym": (X_BOLT * IN, -SET_Y * IN, H * IN), "set_top_yp": (X_BOLT * IN, SET_Y * IN, H * IN),
        "set_bot_ym": (X_BOLT * IN, -SET_Y * IN, 0.0), "set_bot_yp": (X_BOLT * IN, SET_Y * IN, 0.0),
        "notch_top_ym": (L * IN, -NOTCH_W / 2 * IN, H * IN), "notch_top_yp": (L * IN, NOTCH_W / 2 * IN, H * IN),
        "notch_top_apex": ((X_NOTCH - NOTCH_W / 2) * IN, 0.0, H * IN),
        "notch_bot_ym": (L * IN, -NOTCH_W / 2 * IN, 0.0), "notch_bot_yp": (L * IN, NOTCH_W / 2 * IN, 0.0),
        "load_seat_top": (X_LOAD * IN, 0.0, (H - T - GAP) * IN), "load_seat_bottom": (X_LOAD * IN, 0.0, (T + GAP) * IN),
        "pin_ym": ((L - END_RECESS) * IN, -PIN_Y * IN, PIN_Z * IN), "pin_yp": ((L - END_RECESS) * IN, PIN_Y * IN, PIN_Z * IN),
        "window_ym_z0": (L * IN, (-W / 2 + T) * IN, T * IN), "window_yp_z0": (L * IN, (W / 2 - T) * IN, T * IN),
        "window_ym_z1": (L * IN, (-W / 2 + T) * IN, (H - T) * IN), "window_yp_z1": (L * IN, (W / 2 - T) * IN, (H - T) * IN),
        "cable_exit": (0.0, CABLE_Y * IN, CABLE_Z * IN),
        "label_tt_x0z0": (LABEL["x0"] * IN, W / 2 * IN, LABEL["z0"] * IN), "label_tt_x1z1": (LABEL["x1"] * IN, W / 2 * IN, LABEL["z1"] * IN),
    })
    return k


DATUMS = {
    # seat under the fixed end; the whole bottom plate is flat (the set screws do not protrude)
    "mount_face": dict(origin=(X_BOLT * IN, 0.0, 0.0), normal=(0, 0, -1)),
    # head seat of the 6-32 SHCS: the counterbore floor (was 10.16 mm in the slotted-beam model)
    "bolt_down_seat": dict(origin=(X_BOLT * IN, 0.0, (H - CB_DEPTH) * IN), normal=(0, 0, 1)),
    # where the load axis crosses the top face plane (kept for the models that stack parts on it); the
    # load is taken on load_seat_top, 0.090 in. lower (the 0.080 in. plate and the free block's 0.010 in.
    # gap), inside the 1/4 in. U-notch
    "load_point": dict(origin=(X_LOAD * IN, 0.0, H * IN), normal=(0, 0, 1)),
    "load_point_bottom": dict(origin=(X_LOAD * IN, 0.0, 0.0), normal=(0, 0, -1)),
    # the inner block's faces around the tapped hole: the only faces a stud, stem or holder may bear on
    "load_seat_top": dict(origin=(X_LOAD * IN, 0.0, (H - T - GAP) * IN), normal=(0, 0, 1)),
    "load_seat_bottom": dict(origin=(X_LOAD * IN, 0.0, (T + GAP) * IN), normal=(0, 0, -1)),
    # cable leaves the fixed block's panel along -x
    "cable_exit": dict(origin=(0.0, CABLE_Y * IN, CABLE_Z * IN), normal=(-1, 0, 0)),
    # lock-up pin axes (handling and setup only; remove the pins before loading)
    "lockup_pin_ym": dict(origin=((L - END_RECESS) * IN, -PIN_Y * IN, PIN_Z * IN), normal=(1, 0, 0)),
    "lockup_pin_yp": dict(origin=((L - END_RECESS) * IN, PIN_Y * IN, PIN_Z * IN), normal=(1, 0, 0)),
}

# largest nose that reaches load_seat_top through the U-notch without touching the housing
LOAD_NOSE_MAX_D_MM = 2 * (NOTCH_W / 2 - (X_NOTCH - X_LOAD)) * IN - 2 * 0.25   # 5.24 mm: 0.25 mm radial clearance
LOAD_NOSE_MIN_LEN_MM = (T + GAP) * IN                                     # 2.29 mm: plate plus gap
