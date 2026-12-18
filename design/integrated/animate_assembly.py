#!/usr/bin/env python3
"""Animated assembly of the integrated instrument (issue 9), rendered from the subsystems' own CAD.

Part A builds the growth module from its 19 checked steps (design/growth/build/steps.json). Each part
slides in along the `insert` direction that check_assembly.py replays (400 mm, exact booleans); a part
with no insert direction fades in. Each step shows its title and BOM callouts with prices from
bom/bom.csv, and a running total of what has been fitted.

Part B puts the module in the robotics task's cell (room, benches, stations; design/robotics). The
in-situ camera train (design/in-situ) goes onto the growth deck on its own post stack (BA2 base, PH6
holder, TR6 post) at the side viewport, the mechanical at-line station (design/mechanical) drops onto a
riser on its isolation table, the safety and control panel (design/safety/cad/panel.py) hangs on the
north wall and the 1179F gas cabinet stands in the north-east corner, the DMA 850 option (BOM M91, qty 0)
stands on a bench beside the at-line station, and the UR12e arm on its MiR250 base, with the Hand-E's
real finger pair, runs the robotics task's planned sample path (rob.plan). Part C explodes the
instrument by subsystem with each one's parts cost, then collapses it; the G200X option (M90, qty 0),
which has no clear floor in the room, stands outside it there.

Nothing is drawn before the motion is checked. The robot's planned frames are replayed against the
integrated geometry (growth module, camera train, at-line station, options, panel, gas cabinet,
stations, room) at the robotics task's 1.5 mm threshold, and the camera train, its shelf and post
stack, the riser and the at-line station are swept along their insertion paths (exact overlap, as
check_assembly.py). The robot path is animated only up to the start of the drive that leads to the
first failing frame; motion_check.md says where and why.

Integration placements (agent-proposed, for this render and the checks; docs/interfaces.md):
- growth module: cell center in line with the robot's load-lock tray (x = tray x), gate-valve face
  GATE_GAP behind the enclosure face, bench feet on the floor; the robotics task's placeholder
  enclosure is re-centered on the bench (same size), because the cell sits off-center on its bench;
- camera train: the in-situ task's optics() on the cell's +y viewport, focused on the forest (the
  62-932 lens reaches past the viewport, filters and standoff: IF-05 closed); no backlight and no
  backlight post (no window opposite, IF-04). The camera's BA2 base overhangs the deck's +y edge, so it
  stands on a drawn shelf plate (SHELF_T thick, bolted to the deck; an interface item, not a BOM line);
- at-line station: the mechanical task's 'transfer' configuration turned 180 degrees so its seat is
  at the robot's mechanical hand-off point, on a placeholder riser; the robot's carrier replaces the
  station's own disc carrier (carrier formats differ, IF-01);
- commercial options (qty 0, not in the baseline cost), drawn see-through and labeled: the DMA 850 on a
  drawn bench beside the isolation table, outside the robot's swept volume (checked); the G200X outside
  the room (no floor in it takes its footprint clear of the robot), in Part C only;
- panel and gas cabinet: the safety task's panel (reconstructions only, door off) at the safety
  layout's height on the robotics room's north wall, and the 1179F with its cylinders where the
  robotics room had its gas-cabinet placeholder. The room is still the robotics task's 7 x 5 m
  placeholder (the safety layout drew 7 x 6 m: IF-08).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py
    ... --check-only      # motion checks and motion_check.md, no frames
    ... --preview         # every 6th frame at 640 x 360 into /tmp/assembly_preview, for a look first

Writes design/integrated/out/: assembly.mp4, assembly.gif, still_growth.png, still_cell.png,
still_exploded.png, motion_check.md. Units mm. Every frame is a render of a concept, not a photo.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import subprocess
import sys
import time
import zlib
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"
FPS = 24
SWEEP = 400.0        # mm, check_assembly.py's default --sweep, used for the growth steps
GATE_GAP = 36.0      # mm, agent-proposed: gate-valve face behind the enclosure face (tray clears it)
OPTICS_DROP = 300.0  # mm the camera train and its post drop in from
MECH_DROP = 400.0    # mm the at-line station and its riser drop in from
SHELF_T = 12.7       # mm, agent-proposed: 1/2 in. 6061 shelf under the camera's BA2 where it overhangs the deck
SHELF_OVERLAP = 120.0  # mm of the shelf over the deck, where it is screwed down (agent-proposed)
SHELF_HALF_W = 60.0  # mm, half the shelf's width across the optical axis (BA2 is 50.8 wide)
OPTION_DROP = 500.0  # mm the commercial options, the panel and the gas cabinet come in from
PANEL_XZ = (4835.0, 1381.0)  # safety layout's panel_xz: x and back-face center height on the north wall
CABINET_CX = 6442.0  # 1179F center x against the north wall: the robotics room's gas-cabinet corner
# Options (agent-proposed): the DMA's bench fits beside the isolation table's west end, front facing north. No floor
# in the robotics task's 7 x 5 m room takes the G200X's 813 x 915 footprint beside the at-line station clear of the
# robot's swept volume (2D search at 150 mm; the only clear floor that fits is the north-west corner, where its door
# would face the hotel bench 60 mm away), so it is shown outside the room, south of the station, in Part C only.
G200X_AT = (4106.5, -300.0, 180.0)  # G200X frame origin (front-face center on the floor) x, y and yaw: outside
G200X_IN_ROOM = False
DMA_AT = (2150.0, 535.0, 180.0)     # DMA 850 frame origin (bench top, center, front-most point) x, y and yaw
DMA_BENCH = (600.0, 600.0, 750.0)   # mm, agent-proposed bench under the DMA: width, depth, height (site 380 x 470)
ITEM_CLEAR = 150.0   # mm, agent-proposed layout rule: room items this far from every planned robot frame
OPTION_OPACITY = 0.4  # the qty-0 options are drawn see-through
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


g = load("growth_model", "design/growth/cad/model.py")
ins = load("insitu_model", "design/in-situ/cad/model.py")
mech = load("mech_model", "design/mechanical/cad/model.py")
rob = load("robot_model", "design/robotics/cad/model.py")
saf = load("safety_room_model", "design/safety/cad/model.py")      # 1179F gas cabinet and its cylinders
pnl = load("safety_panel", "design/safety/cad/panel.py")           # safety and control panel (reconstructions)
sys.modules.setdefault("panel", pnl)   # the safety room model imports it as `panel`: share one parts cache
sys.path.insert(0, str(ROOT / "cad" / "library"))
import libcad  # noqa: E402  (cad/library/libcad.py: the parts library)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import visibility as V  # noqa: E402  (visibility-planned cameras, transparency, the per-frame metric; issue 41)
cq = g.cq


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              check=True, cwd=ROOT).stdout.strip()
    except Exception:
        return "unknown"


def T(xyz=(0.0, 0.0, 0.0), rz_deg: float = 0.0) -> np.ndarray:
    a = math.radians(rz_deg)
    M = np.eye(4)
    M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    M[:3, 3] = xyz
    return M


def RX(deg: float) -> np.ndarray:
    a = math.radians(deg)
    M = np.eye(4)
    M[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return M


def wp(shape) -> "cq.Workplane":
    return cq.Workplane("XY").newObject([shape])


def hexcolor(c) -> str:
    return c if isinstance(c, str) else "#%02x%02x%02x" % tuple(int(round(255 * v)) for v in c[:3])


def by_look(items, max_opacity: float = 1.0) -> dict:
    """[(cq.Shape, color, opacity)] -> {key: dict(shape, color, opacity)}, one compound per look (fewer actors)."""
    groups = {}
    for s, c, o in items:
        if s is not None:
            groups.setdefault((hexcolor(c), round(min(float(o), max_opacity), 3)), []).append(s)
    return {f"{i:02d}": dict(shape=wp(cq.Compound.makeCompound(ss)), color=c, opacity=o)
            for i, ((c, o), ss) in enumerate(sorted(groups.items()))}


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def bbox(wp):
    b = wp.val().BoundingBox()
    return np.array([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax])


def money(x: float) -> str:
    return f"${x:,.0f}"


def krange(lo: float, hi: float) -> str:
    def k(v):
        return f"${v / 1000:,.0f}k" if v >= 10000 else f"${v / 1000:,.1f}k"
    return f"{k(lo)} to {k(hi)}"


# ---------------------------------------------------------------------------------------------
# Data: the rolled-up BOM and the growth build steps
# ---------------------------------------------------------------------------------------------
def bom_lines() -> dict:
    with open(ROOT / "bom/bom.csv", newline="") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def module_totals(bom: dict) -> dict:
    tot = {}
    for r in bom.values():
        q = num(r["qty"])
        lo, hi = tot.get(r["module"], (0.0, 0.0))
        tot[r["module"]] = (lo + q * num(r["unit_low_usd"]), hi + q * num(r["unit_high_usd"]))
    return tot


def science_case() -> dict | None:
    """The MRI request range for the 'Science case' scenario, read from bom/cost.md section 4 at run time."""
    import re
    for line in (ROOT / "bom/cost.md").read_text().splitlines():
        if line.startswith("| **Science case** "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            req = [float(v.replace(",", "")) for v in re.findall(r"\$([\d,]+)", cells[2])]
            top = [float(v.replace(",", "")) for v in re.findall(r"\$([\d,]+)", cells[3])]
            if len(req) >= 2:
                return dict(lo=req[0], hi=req[1], indirect_hi=top[0] if top else None, line=cells[4])
    return None


def shares(bom: dict, mod: dict) -> dict:
    """Percent of the baseline parts total (high end, as bom/cost.md's 'Share of high'): R1 and each module."""
    tot = sum(v[1] for v in mod.values()) or 1.0
    out = {m: 100 * v[1] / tot for m, v in mod.items()}
    r1 = bom.get("R1")
    out["R1"] = 100 * num(r1["qty"]) * num(r1["unit_high_usd"]) / tot if r1 else 0.0
    return out


def ids_of(field: str) -> list[str]:
    return [x.strip() for x in str(field or "").replace(";", ",").split(",") if x.strip()]


# ---------------------------------------------------------------------------------------------
# Geometry: every subsystem in room coordinates (robotics task's cell, mm)
# ---------------------------------------------------------------------------------------------
class Layout:
    def __init__(self):
        P = rob.P
        self.sts = {s.name: s for s in rob.stations()}
        # growth module, hardware plus envelopes (for the forest position), envelopes dropped
        self.gp = g.Params()
        gparts = g.build(self.gp, envelopes=True)
        bb = {n: bbox(d["shape"]) for n, d in gparts.items()}
        self.fy = (bb["forest"][2] + bb["forest"][3]) / 2
        self.gparts = {n: d for n, d in gparts.items() if d.get("step") is not None and d["step"] < 90
                       and n != "forest"}
        tray = self.sts["growth"]
        x_off = tray.handoff[0]
        y_off = rob.FACE_Y + GATE_GAP - bb["gate_valve"][2]
        z_off = -bb["frame"][4]
        self.G2R = T((x_off, y_off, z_off))
        fr = bb["frame"]
        cx = x_off + (fr[0] + fr[1]) / 2
        enc = next(b for b in tray.boxes if b.name == "growth_enclosure")
        half = (enc.hi[0] - enc.lo[0]) / 2
        self.enclosure = rob.Box("growth_enclosure", (cx - half, enc.lo[1], enc.lo[2]), (cx + half, enc.hi[1], enc.hi[2]),
                                 enc.color, "growth", opacity=0.12, keepout="face")
        self.enc_shift = cx - (enc.lo[0] + enc.hi[0]) / 2
        tray.boxes = [b for b in tray.boxes if b.name != "growth_enclosure"]
        # camera train on the +y viewport (in-situ optics(), forest at x = 0, camera on -x), on its own post
        # stack: BA2 base, PH6 holder, TR6 post (in-situ task). The backlight and its post stay out: the cell
        # has no window opposite the viewport (IF-04).
        ip = ins.Params()
        glass_t = bb["viewport_glass"][3] - bb["viewport_glass"][2]
        shift = glass_t * (1 - 1 / ip.n_fs) + ip.kg3_t * (1 - 1 / ip.n_kg3) + ip.bp_t * (1 - 1 / ip.n_bp)
        flange_face = bb["viewport_flange"][3] - self.fy
        self.lens_front = ip.lens_wd + shift                     # lens front from the forest at focus
        self.lens_need = flange_face + ip.filt_len + ip.min_standoff
        self.lens_short = self.lens_need - self.lens_front       # > 0: lens moved out of focus to clear (IF-05)
        axis_z = bb["substrate"][5] - ip.bottom_margin + ip.fov_z / 2
        self.O2G = T((0, self.fy, 0), -90)                       # optics frame -> growth frame
        self.O2R = self.G2R @ self.O2G
        deck_top, deck_edge = bb["deck"][5], bb["deck"][3]

        def train(z_base: float):
            o, meta = {}, {}
            ipo = replace(ip, lens_offset=max(0.0, self.lens_short), axis_h=axis_z - z_base)
            ins.optics(ipo, o, zax=axis_z, vp_face=flange_face, shift=shift, meta=meta)
            for k in [k for k in o if k.startswith(("backlight", "bracket_")) or k.endswith("_bl") or "_bl_" in k]:
                o.pop(k)
            return o, meta, ipo

        opt, meta, self.ipo = train(deck_top)
        base = bbox(opt["base_cam"]["shape"])                    # optics frame: growth y = fy - optics x
        y_base_hi = self.fy - base[0]
        self.flange_face, self.deck_edge, self.shelf = flange_face, deck_edge, None
        if y_base_hi > deck_edge - 1.0:
            # the BA2 (and its outer slot screw) overhangs the deck's +y edge: a drawn shelf plate carries it,
            # screwed to the deck over SHELF_OVERLAP mm, with the BA2's two 1/4-20 taps (drawn 6.6 mm) and
            # clearance pockets over any deck-screw heads under it
            y0, y1 = deck_edge - SHELF_OVERLAP, y_base_hi + 10.0
            z0, z1 = deck_top, deck_top + SHELF_T
            sh = ins.box(-SHELF_HALF_W, SHELF_HALF_W, y0, y1, z0, z1).val()
            for k in [k for k in opt if k.startswith("deck_screw_cam")]:
                sb = bbox(opt[k]["shape"])
                c = cq.Vector((sb[0] + sb[1]) / 2, (sb[2] + sb[3]) / 2, 0)
                sh = sh.cut(cq.Solid.makeCylinder(3.3, SHELF_T + 2, cq.Vector(0, self.fy - c.x, z0 - 1)))
            if "deck_screws" in gparts:
                for sv in gparts["deck_screws"]["shape"].val().Solids():
                    sb = sv.BoundingBox()
                    if (sb.zmax > z0 and sb.xmax > -SHELF_HALF_W - 2 and sb.xmin < SHELF_HALF_W + 2
                            and sb.ymax > y0 - 2 and sb.ymin < y1 + 2):
                        r = max(sb.xlen, sb.ylen) / 2 + 1.0
                        sh = sh.cut(cq.Solid.makeCylinder(r, sb.zmax - z0 + 1.0, cq.Vector(sb.center.x, sb.center.y, z0 - 0.5)))
            self.shelf = dict(shape=wp(sh.clean()), material="aluminum 6061", color="#b7c0c8",
                              opacity=1.0, bom="drawn shelf (agent-proposed; interface item, no BOM line yet)",
                              y=(y0, y1), z=(z0, z1))
            opt, meta, self.ipo = train(z1)
        self.z_base = deck_top + (SHELF_T if self.shelf else 0.0)
        self.post_meta = meta["posts"]["cam"]
        base = bbox(opt["base_cam"]["shape"])
        xc = (base[0] + base[1]) / 2                             # BA2 center on the optical axis (optics x)
        taps = []
        for k in sorted(k for k in opt if k.startswith("deck_screw_cam")):   # the BA2's slot screws: the tapped holes
            sb = bbox(opt[k]["shape"])
            taps.append((0.0, self.fy - (sb[0] + sb[1]) / 2))
        self.ba2 = dict(center=(0.0, self.fy - xc), taps=taps, z=self.z_base,
                        y=(self.fy - base[1], self.fy - base[0]))
        self.opt = opt
        lens_at = self.lens_front + self.ipo.lens_offset                    # lens front from the forest as placed
        self.standoff = lens_at - self.ipo.filt_len - flange_face           # filter cell front to the flange face
        # mechanical at-line station ('transfer': punch parked), turned 180 deg, seat at the hand-off
        mp = mech.Params()
        A = mech.build(mp, "transfer")
        self.mparts = {k: v for k, v in A.items() if v["group"] == "atline"
                       and k not in ("specimen_carrier", "substrate_atline", "forest_atline")}
        kb = bbox(A["kinematic_base"]["shape"])
        seat = ((kb[0] + kb[1]) / 2, (kb[2] + kb[3]) / 2, kb[5])
        ho = self.sts["mechanical"].handoff
        self.M2R = T((ho[0] + seat[0], ho[1] + seat[1], ho[2] - seat[2]), 180)
        feet = bbox(A["iso_feet"]["shape"])
        table = next(b for b in self.sts["mechanical"].boxes if b.name == "isolation_table")
        lo = self.M2R @ np.array([feet[0], feet[2], feet[4], 1.0])
        hi = self.M2R @ np.array([feet[1], feet[3], feet[4], 1.0])
        x0, x1 = sorted((lo[0], hi[0]))
        y0, y1 = sorted((lo[1], hi[1]))
        self.riser = rob.Box("atline_riser", (x0 - 15, y0 - 15, table.hi[2]), (x1 + 15, y1 + 15, lo[2]),
                             "#95a5a6", "mechanical")
        self.riser_h = lo[2] - table.hi[2]
        self.sts["mechanical"].boxes = [b for b in self.sts["mechanical"].boxes
                                        if b.name not in ("stage", "test_frame", "pads_mechanical")]
        # the safety layout's 1179F (below) replaces the robotics room's gas-cabinet placeholder box
        self.extra = [b for b in rob.static_boxes() if b.name != "gas_cabinet"]
        north = next(b for b in rob.static_boxes() if b.name == "wall_north")
        self.room_y, self.wall_h = north.lo[1], north.hi[2]
        self.items = {}
        self._options()
        self._panel()
        self._cabinet()
        # robot
        self.arm = rob.Arm("ur12e")
        self.parts_tm = {k: rob.to_trimesh(v) for k, v in rob.cq_parts().items()}
        self.robot = rob.Robot(self.arm, self.parts_tm)
        self.frames, _ = rob.plan(self.arm, self.sts)
        self.P = P

    # Room items beyond the robotics task's cell: each is {parts: {key: dict(shape, color, opacity)}, M: its frame
    # in the room, path: unit vector it is brought in along (from `drop` mm out), label, kind, check: extra shapes
    # that only the motion check sees (doors and lids at their open positions)}
    def _options(self):
        """Commercial options (BOM qty 0): KLA G200X on the floor, TA DMA 850 on a drawn bench (reconstructions)."""
        G = libcad.load_module("kla/G200X")
        closed = G.build_parts("closed")
        opened = G.build_parts("open")
        self.items["g200x"] = dict(
            parts=by_look([(p.solid.val(), p.color, p.opacity) for p in closed.values()], OPTION_OPACITY),
            check={"lid_open": wp(cq.Compound.makeCompound([p.solid.val() for p in opened.values() if p.moves_with]))},
            M=T(G200X_AT[:2] + (0.0,), G200X_AT[2]), path=(0.0, 0.0, 1.0), drop=OPTION_DROP, kind="option",
            where="room" if G200X_IN_ROOM else "outside",
            label="KLA G200X nanoindenter (M90): option, not in the baseline", short="G200X (M90, option)")
        D = libcad.load_module("ta-instruments/DMA850")
        dp = D.P()
        shut = {k: v for k, v in D.build_parts(dp, "closed").items() if k != "_theta"}
        opn = {k: v for k, v in D.build_parts(dp, "open").items() if k != "_theta"}
        bw, bd, bh = DMA_BENCH
        y0 = (dp.depth - bd) / 2
        bench = ins.box(-bw / 2, bw / 2, y0, y0 + bd, -bh, 0.0).val()
        items = [(p.shape, p.color, 1.0) for p in shut.values()] + [(bench, "#a3a8ad", 1.0)]
        self.items["dma850"] = dict(
            parts=by_look(items, OPTION_OPACITY),
            check={"furnace_open": wp(cq.Compound.makeCompound([p.shape for p in opn.values() if p.group == "furnace"]))},
            M=T((DMA_AT[0], DMA_AT[1], bh), DMA_AT[2]), path=(0.0, 0.0, 1.0), drop=OPTION_DROP, kind="option",
            label=f"TA DMA 850 (M91) on a drawn {bh:.0f} mm bench: option, not in the baseline",
            short="DMA 850 (M91, option)", site=(dp.site_width, dp.depth), where="room")

    def _panel(self):
        """Safety and control panel (design/safety/cad/panel.py, library reconstructions), door off, on the north wall."""
        pp = pnl.build()
        enc_lib = libcad.load_module("automationdirect/SCE-30H2408LP")
        items = []
        for n, p in pp.items():
            if n == "_meta" or p["shape"] is None:
                continue
            s = p["shape"]
            if p["role"] == "enclosure":   # door off: keep the body (z <= its depth), drop the door and its hinges
                s = s.cut(ins.box(-1000, 1000, -1000, 1000, enc_lib.D, enc_lib.D + 400).val())
            items.append((s, p["color"], 1.0 if p["role"] == "enclosure" else p["opacity"]))   # open box: opaque
        px, pz = PANEL_XZ
        self.items["panel"] = dict(
            # on its wall-mount feet, whose wall face is 5.461 behind the back (Saginaw's STEP, issue 48)
            parts=by_look(items), check={}, M=T((px, self.room_y + enc_lib.DATUMS["wall_face"]["origin"][2], pz)) @ RX(90),
            path=(0.0, -1.0, 0.0),
            drop=OPTION_DROP, kind="safety", label="Safety and control panel, SCE-30H2408LP (door off): E817 and DIN devices",
            short="Safety and control panel", where="room")

    def _cabinet(self):
        """Matheson 1179F with its H2 and C2H4 cylinders (design/safety/cad/model.py) in the north-east corner."""
        sp = saf.build()
        cw = saf.P("cabinet")[0]
        cx_saf = saf.P("cabinet_x0") + cw / 2
        w_saf = saf.P("room")[1]
        items = []
        for n in ("gas_cabinet", "cylinder_h2", "valve_h2", "cylinder_c2h4", "valve_c2h4", "duct_cabinet"):
            p = sp[n]
            s = p["shape"]
            if n == "duct_cabinet":            # up to the top of the robotics room's wall (the main is not drawn)
                s = s.intersect(ins.box(-1e4, 1e4, -1e4, 1e4, 0, self.wall_h).val())
            items.append((s, p["color"], p["opacity"]))
        self.items["cabinet"] = dict(
            parts=by_look(items), check={}, M=T((CABINET_CX - cx_saf, self.room_y - w_saf, 0.0)), path=(0.0, -1.0, 0.0),
            drop=OPTION_DROP, kind="safety", label="Matheson 1179F gas cabinet (SF22): H2 and C2H4 cylinders",
            short="1179F gas cabinet (SF22)", where="room")


# ---------------------------------------------------------------------------------------------
# Checks before any frame is drawn
# ---------------------------------------------------------------------------------------------
def tm_of(shape, M=None, tol=0.4):
    m = rob.to_trimesh(shape, tol)
    if M is not None:
        m.apply_transform(M)
    return m


class Replay:
    """Robot.posed() for distance queries, with each part's BVH built once in its own frame and moved by the
    frame's transform (posed() returns new world meshes, so every query rebuilt a BVH: too slow with the makers'
    meshes). verify() checks the transforms against posed() on sample frames."""

    def __init__(self, L: Layout):
        import fcl
        import trimesh
        self.fcl, self.L, R = fcl, L, L.robot
        self.F = rob.FING.F
        ref_open = 2 * (self.F["grip_stroke"] - self.F["face_offset"] - self.F["insert_boss"] - self.F["v_proud"])
        fing = R.finger_meshes(ref_open)
        self.local = {"mir250_base": R.base_col, "top_module": R.module_col, "transport_pod": R.pod_mesh}
        if R.link_meshes:
            self.local["arm_base"] = R.link_meshes["base"]
            for ln in rob.LINK_MESHES:
                self.local["arm_" + ln] = R.link_meshes[ln]
        self.local |= dict(gripper=R.gripper, camera=R.camera, bracket=R.bracket, finger_0=fing[0], finger_1=fing[1],
                           carrier=R.carrier)
        self.obj, self.hull = {}, {}
        for n, m in self.local.items():
            b = trimesh.collision.mesh_to_BVH(m)
            self.obj[n] = (b, fcl.CollisionObject(b, fcl.Transform()))
            h = trimesh.collision.mesh_to_BVH(m.convex_hull)   # for the far-field queries: a lower bound
            self.hull[n] = (h, fcl.CollisionObject(h, fcl.Transform()))
        self.corners = {n: trimesh.bounds.corners(m.bounds) for n, m in self.local.items()}

    def poses(self, f) -> dict:
        L, R = self.L, self.L.robot
        fr = L.arm.frames(f.q, rob.arm_base_tf(f.t_robot))
        t0 = fr[-1] @ L.arm.t_tool0
        a = np.asarray(R.finger_axis, float) * (R.stroke(f.opening) - self.F["grip_stroke"])
        out = {"mir250_base": f.t_robot, "top_module": f.t_robot, "transport_pod": f.t_robot}
        if R.link_meshes:
            out["arm_base"] = fr[0]
            for ln, x in zip(rob.LINK_MESHES, fr[1:]):
                out["arm_" + ln] = x
        out |= dict(gripper=t0, camera=t0, bracket=t0, finger_0=t0 @ T(tuple(-a)), finger_1=t0 @ T(tuple(a)))
        if f.carrier_in_hand:
            out["carrier"] = t0 @ L.arm.t_tcp @ R.t_carrier_tool
        return out

    def place(self, f):
        """Move every part's collision object (and its convex hull's) to frame f; yields (name, bvh, object,
        (hull bvh, hull object, world AABB low, world AABB high))."""
        for n, M in self.poses(f).items():
            tf = self.fcl.Transform(M[:3, :3], M[:3, 3])
            b, o = self.obj[n]
            o.setTransform(tf)
            hb, ho = self.hull[n]
            ho.setTransform(tf)
            c = self.corners[n] @ M[:3, :3].T + M[:3, 3]
            yield n, b, o, (hb, ho, c.min(0), c.max(0))

    def verify(self, idx) -> float:
        worst = 0.0
        for i in idx:
            f = self.L.frames[i]
            ref = self.L.robot.posed(f.t_robot, f.q, f.opening, f.carrier_in_hand)
            mine = self.poses(f)
            assert set(ref) == set(mine), (sorted(ref), sorted(mine))
            for n, m in ref.items():
                v = np.c_[self.local[n].vertices, np.ones(len(self.local[n].vertices))] @ mine[n].T
                worst = max(worst, float(np.abs(v[:, :3] - m.vertices).max()))
        return worst

    def distance(self, mgr, b, o):
        """(distance, name of the closest object) between a placed part and a trimesh CollisionManager."""
        fcl = self.fcl
        dd = fcl.DistanceData(fcl.DistanceRequest(enable_signed_distance=True))
        mgr._manager.distance(o, dd, fcl.defaultDistanceCallback)
        cg = dd.result.o1 if dd.result.o1 != b else dd.result.o2
        try:
            name = mgr._extract_name(cg)
        except KeyError:
            name = None
        return dd.result.min_distance, name


def share(dst, src, name, as_name=None):
    """Register src's collision object `name` in dst as well (as as_name), on the same BVH: the sweeps' manager of the
    growth parts reuses the cell check's trees instead of building a second copy (about 0.5 GB per million
    triangles; the reconstructed growth module is about 5 million). Both were built from the same meshes, so the
    results are the same."""
    import fcl
    e = src._objs[name]
    o = fcl.CollisionObject(e["geom"], fcl.Transform())   # env meshes are already in room coordinates
    as_name = as_name or name
    dst._objs[as_name] = {"obj": o, "geom": e["geom"]}
    dst._names[id(e["geom"])] = as_name
    dst._manager.registerObject(o)
    dst._manager.update()
    return o


def mover(mesh):
    """(bvh, collision object) for a mesh that the sweeps move by translation only."""
    import fcl
    import trimesh
    b = trimesh.collision.mesh_to_BVH(mesh)
    return b, fcl.CollisionObject(b, fcl.Transform())


def hits(mgr, b, o) -> list:
    import fcl
    cd = fcl.CollisionData(fcl.CollisionRequest(num_max_contacts=4, enable_contact=True))
    mgr._manager.collide(o, cd, fcl.defaultCollisionCallback)
    if not cd.result.is_collision:
        return []
    out = set()
    for c in cd.result.contacts:
        cg = c.o1 if c.o1 != b else c.o2
        try:
            out.add(mgr._extract_name(cg))
        except KeyError:
            out.add("?")
    return sorted(out) or ["?"]


def check(L: Layout) -> tuple[int | None, list[str], bool]:
    import trimesh
    thr = L.P["contact_threshold"]
    md = []
    env = {}
    for s in L.sts.values():
        for b in s.boxes:
            if b.collide:
                env[b.name] = rob.box_mesh(b)
    for b in L.extra + [L.enclosure, L.riser]:
        if b.collide:
            env[b.name] = rob.box_mesh(b)
    for n, d in L.gparts.items():
        env["growth:" + n] = tm_of(d["shape"], L.G2R)
    if L.shelf:
        env["insitu:optics_shelf"] = tm_of(L.shelf["shape"], L.G2R)
    for n, d in L.opt.items():
        env["insitu:" + n] = tm_of(d["shape"], L.O2R)
    for n, d in L.mparts.items():
        env["mech:" + n] = tm_of(d["shape"], L.M2R)
    item_keys, hulls = {}, {}
    for it, d in L.items.items():
        shapes = {k: v["shape"] for k, v in d["parts"].items()} | dict(d["check"])
        item_keys[it] = [f"{it}:{k}" for k in shapes]
        for k, sh in shapes.items():
            env[f"{it}:{k}"] = tm_of(sh, d["M"], tol=1.0)
            hulls[f"{it}:{k}"] = env[f"{it}:{k}"].convex_hull
    cm = trimesh.collision.CollisionManager()
    for n, m in env.items():
        cm.add_object(n, hulls.get(n, m))
    # NEC 110.26(A) working space in front of the panel (the safety task's rule and size), from its left edge
    wd, ww, wh = saf.P("working_space")
    pb = np.array([env[k].bounds for k in item_keys["panel"]])
    plo, phi = pb[:, 0].min(0), pb[:, 1].max(0)
    ws_lo = np.array([plo[0], plo[1] - wd, 0.0])
    ws_hi = np.array([plo[0] + max(ww, phi[0] - plo[0]), plo[1] - 1.0, wh])
    ws = trimesh.creation.box(extents=ws_hi - ws_lo)
    ws.apply_translation((ws_lo + ws_hi) / 2)
    wsm = trimesh.collision.CollisionManager()
    wsm.add_object("working_space", ws)
    seat_ok = {"pads_growth", "pads_balance", "bench_west", "microscope_base", "mech:kinematic_base"}
    rp = Replay(L)
    carry = next((i for i, f in enumerate(L.frames) if f.carrier_in_hand), 0)
    dev = rp.verify(sorted({0, carry, len(L.frames) // 2, len(L.frames) - 1}))
    assert dev < 1e-6, f"replay transforms differ from Robot.posed() by {dev} mm"
    imgr = {}
    for it, keys in item_keys.items():
        imgr[it] = trimesh.collision.CollisionManager()
        for k in keys:
            imgr[it].add_object(k, hulls[k])
    first_fail, fails, worst = None, [], {}
    near = {it: (float("inf"), None, None) for it in imgr}
    ws_min = (1e9, None, None)
    t0 = time.time()
    tq = {"cell": 0.0, "items and working space (hulls)": 0.0}
    def gap(lo, hi, box):                  # AABB to AABB distance: a lower bound on any distance between them
        return float(np.linalg.norm(np.maximum(0.0, np.maximum(box[0] - hi, lo - box[1]))))

    ibox = {it: (np.array([env[k].bounds[0] for k in keys]).min(0), np.array([env[k].bounds[1] for k in keys]).max(0))
            for it, keys in item_keys.items()}
    for i, f in enumerate(L.frames):
        for name, b, o, (hb, ho, alo, ahi) in rp.place(f):
            tq0 = time.perf_counter()
            d, pair = rp.distance(cm, b, o)
            tq1 = time.perf_counter()
            if gap(alo, ahi, (ws_lo, ws_hi)) < ws_min[0]:
                dw, _ = rp.distance(wsm, hb, ho)
                if dw < ws_min[0]:
                    ws_min = (dw, i, name)
            for it, mg in imgr.items():
                if gap(alo, ahi, ibox[it]) < near[it][0]:
                    di, _ = rp.distance(mg, hb, ho)
                    if di < near[it][0]:
                        near[it] = (di, name, i)
            tq["cell"] += tq1 - tq0
            tq["items and working space (hulls)"] += time.perf_counter() - tq1
            if name == "carrier" and pair in seat_ok:
                continue
            if (name, pair) not in worst or d < worst[(name, pair)][0]:
                worst[(name, pair)] = (d, i)
            if d < thr:
                fails.append((i, f.caption or f.phase, name, pair, d))
                first_fail = i if first_fail is None else first_fail
    dt = time.time() - t0
    md += ["# Motion check for the integrated animation", "",
           f"Generated by [`animate_assembly.py`](../animate_assembly.py) at {commit()}; do not edit. Units mm.", "",
           f"## Robot path against the integrated cell ({len(L.frames)} planned frames, threshold {thr} mm, {dt:.0f} s: "
           + ", ".join(f"{k} {v:.0f} s" for k, v in tq.items()) + ")", "",
           "The robotics task's planned frames (`rob.plan`), replayed against the growth module, the in-situ camera "
           "train on its shelf and post stack, the at-line station on its riser, the commercial options (G200X with "
           "its lid open as well as shut, DMA 850 with its furnace open as well as shut, and the DMA's bench), the "
           "safety and control panel, the 1179F gas cabinet with its cylinders, the stations' and room's boxes, and "
           "the re-centered growth enclosure. The room items enter as the convex hulls of their parts (so their "
           "distances below are lower bounds); everything else is the exact tessellated geometry. The robot's "
           "fingers are the Hand-E's real pair (`finger_meshes`). The "
           "carrier may touch the surface it is set on. The robotics task's own check "
           "(`design/robotics/out/checks.md`) covers self-collision, reach, tipping and the route on the same frames.", ""]
    if fails:
        fi = L.frames[first_fail]
        md += [f"**{len(fails)} frame-part contacts below {thr} mm; the first at frame {first_fail} "
               f"({fi.station}, {fi.phase}).**", "",
               "| Frame | Caption | Robot part | Object | Distance (mm) |", "|---|---|---|---|---|"]
        md += [f"| {i} | {c} | {n} | {p} | {d:.1f} |" for i, c, n, p, d in fails[:25]]
        md += [""]
    else:
        md += ["**Pass: no robot part comes within the threshold of the integrated geometry.**", ""]
    md += ["Closest approaches (the 15 smallest):", "", "| Robot part | Object | Distance (mm) | Frame |", "|---|---|---|---|"]
    for (a, b), (d, i) in sorted(worst.items(), key=lambda kv: kv[1][0])[:15]:
        md += [f"| {a} | {b} | {d:.1f} | {i} |"]
    md += [""]
    # the room items: where they stand and how close the robot comes (every frame, every part)
    static_ok = True
    gas_margin = rob.P["gas_cabinet_margin"]
    md += ["## Room items (agent-proposed placements)", "",
           f"Footprints in room coordinates (x east, y north, origin at the room's south-west floor corner). Layout "
           f"rule for this render (agent-proposed): every item at least {ITEM_CLEAR:.0f} mm from every robot frame; "
           f"the gas cabinet at least {gas_margin:.0f} mm (the robotics task's `gas_cabinet_margin`). Distances are "
           f"between convex hulls (the robot part's and the item's parts'), so the true clearance is at least this.", "",
           "| Item | x | y | Top z | Closest robot part | Distance (mm) | Frame | Limit (mm) | Result |",
           "|---|---|---|---|---|---|---|---|---|"]
    L.clearance = {}
    for it, keys in item_keys.items():
        bb_ = np.array([env[k].bounds for k in keys if k.split(":", 1)[1] in L.items[it]["parts"]])
        lo, hi = bb_[:, 0].min(0), bb_[:, 1].max(0)
        best = near[it]
        lim = gas_margin if it == "cabinet" else ITEM_CLEAR
        ok = best[0] >= lim
        static_ok &= ok
        L.clearance[it] = dict(lo=lo, hi=hi, d=best[0], part=best[1], frame=best[2])
        md.append(f"| {L.items[it]['short']}{' (outside the room)' if L.items[it]['where'] != 'room' else ''} | "
                  f"{lo[0]:.0f} to {hi[0]:.0f} | {lo[1]:.0f} to {hi[1]:.0f} | {hi[2]:.0f} | "
                  f"{best[1]} | {best[0]:.0f} | {best[2]} | {lim:.0f} | {'pass' if ok else 'FAIL'} |")
    # nothing stands in the panel's working space; the robot's closest approach to it, for information
    inside = []
    for k, m in env.items():
        if k.startswith("panel:"):
            continue
        mlo, mhi = m.bounds
        if np.all(mhi > ws_lo) and np.all(mlo < ws_hi):
            vin = np.all((m.vertices > ws_lo) & (m.vertices < ws_hi), axis=1).any()
            if vin or wsm.in_collision_single(m):
                inside.append(k)
    static_ok &= not inside
    md += ["", f"Panel working space (NEC 110.26(A), the safety task's {wd:.0f} deep x {max(ww, phi[0] - plo[0]):.0f} "
               f"wide x {wh:.0f} high, x {ws_lo[0]:.0f} to {ws_hi[0]:.0f}, y {ws_lo[1]:.0f} to {ws_hi[1] + 1:.0f}): "
               + (f"**FAIL**, {', '.join(inside)} inside" if inside else "clear of every room item")
               + f"; the robot's closest approach to it is {ws_min[0]:.0f} mm ({ws_min[2]}, frame {ws_min[1]}).", ""]
    L.ws = (ws_lo, ws_hi, ws_min)
    # insertion sweeps for the parts Part B adds (exact overlap of the tessellated parts, as check_assembly.py)
    md += ["## Insertion sweeps (Part B)", "", "| Parts | Path | Against | Result |", "|---|---|---|---|"]
    grow = trimesh.collision.CollisionManager()
    for n, d in L.gparts.items():
        share(grow, cm, "growth:" + n, n)

    def sweep(label, meshes, axis, dist, against, against_label, path=None):
        nonlocal static_ok
        hit = None
        movers = {n: mover(m) for n, m in meshes.items()}
        for t in np.linspace(dist, 1.0, int(dist // 5) + 1):
            for n, (b, o) in movers.items():
                o.setTranslation(np.array(axis, float) * t)
                names = hits(against, b, o)
                if names:
                    hit = (n, names, t)
                    break
            if hit:
                break
        static_ok &= hit is None
        res = "clear" if hit is None else f"{hit[0]} hits {', '.join(hit[1])} {hit[2]:.0f} mm before seating"
        md.append(f"| {label} | {path or 'down'} {dist:.0f} mm | {against_label} | {res} |")

    opt = {n: env["insitu:" + n] for n in L.opt}
    if L.shelf:
        sweep(f"camera shelf ({SHELF_T:.1f} mm 6061, drawn)", {"optics_shelf": env["insitu:optics_shelf"]},
              (0, 0, 1), OPTICS_DROP, grow, "growth module")
        grow.add_object("optics_shelf", env["insitu:optics_shelf"])
    base = {n: m for n, m in opt.items() if n in ("base_cam", "post_holder_cam", "base_screw_cam")}
    sweep("BA2 base, PH6 holder and their screw", base, (0, 0, 1), OPTICS_DROP, grow,
          "growth module" + (" and shelf" if L.shelf else ""))
    for n, m in base.items():
        grow.add_object(n, m)
    taps = {n: m for n, m in opt.items() if n.startswith("deck_screw_cam")}
    sweep("BA2 slot screws (1/4-20)", taps, (0, 0, 1), OPTICS_DROP, grow,
          ("shelf (tapped)" if L.shelf else "deck") + ", BA2 and the rest of the module")
    for n, m in taps.items():
        grow.add_object(n, m)
    grow.remove_object("post_holder_cam")      # the post slides in the PH6's bore: depth and seat checked below
    sweep("TR6 post into the PH6", {"post_cam": opt["post_cam"]}, (0, 0, 1), OPTICS_DROP, grow,
          "growth module, shelf, BA2 and its screws")
    grow.add_object("post_holder_cam", opt["post_holder_cam"])
    seated = set(base) | set(taps)
    train = {n: m for n, m in opt.items() if n not in seated and n != "post_cam"}
    sweep("camera train (lens, camera, filter cell, filters, clamp)", train, (0, 0, 1), OPTICS_DROP, grow,
          "growth module, shelf, BA2 and PH6 (the clamp's setscrew seats in the post's tap)")
    pm = L.post_meta
    ins_mm, clr = pm["ph_top"] - pm["post_bottom"], pm["stud_low"] - pm["bore_bottom"]
    post_ok = ins_mm >= L.ipo.post_min_insert and clr >= 0.5
    static_ok &= post_ok
    table = trimesh.collision.CollisionManager()
    for b in L.sts["mechanical"].boxes:
        if b.name == "isolation_table":
            table.add_object(b.name, rob.box_mesh(b))
    sweep("at-line riser (placeholder)", {"riser": rob.box_mesh(L.riser)}, (0, 0, 1), MECH_DROP, table, "isolation table")
    table.add_object("riser", rob.box_mesh(L.riser))
    sweep("at-line station", {n: env["mech:" + n] for n in L.mparts}, (0, 0, 1), MECH_DROP, table,
          "isolation table and riser (enclosure panels fitted after)")
    # room items, each along its path against everything else in the room (walls and floor excluded, as above)
    for it, d in L.items.items():
        if d["where"] != "room":
            md.append(f"| {d['short']} | outside the room | - | not swept: no clear floor in the room (Part C only) |")
            continue
        for k in item_keys[it]:
            cm.remove_object(k)
        path = "down" if d["path"][2] > 0 else "back to the wall"
        sweep(d["short"], {k: env[k] for k in item_keys[it] if k.split(":", 1)[1] in d["parts"]}, d["path"], d["drop"],
              cm, "the cell, the other items", path=path)
        for k in item_keys[it]:
            cm.add_object(k, hulls[k])
    ba = L.ba2
    md += ["", f"TR6 post {ins_mm:.1f} mm into the PH6 (>= {L.ipo.post_min_insert:g}) and {clr:.1f} mm above its bore "
               f"bottom (>= 0.5): {'pass' if post_ok else 'FAIL'}. The camera's BA2 stands at growth y "
               f"{ba['y'][0]:.1f} to {ba['y'][1]:.1f} (x = 0, base at z {ba['z']:.1f}); its slot screws at y "
               + " and ".join(f"{t[1]:.1f}" for t in ba["taps"]) + f"; the deck's +y edge is at y {L.deck_edge:.1f}"
               + (f", so a drawn {SHELF_T:.1f} mm shelf (y {L.shelf['y'][0]:.0f} to {L.shelf['y'][1]:.0f}, "
                  f"x +-{SHELF_HALF_W:.0f}, screwed to the deck over {SHELF_OVERLAP:.0f} mm) carries it: an interface "
                  f"item, not a BOM line." if L.shelf else ".")]
    md += [f"Lens front {L.lens_front:.1f} mm from the forest at focus; the filter cell then stands {L.standoff:.1f} mm "
           f"off the viewport flange (in-situ standoff >= {L.ipo.min_standoff:g}): "
           + ("in focus, IF-05 closed." if L.lens_short <= 0 else f"lens moved {L.lens_short:.1f} mm out of focus (IF-05).")
           + f" At-line riser {L.riser_h:.1f} mm (placeholder). Growth enclosure re-centered {L.enc_shift:+.0f} mm in x "
             f"on the bench.", ""]
    if not static_ok:
        md += ["**An insertion sweep, a room-item clearance or the post check failed; Part B does not render until "
               "it is fixed.**", ""]
    return (first_fail, md, static_ok)


# ---------------------------------------------------------------------------------------------
# Rendering (issue 41): visibility-planned cameras, a fixed transparency language, section cuts, and the
# visible fractions of the active part and of its mating features measured on every frame (visibility.py)
# ---------------------------------------------------------------------------------------------
# stills chosen by eye from the full render at 7cad4e3: saved when the frame number, step and callout all match
# (a partial run never matches and falls back to the automatic choice in Movie.pick_still)
STILL_AT = {"still_ghost.png": (3384, "A15", "G12"),   # G12 behind the see-through exhaust cross
            "still_cell.png": (6593, "B-path", "gripper and carrier")}   # the robot arriving at the growth module
LEGEND = (("active", "Fitting now"), ("mate", "What it fits to"), ("fitted", "Already fitted (muted)"),
          ("ghost", "See-through: in front, walls, options"), ("cut", "Section cut"))
FASTENER = ("screw", "bolt", "nut", "washer", "clamp", "claw", "centering ring", "gasket", "ferrule", "union",
            "connector", "stud", "coupling", "terminal", "socket", "contact", "set screw", "locknut")
TRAVEL_MIN = 70.0     # mm: shortest animated approach (small parts); the motion check replays SWEEP mm for every part
WINDOW = 0.25         # the joint is 'being made' over the last quarter of the approach: the metric's targets apply
PLAN_AT = 0.30        # planning also scores the part this far back along its path, and frames that much of the approach
SEE_KEYS = ("room:wall", "st:encl_", "st:shield_", "enclosure", "x:g200x:", "x:dma850:")


class Movie:
    def __init__(self, L: Layout, size, preview: bool, out: Path, tag: str, measure_only: bool = False):
        import imageio.v2 as imageio
        import pyvista as pv
        from PIL import ImageFont
        self.pv, self.L, self.preview, self.out, self.tag = pv, L, preview, out, tag
        self.W, self.H = size
        self.s = self.H / 720
        self.aspect = self.W / self.H
        self.k = 0
        self.stride = 6 if preview else 1
        self.measure_only = measure_only
        self.f_title = ImageFont.truetype(FONT_B, max(14, self.H // 28))
        self.f_text = ImageFont.truetype(FONT, max(10, self.H // 48))
        self.f_bold = ImageFont.truetype(FONT_B, max(10, self.H // 48))
        self.f_small = ImageFont.truetype(FONT, max(9, self.H // 56))
        self.f_big = ImageFont.truetype(FONT_B, max(18, self.H // 18))
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        pl.enable_depth_peeling(6)
        self.pl = pl
        self.writer = None if measure_only else imageio.get_writer(
            out / ("preview.mp4" if preview else "assembly.mp4"), fps=FPS // self.stride, codec="libx264", quality=8,
            pixelformat="yuv420p", macro_block_size=8)
        self.dv = V.DepthView(size, scale=320.0 / self.W)          # the metric's frame: 320 x 180 at any size
        self.actors, self.edges, self.fe, self.planes, self.cutlines = {}, {}, {}, {}, {}
        self.trans, self.pts_cache, self.markers = {}, {}, {}
        self.shot, self.cam, self.meas, self.last = None, None, None, None
        self.log = []
        self.stills = {}
        self.legend_on = False
        self.section_name = ""

    # actors and their looks -----------------------------------------------------------------------
    def add(self, key, mesh, color, opacity=1.0, M=None, smooth=True, visible=False, see=None):
        a = self.pl.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=smooth, split_sharp_edges=smooth,
                             reset_camera=False)
        a.SetVisibility(visible)
        see = key.startswith(SEE_KEYS) if see is None else see
        d = dict(actor=a, op=float(opacity), home=np.eye(4) if M is None else np.asarray(M, float), mesh=mesh,
                 rgb=np.array(self.pv.Color(color).float_rgb, float), see=see, fade=1.0, role="fitted")
        d["look"] = self.look_target(d, "ghost" if see else "fitted")
        self.actors[key] = d
        a.user_matrix = d["home"]
        self.dv.add(key, mesh)
        self.apply_look(key)

    def set(self, key, visible=None, offset=None, M=None, fade=None):
        d = self.actors[key]
        a = d["actor"]
        if visible is not None:
            a.SetVisibility(bool(visible))
        if M is not None:
            a.user_matrix = np.asarray(M, float)
        elif offset is not None:
            a.user_matrix = T(offset) @ d["home"]
        if M is not None or offset is not None:
            for e in self.edges.get(key, {}).values():
                if e is not None:
                    e.user_matrix = a.user_matrix
        if fade is not None:
            d["fade"] = float(fade)
        self.apply_look(key)

    def bounds(self, key):
        return np.array(self.actors[key]["actor"].GetBounds())

    def M(self, key):
        return np.asarray(self.actors[key]["actor"].user_matrix, float)

    def shown(self, key):
        return bool(self.actors[key]["actor"].GetVisibility())

    @staticmethod
    def look_target(d, role):
        rgb, op = d["rgb"], d["op"]
        muted = rgb * (1 - V.MUTE_AMOUNT) + np.asarray(V.MUTE_TOWARD) * V.MUTE_AMOUNT
        if role in ("active", "mate", "show"):
            return dict(rgb=rgb, op=op, ge=0.0, ae=1.0 if role == "active" else 0.0, cull=0.0)
        if role == "ghost":
            return dict(rgb=muted, op=min(op, V.GHOST_OPACITY), ge=1.0, ae=0.0, cull=1.0)
        return dict(rgb=muted, op=op, ge=0.0, ae=0.0, cull=0.0)

    def set_roles(self, roles: dict, n: int = 8, default: str = "fitted"):
        """roles: {key: 'active' | 'mate' | 'show' | 'ghost'}; every other actor is 'fitted' (muted), and the
        see-through items (walls, enclosures, qty-0 options) stay ghosted. Looks ease over n frames."""
        for key, d in self.actors.items():
            role = roles.get(key, default)
            if d["see"] and role in ("fitted", "show"):
                role = "ghost"
            d["role"] = role
            tgt = self.look_target(d, role)
            cur = d["look"]
            if any(np.any(np.abs(np.asarray(cur[f], float) - np.asarray(tgt[f], float)) > 1e-3) for f in tgt):
                self.trans[key] = (dict(cur), tgt, 0, max(1, int(n)))
            else:
                self.trans.pop(key, None)

    def tick(self):
        for key in list(self.trans):
            src, tgt, k, n = self.trans[key]
            k += 1
            x = ease(k / n)
            self.actors[key]["look"] = {f: np.asarray(src[f], float) * (1 - x) + np.asarray(tgt[f], float) * x
                                        for f in tgt}
            self.apply_look(key)
            if k >= n:
                del self.trans[key]
            else:
                self.trans[key] = (src, tgt, k, n)

    def eff_op(self, key):
        d = self.actors[key]
        return float(d["look"]["op"]) * d["fade"]

    def apply_look(self, key):
        d = self.actors[key]
        a, lk = d["actor"], d["look"]
        p = a.GetProperty()
        p.SetColor(*[float(v) for v in lk["rgb"]])
        p.SetOpacity(self.eff_op(key))
        p.SetBackfaceCulling(bool(float(lk["cull"]) > 0.5))
        on = bool(a.GetVisibility())
        for kind, alpha in (("ghost", float(lk["ge"]) * V.GHOST_EDGE_OPACITY), ("active", float(lk["ae"]))):
            alpha *= d["fade"]
            e = self.edge_actor(key, kind) if (alpha > 0.02 and on) else self.edges.get(key, {}).get(kind)
            if e is not None:
                e.SetVisibility(on and alpha > 0.02)
                e.GetProperty().SetOpacity(min(1.0, alpha))

    def feature_edges(self, key):
        if key not in self.fe:
            m = self.actors[key]["mesh"]
            try:
                fe = m.clean().extract_feature_edges(feature_angle=35.0, boundary_edges=True, non_manifold_edges=False,
                                                     feature_edges=True, manifold_edges=False)
            except Exception:
                fe = None
            self.fe[key] = fe if fe is not None and fe.n_points else None
        return self.fe[key]

    def edge_actor(self, key, kind):
        e = self.edges.setdefault(key, {})
        if kind not in e:
            fe = self.feature_edges(key)
            if fe is None:
                e[kind] = None
            else:
                col = V.GHOST_EDGE if kind == "ghost" else V.ACTIVE_EDGE
                a = self.pl.add_mesh(fe, color=col, line_width=1.6 if kind == "ghost" else 3.4, lighting=False,
                                     reset_camera=False)
                a.user_matrix = self.actors[key]["actor"].user_matrix
                a.SetVisibility(False)
                self._clip(a, self.planes.get(key, ()))
                e[kind] = a
        return e[kind]

    @staticmethod
    def _clip(actor, planes):
        import vtk
        mp = actor.GetMapper()
        mp.RemoveAllClippingPlanes()
        for o, n in planes:
            p = vtk.vtkPlane()
            p.SetOrigin(*map(float, o))
            p.SetNormal(*map(float, n))
            mp.AddClippingPlane(p)

    def cut(self, key, plane=None):
        """Section plane (origin, normal; the normal's side is kept) on an actor and its edges, with the cut's
        outline drawn in red; plane None removes it."""
        d = self.actors[key]
        if key in self.cutlines:
            self.pl.remove_actor(self.cutlines.pop(key), render=False)
        planes = [] if plane is None else [(np.asarray(plane[0], float), V.unit(plane[1]))]
        for a in [d["actor"]] + [e for e in self.edges.get(key, {}).values() if e is not None]:
            self._clip(a, planes)
        if not planes:
            self.planes.pop(key, None)
            return
        self.planes[key] = planes
        mw = d["mesh"].copy()
        mw.transform(self.M(key), inplace=True)
        try:
            sl = mw.slice(normal=planes[0][1], origin=planes[0][0])
        except Exception:
            sl = None
        if sl is not None and sl.n_points:
            la = self.pl.add_mesh(sl, color=V.SECTION_EDGE, line_width=4.5, lighting=False, reset_camera=False)
            la.SetVisibility(self.shown(key))
            self.cutlines[key] = la

    def uncut_all(self):
        for k in list(self.planes):
            self.cut(k, None)

    def marker(self, name, lo=None, hi=None, on=True):
        """Orange outline box where the next subassembly goes (establishing shots)."""
        if name not in self.markers and lo is not None:
            b = self.pv.Box(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])).extract_feature_edges()
            self.markers[name] = self.pl.add_mesh(b, color=V.ACTIVE_EDGE, line_width=4.0, lighting=False,
                                                  reset_camera=False)
        if name in self.markers:
            self.markers[name].SetVisibility(on)

    # points and the scene for the metric -----------------------------------------------------------------
    def pts(self, key):
        if key not in self.pts_cache:
            m = self.actors[key]["mesh"]
            n = int(np.clip(m.area / 40.0, 300, 1500))
            P, N, _ = V.sample_surface(m, n, seed=zlib.crc32(key.encode()) & 0x7FFFFFFF)
            self.pts_cache[key] = (P, N)
        return self.pts_cache[key]

    def world(self, keys, local=None, Ms=None, planes=True):
        """World points and normals of keys (their sample points, or `local` {key: (P, N)}), at their current
        transforms or at Ms {key: M}; points on the removed side of a section plane are dropped."""
        Ps, Ns = [], []
        for k in keys:
            P, N = local[k] if local is not None else self.pts(k)
            if not len(P):
                continue
            Pw, Nw = V.apply(Ms[k] if Ms and k in Ms else self.M(k), P, N)
            for o, n in (self.planes.get(k, ()) if planes else ()):
                keep = (Pw - o) @ n >= -0.5
                Pw, Nw = Pw[keep], Nw[keep]
            Ps.append(Pw)
            Ns.append(Nw)
        if not Ps:
            return np.zeros((0, 3)), np.zeros((0, 3))
        return np.vstack(Ps), np.vstack(Ns)

    def scene(self, force=(), near=None):
        """{key: (M, planes)} of the shown actors that hide what is behind them (drawn above SEE_THROUGH_MAX),
        plus `force`. near=(camera position, depth): skip actors wholly farther than that."""
        st = {}
        for key, d in self.actors.items():
            if not d["actor"].GetVisibility():
                continue
            if key not in force and self.eff_op(key) <= V.SEE_THROUGH_MAX:
                continue
            if near is not None and key not in force:
                b = d["actor"].GetBounds()
                q = np.clip(near[0], [b[0], b[2], b[4]], [b[1], b[3], b[5]])
                if np.linalg.norm(q - near[0]) > near[1]:
                    continue
            st[key] = (self.M(key), tuple(self.planes.get(key, ())))
        return st

    # camera -----------------------------------------------------------------------------------------
    def look(self, pos, focal):
        self.cam = (np.asarray(pos, float), np.asarray(focal, float))
        self.shot = None

    def use(self, shot):
        self.shot = shot
        self.cam = shot.pos_focal(self.aspect)

    def apply_cam(self):
        pos, focal = self.cam
        self.pl.camera_position = [tuple(pos), tuple(focal), (0, 0, 1)]
        self.pl.camera.view_angle = V.VIEW_ANGLE
        self.pl.renderer.ResetCameraClippingRange()

    def project(self, pt):
        ren = self.pl.renderer
        ren.SetWorldPoint(float(pt[0]), float(pt[1]), float(pt[2]), 1.0)
        ren.WorldToDisplay()
        x, y, _ = ren.GetDisplayPoint()
        return x, self.H - y

    def tag_anchor(self, key):
        """Screen point just above an actor's projected box (a tag there does not cover the part)."""
        b = self.bounds(key)
        return self.box_anchor(b[0::2], b[1::2])

    def box_anchor(self, lo, hi):
        xy = np.array([self.project((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        return float(xy[:, 0].mean()), float(xy[:, 1].min()) - 4 * self.s

    # frames -------------------------------------------------------------------------------------------
    def ctx(self, clear=False, **kw):
        """What the next frames measure: act (keys), mates (keys), joint ({key: (P, N) local}), step, part,
        phase, window (True while the joint is made)."""
        self.meas = None if clear else dict(self.meas or {}, **kw)

    def frame(self, title="", section="", panel=None, total=None, tags=(), labels=(), caption="", card=None,
              legend=None, fade_from=None):
        """Render one frame (or skip it in preview), overlay it, measure it and write it."""
        self.k += 1
        self.tick()
        if (self.k - 1) % self.stride:
            return None
        if card is None:
            self.apply_cam()
            if self.measure_only:
                img = np.full((self.H, self.W, 3), 255, np.uint8)
            else:
                self.pl.render()  # screenshot() alone can return the last image after actor changes
                img = self.pl.screenshot(return_img=True)
                if fade_from is not None:
                    src, x = fade_from
                    img = (src.astype(float) * (1 - x) + img.astype(float) * x).round().astype(np.uint8)
            self.last = img
        else:
            img = np.full((self.H, self.W, 3), 255, np.uint8)
        show_legend = (self.legend_on if legend is None else legend) and card is None
        img, rects = self.overlay(img, title, section, panel, total, tags, labels, caption, card, show_legend)
        if card is None:
            self.measure(rects)
            self.pick_still(img)
        if self.writer is not None:
            self.writer.append_data(img)
        return img

    def snapshot(self, shot, title="", section="", total=None, caption=""):
        """A still from another camera, not written to the video (the cell from a wide view)."""
        if self.measure_only or shot is None:
            return None
        keep_shot, keep_cam = self.shot, self.cam
        self.use(shot)
        self.apply_cam()
        self.pl.render()
        img = self.pl.screenshot(return_img=True)
        img, _ = self.overlay(img, title, section, None, total, (), (), caption, None, self.legend_on)
        self.shot, self.cam = keep_shot, keep_cam
        self.apply_cam()
        return img

    def pick_still(self, img):
        """Keep the frames that best show the transparency at work: a section cut while a part goes in, and the
        most ghosting with the part and its joint fully in view."""
        r = self.log[-1] if self.log else None
        for name, (k, step, part) in STILL_AT.items():
            if r is not None and r["frame"] == k and (r["step"], r["part"]) == (step, part):
                self.stills[name] = (1e9, img)
        if r is None or not r["window"] or r["v_part"] is None or r["v_part"] < 0.85:
            return
        vm = r["v_mate"] if r["v_mate"] is not None else 1.0
        if r["cuts"] and vm >= 0.9:
            sc = (10.0 if (r["step"], r["part"]) == ("A8", "B10") else 0.0) + r["v_part"] + vm
            if sc > self.stills.get("still_section.png", (-1, None))[0]:
                self.stills["still_section.png"] = (sc, img)
        if r["ghosts"] >= 3 and vm >= 0.9:
            sc = r["ghosts"] + r["v_part"] + vm
            if sc > self.stills.get("still_ghost.png", (-1, None))[0]:
                self.stills["still_ghost.png"] = (sc, img)

    def measure(self, rects):
        c = self.meas or {}
        row = dict(frame=self.k, t=round((self.k - 1) / FPS, 3), section=self.section_name, step=c.get("step", ""),
                   part=c.get("part", ""), phase=c.get("phase", ""), window=bool(c.get("window")), v_part=None,
                   v_mate=None, n_part=0, n_mate=0, size=None,
                   ghosts=sum(1 for d in self.actors.values() if d["role"] == "ghost" and not d["see"]
                              and d["actor"].GetVisibility()),
                   cuts=len(self.planes), az=None, el=None, dist=None)
        if self.shot is not None:
            row["az"], row["el"] = (round(v, 1) for v in self.shot.az_el())
            row["dist"] = round(float(self.shot.d))
        act = [k for k in c.get("act", ()) if self.shown(k)]
        if act:
            mates = [k for k in c.get("mates", ()) if self.shown(k)]
            pos, focal = self.cam
            AP = self.world(act)
            joint = {k: v for k, v in (c.get("joint") or {}).items() if self.shown(k)}
            JP = self.world(list(joint), joint) if joint else None
            allp = np.vstack([AP[0]] + ([JP[0]] if JP is not None and len(JP[0]) else []))
            dmax = float(np.linalg.norm(allp - pos, axis=1).max()) + 5.0 if len(allp) else 1e9
            scene = self.scene(force=act + mates, near=(pos, dmax))
            m = self.dv.measure(scene, act, act + mates, AP, JP, pos, focal, rects)
            row.update(v_part=m["part"], v_mate=m["mate"], n_part=m["n_part"], n_mate=m["n_mate"],
                       size=round(m["size"], 4))
        self.log.append(row)

    def overlay(self, img, title, section, panel, total, tags, labels, caption, card, legend):
        """Text and boxes on the finished frame; returns the image and the boxes it drew (the metric treats them
        as covering the geometry under them). Backgrounds are at least 96 % opaque, so text keeps its contrast
        over translucent geometry."""
        from PIL import Image, ImageDraw
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im, "RGBA")
        W, H, s = self.W, self.H, self.s
        rects = []
        if card:
            y = H * 0.2
            for i, (ln, big) in enumerate(card):
                f = self.f_big if big == 2 else (self.f_title if big == 1 else self.f_text)
                d.text((W * 0.07, y), ln, fill=(30, 30, 30) if big else (70, 70, 70), font=f)
                y += (f.size * 1.6)
        placed = []
        for (pt, txt, color) in labels:
            x, y = self.project(pt)
            y = max(y, 96 * s)
            if 0 < x < W and 0 < y < H:
                tw = d.textlength(txt, font=self.f_bold)
                box = [x - tw / 2 - 6 * s, y - 22 * s, x + tw / 2 + 6 * s, y]
                shift = min(0.0, W - 6 * s - box[2]) + max(0.0, 6 * s - box[0])  # keep inside the frame
                box[0] += shift
                box[2] += shift
                for _ in range(8):  # move down past labels already drawn
                    hit = next((b for b in placed if box[0] < b[2] and box[2] > b[0] and box[1] < b[3] and box[3] > b[1]),
                               None)
                    if hit is None:
                        break
                    dy = hit[3] - box[1] + 4 * s
                    box[1] += dy
                    box[3] += dy
                placed.append(box)
                d.rounded_rectangle(tuple(box), 4 * s, fill=color + (248,), outline=(60, 60, 60, 255))
                d.text((box[0] + 6 * s, box[1] + 2 * s), txt, fill=(20, 20, 20), font=self.f_bold)
                rects.append(tuple(box))
        for (who, txt) in tags:
            if isinstance(who, tuple) and len(who) == 3 and who[0] == "box":
                x, y = self.box_anchor(who[1], who[2])
            else:
                x, y = self.tag_anchor(who) if isinstance(who, str) else self.project(who)
            if 0 < x < W and 0 < y < H:
                tw = d.textlength(txt, font=self.f_bold)
                y = max(y, 92 * s)
                box = (x - tw / 2 - 5 * s, y - 20 * s, x + tw / 2 + 5 * s, y)
                d.rectangle(box, fill=(255, 224, 138, 250), outline=(90, 90, 90, 255))
                d.text((x - tw / 2, y - 18 * s), txt, fill=(20, 20, 20), font=self.f_bold)
                rects.append(box)
        if title:
            if d.textlength(title, font=self.f_title) > W - 28 * s:      # a long step title: cut it to the frame
                while title and d.textlength(title + "...", font=self.f_title) > W - 28 * s:
                    title = title[:-1]
                title = title.rstrip(" ,:;") + "..."
            d.rectangle((0, 0, W, 40 * s), fill=(255, 255, 255, 250))
            d.line((0, 40 * s, W, 40 * s), fill=(200, 200, 200, 255), width=max(1, int(s)))
            d.text((14 * s, 7 * s), title, fill=(20, 20, 20), font=self.f_title)
            rects.append((0, 0, W, 41 * s))
            tt = d.textlength(title, font=self.f_title)
            if section and tt + d.textlength(section, font=self.f_text) + 50 * s < W:
                tw = d.textlength(section, font=self.f_text)
                d.text((W - tw - 14 * s, 12 * s), section, fill=(90, 90, 90), font=self.f_text)
        if caption:
            d.rectangle((0, 42 * s, W, 68 * s), fill=(255, 250, 235, 250))
            d.text((14 * s, 46 * s), caption, fill=(130, 70, 0), font=self.f_text)
            rects.append((0, 42 * s, W, 68 * s))
        if panel:
            x0, y0, w = W - 470 * s, (74 if caption else 52) * s, 458 * s
            rows = panel["rows"]
            h = (30 + 19 * len(rows) + (22 if panel.get("foot") else 0)) * s
            d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 6 * s, fill=(255, 255, 255, 248), outline=(170, 170, 170, 255))
            rects.append((x0, y0, x0 + w, y0 + h))
            d.text((x0 + 10 * s, y0 + 6 * s), panel["head"], fill=(40, 40, 40), font=self.f_bold)
            y = y0 + 28 * s
            idw = max([42 * s] + [d.textlength(r["id"], font=self.f_bold) + 8 * s for r in rows])  # id column
            for r in rows:
                if r.get("hl"):
                    d.rectangle((x0 + 3 * s, y - 1 * s, x0 + w - 3 * s, y + 17 * s), fill=(255, 224, 138, 255))
                d.text((x0 + 10 * s, y), r["id"], fill=(20, 20, 20), font=self.f_bold)
                pr = r.get("price", "")
                tw = d.textlength(pr, font=self.f_small)
                room = w - (idw + 10 * s) - tw - 18 * s
                item = r["text"]
                while d.textlength(item + "...", font=self.f_small) > room and len(item) > 4:
                    item = item[:-1]
                if item != r["text"]:
                    item = item.rstrip(" ,;(") + "..."
                d.text((x0 + 10 * s + idw, y + 1 * s), item, fill=(40, 40, 40), font=self.f_small)
                d.text((x0 + w - tw - 10 * s, y + 1 * s), pr, fill=(40, 40, 40), font=self.f_small)
                y += 19 * s
            if panel.get("foot"):
                d.text((x0 + 10 * s, y + 3 * s), panel["foot"], fill=(90, 90, 90), font=self.f_small)
        lg = self.legend(d) if legend else None
        if total:
            tw = d.textlength(total, font=self.f_bold)
            box = (W - tw - 26 * s, H - 64 * s, W - 10 * s, H - 36 * s)
            if lg is not None and lg[2] > box[0] - 6 * s:      # small frames: the total goes above the key
                box = (box[0], box[1] - 32 * s, box[2], box[3] - 32 * s)
            d.rounded_rectangle(box, 5 * s, fill=(235, 245, 255, 250), outline=(120, 150, 190, 255))
            d.text((W - tw - 18 * s, box[1] + 4 * s), total, fill=(20, 40, 80), font=self.f_bold)
            rects.append(box)
        if lg is not None:
            rects.append(lg)
        d.rectangle((0, H - 28 * s, W, H), fill=(255, 255, 255, 250))
        d.text((14 * s, H - 23 * s), self.tag, fill=(80, 80, 80), font=self.f_small)
        rects.append((0, H - 28 * s, W, H))
        return np.asarray(im), rects

    def legend(self, d):
        """The transparency language, bottom left, the same in every frame that uses it."""
        s, H = self.s, self.H
        x, y0, y1 = 10 * s, H - 60 * s, H - 33 * s
        sw = 15 * s
        widths = [sw + 8 * s + d.textlength(t, font=self.f_small) + 14 * s for _, t in LEGEND]
        box = (x, y0, x + sum(widths) + 8 * s, y1)
        d.rounded_rectangle(box, 5 * s, fill=(255, 255, 255, 250), outline=(170, 170, 170, 255))
        cx = x + 8 * s
        cy = (y0 + y1) / 2
        act = tuple(int(255 * v) for v in V.ACTIVE_EDGE)
        sec = tuple(int(255 * v) for v in V.SECTION_EDGE)
        gho = tuple(int(255 * v) for v in V.GHOST_EDGE)
        for (kind, txt), w in zip(LEGEND, widths):
            r = (cx, cy - 6 * s, cx + sw, cy + 6 * s)
            if kind == "active":
                d.rectangle(r, fill=(70, 110, 160, 255), outline=act + (255,), width=max(2, int(2.5 * s)))
            elif kind == "mate":
                d.rectangle(r, fill=(70, 110, 160, 255), outline=(40, 40, 40, 255))
            elif kind == "fitted":
                muted = tuple(int(255 * (c * (1 - V.MUTE_AMOUNT) + t * V.MUTE_AMOUNT))
                              for c, t in zip((70 / 255, 110 / 255, 160 / 255), V.MUTE_TOWARD))
                d.rectangle(r, fill=muted + (255,), outline=(150, 150, 150, 255))
            elif kind == "ghost":
                d.rectangle(r, fill=(70, 110, 160, int(255 * V.GHOST_OPACITY)), outline=gho + (255,))
            else:
                d.rectangle(r, fill=(235, 235, 235, 255))
                d.line((cx, cy + 5 * s, cx + sw, cy - 5 * s), fill=sec + (255,), width=max(2, int(3 * s)))
            d.text((cx + sw + 6 * s, cy - 7 * s), txt, fill=(30, 30, 30), font=self.f_small)
            cx += w
        return box

    def close(self):
        if self.writer is not None:
            self.writer.close()
        self.pl.close()
        self.dv.pl.close()


def callout_rows(ids_qty, bom, hl=()):
    rows, lo, hi = [], 0.0, 0.0
    for cid, bid, label, q in ids_qty:
        r = bom.get(bid)
        if r:
            ul, uh = num(r["unit_low_usd"]), num(r["unit_high_usd"])
            lo, hi = lo + q * ul, hi + q * uh
            pr = (money(q * ul) if ul == uh else f"{money(q * ul)}-{money(q * uh)}")
        else:
            pr = ""
        rows.append(dict(id=cid, text=f"{bid} {label} x{q:g}" if bid else f"{label} x{q:g}", price=pr, hl=cid in hl))
    return rows, lo, hi


def growth_moves(steps_doc, have) -> list:
    """Per growth step, the moves the animation plays: [(step, [move])]; move = dict(cid, keys, d, base, own).
    A part is animated once, by the first callout that lists it, except that a later callout with an insert
    direction carries the parts earlier callouts of its step listed (the heated stage is built on its flange,
    below the port, then raised in as one): those are put together at the carrier's start, then it moves."""
    co = steps_doc["callouts"]
    shown, out = set(), []
    for s in steps_doc["steps"]:
        ent = []
        for p in s["parts"]:
            c = co[p["callout"]]
            d = p.get("insert") or c.get("insert")
            names = [n for n in (p.get("cad_parts") or c.get("cad_parts") or []) if "g:" + n in have and n not in shown]
            ent.append((p["callout"], names, None if not d else V.unit(d)))
        moves, claimed = [], {}
        carriers = {}
        for i, (cid, names, d) in enumerate(ent):
            if d is None:
                continue
            earlier = {n for j in range(i) for n in ent[j][1] if ent[j][2] is None}
            car = [n for n in names if n in earlier]
            if car:
                carriers[i] = car
        pre_done = set()
        for i, (cid, names, d) in enumerate(ent):
            own = [n for n in names if n not in claimed]
            carried_by = next((j for j, car in carriers.items() if j > i and any(n in car for n in own)), None)
            if carried_by is not None:
                cj, cnames, cd = ent[carried_by]
                base = -SWEEP * cd
                if carried_by not in pre_done:        # the carrier's own parts first, where it starts from
                    lead = [n for n in cnames if n not in claimed and n not in carriers[carried_by]]
                    if lead:
                        moves.append(dict(cid=cj, keys=["g:" + n for n in lead], d=None, base=base, own=lead))
                        for n in lead:
                            claimed[n] = cj
                    pre_done.add(carried_by)
                own = [n for n in own if n not in claimed]
                if own:
                    moves.append(dict(cid=cid, keys=["g:" + n for n in own], d=None, base=base, own=own))
                    for n in own:
                        claimed[n] = cid
                continue
            if i in carriers:
                keys = list(names)
                moves.append(dict(cid=cid, keys=["g:" + n for n in keys], d=d, base=np.zeros(3), own=keys, carrier=True))
                for n in keys:
                    claimed[n] = cid
                continue
            if own:
                moves.append(dict(cid=cid, keys=["g:" + n for n in own], d=d, base=np.zeros(3), own=own))
                for n in own:
                    claimed[n] = cid
        shown |= set(claimed)
        out.append((s, moves))
    return out


def render(L: Layout, first_fail, preview: bool, out: Path, measure_only: bool = False, only=None,
           parts: str = "ABC"):
    import json
    import tempfile
    pv = __import__("pyvista")
    bom = bom_lines()
    mod = module_totals(bom)
    share = shares(bom, mod)
    req = science_case()
    steps_doc = json.loads((ROOT / "design/growth/build/steps.json").read_text())
    co = steps_doc["callouts"]
    cm = commit()
    tag = (f"Render, not a photo. Concept CAD at {cm} (growth, in-situ, mechanical, robotics models); "
           f"paths checked before rendering: motion_check.md")
    size = (640, 360) if preview else (1280, 720)
    mv = Movie(L, size, preview, out, tag, measure_only)
    s_ = mv.s
    plans = []   # one row per planned shot, for camera_plan.json
    RENDER_STATE.update(mv=mv, plans=plans)
    tmp = Path(tempfile.mkdtemp())
    t_start = time.time()

    def pvm(shape, name, tol=0.1):
        f = tmp / f"{name}.stl"
        cq.exporters.export(shape, str(f), tolerance=tol, angularTolerance=0.25)
        return pv.read(str(f))

    # --- actors ------------------------------------------------------------------------------
    for b in L.extra:
        mv.add("room:" + b.name, pv.Box(bounds=(b.lo[0], b.hi[0], b.lo[1], b.hi[1], b.lo[2], b.hi[2])), b.color,
               0.3 if b.name.startswith("wall") else b.opacity, smooth=False, visible=b.name == "floor")
    for s in L.sts.values():
        for b in s.boxes:
            op = 0.18 if b.name.startswith(("encl_", "shield_")) else b.opacity
            mv.add("st:" + b.name, pv.Box(bounds=(b.lo[0], b.hi[0], b.lo[1], b.hi[1], b.lo[2], b.hi[2])), b.color, op,
                   smooth=False)
    e = L.enclosure
    mv.add("enclosure", pv.Box(bounds=(e.lo[0], e.hi[0], e.lo[1], e.hi[1], e.lo[2], e.hi[2])), e.color, 0.10, smooth=False)
    r = L.riser
    mv.add("riser", pv.Box(bounds=(r.lo[0], r.hi[0], r.lo[1], r.hi[1], r.lo[2], r.hi[2])), r.color, 1.0, smooth=False)
    hotel = L.parts_tm["hotel_rack"].copy().apply_translation((250, 3200, L.P["bench_h"]))
    mv.add("hotel_rack", rob.pv_mesh(hotel), "#5dade2", 1.0)
    for s in L.sts.values():
        fm = L.parts_tm["fiducials"].copy()
        if s.name in ("growth", "mechanical"):
            fm.apply_transform(rob.tf((0, 0, 0), rob.rpy(math.pi / 2, 0, 0)))
        fm.apply_translation(s.fiducial)
        mv.add("fid:" + s.name, rob.pv_mesh(fm), "#111111", 1.0, smooth=False)
    for n, d in L.gparts.items():
        mv.add("g:" + n, pvm(d["shape"], "g_" + n), d["color"], d["opacity"], M=L.G2R)
    if L.shelf:
        mv.add("o:optics_shelf", pvm(L.shelf["shape"], "o_shelf"), L.shelf["color"], 1.0, M=L.G2R)
    for n, d in L.opt.items():
        mv.add("o:" + n, pvm(d["shape"], "o_" + n), d["color"], d["opacity"], M=L.O2R)
    for it, d in L.items.items():
        for k, q in d["parts"].items():
            mv.add(f"x:{it}:{k}", pvm(q["shape"], f"x_{it}_{k}", tol=0.5), q["color"], q["opacity"], M=d["M"])
    for n, d in L.mparts.items():
        mv.add("m:" + n, pvm(d["shape"], "m_" + n), d["color"], d["opacity"], M=L.M2R)
    R = L.robot
    # the Hand-E's real finger pair (rob.Robot.finger_meshes), made at the opening where the stroke offset is zero;
    # each frame then slides them along the finger axis, as posed() does
    F = rob.FING.F
    ref_open = 2 * (F["grip_stroke"] - F["face_offset"] - F["insert_boss"] - F["v_proud"])
    fingers = R.finger_meshes(ref_open)
    rparts = {"mir250_base": R.base_mesh, "top_module": R.module_mesh, "transport_pod": R.pod_mesh,
              "arm_base": R.link_meshes["base"], "gripper": R.gripper, "camera": R.camera, "bracket": R.bracket,
              "finger_0": fingers[0], "finger_1": fingers[1], "carrier": R.carrier}
    for ln in rob.LINK_MESHES:
        rparts["arm_" + ln] = R.link_meshes[ln]
    for n, m in rparts.items():
        mv.add("r:" + n, rob.pv_mesh(m), rob.COLORS.get(n, "#999999"), 1.0)
    rkeys = ["r:" + n for n in rparts]
    print(f"actors: {len(mv.actors)} ({time.time() - t_start:.0f} s)", flush=True)

    def robot_pose(f, lift=(0.0, 0.0, 0.0), arm_lift=0.0, carrier_world=None):
        arm, P = L.arm, L.P
        tb = T(lift) @ f.t_robot
        fr = arm.frames(f.q, rob.arm_base_tf(tb))
        if arm_lift:
            fr = [T((0, 0, arm_lift)) @ x for x in fr]
        t0 = fr[-1] @ arm.t_tool0
        mv.set("r:mir250_base", M=tb)
        mv.set("r:top_module", M=tb)
        mv.set("r:transport_pod", M=tb)
        mv.set("r:arm_base", M=fr[0])
        for ln, x in zip(rob.LINK_MESHES, fr[1:]):
            mv.set("r:arm_" + ln, M=x)
        for n in ("gripper", "camera", "bracket"):
            mv.set("r:" + n, M=t0)
        ds = R.stroke(f.opening) - F["grip_stroke"]
        for i, sgn in enumerate((-1, 1)):
            mv.set(f"r:finger_{i}", M=t0 @ T(tuple(sgn * ds * np.asarray(R.finger_axis, float))))
        if f.carrier_in_hand:
            mv.set("r:carrier", M=t0 @ arm.t_tcp @ rob.tf((0, 0, P["carrier_t"] / 2), rob.rpy(math.pi, 0, 0)))
        else:
            mv.set("r:carrier", M=carrier_world if carrier_world is not None else f.carrier_world)

    def robot_visible(v):
        for k in rkeys:
            mv.set(k, visible=v)

    def keys_of(*prefixes):
        return [k for k in mv.actors if k.startswith(prefixes)]

    # --- shots, joints, plans ---------------------------------------------------------------------------
    def safe(panel=True):
        x1 = mv.W - 486 * s_ if panel else mv.W - 16 * s_
        return V.safe_ndc((16 * s_, 80 * s_, x1, mv.H - 68 * s_), mv.W, mv.H)

    def sphere(Ps, rmin=40.0):
        P = np.vstack([p for p in Ps if len(p)])
        lo, hi = P.min(0), P.max(0)
        return (lo + hi) / 2, max(float(np.linalg.norm(hi - lo)) / 2, rmin)

    def joint_of(keys, Ms):
        act = {k: (mv.actors[k]["mesh"], Ms[k]) for k in keys}
        inst = {k: (d["mesh"], mv.M(k)) for k, d in mv.actors.items()
                if d["actor"].GetVisibility() and k not in act and not d["see"] and not k.startswith("r:")}
        return V.joint_points(act, inst, seed=zlib.crc32(keys[0].encode()) & 0xFFFF)

    def sample(keys, Ms, mates, joint, weight=1.0, extra=None, roles=None, cuts=None):
        """The scene for planning: shown actors at their own opacity (no ghosting, no cuts), plus `extra`
        {key: M} not shown yet, plus the active keys at Ms. With roles and cuts: as it will be drawn (ghosts
        left out, cut actors and their joint points clipped)."""
        scene = {}
        cuts = cuts or {}
        for k, d in mv.actors.items():
            if d["actor"].GetVisibility() and not d["see"] and d["op"] > V.SEE_THROUGH_MAX and k not in keys:
                scene[k] = (mv.M(k), ())
        for k, M in (extra or {}).items():
            if mv.actors[k]["op"] > V.SEE_THROUGH_MAX:
                scene[k] = (M, ())
        if roles is not None:
            scene = {k: st for k, st in scene.items() if roles.get(k) != "ghost"}
        for k in list(scene):
            if k in cuts:
                scene[k] = (scene[k][0], ((np.asarray(cuts[k][0], float), V.unit(cuts[k][1])),))
        for k in keys:
            scene[k] = (Ms[k], ())
        AP = mv.world(keys, Ms=Ms, planes=False)
        JP = None
        if joint:
            Ps, Ns = [], []
            for k, (P, N) in joint.items():
                Pw, Nw = V.apply(Ms[k] if k in Ms else mv.M(k), P, N)
                if k in cuts:
                    keep = (Pw - cuts[k][0]) @ V.unit(cuts[k][1]) >= -0.5
                    Pw, Nw = Pw[keep], Nw[keep]
                Ps.append(Pw)
                Ns.append(Nw)
            JP = (np.vstack(Ps), np.vstack(Ns)) if Ps else None
        return V.Sample(scene, list(keys), AP, list(keys) + [k for k in mates if k in scene], JP, weight)

    def predict(shot, keys, Ms_list, mates, joint, roles, cuts, rows=14):
        """Lowest part and mate fractions over the poses, as the shot will be drawn (ghosts, cuts, the title,
        BOM panel, legend and footer boxes)."""
        pos, focal = shot.pos_focal(mv.aspect)
        W, H = mv.W, mv.H
        rects = [(0, 0, W, 41 * s_), (W - 470 * s_, 52 * s_, W - 12 * s_, (82 + 19 * rows) * s_),
                 (0, H - 60 * s_, 0.62 * W, H), (0, H - 28 * s_, W, H)]
        vp, vm = 1.0, None
        for Ms in Ms_list:
            smp = sample(keys, Ms, mates, joint, roles=roles, cuts=cuts)
            m = mv.dv.measure(smp.scene, smp.act_keys, smp.joint_keys, smp.act_pts, smp.joint_pts, pos, focal, rects)
            vp = min(vp, m["part"] if m["part"] is not None else 0.0)
            if m["mate"] is not None:
                vm = m["mate"] if vm is None else min(vm, m["mate"])
        return vp, vm

    def prune(samples, center, reach):
        for smp in samples:
            keep = {}
            for k, st in smp.scene.items():
                if k in smp.act_keys or k in smp.joint_keys:
                    keep[k] = st
                    continue
                lo, hi = V.world_box(np.asarray(mv.actors[k]["mesh"].bounds, float), st[0])
                if np.linalg.norm(np.clip(center, lo, hi) - center) <= reach:
                    keep[k] = st
            smp.scene = keep

    def plan_shot(samples, center, radius, d_ins, panel=True, rmin=45.0, el_pref=30.0, elevations=None, fill=0.9):
        radius = max(radius, rmin)
        sf = safe(panel)
        reach = V.frame(center, radius, (1.0, 0.0, 0.0), sf, mv.aspect, fill).d + 60.0
        prune(samples, center, reach)
        best, rows = V.plan(mv.dv, samples, center, radius, sf, mv.shot, d_ins, el_pref=el_pref, fill=fill,
                            elevations=elevations or (-10.0, 15.0, 35.0, 60.0), zmin=150.0)
        plan_shot.rows = rows
        return best

    enc_cache = {}

    def enclosing(k, center):
        """Share of six 56-degree views from `center` that the actor fills: 'center is inside it'."""
        key = (k, tuple(np.round(center, 0)))
        if key not in enc_cache:
            st = {k: (mv.M(k), ())}
            tot = 0.0
            for u in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                Z = mv.dv.depth(st, center, np.asarray(center, float) + np.asarray(u, float) * 100.0)
                tot += float(np.isfinite(Z).mean())
            enc_cache[key] = tot / 6.0
        return enc_cache[key]

    def assign(shot, keys, Ms_list, mates, joint):
        """Roles and section cuts for a shot: each shown actor that hides the active part or its joint at any of
        the poses in Ms_list is ghosted, or cut away by a plane through the part when it is a mate or
        encloses it; see-through boxes that enclose the part are cut too (the enclosure)."""
        pos, focal = shot.pos_focal(mv.aspect)
        hide = {}
        for Ms in Ms_list:
            smp = sample(keys, Ms, mates, joint)
            cand = [k for k in smp.scene if k not in keys]
            nA = max(1, len(smp.act_pts[0]))
            for k, n in mv.dv.occluders(smp.scene, cand, smp.act_pts, pos, focal).items():
                hide[k] = max(hide.get(k, 0.0), n / nA)
            if smp.joint_pts is not None and len(smp.joint_pts[0]):
                nJ = len(smp.joint_pts[0])
                for k, n in mv.dv.occluders(smp.scene, cand, smp.joint_pts, pos, focal).items():
                    hide[k] = max(hide.get(k, 0.0), n / nJ)
        c = mv.world(keys, Ms=Ms_list[0], planes=False)[0].mean(0)
        nrm = c - pos
        if abs(V.unit(nrm)[2]) < 0.8:
            nrm[2] = 0.0
        nrm = V.unit(nrm)
        roles = {k: "mate" for k in mates if k in mv.actors}
        roles.update({k: "active" for k in keys})
        cuts = {}
        for k, f in hide.items():
            if k in mates:
                if f >= 0.08:
                    cuts[k] = (c, nrm)
            elif f >= 0.15 and enclosing(k, c) >= 0.55:
                cuts[k] = (c, nrm)
                roles[k] = "fitted"
            else:
                roles[k] = "ghost"
        for k, d in mv.actors.items():          # see-through enclosures around the part: cut open as well
            if d["see"] and d["actor"].GetVisibility() and k not in cuts:
                b = np.array(d["actor"].GetBounds())
                if np.all(c > b[0::2]) and np.all(c < b[1::2]) and enclosing(k, c) >= 0.8:
                    cuts[k] = (c, nrm)
        return roles, cuts, hide

    def apply_plan(roles, cuts, n):
        mv.uncut_all()
        mv.set_roles(roles, n=n)
        for k, p in cuts.items():
            mv.cut(k, p)

    def cam_to(shot, frame_kw, secs=None, labels_fn=None):
        """Eased move (smootherstep: no jerk at either end) to shot, or a short cross-fade when the turn is over
        120 degrees (a cut is then clearer than a swing round the assembly)."""
        cur = mv.shot
        if cur is None:
            mv.use(shot)
            return 0
        turn = V.angle_deg(cur.u, shot.u)
        if turn > 120.0 and mv.last is not None:
            src = mv.last
            n = int(0.45 * FPS)
            mv.use(shot)
            for k in range(n):
                mv.frame(**frame_kw, labels=labels_fn() if labels_fn else (), fade_from=(src, (k + 1) / n))
            return n
        n = max(2, int(round((secs or V.move_seconds(cur, shot)) * FPS)))
        if (np.linalg.norm(np.asarray(cur.c) - np.asarray(shot.c)) < 1.0 and turn < 0.5
                and abs(cur.d - shot.d) < 1.0 and secs is None):
            return 0
        for k in range(n):
            mv.use(V.lerp_shot(cur, shot, (k + 1) / n))
            mv.frame(**frame_kw, labels=labels_fn() if labels_fn else ())
        return n

    def biggest(keys):
        return max(keys, key=lambda k: mv.actors[k]["mesh"].area)

    def note(kind, label, shot, hide=None, cuts=None):
        az, el = shot.az_el()
        plans.append(dict(kind=kind, label=label, az=round(az, 1), el=round(el, 1), dist_mm=round(float(shot.d)),
                          center_mm=[round(float(v), 1) for v in shot.c],
                          score={k: round(float(v), 3) for k, v in shot.info.items() if isinstance(v, (int, float))},
                          ghosted=sorted(k for k, f in (hide or {}).items() if k not in (cuts or {})),
                          cut=sorted(cuts or {})))

    def play_move(mvd, frame_kw_fn, step_label, travel, secs):
        """One part (or carried group) moving along its insertion path, or fading in, with its tag."""
        keys, d, base = mvd["keys"], mvd["d"], np.asarray(mvd["base"], float)
        n = max(6, int(round(secs * FPS)))
        joint = mvd["joint"] or {}

        def tag_box():
            """The tag goes above the part and its joint (so it covers neither)."""
            bs = np.array([mv.bounds(k) for k in keys])
            lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
            if joint:
                J = mv.world(list(joint), joint)[0]
                if len(J):
                    lo, hi = np.minimum(lo, J.min(0)), np.maximum(hi, J.max(0))
            return ("box", lo, hi)
        mv.ctx(act=keys, mates=list(mvd["mates"]), joint=mvd["joint"], step=step_label, part=mvd["cid"],
               phase="insert" if d is not None else "place", window=False)
        for k in range(n + 1):
            x = ease(k / n)
            for kk in keys:
                if d is not None:
                    mv.set(kk, visible=True, offset=tuple(base - (1 - x) * travel * d), fade=1.0)
                else:
                    mv.set(kk, visible=k > 0, offset=tuple(base), fade=x)
            mv.ctx(window=(1.0 - x) <= WINDOW + 1e-9)
            mv.frame(**frame_kw_fn(mvd["cid"]), tags=[(tag_box(), mvd["cid"])])
        mv.ctx(phase="seated", window=True)
        for k in range(int(0.25 * FPS)):
            mv.frame(**frame_kw_fn(mvd["cid"]), tags=[(tag_box(), mvd["cid"])])

    def run_move(mvd, frame_kw_fn, step_label, step_shot=None, step_r=None, kind="move"):
        """Joint, shot (the step's, or a planned close-up for a fastener or a small part), roles and cuts, camera,
        then the move itself."""
        keys = mvd["keys"]
        Ms = {k: T(tuple(mvd["base"])) @ mv.actors[k]["home"] for k in keys}
        if mvd.get("Ms") is not None:
            Ms = mvd["Ms"]
        mates, joint = joint_of(keys, Ms)
        mvd["mates"], mvd["joint"] = mates, joint
        AP = mv.world(keys, Ms=Ms, planes=False)[0]
        size = float(np.linalg.norm(AP.max(0) - AP.min(0))) if len(AP) else 50.0
        carrier = bool(mvd.get("carrier"))
        travel = SWEEP if carrier or mvd["d"] is None else float(np.clip(4.0 * size, TRAVEL_MIN, SWEEP))
        if mvd.get("travel"):
            travel = mvd["travel"]
        mvd["travel"] = travel
        app = {k: T(tuple(np.asarray(mvd["base"], float) - PLAN_AT * travel * (mvd["d"] if mvd["d"] is not None
                                                                                else np.zeros(3)))) @ mv.actors[k]["home"]
               for k in keys} if mvd.get("Ms") is None else Ms
        label = " ".join(co[mvd["cid"]]["label"].lower().split()[:6]) if mvd["cid"] in co else mvd["cid"]
        small = step_r is not None and size < 0.55 * step_r
        fast = any(w in label for w in FASTENER)
        JPs = [V.apply(mv.M(k), joint[k][0]) if k not in keys else V.apply(Ms[k], joint[k][0]) for k in joint]
        center, radius = sphere([AP, mv.world(keys, Ms=app, planes=False)[0]] + JPs)   # the final approach too
        poses = [Ms, app]
        tries = []                       # shots to try in order: the step's view, or the close view already up
        cur = mv.shot
        if step_shot is not None and not (small or fast):
            tries.append(step_shot)
        if (cur is not None and cur.info.get("kind") == "close" and np.linalg.norm(cur.c - center) < 0.5 * cur.d
                and 0.4 < max(radius, 45.0) / max(cur.info.get("r", 1.0), 1.0) < 2.5):
            tries.append(cur)                                    # the next fastener may be in the same close view
        shot = None
        for sh in tries:
            roles, cuts, hide = assign(sh, keys, poses, mates, joint)
            vp, vm = predict(sh, keys, poses, mates, joint, roles, cuts)
            if vp >= V.TARGET_PART + 0.05 and (vm is None or vm >= V.TARGET_MATE + 0.02):
                shot = sh
                break
        if shot is None:                 # plan a close view; of the best few by score, the first that is on target
            smp = [sample(keys, Ms, mates, joint, 1.0), sample(keys, app, mates, joint, 0.5)]
            plan_shot(smp, center, radius, mvd["d"], rmin=45.0)
            best = None
            for sh in plan_shot.rows[:4]:
                r_, c_, h_ = assign(sh, keys, poses, mates, joint)
                vp, vm = predict(sh, keys, poses, mates, joint, r_, c_)
                ok = vp >= V.TARGET_PART + 0.05 and (vm is None or vm >= V.TARGET_MATE + 0.02)
                key = (ok, min(vp, 1.0) + (vm if vm is not None else 1.0) + 0.3 * sh.info["score"])
                if best is None or key > best[0]:
                    best = (key, sh, r_, c_, h_)
                if ok:
                    break
            _, shot, roles, cuts, hide = best
            shot.info.update(kind="close", r=max(radius, 45.0))
            note("close-up", f"{step_label} {mvd['cid']} {label}", shot, hide, cuts)
        plans.append(dict(kind=kind, label=f"{step_label} {mvd['cid']}", parts=[k.split(":", 1)[-1] for k in keys],
                          mates=sorted(mates), ghosted=sorted(k for k, r in roles.items() if r == "ghost"),
                          cut=sorted(cuts), shot=shot.info.get("kind", "step"),
                          hidden_by={k: round(float(v), 3) for k, v in sorted(hide.items(), key=lambda kv: -kv[1])[:8]}))
        n = V.move_seconds(mv.shot, shot) if (mv.shot is not None and mv.shot is not shot) else 0.25
        apply_plan(roles, cuts, max(6, int(n * FPS)))
        mv.ctx(act=keys, mates=list(mates), joint=joint, step=step_label, part=mvd["cid"], phase="camera", window=False)
        cam_to(shot, frame_kw_fn(mvd["cid"]))
        play_move(mvd, frame_kw_fn, step_label, travel, 0.5 if size < 250 else 0.75)
        return shot

    stills = {}

    # --- title card ------------------------------------------------------------------------
    for _ in range(int(2.5 * FPS)):
        mv.frame(card=[("Autonomous CNT growth instrument", 2),
                       ("Integrated concept, assembled from the subsystems' CAD", 1),
                       ("A. The growth module, built in its 19 checked steps", 0),
                       ("B. The cell: in-situ camera, at-line station, options, panel and gas cabinet, UR12e on a MiR250", 0),
                       ("C. The whole instrument, exploded by subsystem, with parts costs", 0),
                       ("Each step is filmed from the view that shows the part and what it fits to best; parts in", 0),
                       ("front of it go see-through and enclosing parts are cut open (key, bottom left).", 0),
                       (f"Concept at commit {cm}. Render, not a photo. Prices: bom/bom.csv (mostly estimates).", 0)])

    # --- opening: the finished cell (establishing shot) ----------------------------------------
    floor = mv.bounds("room:floor")
    room_lo = np.array([floor[0], floor[2], 0.0])
    room_hi = np.array([floor[1], floor[3], L.wall_h])
    room_c = (room_lo + room_hi) / 2
    room_r = 0.5 * float(np.linalg.norm((room_hi - room_lo)[:2])) * 0.86

    def est(az=235.0, el=34.0):
        return V.frame(room_c, room_r, V.direction(az, el), safe(False), mv.aspect, fill=0.98)

    f0 = L.frames[0]
    src = None
    inroom = [k for k in mv.actors if not (k.startswith("x:") and L.items[k.split(":")[1]]["where"] != "room")]
    if "A" in parts:
        mv.section_name = "opening"
        for k in inroom:
            mv.set(k, visible=True)
        robot_pose(f0)
        mv.set_roles({}, n=1, default="show")
        mv.legend_on = True
        n_op = int(3.2 * FPS)
        for k in range(n_op):
            sh = est(235.0 + 14.0 * k / n_op, 34.0)
            mv.use(sh)
            mv.frame("The finished cell: what this video assembles", "integrated concept",
                     caption="Growth module, in-situ camera, at-line station, panel, gas cabinet, UR12e on a MiR250. "
                             "Key to the transparency, bottom left")
        src = mv.last
        for k in mv.actors:
            mv.set(k, visible=(k == "room:floor"), offset=(0, 0, 0), fade=1.0)
        mv.marker("x", on=False)

    # --- Part A: growth module, step by step ------------------------------------------------
    mv.section_name = "A"
    gkeys = ["g:" + n for n in L.gparts]
    allg = np.array([mv.bounds(k) for k in gkeys])
    g_lo, g_hi = allg[:, 0::2].min(0), allg[:, 1::2].max(0)
    g_c, g_r = (g_lo + g_hi) / 2, 0.5 * float(np.linalg.norm(g_hi - g_lo))

    def context(u):
        az, el = V.az_el(u)
        return V.frame(g_c, g_r, V.direction(az, min(max(el, 22.0), 45.0)), safe(True), mv.aspect, fill=0.95)

    fitted_lo = fitted_hi = 0.0
    nsteps = len(steps_doc["steps"])
    moves_by_step = growth_moves(steps_doc, set(mv.actors))
    first = True
    for s, moves in moves_by_step:
        ids = [(p["callout"], co[p["callout"]]["bom_id"], co[p["callout"]]["label"], float(p["qty"])) for p in s["parts"]]
        rows, slo, shi = callout_rows(ids, bom)
        title = f"A. Growth module, step {s['n']} of {nsteps}: {s['title']}"
        sect = "design/growth/build/steps.json"
        step_label = f"A{s['n']}"
        if "A" not in parts or (only and s["n"] not in only):
            for m in moves:
                for k in m["keys"]:
                    mv.set(k, visible=True, offset=(0, 0, 0), fade=1.0)
            fitted_lo, fitted_hi = fitted_lo + slo, fitted_hi + shi
            continue

        def fkw(cid=None, lo=None, hi=None):
            lo_ = fitted_lo if lo is None else lo
            hi_ = fitted_hi if hi is None else hi
            return dict(title=title, section=sect,
                        panel=dict(head=f"Step {s['n']} BOM callouts (bom/bom.csv)",
                                   rows=callout_rows(ids, bom, hl=(cid,) if cid else ())[0]),
                        total=f"Fitted so far: {money(lo_)} to {money(hi_)}")

        if not moves:      # nothing drawn in this step (leak check, spares): hold on the whole module
            mv.ctx(clear=True)
            mv.ctx(step=step_label, phase="no CAD part")
            sh = context(mv.shot.u if mv.shot is not None else V.direction(240, 30))
            cam_to(sh, fkw())
            fitted_lo, fitted_hi = fitted_lo + slo, fitted_hi + shi
            for k in range(int(1.6 * FPS)):
                mv.frame(**fkw())
            continue
        t_step = time.time()
        # the step's shot: the view that best shows its biggest moves and their joints, all of the step's
        # parts in place
        for m in moves:
            m["Ms0"] = {k: T(tuple(m["base"])) @ mv.actors[k]["home"] for k in m["keys"]}
        Pst = [mv.world(m["keys"], Ms=m["Ms0"], planes=False)[0] for m in moves]
        st_c, st_r = sphere(Pst, rmin=60.0)
        extra = {k: M for m in moves for k, M in m["Ms0"].items()}
        reps = sorted(moves, key=lambda m: -sum(mv.actors[k]["mesh"].area for k in m["keys"]))[:3]
        smp = []
        for m in reps:
            mates, joint = joint_of(m["keys"], m["Ms0"])
            smp.append(sample(m["keys"], m["Ms0"], mates, joint, 1.0,
                              extra={k: M for k, M in extra.items() if k not in m["keys"]}))
        dmain = next((m["d"] for m in reps if m["d"] is not None), None)
        step_shot = plan_shot(smp, st_c, st_r, dmain, rmin=60.0)
        step_shot.info.update(kind="step", r=st_r)
        note("step", step_label, step_shot)
        if first:
            ctx0 = context(step_shot.u)
            mv.use(ctx0)
            mv.ctx(clear=True)
            mv.ctx(step=step_label, phase="establishing")
            if src is not None:
                n = int(0.6 * FPS)
                for k in range(n):
                    mv.frame(**fkw(), fade_from=(src, (k + 1) / n))
            first = False
        for m in moves:
            run_move(m, fkw, step_label, step_shot=step_shot, step_r=st_r)
        fitted_lo, fitted_hi = fitted_lo + slo, fitted_hi + shi
        # pull back: where the step's parts sit in the module
        allk = [k for m in moves for k in m["keys"]]
        mates_all = sorted({k for m in moves for k in m.get("mates", {})} - set(allk))
        joint_all = {}
        for m in moves:
            for k, v in (m.get("joint") or {}).items():
                if k in joint_all:
                    joint_all[k] = (np.vstack([joint_all[k][0], v[0]]), np.vstack([joint_all[k][1], v[1]]))
                else:
                    joint_all[k] = v
        cx = context(step_shot.u)
        roles, cuts, hide = assign(cx, allk, [{k: mv.M(k) for k in allk}], mates_all, joint_all)
        apply_plan(roles, cuts, max(6, int(V.move_seconds(mv.shot, cx) * FPS)))
        mv.ctx(act=allk, mates=mates_all, joint=joint_all, step=step_label, part="all", phase="pull back", window=False)
        cam_to(cx, fkw())
        mv.ctx(phase="context")
        for k in range(int(0.5 * FPS)):
            mv.frame(**fkw())
        mv.uncut_all()
        print(f"step {s['n']}: {len(moves)} moves, frame {mv.k}, {time.time() - t_step:.0f} s "
              f"(depth renders {mv.dv.renders})", flush=True)
    glo, ghi = mod.get("growth", (0, 0))
    if "A" in parts:
        mv.set_roles({k: "show" for k in gkeys}, n=10)
        mv.ctx(clear=True)
        mv.ctx(step="A", phase="assembled")
        cx = context(mv.shot.u if mv.shot is not None else V.direction(240, 30))
        cam_to(cx, dict(title="A. Growth module assembled: 19 steps", section="design/growth"))
        for k in range(int(2.0 * FPS)):
            img = mv.frame("A. Growth module assembled: 19 steps", "design/growth",
                           dict(head="Growth module", rows=[
                               dict(id="BOM", text="all lines with qty > 0", price=krange(glo, ghi)),
                               dict(id="Steps", text="fitted in the 19 steps",
                                    price=f"{money(fitted_lo)}-{money(fitted_hi)}")],
                               foot="Gases, spares, tools and services are BOM lines without a build step."),
                           f"Growth module parts: {krange(glo, ghi)}")
            if img is not None and k > 1.0 * FPS:
                stills["still_growth.png"] = img
    if "B" not in parts:
        mv.close()
        return stills, mv, plans

    # --- Part B: the cell ----------------------------------------------------------------------
    mv.section_name = "B"
    room_keys = keys_of("room:", "st:", "hotel_rack", "fid:")
    for k in room_keys:
        mv.set(k, visible=True, fade=0.0)
    for k in keys_of("o:", "m:", "riser", "x:", "st:encl_"):
        mv.set(k, visible=False)
    robot_pose(f0)
    robot_visible(False)
    mv.set("r:carrier", visible=True)
    mv.uncut_all()
    mv.legend_on = True

    def home_box(keys):
        bs = [V.world_box(np.asarray(mv.actors[k]["mesh"].bounds, float), mv.actors[k]["home"]) for k in keys]
        return np.min([b[0] for b in bs], 0), np.max([b[1] for b in bs], 0)

    mv.set_roles({k: "show" for k in gkeys}, n=12)
    mv.ctx(clear=True)
    mv.ctx(step="B0", phase="establishing")
    E = est()
    cam0 = mv.shot or E
    nb = int(3.0 * FPS)
    mv.marker("growth", g_lo - 40, g_hi + 40, on=True)
    btitle = "B. The cell: the growth module in its ventilated enclosure"
    bcap = "Room, benches and station shapes: robotics task placeholders (rooms differ: IF-08)"
    for k in range(nb):
        x = (k + 1) / nb
        mv.use(V.lerp_shot(cam0, E, x))
        for kk in room_keys:
            if not kk.startswith("st:encl_"):
                mv.set(kk, fade=ease(min(1.0, x * 1.5)))
        mv.set("enclosure", visible=True, fade=ease(x))
        mv.frame(btitle, "design/robotics cell layout", caption=bcap,
                 labels=[(((g_lo[0] + g_hi[0]) / 2, (g_lo[1] + g_hi[1]) / 2, g_hi[2] + 150), "Growth module", (255, 224, 138))])
    for k in range(int(0.8 * FPS)):
        mv.frame(btitle, "design/robotics cell layout", caption=bcap,
                 labels=[(((g_lo[0] + g_hi[0]) / 2, (g_lo[1] + g_hi[1]) / 2, g_hi[2] + 150), "Growth module", (255, 224, 138))])
    mv.marker("growth", on=False)

    def establish(name, keys, title, sect, caption, label, panel=None, total=None):
        """Wide shot of the whole cell with an orange box where the next subassembly goes."""
        lo, hi = home_box(keys)
        mv.uncut_all()
        mv.set_roles({}, n=10)
        mv.ctx(clear=True)
        mv.ctx(step=name, phase="establishing")
        mv.marker(name, lo - 30, hi + 30, on=True)
        lab = lambda: [(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 160), label, (255, 224, 138))]  # noqa: E731
        kw = dict(title=title, section=sect, caption=caption, panel=panel, total=total)
        cam_to(est(), kw, labels_fn=lab)
        for k in range(int(1.0 * FPS)):
            mv.frame(**kw, labels=lab())
        mv.marker(name, on=False)

    # in-situ camera train: shelf, BA2 base and PH6, post, then the train, each dropped in
    drawn = {}
    for n, d in L.opt.items():
        for bid in ids_of(d.get("bom", "")):
            drawn[bid] = drawn.get(bid, 0) + 1
    o_ids = []
    for n, d in L.opt.items():
        for bid in ids_of(d.get("bom", "")):
            if bid in bom and bid not in [x[1] for x in o_ids]:
                o_ids.append((bid, bid, bom[bid]["item"], min(num(bom[bid]["qty"]), drawn[bid])))
    rows, olo, ohi = callout_rows(o_ids, bom)
    ilo, ihi = mod.get("in-situ", (0, 0))
    if L.lens_short <= 0:
        ocap = (f"In focus on the forest through the viewport and filters; filter cell {L.standoff:.0f} mm off the "
                f"flange (IF-05 closed). No backlight window (IF-04)")
    else:
        ocap = (f"Lens {L.lens_short:.0f} mm short of focus through the viewport and filters (IF-05); "
                f"no window opposite for the backlight (IF-04)")
    otitle = "B. In-situ: side camera at the growth cell's viewport"
    opanel = dict(head="In-situ camera train (bom/bom.csv, parts drawn)", rows=rows)
    ototal = f"Shown: {money(olo)} to {money(ohi)}"
    okeys = keys_of("o:")
    base_keys = [k for k in okeys if k[2:] in ("base_cam", "post_holder_cam", "base_screw_cam")
                 or k[2:].startswith("deck_screw_cam")]
    train_keys = [k for k in okeys if k not in base_keys and k not in ("o:optics_shelf", "o:post_cam")]
    stages = ([("shelf", ["o:optics_shelf"], f"The camera's BA2 overhangs the deck's edge: a drawn {SHELF_T:.1f} mm shelf "
                                             f"carries it (interface item, no BOM line yet)")] if L.shelf else []) + [
        ("C17 C16 C25", base_keys, "BA2 base and PH6 post holder (C17, C16), two 1/4-20 cap screws (C25) into the "
                                   + ("shelf" if L.shelf else "deck")),
        ("C8", ["o:post_cam"], f"TR6 post (C8), {L.post_meta['ph_top'] - L.post_meta['post_bottom']:.0f} mm into the PH6"),
        ("C2", train_keys, ocap)]
    if "B" in parts:
        establish("optics", okeys, otitle, "design/in-situ", ocap, "In-situ camera train goes here", opanel, ototal)
        for cid, keys, cap in stages:
            mvd = dict(cid=cid, keys=keys, d=np.array([0.0, 0.0, -1.0]), base=np.zeros(3), travel=OPTICS_DROP)
            run_move(mvd, lambda c=None, cap=cap: dict(title=otitle, section="design/in-situ", panel=opanel,
                                                        total=ototal, caption=cap), "B-optics", kind="move")
        for k in range(int(0.5 * FPS)):
            mv.frame(otitle, "design/in-situ", opanel, ototal, caption=ocap)
    # mechanical at-line station
    m_ids = []
    for n, d in L.mparts.items():
        for bid in ids_of(d.get("bom", "")):
            if bid in bom and bid not in [x[1] for x in m_ids]:
                m_ids.append((bid, bid, bom[bid]["item"], num(bom[bid]["qty"])))
    rows_m, mlo_s, mhi_s = callout_rows(m_ids[:12], bom)
    mlo, mhi = mod.get("mechanical", (0, 0))
    mtitle = "B. Mechanical testing: at-line indentation station"
    mpanel = dict(head="At-line station (bom/bom.csv)", rows=rows_m,
                  foot=f"First 12 of {len(m_ids)} lines in the model" if len(m_ids) > 12 else None)
    mtotal = f"Mechanical module: {krange(mlo, mhi)}"
    mcap = f"Placeholder riser {L.riser_h:.0f} mm puts the seat at the robot's hand-off height"
    mkeys = keys_of("m:")
    encl = keys_of("st:encl_")
    if "B" in parts:
        establish("mech", ["riser"] + mkeys, mtitle, "design/mechanical", mcap, "At-line station goes here", mpanel, mtotal)
        for cid, keys in (("riser", ["riser"]), ("M station", mkeys)):
            mvd = dict(cid=cid, keys=keys, d=np.array([0.0, 0.0, -1.0]), base=np.zeros(3), travel=MECH_DROP)
            run_move(mvd, lambda c=None: dict(title=mtitle, section="design/mechanical", panel=mpanel, total=mtotal,
                                              caption=mcap), "B-mech")
        mv.ctx(clear=True)
        mv.ctx(step="B-mech", phase="enclosure panels")
        for k in range(int(0.8 * FPS)):
            for kk in encl:
                mv.set(kk, visible=True, fade=ease((k + 1) / (0.8 * FPS)))
            mv.frame("B. Mechanical testing: enclosure panels on (see-through)", "design/mechanical", None, mtotal)

    # room items: the commercial options beside the at-line station, then the panel and the gas cabinet
    def item_labels(its, lift=0.0):
        out_ = []
        for it in its:
            ks = keys_of(f"x:{it}:")
            bs = np.array([mv.bounds(k) for k in ks])
            lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
            col = (230, 230, 230) if L.items[it]["kind"] == "option" else (250, 215, 215)
            out_.append((((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, min(hi[2], 2000.0) + 80 + lift), L.items[it]["short"],
                         col))
        return out_

    def bring_in(its, title, sect, panel, total, caption):
        for it in its:
            d = L.items[it]
            keys = keys_of(f"x:{it}:")
            establish(it, keys, title, sect, caption, d["short"] + " goes here", panel, total)
            mvd = dict(cid=d["short"], keys=keys, d=-np.asarray(d["path"], float), base=np.zeros(3), travel=d["drop"])
            run_move(mvd, lambda c=None: dict(title=title, section=sect, panel=panel, total=total, caption=caption),
                     f"B-{it}")
            for k in range(int(0.6 * FPS)):
                mv.frame(title, sect, panel, total, caption=caption, labels=item_labels([it]))

    opt_rows = []
    for bid, it in (("M90", "g200x"), ("M91", "dma850")):
        r_ = bom.get(bid)
        if r_:
            opt_rows.append(dict(id=bid, text=f"{r_['item']} (qty {num(r_['qty']):g})",
                                 price=krange(num(r_["unit_low_usd"]), num(r_["unit_high_usd"]))))
    cl = L.clearance
    in_room = [it for it in ("g200x", "dma850") if L.items[it]["where"] == "room"]
    away = [L.items[it]["short"].split(" (")[0] for it in ("g200x", "dma850") if it not in in_room]
    s_ids = [(bid, bid, bom[bid]["item"], num(bom[bid]["qty"])) for bid in ("E817", "SF22", "SF23") if bid in bom]
    rows_s, _, _ = callout_rows(s_ids, bom)
    slo_, shi_ = mod.get("safety", (0, 0))
    if "B" in parts:
        if in_room:
            bring_in(in_room, "B. Options beside the at-line station, not in the baseline", "cad/library (reconstructions)",
                     dict(head="Commercial options (bom/bom.csv, qty 0)", rows=opt_rows,
                          foot="Unit prices; qty 0, so neither is in the baseline parts total"),
                     f"Mechanical module: {krange(mlo, mhi)}",
                     f"Option, qty 0 (drawn see-through), {min(cl[it]['d'] for it in in_room):.0f} mm or more from the robot"
                     + (f". {' and '.join(away)}: no clear floor in this 7 x 5 m room, shown in Part C (IF-08)"
                        if away else ""))
        bring_in(["panel", "cabinet"], "B. Safety: control panel and gas cabinet", "design/safety",
                 dict(head="Safety and control (bom/bom.csv)", rows=rows_s,
                      foot="Panel: library reconstructions only, no vendor CAD"),
                 f"Safety module: {krange(slo_, shi_)}",
                 f"Panel working space clear; 1179F {cl['cabinet']['d']:.0f} mm from the robot (keep-out "
                 f"{rob.P['gas_cabinet_margin']:.0f}). Room: the robotics task's 7 x 5 m placeholder (IF-08)")
    else:
        for k in keys_of("x:", "o:", "m:", "riser", "st:encl_"):
            if not (k.startswith("x:") and L.items[k.split(":")[1]]["where"] != "room"):
                mv.set(k, visible=True, offset=(0, 0, 0), fade=1.0)
    # robot: lowered onto the floor at its first pose, then the planned sample path
    r_ids = [(r_["id"], r_["id"], r_["item"], num(r_["qty"])) for r_ in bom.values()
             if r_["module"] == "robotics" and num(r_["qty"]) > 0]
    rows_r, _, _ = callout_rows(r_ids, bom)
    rlo, rhi = mod.get("robotics", (0, 0))
    rtitle = "B. Robotics: UR12e arm on a MiR250 base, Hand-E gripper, wrist camera"
    rpanel = dict(head="Robotics (bom/bom.csv)", rows=rows_r)
    rtotal = f"Robotics module: {krange(rlo, rhi)}"
    rcap = (f"R1 (arm and base) is a quote placeholder, {share['R1']:.0f} % of the parts total; robotics "
            f"{share['robotics']:.0f} %. The arm and base are general-purpose equipment")
    ee = ["r:gripper", "r:finger_0", "r:finger_1", "r:carrier", "r:camera", "r:bracket"]
    last = f0
    if "B" in parts:
        robot_pose(f0)
        establish("robot", [k for k in rkeys if k != "r:carrier"], rtitle, "design/robotics", rcap,
                  "UR12e on a MiR250 goes here", rpanel, rtotal)
        Ms = {k: mv.M(k) for k in rkeys}
        up = {k: T((0, 0, 0.4 * 600.0)) @ M for k, M in Ms.items()}
        base_keys_r = [k for k in rkeys if k != "r:carrier"]
        mates, joint = joint_of(base_keys_r, Ms)
        rc, rr = sphere([mv.world(base_keys_r, Ms=Ms, planes=False)[0]])
        shot = plan_shot([sample(base_keys_r, Ms, mates, joint, 1.0), sample(base_keys_r, up, mates, joint, 0.5)],
                         rc, rr, (0, 0, -1.0), rmin=300.0)
        note("close-up", "B-robot lowered in", shot)
        roles, cuts, hide = assign(shot, base_keys_r, [Ms, up], mates, joint)
        apply_plan(roles, cuts, 10)
        mv.ctx(act=base_keys_r, mates=list(mates), joint=joint, step="B-robot", part="R1", phase="camera", window=False)
        rkw = dict(title=rtitle, section="design/robotics", panel=rpanel, total=rtotal, caption=rcap)
        cam_to(shot, rkw)
        n = int(1.2 * FPS)
        for k in range(n + 1):
            x = ease(k / n)
            robot_pose(f0, lift=(0, 0, (1 - x) * 600))
            robot_visible(k > 0)
            mv.ctx(phase="insert", window=(1.0 - x) <= WINDOW + 1e-9)
            mv.frame(**rkw)
        mv.ctx(phase="seated", window=True)
        for k in range(int(0.8 * FPS)):
            mv.frame(**rkw)
        # the planned sample path, up to the drive that leads to the first failure. It is filmed in segments (each
        # drive, and each stay at a station): every segment gets the view that shows the gripper and carrier best
        # over the whole segment, close up at a station and wide enough for the whole robot while it drives, with
        # whatever hides them ghosted (the closed pod while driving, arm links, station parts); the camera glides
        # from one view to the next, starting half a move before the next segment does
        end = len(L.frames)
        if first_fail is not None:
            j = first_fail
            while j > 0 and not (L.frames[j].phase == "drive" and L.frames[j - 1].phase != "drive"):
                j -= 1
            end = j
        sub = list(range(0, end, 3))
        fails_cap = (f"Path stops here: the robot's place at the next station is not clear of the integrated "
                     f"geometry (frame {first_fail}; motion_check.md)") if first_fail is not None else ""
        growth_wait = "Growth run (carrier transfer from the tray into the cell is not designed yet: IF-02; time not to scale)"
        ptitle = "B. One sample's path, as the robotics task planned it"

        def carrier_at(f):
            if f.station == "growth" and f.phase == "wait":
                return rob.carrier_tf(L.sts["growth"].handoff, L.sts["growth"].carrier_yaw)
            return f.carrier_world

        segs = []
        for idx, i in enumerate(sub):
            kind = "drive" if L.frames[i].phase == "drive" else "station"
            if segs and (segs[-1][0] == kind or len(segs[-1][1]) < 10):
                segs[-1][1].append(idx)
            else:
                segs.append([kind, [idx]])
        mv.uncut_all()
        rbody = [k for k in rkeys if k != "r:carrier"]

        def act_of(kind, f):
            """What the viewer must see: gripper and carrier (while driving, the carrier only if in hand)."""
            return ee if (kind == "station" or f.carrier_in_hand) else [k for k in ee if k != "r:carrier"]

        def pose_at(idx):
            f = L.frames[sub[idx]]
            robot_pose(f, carrier_world=carrier_at(f))
            return f, {k: mv.M(k) for k in rkeys}

        cam_keep, prev, seg_plans = mv.shot, mv.shot, []
        for kind, idxs in segs:
            picks = sorted({int(round(x)) for x in np.linspace(0, len(idxs) - 1, min(5, len(idxs)))})
            follow = {}
            if kind == "station":           # one view for the stay, close on the gripper and carrier
                pts, smp = [], []
                for p_ in picks:
                    f, Ms = pose_at(idxs[p_])
                    a = act_of(kind, f)
                    pts.append(mv.world(a, Ms=Ms, planes=False)[0])
                    smp.append(sample(a, Ms, {}, None, 1.0, extra={k: Ms[k] for k in rkeys if k not in a}))
                c, rad = sphere(pts)
                if prev is not None:
                    mv.use(prev)                # the turn is scored from the view before
                sh = plan_shot(smp, c, rad, None, panel=False, rmin=250.0, el_pref=32.0, elevations=(15.0, 35.0, 55.0))
            else:                           # one direction for the drive, framed on the whole robot as it moves
                tot = {}
                for p_ in picks:
                    f, Ms = pose_at(idxs[p_])
                    a = act_of(kind, f)
                    body = rbody + (["r:carrier"] if f.carrier_in_hand else [])
                    c, rad = sphere([mv.world(body, Ms=Ms, planes=False)[0]])
                    if prev is not None:
                        mv.use(prev)
                    plan_shot([sample(a, Ms, {}, None, 1.0, extra={k: Ms[k] for k in rkeys if k not in a})], c, rad,
                              None, panel=False, rmin=650.0, el_pref=32.0, elevations=(15.0, 35.0, 55.0))
                    for row in plan_shot.rows:
                        key = (round(row.info["az"], 1), round(row.info["el"], 1))
                        t_ = tot.setdefault(key, [0, 0.0, row])
                        t_[0] += 1
                        t_[1] += row.info["score"]
                key = max(tot, key=lambda k: (tot[k][0], tot[k][1]))
                sh = tot[key][2]
                sh.info = dict(sh.info, score=tot[key][1] / max(1, tot[key][0]))
                u = V.unit(sh.u)
                rng = list(range(max(0, idxs[0] - 30), idxs[-1] + 1))
                cs, rs = [], []
                for idx in rng:
                    f, Ms = pose_at(idx)
                    body = rbody + (["r:carrier"] if f.carrier_in_hand else [])
                    c, rad = sphere([mv.world(body, Ms=Ms, planes=False)[0]])
                    cs.append(c)
                    rs.append(max(rad, 650.0))
                cs, rs = np.array(cs), np.array(rs)
                for j, idx in enumerate(rng):          # smoothed over 0.4 s so the follow does not jitter
                    w = slice(max(0, j - 5), j + 6)
                    follow[idx] = V.frame(cs[w].mean(0), float(rs[w].mean()), u, safe(False), mv.aspect, 0.9)
                    follow[idx].info = dict(sh.info)
                sh = follow[idxs[len(idxs) // 2]]
            # ghosts and cuts from the poses of the whole segment (every third frame)
            roles, cuts, hide = {}, {}, {}
            for idx in sorted(set(idxs[::3]) | {idxs[-1]}):
                f, Ms = pose_at(idx)
                a = act_of(kind, f)
                r_, c_, h_ = assign(follow.get(idx, sh), a, [{k: Ms[k] for k in a}], {}, None)
                for k, v in h_.items():
                    hide[k] = max(hide.get(k, 0.0), v)
                for k, v in r_.items():
                    if roles.get(k) not in ("active", "ghost"):
                        roles[k] = v
                for k, v in c_.items():
                    cuts.setdefault(k, v)
            for k in rkeys:                         # robot parts move: ghost them rather than cut them
                if k in cuts:
                    cuts.pop(k)
                    roles[k] = "ghost"
                if roles.get(k) not in ("active", "ghost"):
                    roles[k] = "show"
            note("path", f"B-path {kind}, frames {sub[idxs[0]]} to {sub[idxs[-1]]}", sh, hide, cuts)
            seg_plans.append((kind, idxs, sh, roles, cuts, follow))
            prev = sh
        if cam_keep is not None:
            mv.use(cam_keep)
        robot_pose(f0)
        starts, seg_of, ref = {}, {}, cam_keep
        for si, (kind, idxs, sh, roles, cuts, follow) in enumerate(seg_plans):
            first = follow.get(idxs[0], sh)
            n_mv = max(6, int(round(min(1.2, V.move_seconds(ref, first)) * FPS))) if ref is not None else 6
            k0 = 0 if si == 0 else max(seg_plans[si - 1][1][0] + 1, idxs[0] - n_mv // 2)
            starts.setdefault(k0, []).append((si, n_mv))
            seg_of.update({idx: si for idx in idxs})
            ref = follow.get(idxs[-1], sh)
        trans = fade = None
        tgt = None                          # the segment the camera is on or moving to
        for idx, i in enumerate(sub):
            f = L.frames[i]
            for si, n_mv in starts.get(idx, ()):
                tgt = si
                sh, roles, cuts, follow = seg_plans[si][2:]
                apply_plan(roles, cuts, n_mv)
                cur = mv.shot
                dest = follow.get(idx, sh)
                if cur is not None and V.angle_deg(cur.u, dest.u) > 120.0 and mv.last is not None:
                    fade, trans = (mv.last, idx, int(0.45 * FPS)), None
                else:
                    trans = (cur if cur is not None else dest, idx, n_mv)
            if tgt is not None:
                sh, follow = seg_plans[tgt][2], seg_plans[tgt][5]
                dest = follow.get(idx, sh)
                if trans is not None:
                    a, k0, n_ = trans
                    x = min(1.0, (idx - k0 + 1) / n_)
                    mv.use(V.lerp_shot(a, dest, x))
                    if x >= 1.0:
                        trans = None
                else:
                    mv.use(dest)
            ff = None
            if fade is not None:
                x = (idx - fade[1] + 1) / fade[2]
                ff = (fade[0], x) if x < 1.0 else None
                if x >= 1.0:
                    fade = None
            robot_pose(f, carrier_world=carrier_at(f))
            caption = growth_wait if (f.station == "growth" and f.phase == "wait") else (f.caption or "Driving")
            kind = seg_plans[seg_of.get(idx, 0)][0]
            mv.ctx(act=act_of(kind, f), mates=[], joint=None, step="B-path", part="gripper and carrier",
                   phase=f.phase, window=False)
            img = mv.frame(ptitle, f"frame {i} of {len(L.frames)}", None, rtotal, caption=caption, fade_from=ff)
            if img is not None and f.station == "growth" and f.phase == "arm" and f.carrier_in_hand is False \
                    and f.opening > rob.P["grip_gap"] + 1.0 and "still_cell.png" not in stills:
                si = seg_of.get(idx, 0)          # the cell from the wide view of the drive before this stay
                wide = next((seg_plans[j][5].get(seg_plans[j][1][-1], seg_plans[j][2]) for j in range(si, -1, -1)
                             if seg_plans[j][0] == "drive"), None)   # the drive's view as the robot arrives
                snap = mv.snapshot(wide, ptitle, f"frame {i} of {len(L.frames)}", rtotal, caption) if wide else None
                stills["still_cell.png"] = snap if snap is not None else img
        last = L.frames[sub[-1]] if sub else f0
        if fails_cap:
            for k in range(int(2.0 * FPS)):
                mv.frame("B. One sample's path, as the robotics task planned it", "", None, rtotal, caption=fails_cap)
    if "C" not in parts:
        mv.close()
        return stills, mv, plans

    # --- Part C: exploded view of the whole instrument -----------------------------------------
    mv.section_name = "C"
    mv.uncut_all()
    mv.ctx(clear=True)
    mv.ctx(step="C", phase="exploded")
    mv.legend_on = False
    mv.set_roles({}, n=10, default="show")
    slo, shi = mod.get("safety", (0, 0))
    clo, chi = mod.get("control", (0, 0))
    tot_lo = sum(v[0] for v in mod.values())
    tot_hi = sum(v[1] for v in mod.values())
    gc = L.G2R[:3, 3]
    ctr = np.array([3400.0, 2600.0, 700.0])

    def orbit(a_deg, dist=9200.0, el=0.58):
        a = math.radians(a_deg)
        v = np.array([math.cos(a), math.sin(a), el])
        v /= np.linalg.norm(v)
        return V.Shot(ctr, v, dist, (0.0, 0.0))

    def opt_labels():
        """The options' labels where they stand now (item_labels follows the explode offsets)."""
        its = ("g200x", "dma850")
        return [(q[0], q[1] + (": outside the room, no clear floor" if L.items[it]["where"] != "room" else ""), q[2])
                for it, q in zip(its, item_labels(list(its)))]

    lab_pts = lambda x: [  # noqa: E731
        ((gc[0] - 700, gc[1] - 100, 1900 + 300 * x), f"Growth module {krange(glo, ghi)}", (252, 228, 190)),
        ((gc[0] + 350, gc[1] + 600 + 500 * x, 1300 + 900 * x), f"In-situ {krange(ilo, ihi)}", (214, 234, 248)),
        ((3100, 600, 1300 + 700 * x), f"Mechanical {krange(mlo, mhi)}", (220, 230, 220)),
        ((last.t_robot[0, 3], last.t_robot[1, 3], 1500 + 700 * x), f"Robotics {krange(rlo, rhi)}", (230, 220, 240)),
    ] + [(item_labels([it])[0][0], txt, col) for it, txt, col in (
        ("cabinet", f"Safety {krange(slo, shi)}", (250, 215, 215)),
        ("panel", f"Control and panel {krange(clo, chi)}", (235, 235, 235)))] + opt_labels()

    def explode(x):
        for n, d in L.gparts.items():
            ex = np.array(d.get("explode", (0, 0, 0)), float)
            mv.set("g:" + n, offset=tuple(ex * 1.6 * x + np.array([0, 0, 260 * x])))
        for kk in keys_of("o:"):
            mv.set(kk, offset=(0, 500 * x, 900 * x))
        for kk in keys_of("m:"):
            mv.set(kk, offset=(0, 0, 700 * x))
        mv.set("riser", offset=(0, 0, 350 * x))
        for it, off in (("g200x", (0, 0, 600)), ("dma850", (0, 0, 600)), ("panel", (0, -500, 300)), ("cabinet", (0, -600, 0))):
            for kk in keys_of(f"x:{it}:"):
                mv.set(kk, offset=tuple(x * np.array(off, float)))
        mv.set("enclosure", fade=1 - x)
        for kk in keys_of("st:encl_"):
            mv.set(kk, fade=1 - x)
        robot_pose(last, lift=(0, 0, 0), arm_lift=700 * x)
        mv.set("r:top_module", M=T((0, 0, 300 * x)) @ last.t_robot)
        mv.set("r:transport_pod", M=T((0, 0, 380 * x)) @ last.t_robot)

    a0 = -125.0
    head = dict(head="Parts cost by module (bom/cost.md)", rows=[
        dict(id="G", text="Growth module", price=krange(glo, ghi)),
        dict(id="C", text="In-situ characterization", price=krange(ilo, ihi)),
        dict(id="M", text="Mechanical testing", price=krange(mlo, mhi)),
        dict(id="R", text=f"Robotics (R1 quote placeholder, {share['R1']:.0f} %)", price=krange(rlo, rhi)),
        dict(id="S", text="Safety and facility", price=krange(slo, shi)),
        dict(id="E", text="Control and data", price=krange(clo, chi)),
        dict(id="All", text="Baseline parts total", price=krange(tot_lo, tot_hi), hl=True)])
    nC = int(3.5 * FPS)
    outside = [k for k in mv.actors if k.startswith("x:") and L.items[k.split(":")[1]]["where"] != "room"]
    cam0 = mv.shot or orbit(a0)
    for k in range(int(1.5 * FPS)):
        mv.use(V.lerp_shot(cam0, orbit(a0), (k + 1) / (1.5 * FPS)))
        for kk in outside:
            mv.set(kk, visible=True, fade=ease((k + 1) / (1.5 * FPS)))
        mv.frame("C. The whole instrument", "", head, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                 labels=opt_labels() if outside else ())
    for k in range(nC + 1):
        x = ease(k / nC)
        explode(x)
        mv.use(orbit(a0 + 40 * k / nC))
        mv.frame("C. Exploded by subsystem", "", None, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                 labels=lab_pts(x))
    for k in range(int(2.5 * FPS)):
        mv.use(orbit(a0 + 40 + 12 * k / (2.5 * FPS)))
        img = mv.frame("C. Exploded by subsystem", "", None, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                       labels=lab_pts(1.0))
        if img is not None and k == int(1.2 * FPS):
            stills["still_exploded.png"] = img
    for k in range(nC + 1):
        x = 1 - ease(k / nC)
        explode(x)
        mv.use(orbit(a0 + 52 + 30 * k / nC))
        mv.frame("C. Collapsed: the integrated concept", "", None, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                 labels=lab_pts(x) if x > 0.3 else ())
    # --- end card ----------------------------------------------------------------------------------
    ifs = ["one carrier format (IF-01)", "the transfer into the cell (IF-02)", "hand-off height (IF-03)",
           "a window opposite the viewport (IF-04)"]
    if L.lens_short > 0:
        ifs.append("the lens working distance (IF-05)")
    if L.shelf:
        ifs.append("the camera post past the deck's edge (shelf, new)")
    ifs += ["the top port (IF-07)", "one room (IF-08)", "interlock inputs and run-record keys (IF-10, IF-11)",
            "purge volume (IF-12)"]
    if first_fail is not None and L.frames[first_fail].station == "mechanical":
        ifs.append("the robot's place at the at-line station (IF-17)")
    if_lines, cur = [], "Open interfaces before design freeze: "
    for i, t in enumerate(ifs):
        t = t + (", " if i < len(ifs) - 1 else ".")
        if len(cur) + len(t) > 112:
            if_lines.append(cur.rstrip())
            cur = ""
        cur += t
    if_lines.append(cur)
    if req:
        side = next((w for w in ("under", "straddles", "over") if req["line"].startswith(w)), "against")
        req_txt = (f"MRI request, science case: about ${req['lo'] / 1e6:.2f}M to ${req['hi'] / 1e6:.2f}M with placeholder "
                   f"personnel rates (bom/cost.md; {side} the $1.4M line)")
    else:
        req_txt = "MRI request: see bom/cost.md section 4 (scenario table not found)"
    for _ in range(int(4.0 * FPS)):
        mv.frame(card=[("Integrated concept, December 2026", 1),
                       (f"Baseline parts {money(tot_lo)} to {money(tot_hi)} (bom/bom.csv; robotics {share['robotics']:.0f} %, "
                        f"R1 a quote placeholder at {share['R1']:.0f} %)", 0),
                       (req_txt, 0)]
                 + [(x, 0) for x in if_lines]
                 + [("Options drawn see-through (G200X, DMA 850) are qty 0, not in the baseline. "
                     "Details: docs/interfaces.md, docs/overview.md.", 0),
                    (f"Render, not a photo. Concept CAD at {cm}. Nothing here is built, ordered or approved.", 0)])
    mv.close()
    return stills, mv, plans


# ---------------------------------------------------------------------------------------------
# The visibility table: per step and per move, over the frames in which the joint is made
# ---------------------------------------------------------------------------------------------
JUSTIFY = {    # (step, part) -> why a move below target is accepted, after review of the table and the frames
    ("A3", "B106"): "the adapter slides over the E5CC's body from behind the door; once on, its inner faces (about "
                    "30 % of its surface) lie against the body, where no view can show them. It is fully in view "
                    "until it reaches the body, and the joint stays fully in view",
}
RENDER_STATE = {}


def visibility_report(log: list, plans: list, out: Path, preview: bool, measured_at: str = "") -> dict:
    import json
    from collections import OrderedDict
    fields = ["frame", "t", "section", "step", "part", "phase", "window", "v_part", "v_mate", "n_part", "n_mate", "size",
              "ghosts", "cuts", "az", "el", "dist"]
    with open(out / "visibility_frames.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in log:
            w.writerow({k: (f"{r[k]:.3f}" if isinstance(r.get(k), float) else r.get(k)) for k in fields})
    (out / "camera_plan.json").write_text(json.dumps(plans, indent=1) + "\n")
    groups = OrderedDict()
    for r in log:
        if r["window"] and r["v_part"] is not None:
            groups.setdefault((r["step"], r["part"]), []).append(r)

    def stats(vals):
        v = [x for x in vals if x is not None]
        if not v:
            return None, None, None
        return min(v), float(np.median(v)), sum(1 for x in v if x is not None) and v

    rows, by_step = [], OrderedDict()
    for (step, part), rs in groups.items():
        vp = [r["v_part"] for r in rs]
        vm = [r["v_mate"] for r in rs if r["v_mate"] is not None]
        ok_p = min(vp) >= V.TARGET_PART - 1e-9
        ok_m = (min(vm) >= V.TARGET_MATE - 1e-9) if vm else True
        row = dict(step=step, part=part, frames=len(rs), p_min=min(vp), p_med=float(np.median(vp)),
                   m_min=min(vm) if vm else None, m_med=float(np.median(vm)) if vm else None,
                   p_share=sum(v >= V.TARGET_PART for v in vp) / len(vp),
                   m_share=(sum(v >= V.TARGET_MATE for v in vm) / len(vm)) if vm else None,
                   ghosts=max(r["ghosts"] for r in rs), cuts=max(r["cuts"] for r in rs), ok=ok_p and ok_m,
                   why=JUSTIFY.get((step, part), ""))
        rows.append(row)
        by_step.setdefault(step, []).append(row)
    pct = lambda v: "n/a" if v is None else f"{100 * v:.0f} %"  # noqa: E731
    md = ["# Visibility of each assembly step", "",
          "Generated by [`animate_assembly.py`](../animate_assembly.py) at "
          + (f"{measured_at} (frames measured; table rewritten at {commit()} with the reasons in JUSTIFY)"
             if measured_at else commit())
          + (" (preview: every 6th frame)" if preview else "") + "; do not edit. Method: "
          "[`visibility.py`](../visibility.py) and the cad-and-visualization skill, section 5.1.", "",
          f"For every rendered frame the depth pass counts the share of the active part's surface samples that are on "
          f"screen, outside the text boxes and not behind anything drawn above {100 * V.SEE_THROUGH_MAX:.0f} % opacity "
          f"(the part's own self-hidden side does not count), and the same for its mating features: the surface of the "
          f"part and of each mate (an already-fitted part within {V.MATE_GAP:g} mm of it when seated) within "
          f"{V.JOINT_ZONE:g} mm of the other side. The table covers the frames in which the joint is made (the last "
          f"{100 * WINDOW:.0f} % of each approach and the seated hold). Targets (issue 41): part at least "
          f"{100 * V.TARGET_PART:.0f} %, mating features at least {100 * V.TARGET_MATE:.0f} %, in every such frame. "
          f"Every frame is in [`visibility_frames.csv`](visibility_frames.csv); the planned shots, their scores and the "
          f"parts ghosted or cut for each are in [`camera_plan.json`](camera_plan.json).", ""]
    n_ok = sum(r["ok"] for r in rows)
    md += [f"**{n_ok} of {len(rows)} moves meet both targets in every joint frame; "
           f"{sum(1 for r in rows if not r['ok'] and r['why'])} more are below target with a reason given; "
           f"{sum(1 for r in rows if not r['ok'] and not r['why'])} are below target without one.**", "",
           "## Per step", "", "| Step | Moves | Joint frames | Part, lowest | Part, median | Mates, lowest | Mates, median | Moves on target |",
           "|---|---|---|---|---|---|---|---|"]
    for step, rs in by_step.items():
        pm = [r["p_min"] for r in rs]
        mm = [r["m_min"] for r in rs if r["m_min"] is not None]
        pmed = [r["p_med"] for r in rs]
        mmed = [r["m_med"] for r in rs if r["m_med"] is not None]
        md.append(f"| {step} | {len(rs)} | {sum(r['frames'] for r in rs)} | {pct(min(pm))} | {pct(float(np.median(pmed)))} | "
                  f"{pct(min(mm) if mm else None)} | {pct(float(np.median(mmed)) if mmed else None)} | "
                  f"{sum(r['ok'] for r in rs)} of {len(rs)} |")
    nocad = list(OrderedDict.fromkeys(r["step"] for r in log if r["phase"] == "no CAD part"))
    if nocad:
        md += ["", f"Not measured: {', '.join(nocad)} (no part of these steps is drawn in the CAD; the step's title "
                   f"and BOM callouts are shown over the finished module)."]
    md += ["", "## Per move", "", "| Step | Callout | Joint frames | Part, lowest | Part, median | Mates, lowest | "
           "Mates, median | Ghosted | Cut | Result |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        res = "on target" if r["ok"] else ("below: " + r["why"] if r["why"] else "**below target**")
        md.append(f"| {r['step']} | {r['part']} | {r['frames']} | {pct(r['p_min'])} | {pct(r['p_med'])} | {pct(r['m_min'])} | "
                  f"{pct(r['m_med'])} | {r['ghosts']} | {r['cuts']} | {res} |")
    path = [r for r in log if r["step"] == "B-path" and r["v_part"] is not None]
    if path:
        vp = [r["v_part"] for r in path]
        stn = [r["v_part"] for r in path if r["phase"] != "drive"]
        drv = [r["v_part"] for r in path if r["phase"] == "drive"]
        part_ = lambda v: (f"{pct(min(v))} at the lowest, {pct(float(np.median(v)))} median, "  # noqa: E731
                           f"{pct(sum(x >= V.TARGET_PART for x in v) / len(v))} of {len(v)} frames at "
                           f"{100 * V.TARGET_PART:.0f} % or more") if v else "n/a"
        md += ["", f"Robot path (no joint, so no target; for information): gripper and carrier visible {part_(vp)}. "
                   f"At the stations (close views): {part_(stn)}. While driving (wide views; the carrier rides in "
                   f"the pod, which goes see-through): {part_(drv)}."]
    allw = [r for r in log if r["window"] and r["v_part"] is not None]
    if allw:
        vp = [r["v_part"] for r in allw]
        vm = [r["v_mate"] for r in allw if r["v_mate"] is not None]
        md += ["", f"Over all {len(allw)} joint frames: part {pct(float(np.median(vp)))} median, "
                   f"{pct(sum(v >= V.TARGET_PART for v in vp) / len(vp))} of frames on target; mates "
                   f"{pct(float(np.median(vm)) if vm else None)} median, "
                   f"{pct(sum(v >= V.TARGET_MATE for v in vm) / len(vm) if vm else None)} of frames on target."]
    (out / "visibility.md").write_text("\n".join(md) + "\n")
    return dict(moves=len(rows), ok=n_ok, rows=rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--measure-only", action="store_true",
                    help="plan and measure every frame (visibility table) without drawing the movie")
    ap.add_argument("--steps", default="", help="growth steps to play, e.g. 7,8 (the rest are fitted without frames)")
    ap.add_argument("--parts", default="ABC", help="which parts to play: any of A, B, C")
    ap.add_argument("--out", default="", help="output folder (default design/integrated/out, /tmp/... for previews)")
    ap.add_argument("--reuse-check", action="store_true",
                    help="partial runs only: take the motion check's result from the last full check (/tmp)")
    ap.add_argument("--report-only", action="store_true",
                    help="rewrite visibility.md from the committed visibility_frames.csv and camera_plan.json "
                         "(after editing JUSTIFY), without the layout or any frame")
    a = ap.parse_args()
    if a.report_only:
        import json
        out = Path(a.out) if a.out else OUT
        log = []
        with open(out / "visibility_frames.csv", newline="") as fh:
            for r in csv.DictReader(fh):
                for k in ("v_part", "v_mate", "size", "t"):
                    r[k] = float(r[k]) if r[k] not in ("", "None") else None
                for k in ("frame", "n_part", "n_mate", "ghosts", "cuts"):
                    r[k] = int(float(r[k])) if r[k] not in ("", "None") else 0
                r["window"] = r["window"] == "True"
                log.append(r)
        import re
        old = (out / "visibility.md").read_text() if (out / "visibility.md").exists() else ""
        m = re.search(r"animate_assembly\.py`?\]\(\.\./animate_assembly\.py\) at ([0-9a-f]{7})", old)
        rep = visibility_report(log, json.loads((out / "camera_plan.json").read_text()), out, False,
                                measured_at=m.group(1) if m else "")
        print(f"visibility.md rewritten: {rep['ok']} of {rep['moves']} moves on target")
        return 0
    t0 = time.time()
    L = Layout()
    print(f"layout: {len(L.gparts)} growth parts, {len(L.opt)} optics parts, {len(L.mparts)} at-line parts, "
          f"{sum(len(d['parts']) for d in L.items.values())} room-item groups, {len(L.frames)} robot frames "
          f"({time.time() - t0:.0f} s)", flush=True)
    partial = a.preview or a.measure_only or a.steps or a.parts != "ABC"
    cache = Path("/tmp/assembly_check.json")
    if a.reuse_check and partial and cache.exists():
        import json
        c = json.loads(cache.read_text())
        first_fail, md, sweeps_ok = c["first_fail"], c["md"], c["ok"]
        L.clearance = {k: dict(v, lo=np.array(v["lo"]), hi=np.array(v["hi"])) for k, v in c["clearance"].items()}
    else:
        first_fail, md, sweeps_ok = check(L)
        import json
        cache.write_text(json.dumps(dict(first_fail=first_fail, md=md, ok=sweeps_ok, clearance={
            k: dict(v, lo=[float(x) for x in v["lo"]], hi=[float(x) for x in v["hi"]],
                    d=float(v["d"])) for k, v in L.clearance.items()}), default=str))
    out = Path(a.out) if a.out else (Path("/tmp/assembly_preview") if partial else OUT)
    out.mkdir(parents=True, exist_ok=True)
    if not partial:
        (OUT / "motion_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(x for x in md if x.startswith(("**", "| camera", "| BA2", "| TR6", "| at-line", "TR6", "Lens",
                                                    "Panel working")) or any(x.startswith("| " + d["short"]) for d in L.items.values())))
    print(f"checks done ({time.time() - t0:.0f} s); first robot failure: {first_fail}", flush=True)
    if a.check_only:
        return 0 if (first_fail is None and sweeps_ok) else 1
    if not sweeps_ok:
        print("an insertion sweep failed: not rendering")
        return 1
    only = {int(x) for x in a.steps.split(",") if x.strip()} or None
    try:
        stills, mv, plans = render(L, first_fail, a.preview, out, a.measure_only, only, a.parts)
    except Exception:
        import traceback
        traceback.print_exc()
        if RENDER_STATE.get("mv") is not None:          # keep what was measured and drawn before the error
            visibility_report(RENDER_STATE["mv"].log, RENDER_STATE["plans"], out, a.preview)
            try:
                RENDER_STATE["mv"].close()
            except Exception:
                pass
        return 2
    if not a.measure_only:
        stills.update({k: v[1] for k, v in mv.stills.items()})
    rep = visibility_report(mv.log, plans, out, a.preview)
    import imageio.v2 as imageio
    for n, img in stills.items():
        imageio.imwrite(out / n, img)
    print(f"rendered ({time.time() - t0:.0f} s, {mv.k} frames, {mv.dv.renders} depth renders): {sorted(stills)}; "
          f"visibility: {rep['ok']} of {rep['moves']} moves on target", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
