"""Growth module controls: enclosure hung on the back legs, its subpanel and DIN-rail contents, door-mounted limit
controllers, and the heater supply and DAQ on the shelf.

BOM lines `growth: controls` (G80 to G85 and their lettered lines). Called once from `model.build()`, after
groups/frame.py, whose rail, bracket, T-nut and screw helpers it uses for the hanger rails. Coordinates as in
model.py: mm, +X along the gas flow, -Y toward the robot (the front), +Z up.

Layout (agent-proposed; every part from cad/library, numbers in each part.yaml):
  Saginaw SCE-16H1208LP (16 x 12 x 8 in.) hangs by its four feet (0.44 in. holes on 9.50 x 17.19 in.) on two
  675 mm 5537T902 rails between the back legs, door to the front. Feet screws: M6 x 12 button heads with
  large-OD washers into end-feed T-nuts in the rails' front slots.
  Subpanel SCE-16P12 (13 x 9 in.) on the enclosure's studs, three 200 mm DIN rails (DN-R35S1-2):
    row A  four WEG CWBS12-33-30C03 safety contactors (two in series per heater, BOM G85)
    row B  Eaton FAZ-C20-2-NA-L (furnace branch), FAZ-C6-2-NA-L (supplies branch), Mean Well HDR-150-24
    row C  16 DN-T12-A feed-through terminals, end cover, 2 DN-G10 ground blocks
    every row closed by two DN-EB35 end brackets
  Two Omron E5CC-QX2ASM-800 limit controllers in 45 mm cutouts in the door, in front of row C: 59.0 mm behind the
  door's outer face as drawn, 72.1 mm with the E53-COV17 terminal cover each should get (its 100-240 VAC terminals
  are bare without it; reconstruction 15). The cover goes on from behind after wiring, so it is not drawn on the
  part the assembly replay pushes through the cutout; check() keeps its depth clear. Row A's contactors, 132.9 mm
  deep with their front contact block, leave 64 mm there.
  TDK-Lambda Z20-10-U (stage heater supply) and the LabJack T7 sit on the right shelf plate, clear of the
  pump and of the shelf screws. The T7 hangs on two M4 x 14 button heads standing in the tapped shelf: it is
  lowered over them, heads up through its floor keyholes, and slid 7.6 mm until the shanks sit in the keyholes'
  narrow lobes (daq_keyhole(); the heads ride 0.4 mm over the keyhole bosses inside the case). The Z+ stands
  89.5 mm tall on its rubber legs, 388 mm deep overall (12 mm knobs, 350 mm case, 26 mm busbars), and keeps the
  maker's 55 mm clear behind its rear panel (check() below).
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "cad" / "library"))
import libcad  # noqa: E402

ENCL = (-830.0, -620.0)      # enclosure center x, z (agent-proposed): x as before (the furnace now stands on a flat
                             #   platform, so no riser screws below the deck); z 20 mm lower than rev A because the deck
                             #   came down 40 mm for the MTI furnace: the upper hanger rail stays 14 mm under the top
                             #   ring's corner brackets and the lower feet 38 mm above the shelf ring
Y_RAIL_FACE = 270.0          # front face of the back legs and hanger rails (frame: legs at y = 285)
FOOT_BACK = -107.06          # foot back face in the enclosure frame (vendor STEP)
WASHER = (18.0, 6.4, 1.6)    # M6 large-OD washer OD, ID, thickness (ISO 7093; McMaster part to confirm)
DIN_PITCH = {"A": 95.0, "B": -5.0, "C": -115.0}   # row center lines above the enclosure center (agent-proposed)
DIN_LEN = 200.0              # each DIN rail cut from DN-R35S1-2 (1 m)
N_TB, N_GND = 16, 2          # terminals: 24 V and 0 V distribution, heater and furnace feeds, interlock loop, spares
E5CC_X = (-45.0, 45.0)       # limit controllers across the door, x from the enclosure center
E5CC_Z = -115.0              # in front of row C
SUPPLY = (-95.0, -270.0)     # Z20-10-U: center x, front-panel y on the right shelf plate
DAQ = (94.0, -231.0)         # LabJack T7: center x, center y on the right shelf plate, seated (after its slide)
DAQ_SCREW = 14.0             # M4 x 14 button head standing in the tapped shelf; the T7's keyholes hang on its head
M4_HEAD = (7.6, 2.2)         # ISO 7380 M4 head (McMaster 92095A193 page, 2026-12-23: 7.6 x 2.2 mm, 2.5 mm hex)
DAQ_HEAD_GAP = 0.4           # head underside above the T7's keyhole bosses, so the T7 slides under the heads
                             #   (agent-proposed; with 14 mm screws it leaves 5.5 mm of thread in the 6.35 mm shelf)
DAQ_HEAD_ROOM = 3.0          # room for the head inside the case above the bosses: 0.4 + 2.2 + 0.4 mm (agent-proposed;
                             #   the T7 reconstruction is an envelope, solid there; measure a real T7 before the build)
DAQ_LOBE = 1                 # the lobe the screws end in: +1 is the T7's (+X, -Z) lobe, so the T7 slides -X and -Y

_CACHE: dict = {}


def _lib(ref):
    return libcad.load_module(ref)


def _frame():
    path = Path(__file__).resolve().parent / "frame.py"
    key = "growth_cad_group_frame"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


def _loc(ex, ey, ez, t):
    return _frame()._location(ex, ey, ez, t)


def _moved(shape, ex, ey, ez, t):
    return shape.moved(_loc(ex, ey, ez, t))


# enclosure frame -> world: x -> x, y (up) -> z, z (out through the door) -> -y
EX, EY, EZ = (1, 0, 0), (0, 0, 1), (0, -1, 0)


def _encl_origin():
    xc, zc = ENCL
    return (xc, Y_RAIL_FACE + FOOT_BACK, zc)      # local z = FOOT_BACK lands on the rail face


def _to_world_encl(pt):
    o = _encl_origin()
    return (o[0] + pt[0], o[1] - pt[2], o[2] + pt[1])


def footprint(p):
    """Boxes (x0, x1, y0, y1) taken on the shelf (the heater supply and the DAQ), 5 mm around each; frame.py keeps
    its shelf screws out of them."""
    sx, sy = SUPPLY
    dx, dy = DAQ
    return [(sx - 35 - 5, sx + 35 + 5, sy - 5, sy + 350 + 5),
            (dx - 94 - 5, dx + 94 + 5, dy - 39 - 5, dy + 39 + 5)]


def frame_items(p):
    """What the hangers take from the frame's BOM lines (G70b rails, G70e brackets, G70f T-nuts, G70h screws) and the
    washer line G80i; bom and steps scripts add these to the frame's own counts."""
    f = _frame().FP
    x0, x1 = p.deck_x0 + f.s / 2, f.x_mid
    rail_len = (x1 - f.s / 2) - (x0 + f.s / 2)
    return {"rail_len": rail_len, "rails": 2, "brackets": 4, "tnuts": 4, "m6x12": 4, "washers": 4}


