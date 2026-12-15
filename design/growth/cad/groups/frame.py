"""Growth module bench: T-slot frame, deck, shelf, gas-panel plate and posts, cell stands and furnace riser.

BOM lines `growth: frame` (G60, G61, G70 to G73 and their lettered hardware lines). Called once from
`model.build()` after every other group, so the plates, stands and riser are placed and drilled from the
parts that sit on them (the furnace, the exhaust drop, the MFCs and valves, the controls enclosure).
Coordinates as in model.py: mm, origin at the cross center, +X along the gas flow, -Y toward the robot,
+Z up. Bought parts come from `cad/library/<vendor>/<part number>/build.py` (each with its part.yaml).

Frame (McMaster-Carr 30 mm T-slotted framing, all from one vendor):
  rails 5537T902 (30 mm square, 8 mm slot, cut to length), six legs on 5537T983 leveling mounts threaded
  into the leg ends (tapped M8 x 1.25 in the 7 mm center hole), a shelf ring and a top ring of rails joined to the legs with
  5537T536 open gusset brackets (M6 x 12 screws and drop-in nuts included), two cross rails under the cell,
  5537T67 end-feed T-nuts preloaded in the slots for the deck, shelf and gas-panel screws (18-8 button
  head 92095A226 M6 x 12 through 1/4 in. plates, 92095A240 M6 x 20 through the 1/2 in. deck).

Screw lengths are set by the slot (5537T902): nut seated 2.0 to 5.0 mm below the rail face, slot floor
9.0 mm below it. A screw must reach past the nut (full thread) and stop short of the floor; `check()`
tests every screw against that window.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "cad" / "library"))
import libcad  # noqa: E402  shared parts library (cad/library/README.md)

RAIL = libcad.load_module("mcmaster-carr/5537T902")
BRACKET = libcad.load_module("mcmaster-carr/5537T536")
TNUT = libcad.load_module("mcmaster-carr/5537T67")
FOOT = libcad.load_module("mcmaster-carr/5537T983")
SCREW = libcad.load_module("mcmaster-carr/92095A226")     # builds 92095A240 and 92095A242 too (same family)
SCREW8 = libcad.load_module("mcmaster-carr/92095A286")    # M8 button heads: 92095A286 (x 25) and 92095A290 (x 30)


@dataclass
class FrameParams:
    """Frame and drawn-part dimensions (mm), each with its source."""
    s: float = 30.0                    # rail size (5537T902 drawing)
    cut_step: float = 2.5              # McMaster cuts 5537T902 in 0.25 cm steps (product page, 2026-12-10)
    x_mid: float = -330.0              # middle legs: the left bay takes the controls enclosure (hung on the back
                                       #   legs), the right bay the pump and the shelf supplies (agent-proposed)
    x_cross: tuple = (-195.0, -165.0, 150.0)  # top-ring cross rails: a touching pair under the deck seam and one
                                       #   right of the stage hole, all clear of the cell-stand screws (agent-proposed)
    x_cross_shelf: tuple = (-195.0, -165.0)   # shelf-ring cross rails: the same pair under the shelf seam
    x_seam: float = -180.0             # deck and shelf seam: McMaster's largest stocked 6061 plate is 24 x 48 in.
                                       #   (89155K137, 1/2 in.; 89155K117, 1/4 in.), shorter than the 1470 mm
                                       #   bench, so each is two plates: 870 x 600 left, 600 x 600 right
    foot_gap: float = 6.0              # exposed M8 stem between the mount's hex and its jam nut: leg ends
                                       #   32.5 mm above the floor, legs 677.5 mm, +-5 mm of leveling left
                                       #   (issue 48: was 5.5 with the hex top at 20.5; McMaster's 52 - 32 = 20.0)
    lip: float = 2.0                   # rail face to the underside of the slot lip (5537T902 viewer model)
    nut_t: float = 3.0                 # T-nut plate under the lip (5537T67 viewer model)
    slot_floor: float = 9.0            # rail face to slot floor (5537T902 drawing)
    clear_m6: float = 6.6              # M6 clearance hole, medium fit (ISO 273)
    clear_m8: float = 9.0              # M8 clearance hole, medium fit (ISO 273)
    deck_hole_stage: float = 150.0     # stage hole (concept model; heater and feedthroughs drop through it)
    deck_hole_exhaust: float = 60.0    # exhaust drop to the pump, centered where the bellows passes the deck
                                       #   (groups/exhaust.py x_drop; integration pass, 2026-12-10)
    plate_t_shelf: float = 6.35        # 1/4 in. 6061 (BOM G72)
    plate_t_panel: float = 6.35        # 1/4 in. 6061 (BOM G73)
    notch_clear: float = 0.5           # shelf notch around each leg, per side (agent-proposed)
    panel_x: tuple = (-1010.0, -300.0)  # gas panel plate in X (concept model, BOM G73: 710 mm)
    panel_top: float = 280.0           # gas panel plate top: groups/gas.py PANEL_TOP_NEEDED (was 220 plus an interim
                                       #   extension, G95; integration pass, 2026-12-10)
    stand_w: float = 50.8              # cell stand block, 2 x 4 in. 6061 bar (stock size, X)
    stand_d: float = 101.6             # (stock size, Y)
    stand_top: float = -30.0           # block top, where the V-groove's faces meet the bar's sides (y = +-50.8); was -40
                                       #   with the round cradle (v4 note 1:58; design/growth/analysis/supports.py)
    v_angle: float = 90.0              # V-groove included angle: as stiff up as sideways (agent-proposed). Its faces touch
                                       #   the 4.5 in. CF flange 40.4 mm out and 40.4 mm below the axis
    v_relief: tuple = (6.0, 3.0)       # relief slot along the V's apex, width x depth (keeps the apex clear, standard)
    # locator on the -Z port's flange (holds the cross's slide along X and its roll; supports.py counts the constraints)
    loc_clear: float = 0.15            # each jack screw's tip to the flange OD, set with a feeler gauge (agent-proposed:
                                       #   more than the flange's 0.06 mm growth a side at +60 K, supports.py)
    loc_z: float = -95.25              # jack-screw axis: mid-height of the -Z port's 19.05 mm rotatable ring
    loc_post: tuple = (50.8, 25.4)     # roll-locator posts, 2 x 1 in. 6061 bar (G60c), x by y
    loc_post_y0: float = 76.2          # their inner face: 1.2 mm outside the deck's 150 mm stage hole
    loc_post_top: float = -82.0        # their top, 3.7 mm under the -Z ring's back face
    jack_len: tuple = (80.0, 50.0)     # M8 jack screws (G60d): through a stand (X) and through a post (Y)
    # spring hold-down over the inlet flange pair on stand A (supports.py: 200 N keeps both V faces pressed with the
    # exhaust bellows pumped, twice its 77 N pull)
    hold_bar: tuple = (25.4, 12.7, 152.4)  # 1 x 1/2 in. 6061 bar (G60e): x, z, y
    hold_rod_y: float = 65.0           # its two M6 rods, 7.85 mm outside the flange OD
    hold_bracket_z: float = -110.0     # underside of the two angle brackets on stand A's sides (G60f)
    hold_spring: tuple = (15.2, 1.83, 25.4, 18.0)  # compression spring (G60g): OD, wire, free length, length at preload
    riser_t: float = 12.7              # furnace platform, 1/2 in. 6061, flat on the deck (the MTI furnace's tube axis
                                       #   is 282.8 mm above its feet, so there is no room for posts; model.py z_deck)
    riser_margin: float = 10.0         # platform beyond the shims under the furnace's feet (agent-proposed)
    riser_post_inset: float = 20.0     # platform screw centers in from the middle of each edge (agent-proposed)
    riser_screw: float = 20.0          # 92095A240 M6 x 20 (G70i's packs) down through the platform into tapped deck holes
    riser_cb6: tuple = (11.5, 4.0)     # counterbore for the M6 button head (10.5 x 3.3)
    shim_d: float = 32.0               # shims under the furnace's 30 mm feet: faced 6061 discs from the G72 offcut,
                                       #   nominal thickness = what puts the tube axis on the cell axis (task 8: +-5 mm)
    tap_depth: float = 22.0            # M8 x 1.25 tapped into rail ends (shop, X2), drawn at 8.0 mm (agent-proposed)
    riser_cb: tuple = (15.0, 6.0)      # counterbore for the M8 button head (14 x 4.4): head sits 1.6 mm below
                                       #   the platform top, under the furnace feet (agent-proposed)
    riser_screw_top: float = 25.0      # 92095A286 M8 x 25 through the platform into the post top
    riser_screw_bottom: float = 30.0   # 92095A290 M8 x 30 up through the deck into the post bottom
    panel_hole_d: float = 4.5          # default MFC and valve bracket holes, M4 clearance: agent-proposed
                                       #   until the gas task gives `panel_holes` on its parts
    mfc_hole_dz: float = 25.0          # default MFC holes, +-25 mm about the MFC center (agent-proposed)


FP = FrameParams()


# ------------------------------------------------------------------------------------------- helpers
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def _water():
    """groups/water.py, loaded by path under the key model.load_group uses, so every caller shares one module."""
    import importlib.util
    key = "growth_cad_group_water"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, Path(__file__).resolve().parent / "water.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


def _compound(shapes):
    return cq.Compound.makeCompound(list(shapes))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _location(ex, ey, ez, t) -> cq.Location:
    """Rigid placement: local x, y, z axes -> ex, ey, ez (orthonormal, right-handed); local origin -> t."""
    from OCP.gp import gp_Trsf
    T = gp_Trsf()
    T.SetValues(float(ex[0]), float(ey[0]), float(ez[0]), float(t[0]),
                float(ex[1]), float(ey[1]), float(ez[1]), float(t[1]),
                float(ex[2]), float(ey[2]), float(ez[2]), float(t[2]))
    return cq.Location(T)


def _place(shape: cq.Shape, ex, ey, ez, t) -> cq.Shape:
    return shape.moved(_location(ex, ey, ez, t))


def rail(axis: str, a: float, b: float, c0: float, c1: float):
    """Rail along `axis` ('x', 'y' or 'z') from c0 to c1; (a, b) is its center in the other two axes, in
    x-y-z order (for 'x': (y, z); for 'y': (x, z); for 'z': (x, y))."""
    L = c1 - c0
    s = RAIL.solid(L)
    if axis == "z":
        return s.translate(cq.Vector(a, b, c0))
    if axis == "x":
        return _place(s, (0, 0, -1), (0, 1, 0), (1, 0, 0), (c0, a, b))
    return _place(s, (1, 0, 0), (0, 0, -1), (0, 1, 0), (a, c0, b))


def bracket(corner, into_a, into_b, nut_a=True, nut_b=True) -> list:
    """5537T536 with its fasteners, its corner at `corner`, leg A's screw pointing along `into_a` (into
    member A) and leg B's along `into_b`."""
    ez = tuple(-v for v in into_a)
    ey = tuple(-v for v in into_b)
    ex = _cross(ey, ez)
    # local corner (0, -15, -15) -> world corner
    t = tuple(corner[i] - (ey[i] * -15 + ez[i] * -15) for i in range(3))
    return [_place(sol, ex, ey, ez, t) for sol in BRACKET.solids(nut_a, nut_b)]


