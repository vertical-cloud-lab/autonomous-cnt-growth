"""Panasonic HL-G103-S-J laser displacement sensor (HL-G1 high-function type), 30 +/- 4 mm: our reconstruction and the vendor STEP.

Sources: Panasonic's 3D CAD data hl-g103-s-j.STEP (in gr_hlg1_sj_3d.zip on industry.panasonic.eu; cached,
not committed) for the 20.4 x 60 x 57 mm body, the cable corner, the two 4.5 mm mounting holes, the
emitter and receiver windows and the operator panel; Panasonic's 2D data hl-g103-s-j.dxf (same page) for
the views; the HL-G1 data sheet (ds_hlg1_en.pdf, No. CE-HLG1A-4) for the measuring range and the
optics (see part.yaml). The data sheet does not dimension the HL-G103: it points to the CAD data.

Frame: z along the laser beam, the beam leaving toward -z (down onto the target); origin at the beam
exit, the center of the emitter window on the measuring (bottom) face; the body is above, z = 0 to 57;
y along the 60 mm side, the receiver window on -y (the triangulation baseline), the display and keys on
the +y face; x across the 20.4 mm width, the mounting holes running through along x. The vendor STEP
uses the same origin with the beam along +z.

The STEP (and so this model) shows the 0.5 m cable cut short: 50 mm of cable and the connector.
"""
from __future__ import annotations

import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "panasonic" / "HL-G103-S-J" / "hl-g103-s-j.STEP"

W, Y0, Y1, HZ = 20.4, -47.5, 12.5, 57.0      # STEP: body x +/-10.2, y -47.5..12.5 (60), z 0..57; data sheet 20.4 x 60 x 57, high
CENTER, RANGE = 30.0, 4.0                     # data sheet: measurement center distance 30 mm, measuring range +/-4 mm, high
D_HOLE = 4.5                                  # data sheet / STEP: 2 x 4.5 mm through holes (metal sleeves, 0.8 N m max), high
HOLES = [(8.2, 53.2), (-43.2, 3.8)]           # STEP: (y, z), high
CH_N, CH_D = (-0.726, 0.688), 65.097          # STEP: cable-corner chamfer plane n.(y, z) = d, high
EMIT = (8.0, 5.0)                             # STEP: emitter window (x, y), oval, recessed 0.1 mm, high
RECV = (11.8, -34.4, -7.4)                    # STEP: receiver window width (x) and y span, recessed 0.1 mm, high
C0, CD = (-43.763, 52.82), (-0.726, 0.688)    # STEP: cable axis point at the boot face and direction (y, z), high


def _along(t0, t1, d):
    """A cylinder of diameter d on the cable axis from t0 to t1 (mm along the axis from the boot face)."""
    p0 = cq.Vector(0, C0[0] + CD[0] * t0, C0[1] + CD[1] * t0)
    return cq.Workplane(cq.Plane(origin=p0, xDir=(1, 0, 0), normal=(0, CD[0], CD[1]))).circle(d / 2).extrude(t1 - t0)


def own():
    body = cq.Workplane("XY").box(W, Y1 - Y0, HZ, centered=(True, False, False)).translate((0, Y0, 0))
    # chamfered corner where the cable leaves (between the bottom/back faces at -y, +z)
    big = 200.0
    ny, nz = CH_N
    cutter = (cq.Workplane(cq.Plane(origin=(0, ny * CH_D, nz * CH_D), xDir=(1, 0, 0), normal=(0, ny, nz)))
              .rect(big, big).extrude(big))
    body = body.cut(cutter)
    # two through mounting holes along x
    for (y, z) in HOLES:
        body = body.cut(cq.Workplane("YZ").workplane(offset=-W / 2 - 1).center(y, z).circle(D_HOLE / 2).extrude(W + 2))
    # windows on the measuring face (recessed 0.1 mm): emitter (oval) and receiver
    body = body.cut(cq.Workplane("XY").slot2D(EMIT[0], EMIT[1]).extrude(0.1))
    body = body.cut(cq.Workplane("XY").center(0, (RECV[1] + RECV[2]) / 2).rect(RECV[0], RECV[2] - RECV[1]).extrude(0.1))
    # operator panel on +y: display (recessed 0.1 mm) and the keys (0.1 mm proud)
    body = body.cut(cq.Workplane("XZ").workplane(offset=-Y1).center(-1.6, 27.9).rect(8.4, 27.15).extrude(0.1))
    body = body.union(cq.Workplane("XZ").workplane(offset=-Y1).center(-1.3, 10.0).circle(3.5).extrude(-0.1))
    body = body.union(cq.Workplane("XZ").workplane(offset=-Y1).center(0.0, 45.7).slot2D(12.7, 7.0).extrude(-0.1))
    # cable boot, cable stub and connector (as the vendor STEP shows them)
    p0 = cq.Vector(0, C0[0] + CD[0] * 50.0, C0[1] + CD[1] * 50.0)
    taper = (cq.Workplane(cq.Plane(origin=p0, xDir=(1, 0, 0), normal=(0, CD[0], CD[1]))).circle(4.5)
             .workplane(offset=12.0).circle(6.249).loft())
    cable = (_along(-3.0, 0.0, 11.0).union(_along(-1.0, 50.5, 6.85)).union(taper).union(_along(61.5, 77.0, 12.5))
             .union(_along(76.5, 88.5, 13.0)).union(_along(88.0, 93.0, 9.5)))      # segments overlap 0.5 mm so they fuse
    return body.union(cable)


_cache: dict = {}


def vendor():
    if not STEP.exists():
        return None
    if "v" not in _cache:
        raw = cq.importers.importStep(str(STEP))
        comp = cq.Compound.makeCompound(raw.vals())
        # maker's frame: origin at the beam exit, beam along +z, body at z < 0. Ours: 180 deg about y.
        _cache["v"] = comp.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180)
    return cq.Workplane("XY").newObject([_cache["v"]])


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


_t_end = 93.0
DATUMS = {
    "beam_exit": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
    "measuring_center": dict(origin=(0.0, 0.0, -CENTER), normal=(0, 0, -1)),
    "range_near": dict(origin=(0.0, 0.0, -(CENTER - RANGE)), normal=(0, 0, -1)),
    "range_far": dict(origin=(0.0, 0.0, -(CENTER + RANGE)), normal=(0, 0, -1)),
    "receiver_window": dict(origin=(0.0, (RECV[1] + RECV[2]) / 2, 0.0), normal=(0, 0, -1)),
    "mount_holes": dict(origin=(W / 2, HOLES[0][0], HOLES[0][1]), normal=(1, 0, 0), d=D_HOLE, length=W,
                        points=[(W / 2, y, z) for (y, z) in HOLES],
                        note="through along x; M4 screws, 0.8 N m max (metal sleeves)"),
    "mount_face_pos_x": dict(origin=(W / 2, 0.0, HZ / 2), normal=(1, 0, 0)),
    "mount_face_neg_x": dict(origin=(-W / 2, 0.0, HZ / 2), normal=(-1, 0, 0)),
    "cable_or_connector": dict(origin=(0.0, C0[0], C0[1]), normal=(0, CD[0], CD[1]),
                               connector_end=(0.0, C0[0] + CD[0] * _t_end, C0[1] + CD[1] * _t_end)),
}