def keepout(p):
    """(x0, x1, y0, y1): the enclosure's plan outline (door shut), for frame.py's furnace-riser posts."""
    xc, _ = ENCL
    y_back = Y_RAIL_FACE
    y_door = _encl_origin()[1] - 130.38                # door handle and latches, enclosure frame z = 130.38 (vendor STEP)
    return (xc - 152.4, xc + 152.4, y_door, y_back)


def daq_keyhole(p=None) -> dict:
    """The T7's keyhole mount in world terms. The screws stand in the shelf with their heads' undersides ``head_z``
    above its top. The T7 is lowered with its keyhole reliefs (8.6 mm) over the heads (7.6 mm), then slides
    ``slide_mm`` along ``slide`` until the screws sit in the keyholes' narrow lobes (4.3 mm), under the bosses.
    ``lobe`` is where a screw ends up from its keyhole's center (x, y)."""
    t7 = _lib("labjack/T7")
    lx, lz = DAQ_LOBE * t7.LOBE[0], -DAQ_LOBE * t7.LOBE[1]     # the lobe from the keyhole center, T7 frame (x, z)
    lobe = (lx, -lz)                                           # world (x, y): the T7's z is world -y
    mm = math.hypot(*lobe)
    return dict(lobe=lobe, slide=(-lobe[0] / mm, -lobe[1] / mm, 0.0), slide_mm=mm,
                head_z=(t7.Y_FLOOR - t7.Y0) + DAQ_HEAD_GAP, thread_mm=DAQ_SCREW - (t7.Y_FLOOR - t7.Y0) - DAQ_HEAD_GAP)