def tnut(at, normal, along) -> cq.Shape:
    """5537T67 in a slot: `at` is the screw axis on the rail face, `normal` the face's outward normal, `along`
    the rail axis (the nut's long end toward +along)."""
    ez = normal
    ex = along
    ey = _cross(ez, ex)
    t = tuple(at[i] - 0.5 * normal[i] for i in range(3))  # boss top 0.5 mm below the face (2.0 lip - 1.5 boss)
    return _place(TNUT.solid(), ex, ey, ez, t)


def screw(at, axis_in, length, m8: bool = False) -> cq.Shape:
    """Button head, M6 (92095A226/240/242) or M8 (92095A286/290): bearing face at `at`, shank along `axis_in`."""
    ez = tuple(-v for v in axis_in)
    ex = (1, 0, 0) if abs(ez[0]) < 0.9 else (0, 1, 0)
    ey = _cross(ez, ex)
    ex = _cross(ey, ez)
    return _place((SCREW8 if m8 else SCREW).solid(length), ex, ey, ez, at)


def _hex_nut(af: float, t: float, bore: float, at, axis) -> cq.Shape:
    """Hex nut, across flats af, thickness t, drawn with the bolt's major-diameter bore so the two only touch;
    `at` is the center of its face nearest the start of `axis`."""
    n = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(t).faces(">Z").workplane() \
        .hole(bore).val()
    ez = tuple(axis)
    ex = (1, 0, 0) if abs(ez[0]) < 0.9 else (0, 1, 0)
    ey = _cross(ez, ex)
    ex = _cross(ey, ez)
    return _place(n, ex, ey, ez, at)


