"""Kurt J. Lesker QF-SSC-ALM: CLAMP, SINGLE CLAW FOR QF63-100, 4 REQ, METRIC BOLT M8.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and
measured in /tmp; never committed or rendered) and checked against Lesker's spec table (M8 bolt). The claw is an
aluminum block 16.891 wide: a heel that stands on the ISO-F face, a body the M8 bolt passes through, and a nose that
presses into the groove in the back face of the ISO-K flange (reconstruction 11 measured it on F0450XQF63: r 40.005 to
44.983, 2.032 deep), with a notch that clears the K flange's rim. Lesker draws a 1.375 in. long bolt (34.925 under
the head, hex 12.548 across flats), a 1.016 washer, and the claw with its nose seated and its heel 0.23 off the F
face for the 3.914 web of QF63-SAVR.
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own model.
Frame: the joint's, with the ISO-F face at z = 0 and the bolt axis at x = 0; the claw reaches toward -x (the flange
center), +x is radially outward.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF-SSC-ALM"

# Lesker's outline (x inward from the heel's outer face, y up from the claw's underside; heel bottom at y = -3.048)
OUTLINE = [(0.0, -3.048), (4.445, -3.048), (4.445, 0.0), (16.256, 0.0), (16.256, 12.573), (19.812, 12.573),
           (19.812, 10.541), (23.876, 10.541), (23.876, 14.350)]
NOSE_ARC = ((17.526, 14.351), 6.350)        # nose top round (center, radius)
HEEL_ARC = ((3.048, 17.653), 3.048)         # heel top round
TOP_Y = 20.701
WIDTH = 16.891
BOLT_X = 9.073                              # bolt axis from the heel's outer face
NOSE_DROP = 10.541 + 3.048                  # heel underside to nose underside, 13.589
NOTCH_STEP = 12.573 - 10.541                # nose underside to the notch roof, 2.032 (= the K groove depth)
K_GROOVE = dict(r_in=40.005, r_out=44.983, depth=2.032, corner=0.38)   # ISO63-K back-face groove and its corner
                                                            # chamfers (F0450XQF63, reconstruction 11)
F_BC = 110.0                                # ISO63-F bolt circle (ISO 1609; the M8 tapped holes)
BOLT = dict(d=7.96, tip_y=-13.208, tip_chamfer=0.68, head_af=12.548, head_h=5.715, head_y=21.717,
            washer_od=16.22, washer_id=8.4, washer_t=1.016)
SCREW_L = BOLT["head_y"] - BOLT["tip_y"]    # 34.925 under the head (Lesker's bolt; its bolted kit HBKM8X30-4 is 30)
HOLE_D = 8.4                                # clearance hole for the M8 bolt (rule: ISO 273 fine)
TAP_D = 6.8                                 # the bolt below the F face is drawn at the tap drill (the face is drilled)
DATUMS = dict(f_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                          note="tapped ISO-F face; bolt axis at x = 0, the claw reaches toward -x (flange center)"))


def groove_z(gap: float, k_t: float) -> float:
    """Height above the ISO-F face of the K flange's back-face groove floor, where the nose seats."""
    return gap + k_t - K_GROOVE["depth"]


def seat(f_bc: float = F_BC) -> tuple:
    """(radial shift of the claw, height of the nose above the groove floor). The nose is straight and 16.891
    wide but the groove is curved, so the nose spans r 40.20 (tip, centerline) to 45.06 (outer corners at the side
    faces) against a groove 40.005 to 44.983 whose floor corners are chamfered 0.38: it cannot sit on the floor.
    The claw shifts inward within its bolt-hole play (8.4 hole, 7.96 bolt) until it rests on both chamfers."""
    import math
    gi, go, c = K_GROOVE["r_in"], K_GROOVE["r_out"], K_GROOVE["corner"]
    rb, hw = f_bc / 2, WIDTH / 2
    h_in = lambda s: (gi + c) - (rb - (23.876 - BOLT_X) + s)                                # noqa: E731
    h_out = lambda s: math.hypot(rb - (19.812 - BOLT_X) + s, hw) - (go - c)                 # noqa: E731
    lo, hi = -(HOLE_D - BOLT["d"]) / 2, (HOLE_D - BOLT["d"]) / 2
    for _ in range(60):                       # h_in falls and h_out rises with s: balance them
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if h_in(mid) > h_out(mid) else (lo, mid)
    s = (lo + hi) / 2
    return s, max(h_in(s), h_out(s), 0.0)


def lift(gap: float = 8.0, k_t: float = 11.938) -> float:
    """How far the heel stands off the F face when the nose rests in the groove (0.56 for the 3.914 ISO63 web;
    Lesker's assembly draws 0.23, the nose on the groove floor through the corner chamfers)."""
    return groove_z(gap, k_t) + seat()[1] - NOSE_DROP


def engagement(gap: float = 8.0, k_t: float = 11.938) -> float:
    """M8 thread engaged in the ISO-F face, mm."""
    return SCREW_L - (BOLT["head_y"] + 3.048 + lift(gap, k_t))