def shelf_holes(p):
    """(x, y, d): two M4 holes tapped through the shelf under the seated T7's keyhole lobes, where its screws stand
    (drawn at the 4.0 major diameter)."""
    dx, dy = DAQ
    s = _lib("labjack/T7").DATUMS["mount_slots"]["points"]
    lo = daq_keyhole(p)["lobe"]
    return [(dx + pt[0] + lo[0], dy - pt[2] + lo[1], 4.0) for pt in s]


def _daq_head_room(t7):
    """What the T7 reconstruction (an envelope, solid above the keyhole bosses) leaves out: the room inside the case
    that each screw head passes into through the keyhole relief and slides along to either lobe, as wide as the
    relief, from the bosses' top up DAQ_HEAD_ROOM. T7 frame."""
    y0, r = t7.Y_FLOOR - 0.05, t7.SLOT_R
    room = None
    for xc in (-t7.SLOT_X, t7.SLOT_X):
        for s in (-1, 1):
            lx, lz = s * t7.LOBE[0], -s * t7.LOBE[1]
            w = (cq.Workplane("XZ", origin=(0, y0, 0)).center(xc + lx / 2, lz / 2)
                 .slot2D(math.hypot(lx, lz) + 2 * r, 2 * r, math.degrees(math.atan2(lz, lx))).extrude(-(DAQ_HEAD_ROOM + 0.05)))
            room = w if room is None else room.union(w)
    return room


def build(p, P: dict, part) -> dict:
    """Return the controls parts. p: model Params; P: the parts built so far (the frame included); part: model.part()."""
    key = (p.shelf_z, p.z_deck, p.deck_t, p.leg_h, ENCL)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = _build(p, P)
    shapes = _CACHE[key]
    spec = {  # name: (material, color, BOM line, step, explode)
        "controls_hangers": ("aluminum 6061", "#d0d5da", "G70b", 3, (0, -150, 0)),
        "controls_hanger_screws": ("stainless 18-8", "#8c939a", "G70h", 3, (0, -260, 0)),
        "controls_box": ("steel, ANSI 61 gray", "#9a9c9e", "G80", 3, (0, -380, 0)),
        "controls_subpanel": ("steel, white", "#f2f2f0", "G80a", 3, (0, -520, 0)),
        "controls_din": ("steel", "#b8bcc0", "G80b", 3, (0, -560, 0)),
        "contactors": (None, "#5b6670", "G85", 3, (0, -600, 0)),
        "breakers": (None, "#e9e9e6", "G80c", 3, (0, -600, 0)),
        "psu_24v": (None, "#c8ccd0", "G82", 3, (0, -600, 0)),
        "terminal_blocks": (None, "#a7abaf", "G80e", 3, (0, -600, 0)),
        "limit_controllers": (None, "#2b2b2b", "G83", 3, (0, -700, 0)),
        "limit_controller_adapters": (None, "#3a3a3a", "G83", 3, (0, -640, 0)),
        "heater_supply": (None, "#d4d6d8", "G84", 3, (0, -300, 0)),
        "daq": (None, "#cfd4c8", "G81", 3, (0, 0, 120)),
        "daq_screws": ("stainless 18-8", "#8c939a", "G81a", 3, (0, 0, 200)),
    }
    return {n: part(shapes[n], mat, col, bom, step, explode=ex) for n, (mat, col, bom, step, ex) in spec.items()}


def _place_din(shape, x_world, z_row, y_crown):
    """DIN device frame (X along the rail, Y up, Z out of the panel; z = 0 on the crown) -> world."""
    return _moved(shape, EX, EY, EZ, (x_world, y_crown, z_row))


