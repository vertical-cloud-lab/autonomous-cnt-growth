#!/usr/bin/env python3
"""Sample hotel (BOM R9), a drawn part: 24 carrier pockets in a 6061 plate, finger reliefs, hinged lid, fiducial.

    build("plate")    the pocket plate. Frame: origin at the center of the plate's bottom face, +z up, +x toward
                      the robot when docked (the bench front), carriers' long axes along x
    build("lid")      the 1/4 in. polycarbonate lid, shown open (vertical) behind the plate
    pockets()         pocket centers (x, y) in the plate frame, and the carrier-bottom height above the bench

Each pocket holds one carrier (BOM R8) 1.5 mm deep with 1.5 mm clearance per side; the finger reliefs either side
of the carrier's notches take the fingers and V-inserts 6 mm below the plate top (the blades reach 2 mm below
the carrier, the V-inserts 1 mm).
Fastened to the bench with 4 x M6 x 20 socket head screws (part number in bom.csv) in counterbores; the
lid hangs on two McMaster hinges at the back edge; the fiducial plate (R6) sits on the front-right corner.
"""
from __future__ import annotations

H = dict(
    nx=4, ny=6, pitch_x=75.0, pitch_y=66.0, margin=17.0,
    t=12.7,                          # 1/2 in. 6061-T651 plate
    carrier_l=60.0, carrier_w=30.0,  # carrier part (R8)
    clear=1.5, pocket_depth=1.5,     # per side; pocket floor 1.5 below the top
    relief_x=30.0,                   # finger blade width 24 (fingers part) + 2 x 3 mm
    relief_y=(10.0, 31.0),           # from the carrier center: V-insert apex at grip (12.3, fingers part) - 2.3,
                                     # to the open finger's back (28.55 at a 34 mm apex gap) + 2.45
    relief_depth=6.0,                # below the plate top: 1.5 pocket + 2 finger below + 2.5 clearance
    bolt_cbore=(11.0, 6.5, 6.6),     # M6 counterbore Ø11 x 6.5, clearance Ø6.6, at the four corners
    lid_t=6.35, lid_gap=3.0,
)
H["lx"] = H["nx"] * H["pitch_x"] + 2 * H["margin"]
H["ly"] = H["ny"] * H["pitch_y"] + 2 * H["margin"]
DATUMS = {"bench_face": ((0, 0, 0), (0, 0, -1)),
          "pocket_floor": ((0, 0, H["t"] - H["pocket_depth"]), (0, 0, 1))}


def pockets(nx: int | None = None, ny: int | None = None):
    nx, ny = nx or H["nx"], ny or H["ny"]
    out = []
    for i in range(nx):
        for j in range(ny):
            out.append(((i - (nx - 1) / 2) * H["pitch_x"], (j - (ny - 1) / 2) * H["pitch_y"]))
    return out


def carrier_floor_z() -> float:
    return H["t"] - H["pocket_depth"]


def plate(nx: int | None = None, ny: int | None = None, lx: float | None = None, ly: float | None = None,
          bolts=None):
    """Pocket plate with nx x ny pockets (defaults: the hotel); bolts = counterbored M6 positions."""
    import cadquery as cq

    nx, ny = nx or H["nx"], ny or H["ny"]
    lx = lx or nx * H["pitch_x"] + 2 * H["margin"]
    ly = ly or ny * H["pitch_y"] + 2 * H["margin"]
    s = cq.Workplane("XY").box(lx, ly, H["t"], centered=(True, True, False)).edges("|Z").fillet(6.0)
    top = s.faces(">Z").workplane()
    s = top.pushPoints(pockets(nx, ny)).rect(H["carrier_l"] + 2 * H["clear"], H["carrier_w"] + 2 * H["clear"]) \
        .cutBlind(-H["pocket_depth"])
    r0, r1 = H["relief_y"]
    rel = []
    for (x, y) in pockets(nx, ny):
        rel += [(x, y + (r0 + r1) / 2), (x, y - (r0 + r1) / 2)]
    s = s.faces(">Z").workplane().pushPoints(rel).rect(H["relief_x"], r1 - r0).cutBlind(-H["relief_depth"])
    d, depth, c = H["bolt_cbore"]
    if bolts is None:
        bolts = [(sx * (lx / 2 - 9.0), sy * (ly / 2 - 9.0)) for sx in (1, -1) for sy in (1, -1)]
    s = s.faces(">Z").workplane().pushPoints(bolts).cboreHole(c, d, depth)
    return s


def build(which: str = "plate"):
    import cadquery as cq

    if which == "plate":
        return plate()
    if which == "lid":
        # open: standing vertically behind the plate's back edge (-x), hinge line at the top back edge
        return (cq.Workplane("YZ").workplane(offset=-H["lx"] / 2 - H["lid_gap"] - H["lid_t"])
                .center(0, H["t"] + H["lx"] / 2).rect(H["ly"], H["lx"]).extrude(H["lid_t"]))
    raise ValueError(which)


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("hotel plate", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 2), "pockets", len(pockets()))