def fit(gap: float = 8.0, k_t: float = 11.938, reach: float = 7.5, f_bc: float = 110.0) -> dict:
    """Clearances of the seated claw: notch wall to the K rim, nose to the groove walls (radii)."""
    r_bolt = f_bc / 2
    import math
    sh, h = seat(f_bc)
    r_tip, r_out = r_bolt - (23.876 - BOLT_X) + sh, math.hypot(r_bolt - (19.812 - BOLT_X) + sh, WIDTH / 2)
    return dict(lift=lift(gap, k_t), engagement=engagement(gap, k_t), radial_shift=sh, nose_above_floor=h,
                rim_clear=reach - (16.256 - BOLT_X) + sh, nose_r=(r_tip, r_out),
                nose_clear_in=r_tip - K_GROOVE["r_in"], nose_clear_out=K_GROOVE["r_out"] - r_out)


def _lesker_parts(lesker_step: bool = False) -> dict:
    """Claw, washer and bolt in Lesker's frame (x inward, y up, z across the width). lesker_step: as Lesker's STEP
    draws them (bolt 8.001, washer 16.312, the claw's hole closed onto the bolt)."""
    import math
    (cx, cy), r = NOSE_ARC
    (hx, hy), hr = HEEL_ARC
    wp = cq.Workplane("XY").workplane(offset=-WIDTH / 2).polyline(OUTLINE)
    wp = wp.threePointArc((cx + r * math.cos(math.radians(45)), cy + r * math.sin(math.radians(45))), (cx, TOP_Y))
    wp = wp.lineTo(hx, TOP_Y).threePointArc((hx - hr * math.cos(math.radians(45)), hy + hr * math.sin(math.radians(45))),
                                            (0.0, hy)).close()
    claw = wp.extrude(WIDTH)
    ycyl = lambda rad, y0, y1: cq.Workplane("XY").newObject(   # noqa: E731
        [cq.Solid.makeCylinder(rad, y1 - y0, cq.Vector(BOLT_X, y0, 0), cq.Vector(0, 1, 0))])
    b = dict(BOLT, **(dict(d=8.001, washer_od=16.312) if lesker_step else {}))
    claw = claw.cut(ycyl((b["d"] if lesker_step else HOLE_D) / 2, -5, TOP_Y + 5))
    washer = ycyl(b["washer_od"] / 2, TOP_Y, TOP_Y + b["washer_t"]).cut(ycyl(b["washer_id"] / 2, TOP_Y - 1, TOP_Y + 3))
    head = (cq.Workplane("XZ", origin=(BOLT_X, b["head_y"], 0)).polygon(6, b["head_af"] / math.cos(math.radians(30)))
            .extrude(-b["head_h"]))
    y_top, rf = b["head_y"] + b["head_h"], b["head_af"] / 2
    rb = rf + 1.0 / math.tan(math.radians(15))                     # 15 deg corner chamfer down to the flats circle
    env = (cq.Workplane("XY").polyline([(BOLT_X, b["head_y"] - 1), (BOLT_X + rb, b["head_y"] - 1),
                                        (BOLT_X + rb, y_top - 1.0), (BOLT_X + rf, y_top), (BOLT_X, y_top)]).close()
           .revolve(360, (BOLT_X, 0, 0), (BOLT_X, 1, 0)))
    head = head.intersect(env)
    ch = b["tip_chamfer"]
    shank = ycyl(b["d"] / 2, b["tip_y"] + ch, b["head_y"] + 0.01).union(cq.Workplane("XY").newObject(
        [cq.Solid.makeCone(b["d"] / 2 - ch, b["d"] / 2, ch, cq.Vector(BOLT_X, b["tip_y"], 0), cq.Vector(0, 1, 0))]))
    return dict(claw=claw, washer=washer, bolt=head.union(shank))


def own_parts(gap: float = 8.0, k_t: float = 11.938, reach: float = 7.5, lesker_step: bool = False) -> dict:
    """Claw, washer and bolt in the joint frame, the nose seated on the K groove floor for faces `gap` apart.
    lesker_step: as Lesker's STEP draws them, for the fidelity check only: the claw centered on the bolt, the bolt
    8.001 and full size below the F face, the washer 16.312, all one solid."""
    dz = 3.048 + lift(gap, k_t)
    sh = 0.0 if lesker_step else seat()[0]
    out = {}
    for k, w in _lesker_parts(lesker_step).items():
        dx = BOLT_X + (sh if k == "claw" else 0.0)            # the claw sits off the bolt axis within its hole
        w = w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180).translate((dx, 0, dz))
        if k == "bolt" and not lesker_step:   # below the F face the thread is drawn at the tap drill (drilled face)
            below = cq.Workplane("XY").box(40, 40, 40).translate((0, 0, -20))
            w = w.cut(below).union(w.intersect(below).intersect(
                cq.Workplane("XY").circle(TAP_D / 2 - 0.01).extrude(-40)))
        out[k] = w
    return out


def reconstruction(gap: float = 8.0, k_t: float = 11.938, reach: float = 7.5, lesker_step: bool = False) -> cq.Workplane:
    """Claw for a joint whose ISO-K face sits `gap` above the ISO-F face (k_t thick K flange); `reach` (the ISO-F
    bolt circle radius minus the K flange radius) is only checked, in fit()."""
    sol = []
    parts = own_parts(gap, k_t, reach, lesker_step)
    if lesker_step:
        return parts["claw"].union(parts["washer"]).union(parts["bolt"])
    for w in parts.values():
        sol += list(w.solids().vals())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(sol)])


def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: Lesker's STEP from cad/vendor-cache/ when
    part.yaml lists it and the hash matches, otherwise the reconstruction ("drawing"). Options (kw) always use the
    reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 3), "cm3", fit(3.914), fit(8.0))