def _build(p, P: dict) -> dict:
    fr = _frame()
    f = fr.FP
    h = f.s / 2
    xc, zc = ENCL
    out = {}

    # ---------------------------------------------------------------- hanger rails between the back legs
    x0, x1 = p.deck_x0 + h, fr.FP.x_mid                 # back legs (x = -1035, -330)
    y_rail = p.deck_y - h
    feet = [(xc + sx * 120.65, zc + sz * 218.3) for sx in (-1, 1) for sz in (-1, 1)]   # 9.50 x 17.19 in. holes
    hang, scr = [], []
    for zr in sorted({z for _, z in feet}):
        hang.append(fr.rail("x", y_rail, zr, x0 + h, x1 - h))
        for xe, sg in ((x0 + h, -1), (x1 - h, 1)):
            hang.extend(fr.bracket((xe, y_rail, zr - h), (0, 0, 1), (sg, 0, 0)))
    w_od, w_id, w_t = WASHER
    for x, z in feet:
        hang.append(fr.tnut((x, Y_RAIL_FACE, z), (0, -1, 0), (1, 0, 0)))
        washer = (cq.Workplane("XZ").circle(w_od / 2).circle(w_id / 2).extrude(w_t)        # XZ normal is -Y
                  .translate((x, Y_RAIL_FACE - 2.66, z)).val())
        scr.append(washer)
        scr.append(fr.screw((x, Y_RAIL_FACE - 2.66 - w_t, z), (0, 1, 0), 12.0))
    out["controls_hangers"] = cq.Compound.makeCompound(hang)
    out["controls_hanger_screws"] = cq.Compound.makeCompound(scr)

    # ---------------------------------------------------------------- enclosure, door cutouts for the limit controllers
    o = _encl_origin()
    encl = _lib("automationdirect/SCE-16H1208LP").drawing().val()
    e5 = _lib("omron/E5CC-QX2ASM-800")
    door_z = 122.2                                       # door outer face, enclosure frame (vendor STEP)
    cut = [cq.Solid.makeBox(e5.CUTOUT, e5.CUTOUT, 40.0, cq.Vector(dx - e5.CUTOUT / 2, E5CC_Z - e5.CUTOUT / 2, door_z - 30.0))
           for dx in E5CC_X]
    encl = encl.cut(cq.Compound.makeCompound(cut))
    out["controls_box"] = _moved(encl, EX, EY, EZ, o)

    # ---------------------------------------------------------------- subpanel and DIN rails
    sp = _lib("automationdirect/SCE-16P12")
    sp_front_local = -87.0 + 2.64                        # panel seated on the studs at z = -87.0 (vendor STEP)
    y_sp_front = o[1] - sp_front_local
    out["controls_subpanel"] = _moved(sp.drawing().val(), EX, EY, EZ, (xc, y_sp_front, zc))
    rail = _lib("automationdirect/DN-R35S1-2")
    y_crown = y_sp_front - rail.HT
    rails = []
    for row, dz in DIN_PITCH.items():
        r = rail.drawing(DIN_LEN).val()                  # x = 0..L, back at z = -7.5
        rails.append(_moved(r, EX, EY, EZ, (xc - DIN_LEN / 2, y_crown, zc + dz)))
    out["controls_din"] = cq.Compound.makeCompound(rails)

    def rail_cut(w):
        """The rail's EN 60715 profile (as DN-R35S1-2 draws it since issue 48: base on the panel, 1 mm lips out to
        35 mm at the front, z = -1 to 0) over a device's width, in the DIN device frame. The library models' clips
        were drawn for the profile the wrong way up, so each device takes this out of its back where it clips on,
        as its real clip channel does; the seat (the device's back on the lips' front face, z = 0) is unchanged."""
        c, o, W2, H, T = rail.CROWN / 2, rail.CROWN / 2 + rail.T, rail.W / 2, rail.HT, rail.T
        pts = [(-W2, 0.0), (-c, 0.0), (-c, -H + T), (c, -H + T), (c, 0.0), (W2, 0.0), (W2, -T), (o, -T), (o, -H),
               (-o, -H), (-o, -T), (-W2, -T)]
        return cq.Workplane("YZ").polyline(pts).close().extrude(w + 2.0).translate((-w / 2 - 1.0, 0, 0)).val()

    def row_items(items, dz):
        """items: list of (library ref, count); packed left to right from the rail's center."""
        width = sum(_lib(ref).WIDTH * n for ref, n in items)
        x = xc - width / 2
        placed = {}
        for ref, n in items:
            m = _lib(ref)
            sol = m.drawing().val()
            sol = sol.cut(rail_cut(m.WIDTH))
            for _ in range(n):
                placed.setdefault(ref, []).append(_place_din(sol, x + m.WIDTH / 2, zc + dz, y_crown))
                x += m.WIDTH
        return placed

    EB, CW, FAZ20, FAZ6, PSU = ("automationdirect/DN-EB35MN", "automationdirect/CWBS12-33-30C03", "automationdirect/FAZ-C20-2-NA-L",
                                "automationdirect/FAZ-C6-2-NA-L", "mean-well/HDR-150-24")
    TB, EC, GND = "automationdirect/DN-T12-A", "automationdirect/DN-EC1210MN", "automationdirect/DN-G10-10"
    a = row_items([(EB, 1), (CW, 4), (EB, 1)], DIN_PITCH["A"])
    b = row_items([(EB, 1), (FAZ20, 1), (FAZ6, 1), (PSU, 1), (EB, 1)], DIN_PITCH["B"])
    c = row_items([(EB, 1), (TB, N_TB), (EC, 1), (GND, N_GND), (EB, 1)], DIN_PITCH["C"])
    out["contactors"] = cq.Compound.makeCompound(a[CW])
    out["breakers"] = cq.Compound.makeCompound(b[FAZ20] + b[FAZ6])
    out["psu_24v"] = cq.Compound.makeCompound(b[PSU])
    out["terminal_blocks"] = cq.Compound.makeCompound(a[EB] + b[EB] + c[EB] + c[TB] + c[EC] + c[GND])

    # ---------------------------------------------------------------- limit controllers in the door
    # the controller goes in through the 45 mm cutout from the front; its mounting adapter (58 mm over the bars, in
    # the box) cannot pass the cutout, so it is its own part, slid on from behind (PR 40 integration)
    lc, la = [], []
    for dx in E5CC_X:
        wx, wy, wz = _to_world_encl((dx, E5CC_Z, door_z))
        lc.append(_moved(e5.drawing(adapter=False).val(), EX, EY, EZ, (wx, wy, wz)))
        la.append(_moved(e5.adapter_part().val(), EX, EY, EZ, (wx, wy, wz)))
    out["limit_controllers"] = cq.Compound.makeCompound(lc)
    out["limit_controller_adapters"] = cq.Compound.makeCompound(la)

    # ---------------------------------------------------------------- heater supply and DAQ on the shelf
    zs = p.shelf_z + f.plate_t_shelf
    sx, sy = SUPPLY
    out["heater_supply"] = _lib("tdk-lambda/Z20-10-U").drawing().val().translate(cq.Vector(sx, sy, zs))
    t7 = _lib("labjack/T7")
    dx, dy = DAQ
    # T7 frame: X along, Y up from the base (base y = -17.34), Z across -> world: x, z, -y... keep its axes: X->X, Y->Z, Z->-Y
    daq = _moved(t7.drawing().cut(_daq_head_room(t7)).val(), (1, 0, 0), (0, 0, 1), (0, -1, 0), (dx, dy, zs - t7.Y0))
    out["daq"] = daq
    sc = []
    hz = zs + daq_keyhole(p)["head_z"]
    for x, y, _ in shelf_holes(p):
        head = cq.Solid.makeCylinder(M4_HEAD[0] / 2, M4_HEAD[1], cq.Vector(x, y, hz))
        shank = cq.Solid.makeCylinder(2.0, DAQ_SCREW, cq.Vector(x, y, hz - DAQ_SCREW))
        sc.append(head.fuse(shank).clean())
    out["daq_screws"] = cq.Compound.makeCompound(sc)
    return out