def _shcs(d: float, length: float, at, axis) -> list:
    """Socket head cap screw, ISO 4762 (M8: head 13 x 8, 6 mm socket), its bearing face at `at`, shank along `axis`;
    the shank is drawn 0.02 mm under the major diameter so it only touches a tapped hole drawn at the major diameter."""
    a = cq.Vector(*axis)
    dk, k, s_af = {8.0: (13.0, 8.0, 6.0)}.get(d, (1.5 * d, d, 0.75 * d))
    head = _cyl(dk / 2, tuple(cq.Vector(*at) - a * k), axis, k)
    head = head.cut(_cyl(s_af / 2, tuple(cq.Vector(*at) - a * (k + 0.01)), axis, 0.6 * k))        # socket (drawn round)
    shank = _cyl(d / 2 - 0.01, at, axis, length)
    return [head, shank]


def _holddown_taps(blk: cq.Shape, p, f) -> cq.Shape:
    """Stand A's side faces: two M6 tapped holes each for the hold-down brackets (14 mm deep, drawn at 6.0 mm)."""
    c = p.cross_c2f
    for sy in (1, -1):
        for dx in (-8.0, 8.0):
            blk = blk.cut(_cyl(3.0, (-c + dx, sy * f.stand_d / 2, -88.0), (0, -sy, 0), 14.0))
    return blk


def _locator_and_holddown(p, f, R45: float, zd0: float, lay) -> tuple[list, list, list, list, list]:
    """Roll-locator posts and the four M8 jack screws on the -Z port's flange; the spring hold-down on stand A.
    Returns (locator posts, locator screws and nuts, hold-down bar, hold-down rods, springs, washers, nuts and bracket
    screws, hold-down brackets). Every M8 screw tip sits loc_clear off the flange OD."""
    c = p.cross_c2f
    tip = R45 + f.loc_clear
    loc, scr, hold, hw, brk = [], [], [], [], []
    # X: through each stand from its outer face; jam nut on the outer face (DIN 439 M8: 13 AF x 5)
    Lx, Ly = f.jack_len
    for sx in (1, -1):
        at = (sx * (tip + Lx), 0.0, f.loc_z)
        scr += _shcs(8.0, Lx, at, (-sx, 0, 0))
        scr.append(_hex_nut(13.0, 5.0, 8.0, (sx * (c + f.stand_w / 2), 0.0, f.loc_z), (sx, 0, 0)))
    # Y: two posts on the deck, a jack screw through each
    px, py = f.loc_post
    for sy in (1, -1):
        y0, y1 = sorted((sy * f.loc_post_y0, sy * (f.loc_post_y0 + py)))
        post = _box(-px / 2, px / 2, y0, y1, p.z_deck, f.loc_post_top)
        post = post.cut(_cyl(4.0, (0, y0 - 1, f.loc_z), (0, 1, 0), py + 2))                   # M8, tapped through
        for x in (-12.7, 12.7):
            post = post.cut(_cyl(3.0, (x, (y0 + y1) / 2, p.z_deck), (0, 0, 1), 15.0))          # M6, 15 deep
            scr.append(screw((x, (y0 + y1) / 2, zd0), (0, 0, 1), 20.0))
            lay.tapped.append(("deck to roll-locator post, M6 x 20", 6.0, 20.0, p.deck_t, 15.0))
        loc.append(post)
        at = (0.0, sy * (tip + Ly), f.loc_z)
        scr += _shcs(8.0, Ly, at, (0, -sy, 0))
        scr.append(_hex_nut(13.0, 5.0, 8.0, (0.0, sy * (f.loc_post_y0 + py), f.loc_z), (0, sy, 0)))
    lay.screws[20.0] = lay.screws.get(20.0, 0) + 4
    # hold-down on stand A (x = -c): bar on the flange pair's top, two rods down to brackets, springs underneath
    bx, bz, by = f.hold_bar
    bar = _box(-c - bx / 2, -c + bx / 2, -by / 2, by / 2, R45, R45 + bz)
    for sy in (1, -1):
        bar = bar.cut(_cyl(3.3, (-c, sy * f.hold_rod_y, R45 - 1), (0, 0, 1), bz + 2))
    hold.append(bar)
    zb = f.hold_bracket_z
    t_a, leg = 6.35, 38.1                                           # 1-1/2 x 1-1/2 x 1/4 in. angle (G60f)
    od, wire, free, pre = f.hold_spring
    for sy in (1, -1):
        y_face = sy * f.stand_d / 2
        v = _box(-c - 15.0, -c + 15.0, *sorted((y_face, y_face + sy * t_a)), zb, zb + leg)
        h = _box(-c - 15.0, -c + 15.0, *sorted((y_face, y_face + sy * leg)), zb, zb + t_a)
        br = v.fuse(h).clean()
        br = br.cut(_cyl(3.3, (-c, sy * f.hold_rod_y, zb - 1), (0, 0, 1), t_a + 2))
        for dx in (-8.0, 8.0):
            br = br.cut(_cyl(3.3, (-c + dx, y_face - sy * 1, -88.0), (0, sy, 0), t_a + 2))
            hw.append(screw((-c + dx, y_face + sy * t_a, -88.0), (0, -sy, 0), 16.0))
            lay.tapped.append(("hold-down bracket to stand A, M6 x 16", 6.0, 16.0, t_a, 14.0))
        brk.append(br)
        y = sy * f.hold_rod_y
        z_top = R45 + bz + 5.0 + 1.0
        z_bot = zb - pre - 1.6 - 10.0 - 1.0
        hw.append(_cyl(2.99, (-c, y, z_bot), (0, 0, 1), z_top - z_bot))                       # M6 rod (G60h)
        hw.append(_hex_nut(10.0, 5.0, 6.0, (-c, y, R45 + bz), (0, 0, 1)))                     # nut on the bar
        spring = _cyl(od / 2, (-c, y, zb - pre), (0, 0, 1), pre).cut(
            _cyl(od / 2 - wire, (-c, y, zb - pre - 1), (0, 0, 1), pre + 2))                    # spring at preload
        hw.append(spring)
        hw.append(_cyl(9.0, (-c, y, zb - pre - 1.6), (0, 0, 1), 1.6).cut(
            _cyl(3.2, (-c, y, zb - pre - 2.6), (0, 0, 1), 3.6)))                               # washer
        hw.append(_hex_nut(10.0, 5.0, 6.0, (-c, y, zb - pre - 1.6 - 5.0), (0, 0, 1)))          # nut and jam nut
        hw.append(_hex_nut(10.0, 5.0, 6.0, (-c, y, zb - pre - 1.6 - 10.0), (0, 0, 1)))
    lay.screws[16.0] = lay.screws.get(16.0, 0) + 4
    return loc, scr, hold, hw, brk


