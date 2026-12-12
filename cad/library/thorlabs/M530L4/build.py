"""Thorlabs M530L4 530 nm mounted LED (370 mW min, 1000 mA), finned heat sink, SM1 front: our reconstruction and the vendor STEP.

Sources: the maker's drawing mtn010931-e0w.pdf (rev A, "530nm MOUNTED LED", section A-A) for the
diameter 30.5 mm, the 50.0 mm housing, the 60.3 mm overall length, the SM1 (1.035"-40) internal thread
6 mm deep, the 10.3 mm the LED board stands proud of the housing face (3.8 mm of it is the board and
emitter) and the cable feedthrough 35.0 mm from the back; the maker's STEP mtn010931-e0w.step (cached,
not committed) for the fins (twelve, 0.9 mm on a 2.4 mm pitch, root diameter 13.5 mm), the 22 mm core
and board, the emitter and the tapered cable boot (see part.yaml).

Frame: z along the emission axis, toward the scene; origin on the axis at the front face of the housing,
the face with the SM1 internal thread (what a collimator or lens tube seats against); the LED board and
emitter stand proud of it in +z; the heat sink runs back to z = -50; y toward the cable feedthrough.
There is no tapped post-mounting hole on this LED (drawing and STEP): it is held by its SM1 thread
(a lens tube, cage plate or the SM2F32-A collimator) or clamped on the 30.5 mm housing.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "M530L4" / "mtn010931-e0w.step"

D = 30.5                         # drawing: housing and fin diameter, high
L_HOUSING = 50.0                 # drawing: housing face to the back of the heat sink, high
SLEEVE = 21.1                    # STEP: solid sleeve before the first fin gap, high
FIN_T, FIN_PITCH, N_FIN = 0.9, 2.4, 12   # STEP: fins (the last, at the back, is 1.0 mm), high
D_ROOT = 13.5                    # STEP: heat sink root between fins, high
D_SM1, SM1_DEPTH = 26.289, 6.0   # drawing: SM1 internal thread 6 mm deep, modeled at the major diameter, high
D_CORE, CORE_PROUD = 22.0, 6.5   # STEP / drawing: LED core in front of the housing face (6.5 mm), high
PCB_T = 1.6                      # STEP: LED board, high
EMITTER_Z = CORE_PROUD + PCB_T + 0.43   # STEP: emitting surface (top of the 3 x 3 mm package base), medium
TIP_Z = 10.31                    # drawing 10.3 mm (STEP 10.311): front of the emitter dome, high
FEED_Z, FEED_TOP = -15.0, 34.925 # drawing: feedthrough 35.0 mm from the back; STEP: boot tip 34.9 mm off the axis, high
D_BOOT0, D_BOOT1 = 9.5, 6.4      # STEP base diameter, high; tip diameter scaled from the drawing, medium


def own():
    housing = cq.Workplane("XY").circle(D / 2).extrude(-SLEEVE)
    housing = housing.union(cq.Workplane("XY").workplane(offset=-SLEEVE).circle(D_ROOT / 2)
                            .extrude(-(L_HOUSING - SLEEVE)))
    for i in range(N_FIN):
        z1 = -SLEEVE - 1.5 - i * FIN_PITCH
        t = FIN_T if i < N_FIN - 1 else 1.0
        z1 = z1 if i < N_FIN - 1 else -L_HOUSING + t
        housing = housing.union(cq.Workplane("XY").workplane(offset=z1).circle(D / 2).extrude(-t))
    # SM1 internal thread: an annular pocket between the housing and the 22 mm core
    housing = housing.cut(cq.Workplane("XY").circle(D_SM1 / 2).circle(D_CORE / 2).extrude(-SM1_DEPTH))
    # core and LED board standing proud of the housing face
    front = cq.Workplane("XY").circle(D_CORE / 2).extrude(CORE_PROUD + PCB_T)
    front = front.union(cq.Workplane("XY").workplane(offset=CORE_PROUD + PCB_T).rect(3.0, 3.0).extrude(0.43))
    front = front.union(cq.Workplane("XY").workplane(offset=EMITTER_Z).circle(1.4).extrude(TIP_Z - EMITTER_Z)
                        .edges(">Z").fillet(1.2))
    # two board screws (heads) and the EEPROM, as on the drawing's end view
    front = front.union(cq.Workplane("XY").workplane(offset=CORE_PROUD + PCB_T)
                        .pushPoints([(-8.227, -4.75), (8.227, 4.75)]).circle(1.9).extrude(2.0))
    front = front.union(cq.Workplane("XY").workplane(offset=CORE_PROUD + PCB_T).center(-5.9, 1.0).rect(3.6, 3.8).extrude(1.0))
    body = housing.union(front)
    # cable feedthrough boot (+y), 15 mm behind the housing face
    boot = (cq.Workplane("XZ").workplane(offset=-D / 2 + 2.0).center(0, FEED_Z).circle(D_BOOT0 / 2)
            .workplane(offset=-(FEED_TOP - D / 2 + 2.0)).circle(D_BOOT1 / 2).loft())
    body = body.union(boot)
    body = body.cut(cq.Workplane("XZ").workplane(offset=-FEED_TOP).center(0, FEED_Z).circle(2.0).extrude(5.0))
    return body


_cache: dict = {}


def vendor():
    if not STEP.exists():
        return None
    if "v" not in _cache:
        raw = cq.importers.importStep(str(STEP))
        comp = cq.Compound.makeCompound(raw.vals())
        # maker's frame: emission along -x, emitter tip at x = 0... -60.31, housing face at x = -50,
        # back at x = 0, cable boot along -z. Ours: turn +90 deg about y (-x -> +z), then -90 deg about z
        # (boot -> +y), then move the housing face to z = 0.
        o, ry, rz = cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), cq.Vector(0, 0, 1)
        _cache["v"] = comp.rotate(o, ry, 90).rotate(o, rz, -90).translate(cq.Vector(0, 0, -50.0))
    return cq.Workplane("XY").newObject([_cache["v"]])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "front_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), thread='SM1 1.035"-40 internal, 6 mm deep'),
    "back_face": dict(origin=(0.0, 0.0, -L_HOUSING), normal=(0, 0, -1)),
    "sm1_thread": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), major_d=D_SM1, depth=SM1_DEPTH,
                       clear_d=D_CORE, note="male SM1 parts must clear the 22 mm core inside the thread"),
    "emitter": dict(origin=(0.0, 0.0, EMITTER_Z), normal=(0, 0, 1)),
    "emitter_tip": dict(origin=(0.0, 0.0, TIP_Z), normal=(0, 0, 1)),
    "cable_exit": dict(origin=(0.0, FEED_TOP, FEED_Z), normal=(0, 1, 0)),
}
