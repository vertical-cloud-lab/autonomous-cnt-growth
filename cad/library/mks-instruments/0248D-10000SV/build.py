"""MKS Instruments 0248D-10000SV: 248D proportional solenoid control valve, 10,000 sccm N2 full scale, 1/4 in.
Swagelok tube ends, Viton seals.

Reconstruction from the 248A/B/C instruction manual's Figure 3 (Internet Archive copy of a reseller PDF; MKS's own
248D drawing and 3D files need an MKS sign-in, so the 248A/B/C envelope is assumed to carry over), with the features
the figure shows but does not dimension scaled from it (4.65 px/mm: the mean of the 38.1 mm body width and the
85.9 mm height B on the 1275 x 1650 px page render) and checked against MKS's product photo (cited in part.yaml).
Frame (mm): base (mounting face) at z = 0 facing -z, centered; flow along +x (IN at -x, OUT at +x); coil on top.
Growth BOM row G46 is an option (qty 0): this part is in the library, not placed in the model.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "mks-instruments", "0248D-10000SV"

BASE = 38.1          # body footprint 1.50 x 1.50 in. (manual Figure 3)
H = 85.9             # base to the top of the coil nut, dimension B (Figure 3)
A = 70.1             # end to end over the 1/4 in. Swagelok fittings, dimension A (Figure 3)
BODY_H = 37.6        # body block height incl. its 4.0 mm top plate: scaled from Figure 3 (175 px)
PLATE_T = 4.0        # top plate (the photo's separate plate; Figure 3's line 18.5 px under the top): scaled
PORT_Z = 12.9        # flow-axis height, dimension C (shown, not dimensioned): scaled from Figure 3 (60 px)
COIL_D = 25.8        # solenoid coil diameter: scaled from Figure 3 (120 px); the photo agrees (about 0.68 x the body)
NUT_AC, NUT_H = 20.2, 11.8   # coil nut across corners and height: scaled from Figure 3 (94 px, 55 px)
SCREW = dict(r_xy=14.4, d=7.9, h=4.8)   # 4 socket-head cap screws at the plate corners (photo); Figure 3 draws the
                                        # heads 8.1 x 5.2 mm at x = +/-14.4: a No. 10 head (7.9 x 4.8) assumed
FIT = dict(af=9 / 16 * 25.4, body_l=7.5, nut_l=8.5, bore=6.4, bore_d=5.0)   # Swagelok 9/16 in. hex body and nut
HOLES = dict(dy=12.7, d=3.8, depth=7.9)   # two 10-24 UNC x 0.31 in. deep, 1.00 in. apart (Figure 3); drawn at the tap drill
ORIFICE = dict(d=12.7, slot=(9.0, 1.2), depth=0.6)  # screw-in orifice under the coil (Figure 3 bottom view, scaled)
DATUMS = dict(base=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0],
                        note="mounting face: 2 x 10-24 on 25.4 across the flow (along y); needs a 15.7 mm access "
                             "hole under the orifice"),
              port_in=dict(origin=[-A / 2, 0, PORT_Z], normal=[-1, 0, 0], xref=[0, 0, 1],
                           note="1/4 in. Swagelok nut face (IN)"),
              port_out=dict(origin=[A / 2, 0, PORT_Z], normal=[1, 0, 0], xref=[0, 0, 1],
                            note="1/4 in. Swagelok nut face (OUT)"))


def reconstruction() -> cq.Workplane:
    body = cq.Workplane("XY").box(BASE, BASE, BODY_H).translate((0, 0, BODY_H / 2)).edges("|Z").fillet(0.8)
    seam = (cq.Workplane("XY").rect(BASE + 2, BASE + 2).rect(BASE - 0.6, BASE - 0.6).extrude(0.4)
            .translate((0, 0, BODY_H - PLATE_T - 0.2)))
    body = body.cut(seam)                                       # plate-to-block joint line
    coil_h = H - NUT_H - BODY_H
    coil = (cq.Workplane("XY").circle(COIL_D / 2).extrude(coil_h + 0.02).faces(">Z").edges().fillet(1.5)
            .translate((0, 0, BODY_H - 0.01)))
    nut = (cq.Workplane("XY").polygon(6, NUT_AC).extrude(NUT_H).faces(">Z").edges().chamfer(1.2)
           .translate((0, 0, H - NUT_H)))
    out = body.union(coil).union(nut)
    for sx in (-1, 1):
        for sy in (-1, 1):
            head = (cq.Workplane("XY").circle(SCREW["d"] / 2).extrude(SCREW["h"]).faces(">Z").workplane()
                    .polygon(6, 4.0 / 0.866).cutBlind(-2.5)
                    .translate((sx * SCREW["r_xy"], sy * SCREW["r_xy"], BODY_H - 0.01)))
            out = out.union(head)
    ac = FIT["af"] / 0.866
    for sgn in (-1, 1):                                         # Swagelok body hex and nut; the nut face is the port
        x0 = sgn * BASE / 2
        hexb = cq.Workplane("YZ").polygon(6, ac).extrude(FIT["body_l"] + 0.03)
        nutw = cq.Workplane("YZ").polygon(6, ac).extrude(FIT["nut_l"]).faces(">X").edges().chamfer(0.8)
        nutw = nutw.faces(">X").workplane().circle(FIT["bore"] / 2).cutBlind(-FIT["bore_d"])
        if sgn > 0:
            hexb = hexb.translate((x0 - 0.01, 0, PORT_Z))
            nutw = nutw.translate((x0 + FIT["body_l"], 0, PORT_Z))
        else:
            hexb = hexb.mirror("YZ").translate((x0 + 0.01, 0, PORT_Z))
            nutw = nutw.mirror("YZ").translate((x0 - FIT["body_l"], 0, PORT_Z))
        out = out.union(hexb).union(nutw)
    for sy in (-HOLES["dy"], HOLES["dy"]):
        out = out.cut(cq.Workplane("XY").circle(HOLES["d"] / 2).extrude(HOLES["depth"]).translate((0, sy, 0)))
    ring = cq.Workplane("XY").circle(ORIFICE["d"] / 2).circle(ORIFICE["d"] / 2 - 0.5).extrude(ORIFICE["depth"])
    slot = cq.Workplane("XY").rect(*ORIFICE["slot"]).extrude(ORIFICE["depth"]).rotate((0, 0, 0), (0, 0, 1), 45)
    out = out.cut(ring).cut(slot)
    return out


def build(source: str = "auto", **kw):
    """(Workplane, source used): MKS's model from cad/vendor-cache/ if part.yaml ever lists one, else the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    bb = build()[0].val().BoundingBox()
    print(PN, round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2),
          round(bb.zmax, 2), "valid", build()[0].val().isValid(), "solids", len(build()[0].solids().vals()))