def check(p, parts: dict) -> list[tuple[str, bool, str]]:
    """Room the reconstructions ask for around the controls: the Z20-10-U's 55 mm rear keep-out (busbars and
    airflow, full width and height behind the rear panel), 12 mm in front of its panel for the knobs, and each E5CC
    with its E53-COV17 terminal cover (72.1 mm behind the door)."""
    e5 = _lib("omron/E5CC-QX2ASM-800")
    door_z = 122.2                                       # door outer face, enclosure frame (as in build())
    hit = []
    for dx in E5CC_X:
        wx, wy, wz = _to_world_encl((dx, E5CC_Z, door_z))
        sh = _moved(e5.drawing(cover=True).val(), EX, EY, EZ, (wx, wy, wz))
        bb = sh.BoundingBox()
        for n, d in parts.items():
            if n in ("limit_controllers", "limit_controller_adapters"):
                continue
            o = d["shape"].val() if hasattr(d["shape"], "val") else d["shape"]
            b = o.BoundingBox()
            if b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin or b.zmax < bb.zmin or bb.zmax < b.zmin:
                continue
            v = sh.intersect(o).Volume()
            if v > 1e-3:
                hit.append(f"E5CC at {dx:+.0f}: {n} ({v:.0f} mm3)")
    rows = [("limit controllers with their E53-COV17 terminal covers (72.1 mm behind the door's face) clear", not hit,
             "clear" if not hit else "; ".join(hit))]
    z = _lib("tdk-lambda/Z20-10-U")
    zs = p.shelf_z + _frame().FP.plate_t_shelf
    sx, sy = SUPPLY
    zones = {"rear keep-out": cq.Solid.makeBox(z.W, z.REAR_KEEPOUT, z.H_TOTAL, cq.Vector(sx - z.W / 2, sy + z.D, zs)),
             "knob room": cq.Solid.makeBox(z.W, z.KNOB_PROUD, z.H_TOTAL, cq.Vector(sx - z.W / 2, sy - z.KNOB_PROUD, zs))}
    for what, box in zones.items():
        bb = box.BoundingBox()
        hit = []
        for n, d in parts.items():
            if n == "heater_supply":
                continue
            sh = d["shape"].val() if hasattr(d["shape"], "val") else d["shape"]
            b = sh.BoundingBox()
            if b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin or b.zmax < bb.zmin or bb.zmax < b.zmin:
                continue
            v = box.intersect(sh).Volume()
            if v > 1e-3:
                hit.append(f"{n} ({v:.0f} mm3)")
        rows.append((f"heater supply Z20-10-U {what} clear ({z.REAR_KEEPOUT if what == 'rear keep-out' else z.KNOB_PROUD:g} mm"
                     f" x {z.W:g} wide x {z.H_TOTAL:g} tall)", not hit, "clear" if not hit else "; ".join(hit)))
    # the T7's keyhole screws: the head passes the relief, the shank the lobe, and the thread stays in the shelf
    t7, kh, shelf_t = _lib("labjack/T7"), daq_keyhole(p), _frame().FP.plate_t_shelf
    thread, boss = kh["thread_mm"], t7.Y_FLOOR - t7.Y0
    fits = M4_HEAD[0] < 2 * t7.SLOT_R and 4.0 < t7.SLOT_D and kh["head_z"] + M4_HEAD[1] <= boss + DAQ_HEAD_ROOM
    rows.append((f"LabJack T7 keyhole screws M4 x {DAQ_SCREW:g}: head {M4_HEAD[0]:g} mm through the {2 * t7.SLOT_R:.2f} mm "
                 f"relief, shank in the {t7.SLOT_D:.2f} mm lobe, head {DAQ_HEAD_GAP:g} mm over the bosses, at least 5.0 mm "
                 f"of thread (1.25 d, agent-proposed) and no tip below the {shelf_t:g} mm shelf",
                 fits and 5.0 <= thread <= shelf_t,
                 f"{thread:.2f} mm of thread (an M4 x 10 would leave {thread - 4.0:.2f} mm); slide {kh['slide_mm']:.2f} mm"))
    return rows
