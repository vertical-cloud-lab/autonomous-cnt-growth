"""Exhaust and vacuum line of the growth module from library parts (cad/library/), every joint made up.

Called once from model.py's build() after groups/cell.py. Returns the parts (same dict format as model.part())
and the positions the rest of the model needs. Coordinates as in model.py: mm, origin at the cross center,
+X along the gas flow, -Y toward the robot, +Z up.

Line, in flow order (all Kurt J. Lesker unless named):
- cross +X port (DN63CF; its gasket and bolts are in groups/cell.py) -> F0450XQF40 CF-to-KF40 adapter
- KF40 joint -> QF40-150-6X KF40 6-way cross, whose ports carry:
    +Z  KJL275808 convection gauge (KF40)
    -Y  Vaisala 225220SP NW40 flange and DMT153 dew-point transmitter (G1/2, copper ring 221524SP)
    -Z  QF40-150-SB blank (reserved for the capacitance manometer option, G45)
    +Y  vent branch: QF40XQF25, ASVQF25-24DC 24 V vent valve (side port in, axial port down), QF40XQF25,
        CV0150SVQF check valve (flow down) to the building exhaust (hose not modeled)
    +X  C41411000 KF40 pneumatic angle valve (side port in, axial port down; pilot solenoid SE024D3XX on the deck)
- QF40XQF25 -> MH-QF-B24 24 in. KF25 hydroformed bellows down through the deck hole, bowed toward +Y to take up
  its extra length -> QF25XQF16 -> Agilent IDP-3 (IDP3B01) NW16 inlet; the pump stands on the shelf.
Every KF joint has a stainless centering ring with FKM O-ring (QFxx-...-SRV) and a cast aluminum clamp
(QFxx-...-C); the 4 mm face gap is set by the ring (cad/library/standards/vacuum_flanges.py).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

LIB = Path(__file__).resolve().parents[4] / "cad" / "library"
sys.path.insert(0, str(LIB / "standards"))
import vacuum_flanges as V  # noqa: E402
from libload import get, place  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cell import kf_joint  # noqa: E402  (shared KF joint helper)

KJL = "kurt-j-lesker"
F0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
G = V.KF_GAP
PUMP_X = 310.0          # pump centerline: 10 mm from the frame leg at x = 390 (agent-proposed)
SOLENOID_AT = (310.0, 120.0)   # pilot solenoid on the deck (agent-proposed)
BOW_Z = (-300.0, -630.0)       # the bellows runs straight through the deck, bows toward +Y between these heights
                               #   (build() starts the bow 10 mm under the deck: z_deck moved to -300 at integration)


def _compound(wps) -> cq.Workplane:
    solids = [s for w in wps for s in w.solids().vals()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def _part(wp, material, color, bom, step, explode=(0, 0, 0), opacity=1.0):
    return dict(shape=wp, material=material, color=color, opacity=opacity, bom=bom, step=step, explode=explode)


def _add(a, b, s=1.0):
    return tuple(x + s * y for x, y in zip(a, b))


def bellows_path(top, bottom, length, bow_z=BOW_Z, n=40):
    """Centerline for the hose from `top` (flange face, hose below) to `bottom`: straight down to bow_z[0], a
    half-sine bow toward +Y down to bow_z[1] (x moving linearly from top to bottom), then straight to the
    bottom face. The bow's amplitude is solved so the centerline is as long as the hose."""
    (x0, y0, z0), (x1, y1, z1) = top, bottom
    za, zb = bow_z

    def pts(A):
        out = [(x0, y0, z0), (x0, y0, z0 - 40.0), (x0, y0, za)]
        for i in range(1, n):      # zero slope at both ends of the bow, so the centerline has no kink
            t = i / n
            out.append((x0 + (x1 - x0) * (t - math.sin(2 * math.pi * t) / (2 * math.pi)),
                        y0 + A * math.sin(math.pi * t) ** 2, za + (zb - za) * t))
        out += [(x1, y1, zb), (x1, y1, z1 + 40.0), (x1, y1, z1)]
        return out

    def plen(p):
        return sum(math.dist(a, b) for a, b in zip(p, p[1:]))

    lo, hi = 0.0, 400.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if plen(pts(mid)) < length else (lo, mid)
    p = pts((lo + hi) / 2)
    return p, (lo + hi) / 2, plen(p)


