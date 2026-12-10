"""ISO-KF (ISO 2861) flange, centering ring and clamp geometry shared by the Kurt J. Lesker KF parts.

Frame of a flange: axis z, the sealing face at z = 0, the flange body toward -z. A joint is two faces
GAP apart (the centering ring's metal ring sets the gap), with the ring and the clamp centered on the
joint plane. Sources (see each part.yaml): flange OD from Lesker's product pages (KF40 2.16 in.,
KF50 2.95 in.); rim, 15-degree taper, hub and the centering-ring groove measured from Accu-Glass's
own KF40 STEP files (112056 PHTL-K40-1 and 100201 9D-K40, cached 2026-12-10); KF50 values scaled from
KF40 where the standard keeps them the same (rim, taper, gap) and assumed where it does not (groove).
"""
from __future__ import annotations

import math

import cadquery as cq

TAPER = 15.0          # degrees between the clamping taper and the face plane (ISO 2861; measured 14-15.5 on the Accu-Glass STEP)
RIM = 3.0             # cylindrical rim at the flange OD, mm (measured on the Accu-Glass STEP)
GAP = 4.0             # face-to-face gap set by the centering ring's metal ring, mm (assumed from the standard ring, medium)
LIP_DEPTH = 2.5       # depth of the face groove/counterbore that takes the ring's lip (Accu-Glass 9D-K40 STEP)
# ring lip outer diameter cap: KF40 lips must enter Lesker's 41.40 mm counterbore (Figure 6C) and Vaisala's 41.2 mm
# seat as well as Accu-Glass's 42.0 mm groove (fidelity task 1 report; integration pass 2026-12-10)
LIP_OD_MAX = {"KF40": 41.0}

SIZES = {
    # od: Lesker page; hub_r: where the taper meets the tube; cb: ring-lip seat (outer, inner) diameters
    "KF40": dict(od=54.86, hub_r=19.6, cb=(42.0, 37.0), tube_od=38.1, tube_id=34.8),
    "KF50": dict(od=74.93, hub_r=27.0, cb=(52.2, 47.2), tube_od=50.8, tube_id=47.5),
}


def depth(size: str) -> float:
    """Axial thickness of a flange from its face to the end of the taper."""
    s = SIZES[size]
    return RIM + (s["od"] / 2 - s["hub_r"]) * math.tan(math.radians(TAPER))


def _revolve(pts):
    # profile points (r, z) in the XZ plane, revolved about Z
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def flange(size: str, bore: float, neck_r: float | None = None, neck_len: float = 0.0, blank: bool = False):
    """A KF flange (face at z = 0) with an optional tube neck behind it; bore = through diameter."""
    s = SIZES[size]
    R, h = s["od"] / 2, s["hub_r"]
    d = depth(size)
    pts = [(0.0 if blank else bore / 2, 0.0), (R, 0.0), (R, -RIM), (h, -d), (0.0 if blank else bore / 2, -d)]
    f = _revolve(pts)
    if neck_len > 0:
        nr = neck_r or s["tube_od"] / 2
        neck = cq.Workplane("XY").circle(nr).extrude(-neck_len).translate((0, 0, -d + 0.01))
        if not blank:
            neck = neck.cut(cq.Workplane("XY").circle(bore / 2).extrude(-neck_len - 2).translate((0, 0, -d + 1)))
        f = f.union(neck)
    cbo, cbi = s["cb"]
    if blank:      # a blank has an annular groove for the ring lip (Accu-Glass 9D-K40 STEP)
        f = f.cut(cq.Workplane("XY").circle(cbo / 2).circle(cbi / 2).extrude(-LIP_DEPTH).translate((0, 0, 0.01)))
    else:          # a tube flange has a counterbore for the ring lip
        f = f.cut(cq.Workplane("XY").circle(cbo / 2).extrude(-LIP_DEPTH).translate((0, 0, 0.01)))
    return f