def cut_len(L: float) -> float:
    return round(L / FP.cut_step) * FP.cut_step


@dataclass
class Layout:
    """Everything the bench builder computes, kept for the checks, the cut list and the BOM quantities."""
    legs: list = field(default_factory=list)          # (x, y)
    rails: list = field(default_factory=list)         # (name, axis, length, group)
    joints: list = field(default_factory=list)        # screw joints: (what, screw length, grip, part)
    tapped: list = field(default_factory=list)        # (what, thread d, screw length, grip, tapped depth)
    brackets: int = 0
    tnuts: int = 0
    screws: dict = field(default_factory=dict)        # length -> count
    feet: int = 0
    riser_posts: list = field(default_factory=list)   # (x, y) of the furnace-platform screws (tool checks in steps.json)
    furnace_shim: float = 0.0                         # shim under each furnace foot (mm)
    riser_size: tuple = (0.0, 0.0)                    # furnace platform, x by y (mm): fits the G71 offcut


# ------------------------------------------------------------------------------------------- builder
_CACHE: dict = {}


def _key(p, P):
    def bb(n):
        if n not in P:
            return None
        b = P[n]["shape"].val().BoundingBox()
        return tuple(round(v, 3) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    mounted = tuple((n, bb(n)) for n in sorted(P) if n.startswith(("mfc_", "gas_valves", "furnace", "exhaust_line")))
    return (p.z_deck, p.deck_t, p.deck_x0, p.deck_x1, p.deck_y, p.leg_h, p.shelf_z, p.cross_c2f, p.cf45_od, mounted,
            _INFO.get("x_drop"))


_INFO: dict = {}


def build(p, P: dict, part, exhaust_info: dict | None = None) -> dict:
    """Return the bench parts. p: model Params; P: the parts built so far; part: model.part(); exhaust_info: the
    exhaust group's info (x_drop: where the bellows passes the deck)."""
    if exhaust_info:
        _INFO["x_drop"] = exhaust_info.get("x_drop")
    key = _key(p, P)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = _build(p, P)
    shapes, lay = _CACHE[key]
    out = {}
    spec = {  # name: (material, color, BOM line, step, explode)
        "frame": ("aluminum 6061", "#d9dde1", "G70", 0, (0, 0, 0)),
        "frame_top": ("aluminum 6061", "#d0d5da", "G70", 3, (0, 0, 120)),
        "shelf": ("aluminum 6061", "#c9ced3", "G72", 1, (0, 0, 60)),
        "shelf_screws": ("stainless 18-8", "#8c939a", "G70e", 1, (0, 0, 90)),
        "deck": ("aluminum 6061", "#c9ced3", "G71", 3, (0, 0, 200)),
        "deck_screws": ("stainless 18-8", "#8c939a", "G70f", 3, (0, 0, 260)),
        "gas_panel_posts": ("aluminum 6061", "#d0d5da", "G70", 4, (0, 120, 0)),
        "gas_panel": ("aluminum 6061", "#c9ced3", "G73", 4, (0, 220, 0)),
        "gas_panel_screws": ("stainless 18-8", "#8c939a", "G70e", 4, (0, 300, 0)),
        "cell_stand": ("aluminum 6061", "#9aa6b2", "G60", 5, (0, 0, -150)),
        "cell_stand_screws": ("stainless 18-8", "#8c939a", "G60a", 5, (0, 0, -260)),
        "furnace_riser": ("aluminum 6061", "#9aa6b2", "G61", 5, (0, 0, 150)),
        "furnace_riser_screws": ("stainless 18-8", "#8c939a", "G70i", 5, (0, 0, 220)),
        "furnace_shims": ("aluminum 6061", "#b9c1c9", "G61a", 5, (0, 0, 190)),
        "cell_locator": ("aluminum 6061", "#9aa6b2", "G60c", 5, (0, 0, -150)),
        "cell_locator_screws": ("stainless 304", "#4a4f55", "G60d; G60b", 7, (0, 0, -200)),
        "cell_holddown": ("aluminum 6061", "#9aa6b2", "G60e", 15, (0, 0, 160)),
        "cell_holddown_brackets": ("aluminum 6061", "#9aa6b2", "G60f", 15, (0, 0, -120)),
        "cell_holddown_hw": ("stainless 304", "#8c939a", "G60g; G60h; G60i; G60j", 15, (0, 0, 200)),
    }
    for n, (mat, col, bom, step, ex) in spec.items():
        out[n] = part(shapes[n], mat, col, bom, step, explode=ex)
    return out


def layout(p, P: dict) -> Layout:
    key = _key(p, P)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = _build(p, P)
    return _CACHE[key][1]


def _build(p, P: dict):
    f = FP
    s, h = f.s, f.s / 2
    lay = Layout()
    zd0 = p.z_deck - p.deck_t                       # deck underside = top of the top rails and the leg ends
    z_floor = zd0 - p.leg_h
    leg_z0 = z_floor + FOOT.rail_end_z(f.foot_gap)
    leg_len = zd0 - leg_z0
    xs = [p.deck_x0 + h, f.x_mid, p.deck_x1 - h]
    ys = [-(p.deck_y - h), p.deck_y - h]
    lay.legs = [(x, y) for x in xs for y in ys]

    low, top, feet, tn_low, tn_top = [], [], [], [], []
    # legs and leveling mounts
    for x, y in lay.legs:
        low.append(rail("z", x, y, leg_z0, zd0).cut(_cyl(4.0, (x, y, leg_z0 - 1), (0, 0, 1), f.tap_depth + 1)))
        lay.rails.append(("leg", "z", leg_len, "frame"))
        feet.append(FOOT.solid(f.foot_gap).translate(cq.Vector(x, y, z_floor)))
        lay.feet += 1
        stem_in = FOOT.OVERALL - FOOT.rail_end_z(f.foot_gap)          # stem length inside the leg
        lay.tapped.append(("leveling mount stem in the leg end", 8.0, stem_in, 0.0, f.tap_depth))

    def ring(zc, bucket, group, cross):
        """X rails between legs, Y rails at each leg line, cross rails (top ring only), and a bracket under
        every rail end."""
        zb = zc - h
        for y in ys:
            for x0, x1 in zip(xs[:-1], xs[1:]):
                bucket.append(rail("x", y, zc, x0 + h, x1 - h))
                lay.rails.append(("X rail", "x", x1 - x0 - s, group))
                for xe, sg in ((x0 + h, -1), (x1 - h, 1)):        # sg: the leg is on this side of the rail end
                    bucket.extend(bracket((xe, y, zb), (0, 0, 1), (sg, 0, 0)))
                    lay.brackets += 1
        y0, y1 = ys[0] + h, ys[1] - h
        for x in xs + list(cross):
            bucket.append(rail("y", x, zc, y0, y1))
            lay.rails.append(("Y rail" if x in xs else "cross rail", "y", y1 - y0, group))
            for ye, sg in ((y0, -1), (y1, 1)):
                bucket.extend(bracket((x, ye, zb), (0, 0, 1), (0, sg, 0)))
                lay.brackets += 1

    ring(p.shelf_z - h, low, "frame", f.x_cross_shelf)
    ring(zd0 - h, top, "frame_top", f.x_cross)

    # ---------------------------------------------------------------- shelf and its screws (top slots of the shelf ring)
    zs0, zs1 = p.shelf_z, p.shelf_z + f.plate_t_shelf
    shelf = _box(p.deck_x0, p.deck_x1, -p.deck_y, p.deck_y, zs0, zs1)   # split at the seam after drilling
    nc = f.notch_clear
    for x, y in lay.legs:
        shelf = shelf.cut(_box(x - h - nc, x + h + nc, y - h - nc, y + h + nc, zs0 - 1, zs1 + 1))
    shelf_pts = _plate_screw_points(p, xs + list(f.x_cross_shelf), ys, ring_top=p.shelf_z, avoid=_controls_footprint(p))
    sh_scr = []
    for (x, y, along) in shelf_pts:
        shelf = shelf.cut(_cyl(f.clear_m6 / 2, (x, y, zs0 - 1), (0, 0, 1), f.plate_t_shelf + 2))
        tn_low.append(tnut((x, y, p.shelf_z), (0, 0, 1), along))
        sh_scr.append(screw((x, y, zs1), (0, 0, -1), 12.0))
        lay.joints.append(("shelf to shelf rail", 12.0, f.plate_t_shelf, "shelf_screws"))
    shelf = shelf.cut(_controls_holes(p, zs0, zs1, f))
    lay.screws[12.0] = lay.screws.get(12.0, 0) + len(sh_scr)

    # ---------------------------------------------------------------- deck and its screws (top slots of the top ring)
    deck = _box(p.deck_x0, p.deck_x1, -p.deck_y, p.deck_y, zd0, p.z_deck)
    deck = deck.cut(_cyl(f.deck_hole_stage / 2, (0, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))
    xv = _INFO.get("x_drop")
    if xv is None:
        xv = P["exhaust_line"]["shape"].val().BoundingBox().center.x if "exhaust_line" in P else 357.226
    deck = deck.cut(_cyl(f.deck_hole_exhaust / 2, (xv, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))
    post_x = (f.panel_x[0] + h, f.panel_x[1] - h)
    post_y = p.deck_y - h
    avoid_deck = [(px - h - 32, px + h + 32, post_y - h - 32, post_y + h + 1) for px in post_x]
    fb = P["furnace"]["shape"].val().BoundingBox()          # MTI base and feet: the platform lies flat on the deck
    # the platform carries the four feet (on their shims) with a margin, not the whole base: that keeps it inside the
    # 349 x 610 mm offcut of the left deck plate (G71)
    ffeet = [sv for sv in P["furnace"]["shape"].val().Solids() if abs(sv.BoundingBox().zmin - fb.zmin) < 0.05]
    fc = [sv.BoundingBox().center for sv in ffeet]
    m = f.riser_margin + f.shim_d / 2
    rx0, rx1 = min(c.x for c in fc) - m, max(c.x for c in fc) + m
    ry0, ry1 = min(c.y for c in fc) - m, max(c.y for c in fc) + m
    lay.riser_size = (rx1 - rx0, ry1 - ry0)
    avoid_deck.append((rx0 - 8, rx1 + 8, ry0 - 8, ry1 + 8))   # no deck-screw head under the platform
    deck_pts = _plate_screw_points(p, xs + list(f.x_cross), ys, ring_top=zd0, avoid=avoid_deck)
    dk_scr = []
    for (x, y, along) in deck_pts:
        deck = deck.cut(_cyl(f.clear_m6 / 2, (x, y, zd0 - 1), (0, 0, 1), p.deck_t + 2))
        tn_top.append(tnut((x, y, zd0), (0, 0, 1), along))
        dk_scr.append(screw((x, y, p.z_deck), (0, 0, -1), 20.0))
        lay.joints.append(("deck to top rail", 20.0, p.deck_t, "deck_screws"))
    lay.screws[20.0] = lay.screws.get(20.0, 0) + len(dk_scr)

    # ---------------------------------------------------------------- gas panel: two posts on the deck, plate behind them
    posts, panel_scr = [], []
    zp0, zp1 = p.z_deck, f.panel_top
    for px in post_x:
        posts.append(rail("z", px, post_y, zp0, zp1))
        lay.rails.append(("gas panel post", "z", zp1 - zp0, "gas_panel_posts"))
        inner = 1 if px < -600 else -1             # toward the other post
        # front bracket (-Y face of the post) and inner-side bracket, both screwed into tapped deck holes
        for corner, into_b in (((px, post_y - h, p.z_deck), (0, 1, 0)),
                               ((px + inner * h, post_y, p.z_deck), (-inner, 0, 0))):
            sols = bracket(corner, (0, 0, -1), into_b, nut_a=False, nut_b=True)
            posts.extend(sols)
            lay.brackets += 1
            # tapped M6 hole in the deck under leg A's screw: 15 mm from the corner, away from the post
            away = tuple(-v for v in into_b)
            hx, hy = corner[0] + 15 * away[0], corner[1] + 15 * away[1]
            deck = deck.cut(_cyl(3.0, (hx, hy, zd0 + 2.0), (0, 0, 1), p.deck_t))   # 6.0 = screw major diameter
            lay.joints.append(("post bracket to tapped deck", 12.0, 5.0, "gas_panel_posts"))
            lay.tapped.append(("post bracket M6 x 12 in the deck", 6.0, 12.0, BRACKET.T_SEAT, p.deck_t - 2.0))
    yp0, yp1 = p.deck_y, p.deck_y + f.plate_t_panel
    zpl0 = zd0 - s                                   # plate covers the back top rail's back face
    panel = _box(f.panel_x[0], f.panel_x[1], yp0, yp1, zpl0, zp1)
    panel_pts = [((x, zd0 - h), "rail") for x in (-900.0, -655.0, -410.0)]
    panel_pts += [((px, z), "post") for px in post_x for z in (-150.0, 0.0, 150.0)]
    for (x, z), what in panel_pts:
        panel = panel.cut(_cyl(f.clear_m6 / 2, (x, yp0 - 1, z), (0, 1, 0), f.plate_t_panel + 2))
        along = (1, 0, 0) if what == "rail" else (0, 0, 1)
        (tn_top if what == "rail" else posts).append(tnut((x, p.deck_y, z), (0, 1, 0), along))
        panel_scr.append(screw((x, yp1, z), (0, -1, 0), 12.0))
        lay.joints.append((f"gas panel to {what}", 12.0, f.plate_t_panel, "gas_panel_screws"))
    for (x, z, d) in _panel_holes(P, f, p.deck_y):
        panel = panel.cut(_cyl(d / 2, (x, yp0 - 1, z), (0, 1, 0), f.plate_t_panel + 2))
    lay.screws[12.0] = lay.screws.get(12.0, 0) + len(panel_scr)

    # ---------------------------------------------------------------- cell stands: V-groove blocks under the +-X CF joints
    # v4 note 1:58: a round cradle holds the flange up and sideways but lets the cross roll about its axis and slide along
    # it; a 90 deg V holds the same two directions through two lines and adds no constraint (supports.py)
    c, R45 = p.cross_c2f, p.cf45_od / 2
    half = math.radians(f.v_angle / 2)
    z_apex = -R45 / math.sin(half)                    # V faces tangent to the flange OD
    vw, vd = f.v_relief
    stands, st_scr = [], []
    for sg in (1, -1):
        xc = sg * c
        blk = _box(xc - f.stand_w / 2, xc + f.stand_w / 2, -f.stand_d / 2, f.stand_d / 2, p.z_deck, f.stand_top)
        L = 120.0
        vee = (cq.Workplane("YZ", origin=(xc - f.stand_w, 0, 0))
               .polyline([(0.0, z_apex), (L * math.tan(half), z_apex + L), (-L * math.tan(half), z_apex + L)]).close()
               .extrude(2 * f.stand_w).val())
        blk = blk.cut(vee).cut(_box(xc - f.stand_w, xc + f.stand_w, -vw / 2, vw / 2, z_apex - vd, z_apex + 1.0))
        blk = blk.cut(_cyl(4.0, (xc - f.stand_w, 0, f.loc_z), (1, 0, 0), 2 * f.stand_w))   # M8 jack screw, tapped through
        for dx in (-12.7, 12.7):
            for dy in (-35.0, 35.0):
                hx, hy = xc + dx, dy
                blk = blk.cut(_cyl(3.0, (hx, hy, p.z_deck), (0, 0, 1), 15.0))         # tapped M6, 15 deep
                deck = deck.cut(_cyl(f.clear_m6 / 2, (hx, hy, zd0 - 1), (0, 0, 1), p.deck_t + 2))
                st_scr.append(screw((hx, hy, zd0), (0, 0, 1), 25.0))
                lay.joints.append(("deck to stand (tapped)", 25.0, p.deck_t, "cell_stand_screws"))
                lay.tapped.append(("deck to cell stand, M6 x 25", 6.0, 25.0, p.deck_t, 15.0))
        stands.append(blk)
    lay.screws[25.0] = lay.screws.get(25.0, 0) + len(st_scr)
    loc, loc_scr, hold, hold_hw, hold_brk = _locator_and_holddown(p, f, R45, zd0, lay)
    for x, y in [(x, y) for x in (-12.7, 12.7) for y in (-1, 1)]:                     # posts' M6 screws: deck holes
        yy = y * (f.loc_post_y0 + f.loc_post[1] / 2)
        deck = deck.cut(_cyl(f.clear_m6 / 2, (x, yy, zd0 - 1), (0, 0, 1), p.deck_t + 2))
    stands = [_holddown_taps(b, p, f) if b.BoundingBox().center.x < 0 else b for b in stands]   # stand A (-X)
    water = _water()                                                     # cooling coil's tails: 1/2 in. holes with
    for sx in (-1, 1):                                                   # grommets (G50c), behind the cross
        deck = deck.cut(_cyl(water.GROMMET_HOLE / 2, (sx * water.X_PASS, water.Y_PASS, zd0 - 1), (0, 0, 1),
                             p.deck_t + 2))

    # ---------------------------------------------------------------- furnace platform on the deck, shims under the feet
    # MTI's tube axis is 282.8 mm above its feet (cad/library/mti/OTF-1200X-S), the cell's 300 mm above the deck top:
    # the 1/2 in. platform plus a faced shim under each foot make up the rest, and the shims set the axis (+-4.5 mm).
    zr0, zr1 = p.z_deck, p.z_deck + f.riser_t
    lay.furnace_shim = fb.zmin - zr1
    plat = _box(rx0, rx1, ry0, ry1, zr0, zr1)
    riser, ri_scr, shims = [], [], []
    for ft in ffeet:
        c0 = ft.BoundingBox().center
        if lay.furnace_shim > 0.01:
            shims.append(_cyl(f.shim_d / 2, (c0.x, c0.y, zr1), (0, 0, 1), lay.furnace_shim))
    ins = f.riser_post_inset
    cb_d, cb_h = f.riser_cb6
    xm, ym = (rx0 + rx1) / 2, (ry0 + ry1) / 2
    for x, y in ((rx0 + ins, ym), (rx1 - ins, ym), (xm, ry0 + ins), (xm, ry1 - ins)):   # edge midpoints, clear of
        if True:                                                                          # the feet and their shims
            lay.riser_posts.append((x, y))
            plat = plat.cut(_cyl(f.clear_m6 / 2, (x, y, zr0 - 1), (0, 0, 1), f.riser_t + 2))
            plat = plat.cut(_cyl(cb_d / 2, (x, y, zr1 - cb_h), (0, 0, 1), cb_h + 1))     # counterbore for the M6 head
            deck = deck.cut(_cyl(3.0, (x, y, zd0), (0, 0, 1), p.deck_t + 1))             # tapped M6 through the deck
            ri_scr.append(screw((x, y, zr1 - cb_h), (0, 0, -1), f.riser_screw))
            lay.tapped.append(("furnace platform to deck, M6 x 20", 6.0, f.riser_screw, f.riser_t - cb_h, p.deck_t))
    riser.append(plat)

    shapes = {
        "frame": _compound(low + feet + tn_low),
        "frame_top": _compound(top + tn_top),
        "shelf": _split(shelf.clean(), f.x_seam),
        "shelf_screws": _compound(sh_scr),
        "deck": _split(deck.clean(), f.x_seam),
        "deck_screws": _compound(dk_scr),
        "gas_panel_posts": _compound(posts),
        "gas_panel": panel.clean(),
        "gas_panel_screws": _compound(panel_scr),
        "cell_stand": _compound(stands),
        "cell_stand_screws": _compound(st_scr),
        "furnace_riser": _compound(riser),
        "furnace_riser_screws": _compound(ri_scr),
        "furnace_shims": _compound(shims),
        "cell_locator": _compound(loc),
        "cell_locator_screws": _compound(loc_scr),
        "cell_holddown": _compound(hold),
        "cell_holddown_brackets": _compound(hold_brk),
        "cell_holddown_hw": _compound(hold_hw),
    }
    lay.tnuts = len(tn_low) + len(tn_top) + sum(1 for _, what in panel_pts if what == "post")
    return shapes, lay


def _split(plate: cq.Shape, x_seam: float) -> cq.Shape:
    """Two plates meeting at x = x_seam (the seam lies over the touching pair of cross rails)."""
    bb = plate.BoundingBox()
    left = plate.intersect(_box(bb.xmin - 1, x_seam, bb.ymin - 1, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    right = plate.intersect(_box(x_seam, bb.xmax + 1, bb.ymin - 1, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1))
    return _compound([s for part in (left, right) for s in part.Solids()])


def _plate_screw_points(p, xs, ys, ring_top, avoid):
    """Screw points on a ring's top slots: three per X-rail bay, two per Y rail; `avoid` boxes are skipped.
    Returns (x, y, rail axis)."""
    pts = []
    for y in ys:
        for x0, x1 in zip(sorted(xs)[:-1], sorted(xs)[1:]):
            if x1 - x0 < 200:
                continue
            for frac in (0.2, 0.5, 0.8):
                pts.append((x0 + frac * (x1 - x0), y, (1, 0, 0)))
    for x in xs:
        for y in (-135.0, 135.0):
            pts.append((x, y, (0, 1, 0)))
    out = []
    for x, y, a in pts:
        if any(b[0] <= x <= b[1] and b[2] <= y <= b[3] for b in avoid):
            continue
        out.append((round(x, 1), y, a))
    return out


def _controls_group():
    path = Path(__file__).resolve().parent / "controls.py"
    key = "growth_cad_group_controls"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


def _controls_keepout(p):
    """(x0, x1, y0, y1) of the controls enclosure under the deck, or None."""
    g = _controls_group()
    return g.keepout(p) if hasattr(g, "keepout") else None


def _controls_footprint(p):
    g = _controls_group()
    if not hasattr(g, "footprint"):
        return []
    fp = g.footprint(p)
    return list(fp) if fp and isinstance(fp[0], (tuple, list)) else ([fp] if fp else [])


def _controls_holes(p, z0, z1, f):
    g = _controls_group()
    holes = g.shelf_holes(p) if hasattr(g, "shelf_holes") else []
    cut = [_cyl(d / 2, (x, y, z0 - 1), (0, 0, 1), z1 - z0 + 2) for x, y, d in holes]
    return _compound(cut) if cut else _box(0, 0.001, 0, 0.001, 1e6, 1e6 + 0.001)


def _panel_holes(P, f, y_face):
    """Holes for what the gas group mounts on the panel: its `panel_holes` (x, z, d) when it gives them,
    else two M4 clearance holes per MFC and per valve body (agent-proposed defaults)."""
    holes = []
    for n, d in P.items():
        if d.get("panel_holes"):
            holes += list(d["panel_holes"])
            continue
        if n.startswith("mfc_") or n == "gas_valves":
            for sol in d["shape"].val().Solids():
                b = sol.BoundingBox()
                if b.ymax < y_face - 1.0:                # only bodies that reach the panel face
                    continue
                dz = FP.mfc_hole_dz if n.startswith("mfc_") else min(10.0, b.zlen / 4)
                holes += [(b.center.x, b.center.z - dz, FP.panel_hole_d), (b.center.x, b.center.z + dz, FP.panel_hole_d)]
    return holes


# ------------------------------------------------------------------------------------------- checks
def check(p, P: dict) -> list[tuple[str, bool, str]]:
    """Frame-specific checks (model.check() adds them): screw reach in every slot joint, rail cut lengths."""
    f = FP
    lay = layout(p, P)
    R = []
    bad = []
    for what, L, grip, _ in lay.joints:
        if "tapped" in what:
            continue
        tip = L - grip                                  # below the rail face
        nut_bottom = f.lip + f.nut_t
        if not (nut_bottom <= tip <= f.slot_floor - 0.5):
            bad.append(f"{what}: M6 x {L:g} through {grip:g} mm ends {tip:.2f} mm below the face")
    R.append(("frame: every slot screw passes its nut and stops 0.5 mm short of the slot floor", not bad,
              f"{len(lay.joints)} joints; window {f.lip + f.nut_t:.1f} to {f.slot_floor - 0.5:.1f} mm below the face"
              + ("" if not bad else "; " + "; ".join(sorted(set(bad))[:4]))))
    short, deep = [], []
    for what, d, L, grip, depth in lay.tapped:
        eng = L - grip
        if eng < 1.0 * d:
            short.append(f"{what}: {eng:.1f} mm engaged")
        if eng > depth - 0.5:
            deep.append(f"{what}: {eng:.1f} mm in a {depth:.1f} mm thread")
    R.append(("frame: tapped joints engage at least one diameter and stop 0.5 mm short of the thread bottom",
              not short and not deep, f"{len(lay.tapped)} joints, min engagement "
              f"{min(L - g for _, _, L, g, _ in lay.tapped):.1f} mm" + ("" if not (short or deep) else "; " + "; ".join((short + deep)[:4]))))
    hits, n_pairs = [], 0
    for name, shape in _CACHE[_key(p, P)][0].items():
        sols = list(shape.Solids()) if hasattr(shape, "Solids") else [shape]
        bbs = [x.BoundingBox() for x in sols]
        for i in range(len(sols)):
            for j in range(i + 1, len(sols)):
                a, b = bbs[i], bbs[j]
                if (a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin
                        or a.zmax < b.zmin or b.zmax < a.zmin):
                    continue
                n_pairs += 1
                v = sols[i].intersect(sols[j]).Volume()
                if v > 1e-3:
                    hits.append(f"{name}: solids {i}/{j} {v:.2f} mm3")
    lo, hi = getattr(p, "furnace_shim_range", (0.0, 9.0))
    t = lay.furnace_shim
    R.append(("frame: furnace feet on shims that can set the tube axis +-4.5 mm", lo <= t <= hi and t - lo >= 4.0
              and hi - t >= 4.0, f"shim {t:.2f} mm under each foot (range {lo:g} to {hi:g} mm)"))
    a, b = sorted(lay.riser_size)
    R.append(("frame: furnace platform fits the left deck plate's offcut (349 x 610 mm, G71)", a <= 349.0 and b <= 609.0,
              f"{lay.riser_size[0]:.1f} x {lay.riser_size[1]:.1f} mm"))
    R.append(("frame: no overlap inside the frame's multi-solid parts (rails, brackets, nuts, screws, feet)",
              not hits, f"{n_pairs} touching or near pairs tested" + ("" if not hits else "; " + "; ".join(hits[:5]))))
    odd = [r for r in lay.rails if r[0] != "riser post" and abs(r[2] - cut_len(r[2])) > 1e-6]
    R.append(("frame: rail lengths are McMaster cut steps (0.25 cm)", not odd,
              f"{len(lay.rails)} rails" + ("" if not odd else "; off-step: " + ", ".join(f"{r[0]} {r[2]:.2f}" for r in odd))))
    return R


def cut_list(p, P: dict) -> list[tuple[str, float, int, str]]:
    """(member, length mm, count, CAD part), riser posts at their faced length."""
    lay = layout(p, P)
    from collections import Counter
    cnt = Counter((r[0], round(r[2], 2), r[3]) for r in lay.rails)
    return [(m, L, n, g) for (m, L, g), n in sorted(cnt.items(), key=lambda kv: (-kv[0][1], kv[0][0]))]
