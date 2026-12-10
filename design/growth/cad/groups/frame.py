"""Growth module bench: T-slot frame, deck, shelf, gas-panel plate, cell stands and furnace riser.

BOM lines `growth: frame` (G60, G61, G70 to G73). Called once from `model.build()` after every other
group, so the plates and stands can be placed from the parts that mount on them (the furnace, the
exhaust drop, the cell). Coordinates as in model.py: mm, origin at the cross center, +X along the gas
flow, -Y toward the robot, +Z up.
"""
from __future__ import annotations

import cadquery as cq


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def _fuse(shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def build(p, P: dict, part) -> dict:
    """Return the bench parts. p: model Params; P: the parts built so far; part: model.part()."""
    out = {}
    c, R45 = p.cross_c2f, p.cf45_od / 2

    # cell stands under the +-X arm flanges
    stands = []
    for sg in (1, -1):
        x0, x1 = sorted((sg * (R45 + 0.5), sg * c))
        stands.append(_box(x0, x1, -45, 45, p.z_deck, -R45))
    out["cell_stand"] = part(_fuse(stands), "aluminum 6061", "#9aa6b2", "G60", 2)

    # furnace riser under the furnace body
    fb = P["furnace"]["shape"].val().BoundingBox()
    out["furnace_riser"] = part(_box(fb.xmin + 20, fb.xmax - 20, -100, 100, p.z_deck, fb.zmin), "aluminum 6061",
                                "#9aa6b2", "G61", 2)

    # deck, frame, shelf
    xv = P["exhaust_line"]["shape"].val().BoundingBox().center.x
    zd0 = p.z_deck - p.deck_t
    deck = _box(p.deck_x0, p.deck_x1, -p.deck_y, p.deck_y, zd0, p.z_deck)
    deck = deck.cut(_cyl(75, (0, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))       # stage feedthroughs and heater
    deck = deck.cut(_cyl(30, (xv, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))      # exhaust line
    out["deck"] = part(deck, "aluminum 6061", "#c9ced3", "G71", 1)
    s30 = 30.0
    legs = []
    zf = zd0 - p.leg_h
    for x in (p.deck_x0, p.deck_x1 - s30):
        for y in (-p.deck_y, p.deck_y - s30):
            legs.append(_box(x, x + s30, y, y + s30, zf, zd0))
    for z0 in (zd0 - s30, p.shelf_z - s30):
        for y in (-p.deck_y, p.deck_y - s30):
            legs.append(_box(p.deck_x0 + s30, p.deck_x1 - s30, y, y + s30, z0, z0 + s30))
        for x in (p.deck_x0, p.deck_x1 - s30):
            legs.append(_box(x, x + s30, -p.deck_y + s30, p.deck_y - s30, z0, z0 + s30))
    out["frame"] = part(_fuse(legs), "aluminum 6061", "#d9dde1", "G70", 0)
    out["shelf"] = part(_box(p.deck_x0 + s30, p.deck_x1 - s30, -p.deck_y + s30, p.deck_y - s30, p.shelf_z,
                             p.shelf_z + 6.35), "aluminum 6061", "#c9ced3", "G72", 1)

    # gas panel plate (back of the bench)
    out["gas_panel"] = part(_box(-1010, -300, p.deck_y, p.deck_y + 6, p.z_deck, 220), "aluminum 6061", "#c9ced3",
                            "G73", 1)
    return out