def ring(size: str):
    """Centering ring centered on the joint plane z = 0: stainless metal ring with lips into both
    flanges' seats, and the fluoroelastomer O-ring compressed to the gap (drawn as its compressed band)."""
    s = SIZES[size]
    cbo, cbi = s["cb"]
    lip_o, lip_i = min(cbo - 0.3, LIP_OD_MAX.get(size, cbo)), cbi + 0.4
    lip_len = GAP + 2 * (LIP_DEPTH - 0.3)
    metal = cq.Workplane("XY").circle(lip_o / 2).circle(lip_i / 2).extrude(lip_len).translate((0, 0, -lip_len / 2))
    band_o = cbo + 3.0
    band = cq.Workplane("XY").circle(band_o / 2).circle(lip_i / 2).extrude(GAP - 0.4).translate((0, 0, -(GAP - 0.4) / 2))
    oring_i, oring_o = band_o, min(band_o + 7.6, s["od"] - 3.0)
    oring = cq.Workplane("XY").circle(oring_o / 2).circle(oring_i / 2).extrude(GAP).translate((0, 0, -GAP / 2))
    return metal.union(band), oring


def clamp(size: str, wall: float = 7.0):
    """Hinged clamp centered on the joint plane: a ring with an internal 15-degree V groove that bears
    on both flanges' tapers, a hinge boss on -y and a wing-nut screw lug on +y."""
    s = SIZES[size]
    R, h = s["od"] / 2, s["hub_r"]
    d = depth(size)
    half = GAP / 2 + d                       # half the stack width at the hub
    r_in = h + 1.0                           # clamp lip radius (clears the hub)
    ro = R + wall
    z_in = GAP / 2 + RIM + (R + 0.25 - r_in) * math.tan(math.radians(TAPER))
    pts = [(r_in, -half - 1.2), (ro, -half - 1.2), (ro, half + 1.2), (r_in, half + 1.2), (r_in, z_in),
           (R + 0.25, GAP / 2 + RIM), (R + 0.25, -(GAP / 2 + RIM)), (r_in, -z_in)]
    body = _revolve(pts)
    w = 2 * half + 2.4
    hinge = cq.Workplane("XY").box(12.0, 10.0, w).translate((0, -(ro + 3.0), 0))
    hinge = hinge.union(cq.Workplane("XY").circle(3.0).extrude(w + 2).translate((0, -(ro + 5.0), -w / 2 - 1)))
    lug = cq.Workplane("XY").box(16.0, 14.0, w).translate((0, ro + 5.0, 0))
    screw = cq.Workplane("XZ").circle(3.0).extrude(-22.0).translate((0, ro + 2.0, 0))
    wing = cq.Workplane("XY").box(26.0, 6.0, 3.0).translate((0, ro + 24.0, 0)).union(
        cq.Workplane("XZ").circle(5.0).extrude(-8.0).translate((0, ro + 20.0, 0)))
    return body.union(hinge).union(lug).union(screw).union(wing)


def tee(size: str, a: float, tube_od: float, tube_id: float):
    """Equal tee: run along z (faces at z = +/-a), branch along -y (face at y = -a); center at the origin."""
    d = depth(size)
    out = None
    for rot in (None, 180, 90):          # +z arm, -z arm (180 about x), -y arm (+90 about x)
        arm = flange(size, bore=tube_id).translate((0, 0, a))
        arm = arm.union(cq.Workplane("XY").circle(tube_od / 2).extrude(a - d + 0.5))
        if rot is not None:
            arm = arm.rotate((0, 0, 0), (1, 0, 0), rot)
        out = arm if out is None else out.union(arm)
    out = out.cut(cq.Workplane("XY").circle(tube_id / 2).extrude(2 * a + 2).translate((0, 0, -a - 1)))
    out = out.cut(cq.Workplane("XY").circle(tube_id / 2).extrude(a + 1).rotate((0, 0, 0), (1, 0, 0), 90))
    return out


def nipple(size_a: str, size_b: str, length: float, tube_od: float, bore: float):
    """Straight (reducing) nipple along z: size_a face at z = 0 (body toward +z), size_b face at z = length."""
    fa = flange(size_a, bore=bore).rotate((0, 0, 0), (1, 0, 0), 180)
    fb = flange(size_b, bore=bore).translate((0, 0, length))
    tube = cq.Workplane("XY").circle(tube_od / 2).extrude(length - depth(size_a) - depth(size_b) + 1.0) \
        .translate((0, 0, depth(size_a) - 0.5))
    out = fa.union(fb).union(tube)
    return out.cut(cq.Workplane("XY").circle(bore / 2).extrude(length + 2).translate((0, 0, -1)))