def min_bend_radius(p) -> float:
    """Smallest radius of the circle through three consecutive centerline points."""
    r = 1e9
    for a, b, c in zip(p, p[1:], p[2:]):
        ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
        v1 = [b[i] - a[i] for i in range(3)]
        v2 = [c[i] - a[i] for i in range(3)]
        cr = [v1[1] * v2[2] - v1[2] * v2[1], v1[2] * v2[0] - v1[0] * v2[2], v1[0] * v2[1] - v1[1] * v2[0]]
        area2 = math.sqrt(sum(x * x for x in cr))
        if area2 > 1e-9:
            r = min(r, ab * bc * ca / (2 * area2))
    return r


_CACHE: dict = {}


def build(p, cell_info: dict) -> tuple[dict, dict]:
    """Hardware of the exhaust line. cell_info: from groups/cell.py (x_exhaust_face). Cached per parameters."""
    key = (repr(p), cell_info["x_exhaust_face"])
    if key not in _CACHE:
        _CACHE[key] = _build(p, cell_info)
    P, info = _CACHE[key]
    return dict(P), dict(info)


def _build(p, cell_info: dict) -> tuple[dict, dict]:
    P, info = {}, {}
    hw = {"hw_exhaust_kf": [], "hw_vent_kf": [], "hw_drop_kf": []}
    xc = cell_info["x_exhaust_face"]

    # CF-to-KF40 adapter on the cross's +X port (gasket and bolts: groups/cell.py hw_ports)
    ad = get(KJL, "F0450XQF40")
    P["exhaust_adapter"] = _part(place(ad.build()[0], ad.DATUMS["cf_face"], at=(xc, 0, 0), normal=(-1, 0, 0),
                                       xref=(0, 0, 1)), "stainless 304", "#a9b6c2", "G21", 10, explode=(160, 0, 0))
    x1 = xc + ad.A                                             # adapter's KF40 face
    hw["hw_exhaust_kf"] += kf_joint("KF40", (x1 + G / 2, 0, 0), (1, 0, 0), (0, -1, 0))

    # KF40 6-way cross
    x6 = get(KJL, "QF40-150-6X")
    a6 = x6.A
    X6 = x1 + G + a6
    P["exhaust_cross"] = _part(place(x6.build()[0], x6.DATUMS["port_-x"], at=(x1 + G, 0, 0), normal=(-1, 0, 0),
                                     xref=(0, 0, 1)), "stainless 304", "#b8c4ce", "G22", 15, explode=(240, 0, 0))
    info["x_exhaust_cross"] = X6

    # +Z: convection gauge
    g = get(KJL, "KJL275808")
    hw["hw_exhaust_kf"] += kf_joint("KF40", (X6, 0, a6 + G / 2), (0, 0, 1), (-1, 0, 0))   # wing nut toward the cell
    P["pressure_gauge"] = _part(place(g.build()[0], g.DATUMS["kf_face"], at=(X6, 0, a6 + G), normal=(0, 0, -1)),
                                None, "#2f4f6f", "G43", 15, explode=(240, 0, 180))

    # -Z: blank (port reserved for the capacitance manometer option)
    b = get(KJL, "QF40-150-SB")
    hw["hw_exhaust_kf"] += kf_joint("KF40", (X6, 0, -a6 - G / 2), (0, 0, -1), (-1, 0, 0))
    P["exhaust_blank"] = _part(place(b.build()[0], b.DATUMS["face"], at=(X6, 0, -a6 - G), normal=(0, 0, 1)),
                               "stainless 304", "#8fa0ae", "G113", 15, explode=(240, 0, -160))

    # -Y: hygrometer on Vaisala's NW40 flange
    hf = get("vaisala", "225220SP")
    hm = get("vaisala", "DMT153A2AA1A1A0A0N")
    hw["hw_exhaust_kf"] += kf_joint("KF40", (X6, -a6 - G / 2, 0), (0, -1, 0), (0, 0, -1))
    y_f = -a6 - G                                              # flange's KF40 face
    P["hygrometer_flange"] = _part(place(hf.build()[0], hf.DATUMS["kf_face"], at=(X6, y_f, 0), normal=(0, 1, 0)),
                                   "stainless 316", "#a9b6c2", "G119", 15, explode=(240, -200, 0))
    y_t = y_f - hf.OAL                                         # G1/2 mounting face
    ring = (cq.Workplane("XZ").circle(14.0).circle(10.5).extrude(hm.SEAL_T).translate((X6, y_t, 0)))   # 221524SP
    dmt = place(hm.build()[0], hm.DATUMS["seal_face"], at=(X6, y_t - hm.SEAL_T, 0), normal=(0, 1, 0))
    P["hygrometer"] = _part(_compound([dmt, ring]), None, "#3f6f4f", "G44; G120", 15, explode=(240, -280, 0))
    info["hygrometer_tip_y"] = y_t - hm.SEAL_T + hm.INSERT

    # +Y: vent branch to the building exhaust
    r = get(KJL, "QF40XQF25")
    hw["hw_vent_kf"] += kf_joint("KF40", (X6, a6 + G / 2, 0), (0, 1, 0), (1, 0, 0))
    P["vent_reducer"] = _part(place(r.build()[0], r.DATUMS["large_face"], at=(X6, a6 + G, 0), normal=(0, -1, 0)),
                              "stainless 304", "#b8c4ce", "G47", 15, explode=(0, 200, 0))
    y_s = a6 + G + r.L                                         # reducer's KF25 face
    hw["hw_vent_kf"] += kf_joint("KF25", (X6, y_s + G / 2, 0), (0, 1, 0), (1, 0, 0))
    av = get(KJL, "ASVQF25-24DC")
    P["vent_valve"] = _part(place(av.build()[0], av.DATUMS["port_side"], at=(X6, y_s + G, 0), normal=(0, -1, 0),
                                  xref=(1, 0, 0)), "stainless 304", "#6c757d", "G42", 15, explode=(0, 260, 0))
    y_v = y_s + G + av.A                                       # vent valve axis
    z_v = -av.A                                                # its axial (outlet) face, pointing down
    hw["hw_vent_kf"] += kf_joint("KF25", (X6, y_v, z_v - G / 2), (0, 0, -1), (1, 0, 0))
    P["vent_reducer_2"] = _part(place(r.build()[0], r.DATUMS["small_face"], at=(X6, y_v, z_v - G), normal=(0, 0, 1)),
                                "stainless 304", "#b8c4ce", "G47", 15, explode=(0, 260, -100))
    z_r = z_v - G - r.L                                        # its KF40 face, pointing down
    hw["hw_vent_kf"] += kf_joint("KF40", (X6, y_v, z_r - G / 2), (0, 0, -1), (1, 0, 0))
    cv = get(KJL, "CV0150SVQF")
    P["vent_check_valve"] = _part(place(cv.build()[0], cv.DATUMS["inlet_face"], at=(X6, y_v, z_r - G), normal=(0, 0, 1)),
                                  "stainless 304", "#7f8c99", "G112", 15, explode=(0, 260, -180))
    info["vent_outlet"] = (X6, y_v, z_r - G - cv.L)

    # +X: pump isolation valve (angle valve), its axial port down
    vv = get(KJL, "C41411000")
    x_p = X6 + a6
    hw["hw_drop_kf"] += kf_joint("KF40", (x_p + G / 2, 0, 0), (1, 0, 0), (0, -1, 0))
    P["pump_valve"] = _part(place(vv.build()[0], vv.DATUMS["port_side"], at=(x_p + G, 0, 0), normal=(-1, 0, 0),
                                  xref=(0, -1, 0)), "aluminum", "#7f8c99", "G39", 15, explode=(300, 0, 120))
    x_d = x_p + G + vv.A                                       # drop axis
    z_d = -vv.A                                                # valve's axial face, pointing down
    info["x_drop"] = x_d
    sol = get(KJL, "SE024D3XX")
    P["pump_valve_solenoid"] = _part(place(sol.build()[0], sol.DATUMS["base"], at=(*SOLENOID_AT, p.z_deck),
                                           normal=(0, 0, -1)), "aluminum", "#5a6570", "G41", 15, explode=(0, 0, 120))

    # drop: KF40 to KF25 reducer, bellows, KF25 to KF16 reducer, pump inlet
    hw["hw_drop_kf"] += kf_joint("KF40", (x_d, 0, z_d - G / 2), (0, 0, -1), (0, 1, 0))
    P["drop_reducer"] = _part(place(r.build()[0], r.DATUMS["large_face"], at=(x_d, 0, z_d - G), normal=(0, 0, 1)),
                              "stainless 304", "#b8c4ce", "G47", 15, explode=(300, 0, 0))
    z_top = z_d - G - r.L - G                                  # bellows' upper KF25 face
    hw["hw_drop_kf"] += kf_joint("KF25", (x_d, 0, z_top + G / 2), (0, 0, -1), (0, 1, 0))

    pump = get("agilent", "IDP3B01")
    z_shelf = p.shelf_z + 6.35
    ix, iy = pump.INLET
    at_pump = (PUMP_X, iy, z_shelf)                             # turned 180 deg: inlet on y = 0, exhaust end toward +Y
    pw = place(pump.build()[0], dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0]), at=at_pump, normal=(0, 0, 1),
               xref=(-1, 0, 0))
    P["pump"] = _part(pw, None, "#3d5a80", "G40", 3, explode=(0, 0, -200))
    z_in = z_shelf + pump.H                                    # NW16 face
    x_in = PUMP_X - ix                                         # the inlet is on the pump's -X side (end view)
    info["pump_inlet"] = (x_in, 0.0, z_in)
    hw["hw_drop_kf"] += kf_joint("KF16", (x_in, 0, z_in + G / 2), (0, 0, 1), (0, 1, 0))
    r2 = get(KJL, "QF25XQF16")
    P["pump_reducer"] = _part(place(r2.build()[0], r2.DATUMS["small_face"], at=(x_in, 0, z_in + G), normal=(0, 0, -1)),
                              "stainless 304", "#b8c4ce", "G111", 15, explode=(0, 0, -120))
    z_bot = z_in + G + r2.L + G                                # bellows' lower KF25 face
    hw["hw_drop_kf"] += kf_joint("KF25", (x_in, 0, z_bot - G / 2), (0, 0, 1), (0, 1, 0))

    bl = get(KJL, "MH-QF-B24")
    bow = (p.z_deck - p.deck_t - 10.0, BOW_Z[1])               # straight through the deck, bow below it
    path, amp, plen = bellows_path((x_d, 0, z_top), (x_in, 0, z_bot), bl.L, bow_z=bow)
    P["exhaust_line"] = _part(bl.build(path=path)[0], "stainless 304", "#b8c4ce", "G23", 15, explode=(360, 0, 0))
    fine, _, _ = bellows_path((x_d, 0, z_top), (x_in, 0, z_bot), bl.L, bow_z=bow, n=240)
    info["bellows"] = dict(length=round(plen, 1), rated=bl.L, bow_mm=round(amp, 1),
                           min_bend_r=round(min_bend_radius(fine), 1), limit=bl.MIN_BEND_R,
                           drop=round(z_top - z_bot, 1), offset=round(x_d - x_in, 1))

    boms = {"hw_exhaust_kf": "G49; G114", "hw_vent_kf": "G49; G114; G115; G116", "hw_drop_kf": "G49; G114; G115; G116; G117; G118"}
    for k, v in hw.items():
        P[k] = _part(_compound(v), "stainless 304", "#9fb0bf", boms[k], 15)
    return P, info
