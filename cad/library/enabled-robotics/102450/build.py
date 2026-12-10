#!/usr/bin/env python3
"""ER-FLEX 250 top module with the UR12e (Enabled Robotics product no. 102450; ESD version 102550), the top
module inside MiR's MC250 package: a load deck over the whole MiR250 and a tower at one end carrying the arm.

    build()   CadQuery reconstruction (no public CAD; Enabled Robotics' download center is a members area):
              deck plate with its M6 fixing holes, tower, emergency stop, status-light band, and the four
              M8 screws into the MiR250's top-module holes

Units mm. Robot frame (same as the MiR250 part): origin on the floor under the center of the footprint, +x forward.
The tower is drawn at the +x end; which end of the MiR250 it sits on is not dimensioned (part.yaml).
"""
from __future__ import annotations

import math

E = dict(
    length=800.0, width=580.0,      # ER-FLEX spec sheet: "Foot print 80 x 58 cm"
    mir_top=300.0,                  # MiR250 height
    deck_top=357.0,                 # spec sheet drawing: 357 mm floor to load deck
    load_l=516.0, load_w=560.0,     # spec sheet: "Load space 51,6 x 56 cm"
    tower_top=836.0,                # spec sheet drawing: 836 mm
    tower_w=560.0,                  # assumed equal to the load-space width (photo: tower spans the deck)
    deck_corner_r=40.0,
    fix_pitch=50.0, fix_thread="M6",  # MiR MC250 page: "Fixing plate with M6 threads"; pitch assumed (photo)
    estop_d=40.0,                   # photo: red mushroom button on the tower's top front corner (size assumed)
    mir_holes=((235.0, 145.0), (235.0, -145.0), (-235.0, 145.0), (-235.0, -145.0)),  # MiR250 UG 2.1 fig. 15.1
    mass_module_kg=81.5,            # spec sheet weight 209-229 kg minus MiR250 94 kg minus UR12e 33.5 kg (lower end)
    com=(98.0, 0.0, 490.0),         # agent estimate: 60 % of the mass in the tower, 40 % in the deck
)
E["tower_l"] = E["length"] - E["load_l"]                       # 284 mm
E["arm_mount"] = (E["length"] / 2 - E["tower_l"] / 2, 0.0, E["tower_top"])  # center of the tower top
DATUMS = {"arm_mount": (E["arm_mount"], (0, 0, 1)),
          "load_deck": ((-E["tower_l"] / 2, 0.0, E["deck_top"]), (0, 0, 1)),
          "mir_interface": ((0, 0, E["mir_top"]), (0, 0, -1))}


def deck_fixing_holes():
    """M6 fixing holes on the load deck (x, y), on a grid centered on the load space."""
    cx = -E["tower_l"] / 2
    n_x, n_y = int(E["load_l"] // E["fix_pitch"]) - 1, int(E["load_w"] // E["fix_pitch"]) - 1
    return [(cx + (i - (n_x - 1) / 2) * E["fix_pitch"], (j - (n_y - 1) / 2) * E["fix_pitch"])
            for i in range(n_x) for j in range(n_y)]


def build(detail: bool = True):
    import cadquery as cq

    L, W = E["length"], E["width"]
    deck = (cq.Workplane("XY").workplane(offset=E["mir_top"]).rect(L, W).extrude(E["deck_top"] - E["mir_top"])
            .edges("|Z").fillet(E["deck_corner_r"]))
    tx = L / 2 - E["tower_l"] / 2
    tower = (cq.Workplane("XY").workplane(offset=E["deck_top"]).center(tx, 0).rect(E["tower_l"], E["tower_w"])
             .extrude(E["tower_top"] - E["deck_top"]).edges("|Z").fillet(12.0))
    s = deck.union(tower)
    if detail:
        s = s.cut(cq.Workplane("XY").workplane(offset=E["deck_top"]).pushPoints(deck_fixing_holes())
                  .circle(2.5).extrude(-12.0))
        # status-light band 15 mm below the tower top, 3 mm deep
        band = (cq.Workplane("XY").workplane(offset=E["tower_top"] - 25.0).center(tx, 0)
                .rect(E["tower_l"] + 2, E["tower_w"] + 2).rect(E["tower_l"] - 6, E["tower_w"] - 6).extrude(10.0))
        s = s.cut(band)
        estop = (cq.Workplane("XY").workplane(offset=E["tower_top"]).center(L / 2 - 30.0, W / 2 - 50.0)
                 .circle(E["estop_d"] / 2).extrude(28.0))
        s = s.union(estop)
        # UR base pattern on the tower top (UR10e/UR12e manual section 6.1, as universal-robots/ur12e-1300 base):
        # 4 x M8 tapped (Ø6.8 x 16) on Ø170 at 45 deg, Ø8 pin hole and 8 x 13 slot 120 apart, 10 off the center
        # line, 8.5 deep; the pin/slot side follows the UR part's (low-confidence) orientation
        ax, ay = E["arm_mount"][0], E["arm_mount"][1]
        pts = [(ax + 85.0 * math.cos(math.radians(45 + 90 * k)), ay + 85.0 * math.sin(math.radians(45 + 90 * k)))
               for k in range(4)]
        top = cq.Workplane("XY").workplane(offset=E["tower_top"])
        s = s.cut(top.pushPoints(pts).circle(3.4).extrude(-16.0))
        s = s.cut(top.center(ax + 60.0, ay - 10.0).circle(4.0).extrude(-8.5))
        s = s.cut(top.center(ax - 60.0, ay - 10.0).slot2D(13.0, 8.0, 0).extrude(-8.5))
        # M8 screw heads into the MiR250 (UG 2.1 fig. 15.1), seated in counterbores in the deck
        s = s.cut(cq.Workplane("XY").workplane(offset=E["deck_top"]).pushPoints(list(E["mir_holes"]))
                  .circle(7.0).extrude(-12.0))
    return s


def screws():
    """The four M8 x 1.25 x 30 screws (MiR: 23-33 mm below the top-cover surface, 18 Nm) as solids."""
    import cadquery as cq

    out = None
    for x, y in E["mir_holes"]:
        sc = (cq.Workplane("XY").workplane(offset=E["deck_top"] - 12.0).center(x, y).circle(6.5).extrude(8.0)
              .faces("<Z").workplane().circle(4.0).extrude(30.0))
        out = sc if out is None else out.union(sc)
    return out


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("ER-FLEX bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zmin, 1), round(bb.zmax, 1),
          "arm mount", E["arm_mount"], "fixing holes", len(deck_fixing_holes()))
