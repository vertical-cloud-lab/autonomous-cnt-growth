#!/usr/bin/env python3
"""ER-FLEX 250 top module with the UR12e (Enabled Robotics product no. 102450; ESD version 102550), the top
module inside MiR's MC250 package: a load deck over the whole MiR250 and a tower at one end carrying the arm.

    build()   CadQuery reconstruction (no public CAD; Enabled Robotics' download center is a members area):
              deck plate with its 100 mm grid of M6 fixing holes, the tower at the MiR250's rear with the UR base
              pattern, e-stops on both top front corners, status-light band, the teach pendant on the rear face,
              and counterbores for the four M8 screws into the MiR250's top-module holes
    parts()   the same as named, colored solids; mass_budget() the mass split and center of mass

Units mm. Robot frame (same as the MiR250 part): origin on the floor under the center of the footprint, +x forward.
The tower sits at the MiR250's rear (-x): five calibrated renders agree (reconstruction 16, part.yaml).
"""
from __future__ import annotations

import math

E = dict(
    length=800.0, width=580.0,      # ER-FLEX spec sheet: "Foot print 80 x 58 cm" (the MiR250 underneath)
    mir_top=300.0,                  # MiR250 height
    deck_top=357.0,                 # spec sheet drawing: 357 mm floor to load deck
    deck_bottom=303.0,              # joint silhouette fit of five renders: 303.0 (deck plate on the MiR250's top cover)
    deck_x=(-389.8, 390.1),         # joint fit: deck 780 long (+/- 2)
    deck_w=551.8,                   # joint fit: deck 552 wide (+/- 3)
    load_l=482.0, load_w=552.0,     # measured load length (tower front face to deck front); spec sheet says 51.6 x 56 cm
    tower_x=(-389.8, -92.3),        # joint fit: tower 297.5 +/- 3 long at the MiR250's REAR (-x), flush with the deck's rear
    tower_top=836.0,                # spec sheet drawing: 836 mm
    tower_w=520.7,                  # joint fit: 520.7 +/- 5 wide
    tower_bevel=14.9,               # joint fit: 45 deg bevels on the tower's front vertical edges
    deck_corner_r=40.0,
    fix_pitch=100.0, fix_thread="M6",  # deck grid read off two renders: 100 mm, 5 x 5 M6 plus a front pair
    fix_cols=(-65.0, 35.0, 135.0, 235.0, 335.0), fix_rows=(-200.0, -100.0, 0.0, 100.0, 200.0),
    fix_front=((365.0, 100.0), (365.0, -100.0)),
    estop_d=40.0,                   # red mushroom buttons on 45 deg faces at both top front corners of the tower
    light_band=(796.0, 811.0),      # status light band under the tower's top cap (renders; z estimate)
    pendant=dict(w=300.0, h=231.0, t=55.0, z0=520.0),  # UR teach pendant docked on the tower's rear face (renders; estimate)
    mir_holes=((235.0, 145.0), (235.0, -145.0), (-235.0, 145.0), (-235.0, -145.0)),  # MiR250 UG 2.1 fig. 15.1
    mass_module_kg=95.0,            # set from MASS below (spec-sheet weight range over the arm options)
    com=(-144.5, 0.0, 486.0),       # set from MASS below (estimate; see mass_budget())
)
E["tower_l"] = E["tower_x"][1] - E["tower_x"][0]                  # 297.5 mm
E["arm_mount"] = (-247.0, 0.0, E["tower_top"])                   # UR base center triangulated from two renders: -247 +/- 6
DATUMS = {"arm_mount": (E["arm_mount"], (0, 0, 1)),
          "load_deck": (((E["tower_x"][1] + E["deck_x"][1]) / 2, 0.0, E["deck_top"]), (0, 0, 1)),
          "mir_interface": ((0, 0, E["mir_top"]), (0, 0, -1))}


def deck_fixing_holes():
    """M6 fixing holes on the load deck (x, y): the 100 mm grid in front of the tower plus the front pair."""
    return [(x, y) for x in E["fix_cols"] for y in E["fix_rows"]] + list(E["fix_front"])


def _tower_outline():
    x0, x1, hw, b = E["tower_x"][0], E["tower_x"][1], E["tower_w"] / 2, E["tower_bevel"]
    return [(x0, -hw), (x1 - b, -hw), (x1, -hw + b), (x1, hw - b), (x1 - b, hw), (x0, hw)]


def parts(detail: bool = True) -> dict:
    """Named solids {name: (Workplane, color)}: deck, tower, light band, e-stops, pendant, screws."""
    import cadquery as cq
    out = {}
    dx0, dx1, hw = E["deck_x"][0], E["deck_x"][1], E["deck_w"] / 2
    deck = (cq.Workplane("XY").box(dx1 - dx0, 2 * hw, E["deck_top"] - E["deck_bottom"])
            .translate(((dx0 + dx1) / 2, 0, (E["deck_top"] + E["deck_bottom"]) / 2)).edges("|Z").fillet(E["deck_corner_r"]))
    tower = (cq.Workplane("XY").workplane(offset=E["deck_top"] - 1.0).polyline(_tower_outline()).close()
             .extrude(E["tower_top"] - E["deck_top"] + 1.0).edges("|Z").fillet(6.0))
    if detail:
        deck = deck.cut(cq.Workplane("XY").workplane(offset=E["deck_top"]).pushPoints(deck_fixing_holes())
                        .circle(2.5).extrude(-12.0))
        deck = deck.cut(cq.Workplane("XY").workplane(offset=E["deck_top"]).pushPoints(list(E["mir_holes"]))
                        .circle(7.0).extrude(-12.0))
        # 45 deg faces for the e-stops at both top front corners
        for sy in (1, -1):
            c = (cq.Workplane("XY").box(80, 80, 80).rotate((0, 0, 0), (0, 0, 1), 45).rotate((0, 0, 0), (1, -sy, 0), 35.26)
                 .translate((E["tower_x"][1], sy * E["tower_w"] / 2, E["tower_top"])))
            tower = tower.cut(c)
        ax, ay = E["arm_mount"][0], E["arm_mount"][1]
        top = cq.Workplane("XY").workplane(offset=E["tower_top"])
        pts = [(ax + 85.0 * math.cos(math.radians(45 + 90 * k)), ay + 85.0 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
        tower = tower.cut(top.pushPoints(pts).circle(3.4).extrude(-16.0))
        tower = tower.cut(top.center(ax + 60.0, ay - 10.0).circle(4.0).extrude(-8.5))
        tower = tower.cut(top.center(ax - 60.0, ay - 10.0).slot2D(13.0, 8.0, 0).extrude(-8.5))
    out["deck"] = (deck, "#3c4248")
    out["tower"] = (tower, "#5b6770")
    if detail:
        z0, z1 = E["light_band"]
        o = _tower_outline()
        band = (cq.Workplane("XY").workplane(offset=z0).polyline(o).close().offset2D(1.5).extrude(z1 - z0)
                .cut(cq.Workplane("XY").workplane(offset=z0 - 1).polyline(o).close().offset2D(-1.0).extrude(z1 - z0 + 2)))
        out["light_band"] = (band, "#2aa7e0")
        es = None
        for sy in (1, -1):
            n = cq.Vector(1, sy, 1).normalized()
            p = cq.Vector(E["tower_x"][1], sy * E["tower_w"] / 2, E["tower_top"]) - n * (80 * 0.577 - 2)
            base = cq.Workplane(cq.Plane(origin=p, normal=n)).rect(56, 56).extrude(22)
            mush = cq.Workplane(cq.Plane(origin=p + n * 22, normal=n)).circle(E["estop_d"] / 2).extrude(14)
            es_y = base.union(mush)
            es = es_y if es is None else es.union(es_y)
        out["estops"] = (es, "#d32f2f")
        pd = E["pendant"]
        pend = (cq.Workplane("XY").box(pd["t"], pd["w"], pd["h"]).edges("|X").fillet(15)
                .translate((E["tower_x"][0] - pd["t"] / 2, 0, pd["z0"] + pd["h"] / 2)))
        out["pendant"] = (pend, "#e0e0e0")
        out["screws"] = (screws(), "#8a8f94")
    return out


# Mass budget. The spec sheet's 209-229 kg is the whole ER-FLEX (MiR250 94 kg + module + arm) over its arm options
# (UR7e 20.6 kg ... UR15 40 kg): 209 - 94 - 20.6 = 94.4 and 229 - 94 - 40 = 95.0, so the module (with the UR control
# box, pendant and electronics, without the arm) is 95 +/- 3 kg. Its split between tower and deck is not published:
# the tower share is an estimate from the structure (tower: 3 mm panels, frame, a 20 mm arm-mount plate, the UR
# DC control box 12 kg, pendant 1.6 kg, power and safety electronics; deck: plate and frame 780 x 552 x 54).
MASS = dict(total=(95.0, 3.0), tower_share=(0.60, 0.15),
            tower_com=((-241.0, 0.0, 590.0), (6.0, 15.0, 30.0)),   # tower assembly center, with its uncertainty
            deck_com=((0.15, 0.0, 330.0), (5.0, 5.0, 10.0)))


def mass_budget(n: int = 20000, seed: int = 16) -> dict:
    """Module mass and center of mass (robot frame, mm) with 1-sigma uncertainty, by Monte Carlo over MASS."""
    import numpy as np
    rng = np.random.default_rng(seed)
    m = rng.normal(*MASS["total"], n)
    f = np.clip(rng.normal(*MASS["tower_share"], n), 0.2, 0.95)
    tc = rng.normal(MASS["tower_com"][0], MASS["tower_com"][1], (n, 3))
    dc = rng.normal(MASS["deck_com"][0], MASS["deck_com"][1], (n, 3))
    com = f[:, None] * tc + (1 - f[:, None]) * dc
    return {"mass_kg": (float(m.mean()), float(m.std())),
            "com_mm": tuple(float(v) for v in com.mean(0)), "com_sigma_mm": tuple(float(v) for v in com.std(0)),
            "tower_kg": float((m * f).mean()), "deck_kg": float((m * (1 - f)).mean())}


E["mass_module_kg"] = MASS["total"][0]
E["com"] = (round(MASS["tower_share"][0] * MASS["tower_com"][0][0] + (1 - MASS["tower_share"][0]) * MASS["deck_com"][0][0], 1),
            0.0, round(MASS["tower_share"][0] * MASS["tower_com"][0][2] + (1 - MASS["tower_share"][0]) * MASS["deck_com"][0][2], 1))


def build(detail: bool = True):
    s = None
    for name, (w, _c) in parts(detail).items():
        if name in ("screws",):
            continue
        s = w if s is None else s.union(w)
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
    bb = build().val().BoundingBox()  # noqa
    print("ER-FLEX bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zmin, 1), round(bb.zmax, 1),
          "arm mount", E["arm_mount"], "fixing holes", len(deck_fixing_holes()))
