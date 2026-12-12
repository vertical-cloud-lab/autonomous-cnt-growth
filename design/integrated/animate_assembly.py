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
# Rendering
# ---------------------------------------------------------------------------------------------
class Movie:
    def __init__(self, L: Layout, size, preview: bool, out: Path, tag: str):
        import imageio.v2 as imageio
        import pyvista as pv
        from PIL import ImageFont
        self.pv, self.L, self.preview, self.out, self.tag = pv, L, preview, out, tag
        self.W, self.H = size
        self.k = 0
        self.stride = 6 if preview else 1
        self.f_title = ImageFont.truetype(FONT_B, max(14, self.H // 28))
        self.f_text = ImageFont.truetype(FONT, max(10, self.H // 48))
        self.f_bold = ImageFont.truetype(FONT_B, max(10, self.H // 48))
        self.f_small = ImageFont.truetype(FONT, max(9, self.H // 56))
        self.f_big = ImageFont.truetype(FONT_B, max(18, self.H // 18))
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        pl.enable_depth_peeling(4)
        self.pl = pl
        self.writer = imageio.get_writer(out / ("preview.mp4" if preview else "assembly.mp4"), fps=FPS // self.stride,
                                         codec="libx264", quality=8, pixelformat="yuv420p", macro_block_size=8)
        self.actors = {}
        self.cam = None

    # actors -------------------------------------------------------------------------------
    def add(self, key, mesh, color, opacity=1.0, M=None, smooth=True, visible=False):
        a = self.pl.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=smooth,
                             split_sharp_edges=smooth)
        a.SetVisibility(visible)
        self.actors[key] = dict(actor=a, op=opacity, home=np.eye(4) if M is None else M)
        a.user_matrix = self.actors[key]["home"]

    def set(self, key, visible=None, offset=None, M=None, opacity=None):
        d = self.actors[key]
        a = d["actor"]
        if visible is not None:
            a.SetVisibility(bool(visible))
        if M is not None:
            a.user_matrix = M
        elif offset is not None:
            a.user_matrix = T(offset) @ d["home"]
        if opacity is not None:
            a.GetProperty().SetOpacity(float(opacity))

    def bounds(self, key):
        return np.array(self.actors[key]["actor"].GetBounds())

    # camera -------------------------------------------------------------------------------
    def look(self, pos, focal):
        self.cam = (np.array(pos, float), np.array(focal, float))

    def apply_cam(self):
        pos, focal = self.cam
        self.pl.camera_position = [tuple(pos), tuple(focal), (0, 0, 1)]
        self.pl.camera.view_angle = 30.0

    def project(self, pt):
        ren = self.pl.renderer
        ren.SetWorldPoint(float(pt[0]), float(pt[1]), float(pt[2]), 1.0)
        ren.WorldToDisplay()
        x, y, _ = ren.GetDisplayPoint()
        return x, self.H - y

    # frames -------------------------------------------------------------------------------
    def frame(self, title="", section="", panel=None, total=None, tags=(), labels=(), caption="", card=None):
        """Render one frame (or skip it in preview) and write it with its overlays."""
        self.k += 1
        if (self.k - 1) % self.stride:
            return None
        if card is None:
            self.apply_cam()
            self.pl.render()  # screenshot() alone can return the last image after actor changes
            img = self.pl.screenshot(return_img=True)
        else:
            img = np.full((self.H, self.W, 3), 255, np.uint8)
        img = self.overlay(img, title, section, panel, total, tags, labels, caption, card)
        self.writer.append_data(img)
        return img

    def overlay(self, img, title, section, panel, total, tags, labels, caption, card):
        from PIL import Image, ImageDraw
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im, "RGBA")
        W, H, s = self.W, self.H, self.H / 720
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
                d.rounded_rectangle(tuple(box), 4 * s, fill=color + (225,), outline=(60, 60, 60, 255))
                d.text((box[0] + 6 * s, box[1] + 2 * s), txt, fill=(20, 20, 20), font=self.f_bold)
        for (pt, txt) in tags:
            x, y = self.project(pt)
            if 0 < x < W and 0 < y < H:
                tw = d.textlength(txt, font=self.f_bold)
                d.rectangle((x - tw / 2 - 5 * s, y - 20 * s, x + tw / 2 + 5 * s, y), fill=(255, 224, 138, 235),
                            outline=(90, 90, 90, 255))
                d.text((x - tw / 2, y - 18 * s), txt, fill=(20, 20, 20), font=self.f_bold)
        if title:
            if d.textlength(title, font=self.f_title) > W - 28 * s:      # a long step title: cut it to the frame
                while title and d.textlength(title + "...", font=self.f_title) > W - 28 * s:
                    title = title[:-1]
                title = title.rstrip(" ,:;") + "..."
            d.rectangle((0, 0, W, 40 * s), fill=(255, 255, 255, 235))
            d.text((14 * s, 7 * s), title, fill=(20, 20, 20), font=self.f_title)
            tt = d.textlength(title, font=self.f_title)
            if section and tt + d.textlength(section, font=self.f_text) + 50 * s < W:
                tw = d.textlength(section, font=self.f_text)
                d.text((W - tw - 14 * s, 12 * s), section, fill=(90, 90, 90), font=self.f_text)
        if caption:
            d.rectangle((0, 42 * s, W, 68 * s), fill=(255, 250, 235, 235))
            d.text((14 * s, 46 * s), caption, fill=(130, 70, 0), font=self.f_text)
        if panel:
            x0, y0, w = W - 470 * s, (74 if caption else 52) * s, 458 * s
            rows = panel["rows"]
            h = (30 + 19 * len(rows) + (22 if panel.get("foot") else 0)) * s
            d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 6 * s, fill=(255, 255, 255, 228), outline=(170, 170, 170, 255))
            d.text((x0 + 10 * s, y0 + 6 * s), panel["head"], fill=(40, 40, 40), font=self.f_bold)
            y = y0 + 28 * s
            for r in rows:
                if r.get("hl"):
                    d.rectangle((x0 + 3 * s, y - 1 * s, x0 + w - 3 * s, y + 17 * s), fill=(255, 224, 138, 200))
                d.text((x0 + 10 * s, y), r["id"], fill=(20, 20, 20), font=self.f_bold)
                pr = r.get("price", "")
                tw = d.textlength(pr, font=self.f_small)
                room = w - 52 * s - tw - 18 * s
                item = r["text"]
                while d.textlength(item + "...", font=self.f_small) > room and len(item) > 4:
                    item = item[:-1]
                if item != r["text"]:
                    item = item.rstrip(" ,;(") + "..."
                d.text((x0 + 52 * s, y + 1 * s), item, fill=(40, 40, 40), font=self.f_small)
                d.text((x0 + w - tw - 10 * s, y + 1 * s), pr, fill=(40, 40, 40), font=self.f_small)
                y += 19 * s
            if panel.get("foot"):
                d.text((x0 + 10 * s, y + 3 * s), panel["foot"], fill=(90, 90, 90), font=self.f_small)
        if total:
            tw = d.textlength(total, font=self.f_bold)
            d.rounded_rectangle((W - tw - 26 * s, H - 64 * s, W - 10 * s, H - 36 * s), 5 * s, fill=(235, 245, 255, 235),
                                outline=(120, 150, 190, 255))
            d.text((W - tw - 18 * s, H - 60 * s), total, fill=(20, 40, 80), font=self.f_bold)
        d.rectangle((0, H - 28 * s, W, H), fill=(255, 255, 255, 235))
        d.text((14 * s, H - 23 * s), self.tag, fill=(80, 80, 80), font=self.f_small)
        return np.asarray(im)

    def close(self):
        self.writer.close()
        self.pl.close()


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


def render(L: Layout, first_fail, preview: bool, out: Path):
    pv = __import__("pyvista")
    import tempfile
    bom = bom_lines()
    mod = module_totals(bom)
    share = shares(bom, mod)
    req = science_case()
    steps_doc = __import__("json").loads((ROOT / "design/growth/build/steps.json").read_text())
    co = steps_doc["callouts"]
    cm = commit()
    tag = (f"Render, not a photo. Concept CAD at {cm} (growth, in-situ, mechanical, robotics models); "
           f"paths checked before rendering: motion_check.md")
    size = (640, 360) if preview else (1280, 720)
    mv = Movie(L, size, preview, out, tag)
    pl = mv.pl
    tmp = Path(tempfile.mkdtemp())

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
    mv.add("enclosure_edges", pv.Box(bounds=(e.lo[0], e.hi[0], e.lo[1], e.hi[1], e.lo[2], e.hi[2])).extract_feature_edges(),
           "#b07a3a", 1.0, smooth=False)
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
        for n in rparts:
            mv.set("r:" + n, visible=v)

    def group(prefix, **kw):
        for k in mv.actors:
            if k.startswith(prefix):
                mv.set(k, **kw)

    view = np.array([-1170.0, -2300.0, 1250.0])
    view /= np.linalg.norm(view)

    def frame_cam(keys, min_size=450.0, t=0.0, tilt=1.0, vdir=None):
        bs = np.array([mv.bounds(k) for k in keys])
        lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
        ctr, sz = (lo + hi) / 2, max(float((hi - lo).max()), min_size)
        a = math.radians(16.0 * math.sin(2 * math.pi * t / 32.0))
        w = view if vdir is None else np.asarray(vdir, float) / np.linalg.norm(vdir)
        v = np.array([w[0] * math.cos(a) - w[1] * math.sin(a), w[0] * math.sin(a) + w[1] * math.cos(a),
                      w[2] * tilt])
        v /= np.linalg.norm(v)
        return ctr + v * sz * 2.4, ctr

    def shift_right(cam, frac=0.2):
        """Slide a view sideways (camera and focal point together) so the subject sits left of the cost panel."""
        pos, foc = np.asarray(cam[0], float), np.asarray(cam[1], float)
        r = np.cross(foc - pos, (0.0, 0.0, 1.0))
        r *= frac * np.linalg.norm(foc - pos) / np.linalg.norm(r)
        return pos + r, foc + r

    def blend(c0, c1, x):
        x = ease(x)
        return c0[0] + (c1[0] - c0[0]) * x, c0[1] + (c1[1] - c0[1]) * x

    stills = {}
    t_sec = lambda: mv.k / FPS  # noqa: E731
    gkeys = ["g:" + n for n in L.gparts]

    # --- title card ------------------------------------------------------------------------
    for _ in range(int(2.5 * FPS)):
        mv.frame(card=[("Autonomous CNT growth instrument", 2),
                       ("Integrated concept, assembled from the subsystems' CAD", 1),
                       ("A. The growth module, built in its 19 checked steps", 0),
                       ("B. The cell: in-situ camera, at-line station, options, panel and gas cabinet, UR12e on a MiR250", 0),
                       ("C. The whole instrument, exploded by subsystem, with parts costs", 0),
                       (f"Concept at commit {cm}. Render, not a photo. Prices: bom/bom.csv (mostly estimates).", 0)])

    # --- Part A: growth module, step by step ------------------------------------------------
    fitted_lo = fitted_hi = 0.0
    see_through = {8, 12}
    cell = set(getattr(__import__("growth_render") if "growth_render" in sys.modules else None, "CELL", set())) or {
        "cell_cross", "gate_adapter", "gate_valve", "gate_valve_gate", "viewport_flange", "viewport_glass",
        "cooling_coil", "top_reducer", "top_nipple", "top_blank", "stage_flange", "inlet_adapter", "exhaust_adapter",
        "tube_seal", "cell_stand"}
    shown = []
    mv.look(*frame_cam(["g:frame"], t=0))
    nsteps = len(steps_doc["steps"])
    for s in steps_doc["steps"]:
        new = []
        for p in s["parts"]:
            c = co[p["callout"]]
            d = p.get("insert") or c.get("insert")
            for n in (p.get("cad_parts") or c.get("cad_parts") or []):
                if "g:" + n in mv.actors:
                    new.append((p["callout"], n, d))
        ids = [(p["callout"], co[p["callout"]]["bom_id"], co[p["callout"]]["label"], float(p["qty"])) for p in s["parts"]]
        rows, slo, shi = callout_rows(ids, bom)
        title = f"A. Growth module, step {s['n']} of {nsteps}: {s['title']}"
        sect = "design/growth/build/steps.json"
        cap = "Cell drawn see-through for this step" if s["n"] in see_through else ""
        for n in cell:
            if "g:" + n in mv.actors and s["n"] in see_through:
                mv.set("g:" + n, opacity=0.22)
        cam0 = mv.cam
        cam1 = frame_cam(["g:" + n for _, n, _ in new] or ["g:frame"], t=t_sec(),
                         min_size=450.0 if new else 1500.0)
        total_txt = lambda lo, hi: f"Fitted so far: {money(lo)} to {money(hi)}"  # noqa: E731
        nhead = int(0.6 * FPS)
        for k in range(nhead):
            mv.look(*blend(cam0, cam1, (k + 1) / nhead))
            mv.frame(title, sect, dict(head=f"Step {s['n']} BOM callouts (bom/bom.csv)",
                                       rows=rows), total_txt(fitted_lo, fitted_hi), caption=cap)
        nmove = int(0.55 * FPS)
        for cid, n, d in new:
            key = "g:" + n
            hl_rows, _, _ = callout_rows(ids, bom, hl=(cid,))
            for k in range(nmove + 1):
                x = ease(k / nmove)
                if d:
                    off = tuple(-(1 - x) * SWEEP * c for c in d)
                    mv.set(key, visible=True, offset=off)
                else:
                    base = L.gparts[n]["opacity"]
                    mv.set(key, visible=k > 0, offset=(0, 0, 0), opacity=base * x if k < nmove else base)
                b = mv.bounds(key)
                mv.look(*frame_cam(["g:" + m for _, m, _ in new], t=t_sec(), min_size=450.0))
                mv.look(*blend(cam1, mv.cam, 0.0))
                mv.frame(title, sect, dict(head=f"Step {s['n']} BOM callouts (bom/bom.csv)",
                                           rows=hl_rows), total_txt(fitted_lo, fitted_hi),
                         tags=[(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5] + 10), cid)], caption=cap)
            if s["n"] in see_through and n in cell:
                mv.set(key, opacity=0.22)
            shown.append(n)
        fitted_lo, fitted_hi = fitted_lo + slo, fitted_hi + shi
        nhold = int((0.5 if new else 1.6) * FPS)
        for k in range(nhold):
            mv.frame(title, sect, dict(head=f"Step {s['n']} BOM callouts (bom/bom.csv)",
                                       rows=rows), total_txt(fitted_lo, fitted_hi), caption=cap,
                     tags=[(((mv.bounds('g:' + n)[0] + mv.bounds('g:' + n)[1]) / 2,
                             (mv.bounds('g:' + n)[2] + mv.bounds('g:' + n)[3]) / 2, mv.bounds('g:' + n)[5] + 10), cid)
                           for cid, n, _ in new])
        if s["n"] in see_through:
            for n in cell:
                if "g:" + n in mv.actors and n in shown:
                    mv.set("g:" + n, opacity=L.gparts[n]["opacity"])
    glo, ghi = mod.get("growth", (0, 0))
    cam0 = mv.cam
    cam1 = frame_cam(gkeys, t=t_sec(), min_size=1500.0)
    for k in range(int(2.4 * FPS)):
        mv.look(*blend(cam0, cam1, (k + 1) / (1.2 * FPS)))
        img = mv.frame("A. Growth module assembled: 19 steps", "design/growth",
                       dict(head="Growth module", rows=[
                           dict(id="BOM", text="all lines with qty > 0", price=krange(glo, ghi)),
                           dict(id="Steps", text="fitted in the 19 steps",
                                price=f"{money(fitted_lo)}-{money(fitted_hi)}")],
                           foot="Gases, spares, tools and services are BOM lines without a build step."),
                       f"Growth module parts: {krange(glo, ghi)}")
        if img is not None and k > 1.4 * FPS:
            stills["still_growth.png"] = img

    # --- Part B: the cell ----------------------------------------------------------------------
    room_keys = [k for k in mv.actors if k.startswith(("room:", "st:", "hotel_rack", "fid:"))]
    for k in room_keys:
        mv.set(k, visible=True, opacity=0.0)
    for n in ("o:", "m:", "riser"):
        group(n, visible=False)
    for k in [k for k in mv.actors if k.startswith("st:encl_")]:
        mv.set(k, visible=False)
    f0 = L.frames[0]
    robot_pose(f0)
    robot_visible(False)
    mv.set("r:carrier", visible=True)
    cam0 = mv.cam
    cam_room = (np.array([3500 - 5200, 2500 - 6900, 6400.0]), np.array([3300.0, 2700.0, 500.0]))
    nb = int(3.0 * FPS)
    for k in range(nb):
        x = (k + 1) / nb
        mv.look(*blend(cam0, cam_room, x))
        for kk in room_keys:
            a = mv.actors[kk]
            mv.set(kk, opacity=a["op"] * ease(x * 1.5))
        mv.set("enclosure", visible=True, opacity=0.10 * ease(x))
        mv.set("enclosure_edges", visible=x > 0.4)
        mv.frame("B. The cell: growth module in its ventilated enclosure", "design/robotics cell layout",
                 caption="Room, benches and station shapes: robotics task placeholders (rooms differ: IF-08)")
    # in-situ camera train: shelf, BA2 base and PH6, post, then the train, each dropped in
    ocam = shift_right(frame_cam(["g:cell_cross", "g:viewport_flange", "o:camera", "o:base_cam"], min_size=700.0,
                                 t=0.0, vdir=(0.70, -0.20, 0.75)))   # from the east, above: the train runs north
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
    cam0 = mv.cam
    for k in range(int(0.8 * FPS)):
        mv.look(*blend(cam0, ocam, (k + 1) / (0.8 * FPS)))
        mv.frame(otitle, "design/in-situ", opanel, ototal, caption=ocap)
    okeys = [k for k in mv.actors if k.startswith("o:")]
    base_keys = [k for k in okeys if k[2:] in ("base_cam", "post_holder_cam", "base_screw_cam")
                 or k[2:].startswith("deck_screw_cam")]
    train_keys = [k for k in okeys if k not in base_keys and k not in ("o:optics_shelf", "o:post_cam")]
    stages = ([(["o:optics_shelf"], f"The camera's BA2 overhangs the deck's edge: a drawn {SHELF_T:.1f} mm shelf "
                                    f"carries it (interface item, no BOM line yet)")] if L.shelf else []) + [
        (base_keys, "BA2 base and PH6 post holder (C17, C16), two 1/4-20 cap screws (C25) into the "
                    + ("shelf" if L.shelf else "deck")),
        (["o:post_cam"], f"TR6 post (C8), {L.post_meta['ph_top'] - L.post_meta['post_bottom']:.0f} mm into the PH6"),
        (train_keys, ocap)]

    def cam_label():
        b = mv.bounds("o:camera")
        return [(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5] + 20), "C2 camera", (255, 224, 138))]

    no = int(1.1 * FPS)
    for keys, cap in stages:
        for k in range(no + 1):
            x = ease(k / no)
            for kk in keys:
                mv.set(kk, visible=True, offset=(0, 0, (1 - x) * OPTICS_DROP))
            mv.frame(otitle, "design/in-situ", opanel, ototal, caption=cap,
                     labels=cam_label() if keys is train_keys else ())
    for k in range(int(0.6 * FPS)):
        mv.frame(otitle, "design/in-situ", opanel, ototal, caption=ocap, labels=cam_label())
    # mechanical at-line station
    m_ids = []
    for n, d in L.mparts.items():
        for bid in ids_of(d.get("bom", "")):
            if bid in bom and bid not in [x[1] for x in m_ids]:
                m_ids.append((bid, bid, bom[bid]["item"], num(bom[bid]["qty"])))
    rows_m, mlo_s, mhi_s = callout_rows(m_ids[:12], bom)
    mlo, mhi = mod.get("mechanical", (0, 0))
    tb = mv.bounds("st:isolation_table")
    ho = np.array(L.sts["mechanical"].handoff, float)
    mcam = (ho + np.array([1100.0, 1500.0, 950.0]), ho + np.array([0.0, -40.0, 60.0]))
    cam0 = mv.cam
    for k in range(int(1.2 * FPS)):
        mv.look(*blend(cam0, mcam, (k + 1) / (1.2 * FPS)))
        mv.frame("B. Mechanical testing: at-line indentation station", "design/mechanical",
                 dict(head="At-line station (bom/bom.csv)", rows=rows_m,
                      foot=f"First 12 of {len(m_ids)} lines in the model" if len(m_ids) > 12 else None),
                 f"Mechanical module: {krange(mlo, mhi)}",
                 caption=f"Placeholder riser {L.riser_h:.0f} mm puts the seat at the robot's hand-off height")
    for keys, dz in ((["riser"], MECH_DROP), ([k for k in mv.actors if k.startswith("m:")], MECH_DROP)):
        for k in range(int(1.0 * FPS) + 1):
            x = ease(k / (1.0 * FPS))
            for kk in keys:
                mv.set(kk, visible=True, offset=(0, 0, (1 - x) * dz))
            mv.frame("B. Mechanical testing: at-line indentation station", "design/mechanical",
                     dict(head="At-line station (bom/bom.csv)", rows=rows_m,
                          foot=f"First 12 of {len(m_ids)} lines in the model" if len(m_ids) > 12 else None),
                     f"Mechanical module: {krange(mlo, mhi)}",
                     caption=f"Placeholder riser {L.riser_h:.0f} mm puts the seat at the robot's hand-off height")
    for k in range(int(0.8 * FPS)):
        for kk in [kk for kk in mv.actors if kk.startswith("st:encl_")]:
            mv.set(kk, visible=True, opacity=0.18 * ease((k + 1) / (0.8 * FPS)))
        mv.frame("B. Mechanical testing: enclosure panels on", "design/mechanical", None,
                 f"Mechanical module: {krange(mlo, mhi)}")
    # room items: the commercial options beside the at-line station, then the panel and the gas cabinet
    def item_labels(its, lift=0.0):
        out = []
        for it in its:
            ks = [k for k in mv.actors if k.startswith(f"x:{it}:")]
            bs = np.array([mv.bounds(k) for k in ks])
            lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
            col = (230, 230, 230) if L.items[it]["kind"] == "option" else (250, 215, 215)
            out.append((((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, min(hi[2], 2000.0) + 80 + lift), L.items[it]["short"],
                        col))
        return out

    def bring_in(its, title, sect, panel, total, caption, secs=1.4):
        keys = {it: [k for k in mv.actors if k.startswith(f"x:{it}:")] for it in its}
        allk = [k for ks in keys.values() for k in ks]
        cam0 = mv.cam
        cam1 = shift_right(frame_cam(allk, min_size=1800.0, t=t_sec(), tilt=0.8), 0.15)
        for k in range(int(1.0 * FPS)):
            mv.look(*blend(cam0, cam1, (k + 1) / (1.0 * FPS)))
            mv.frame(title, sect, panel, total, caption=caption)
        n = int(secs * FPS)
        for k in range(n + 1):
            x = ease(k / n)
            for it, ks in keys.items():
                d = L.items[it]
                for kk in ks:
                    mv.set(kk, visible=True, offset=tuple((1 - x) * d["drop"] * np.array(d["path"], float)))
            mv.frame(title, sect, panel, total, caption=caption, labels=item_labels(its))
        for k in range(int(1.4 * FPS)):
            mv.frame(title, sect, panel, total, caption=caption, labels=item_labels(its))

    opt_rows = []
    for bid, it in (("M90", "g200x"), ("M91", "dma850")):
        r = bom.get(bid)
        if r:
            opt_rows.append(dict(id=bid, text=f"{r['item']} (qty {num(r['qty']):g})",
                                 price=krange(num(r["unit_low_usd"]), num(r["unit_high_usd"]))))
    cl = L.clearance
    in_room = [it for it in ("g200x", "dma850") if L.items[it]["where"] == "room"]
    away = [L.items[it]["short"].split(" (")[0] for it in ("g200x", "dma850") if it not in in_room]
    if in_room:
        bring_in(in_room, "B. Options beside the at-line station, not in the baseline", "cad/library (reconstructions)",
                 dict(head="Commercial options (bom/bom.csv, qty 0)", rows=opt_rows,
                      foot="Unit prices; qty 0, so neither is in the baseline parts total"),
                 f"Mechanical module: {krange(mlo, mhi)}",
                 f"Option, qty 0 (drawn see-through), {min(cl[it]['d'] for it in in_room):.0f} mm or more from the robot"
                 + (f". {' and '.join(away)}: no clear floor in this 7 x 5 m room, shown in Part C (IF-08)"
                    if away else ""))
    s_ids = [(bid, bid, bom[bid]["item"], num(bom[bid]["qty"])) for bid in ("E817", "SF22", "SF23") if bid in bom]
    rows_s, _, _ = callout_rows(s_ids, bom)
    slo_, shi_ = mod.get("safety", (0, 0))
    bring_in(["panel", "cabinet"], "B. Safety: control panel and gas cabinet", "design/safety",
             dict(head="Safety and control (bom/bom.csv)", rows=rows_s,
                  foot="Panel: library reconstructions only, no vendor CAD"),
             f"Safety module: {krange(slo_, shi_)}",
             f"Panel working space clear; 1179F {cl['cabinet']['d']:.0f} mm from the robot (keep-out "
             f"{rob.P['gas_cabinet_margin']:.0f}). Room: the robotics task's 7 x 5 m placeholder (IF-08)")
    # robot
    r_ids = [(r["id"], r["id"], r["item"], num(r["qty"])) for r in bom.values()
             if r["module"] == "robotics" and num(r["qty"]) > 0]
    rows_r, _, _ = callout_rows(r_ids, bom)
    rlo, rhi = mod.get("robotics", (0, 0))
    cam0 = mv.cam
    t_rb = f0.t_robot[:3, 3]
    rcam = (np.array([t_rb[0] - 2600, t_rb[1] - 3200, 2600.0]), np.array([t_rb[0] - 300, t_rb[1] + 300, 600.0]))
    for k in range(int(2.4 * FPS)):
        x = (k + 1) / (1.0 * FPS)
        mv.look(*blend(cam0, rcam, x))
        robot_pose(f0, lift=(0, 0, (1 - ease(x)) * 600))
        robot_visible(True)
        mv.frame("B. Robotics: UR12e arm on a MiR250 base, Hand-E gripper, wrist camera", "design/robotics",
                 dict(head="Robotics (bom/bom.csv)", rows=rows_r), f"Robotics module: {krange(rlo, rhi)}",
                 caption=f"R1 (arm and base) is a quote placeholder, {share['R1']:.0f} % of the parts total; robotics "
                         f"{share['robotics']:.0f} %. The arm and base are general-purpose equipment")
    # the planned sample path, up to the drive that leads to the first failure
    end = len(L.frames)
    if first_fail is not None:
        j = first_fail
        while j > 0 and not (L.frames[j].phase == "drive" and L.frames[j - 1].phase != "drive"):
            j -= 1
        end = j
    sub = list(range(0, end, 3))
    focus = np.array([t_rb[0], t_rb[1], 600.0])
    cam0 = mv.cam
    fails_cap = (f"Path stops here: the robot's place at the next station is not clear of the integrated "
                 f"geometry (frame {first_fail}; motion_check.md)") if first_fail is not None else ""
    growth_wait = "Growth run (carrier transfer from the tray into the cell is not designed yet: IF-02; time not to scale)"
    for idx, i in enumerate(sub):
        f = L.frames[i]
        tr = f.t_robot[:3, 3]
        focus = 0.9 * focus + 0.1 * np.array([tr[0], tr[1], 700.0])
        tgt = (focus + np.array([-2900.0, -3700.0, 2900.0]), focus.copy())
        mv.look(*blend(cam0, tgt, min(1.0, (idx + 1) / 24)))
        cw = f.carrier_world
        if f.station == "growth" and f.phase == "wait":
            cw = rob.carrier_tf(L.sts["growth"].handoff, L.sts["growth"].carrier_yaw)
        robot_pose(f, carrier_world=cw)
        caption = growth_wait if (f.station == "growth" and f.phase == "wait") else (f.caption or "Driving")
        img = mv.frame("B. One sample's path, as the robotics task planned it", f"frame {i} of {len(L.frames)}",
                       None, f"Robotics module: {krange(rlo, rhi)}", caption=caption)
        # fingers open at the growth tray (the robotics model's own test; the real Hand-E pair opens to 34 mm)
        if img is not None and f.station == "growth" and f.phase == "arm" and f.carrier_in_hand is False \
                and f.opening > rob.P["grip_gap"] + 1.0 and "still_cell.png" not in stills:
            stills["still_cell.png"] = img
    last = L.frames[sub[-1]] if sub else f0
    if fails_cap:
        for k in range(int(2.0 * FPS)):
            mv.frame("B. One sample's path, as the robotics task planned it", "", None,
                     f"Robotics module: {krange(rlo, rhi)}", caption=fails_cap)

    # --- Part C: exploded view of the whole instrument -----------------------------------------
    slo, shi = mod.get("safety", (0, 0))
    clo, chi = mod.get("control", (0, 0))
    tot_lo = sum(v[0] for v in mod.values())
    tot_hi = sum(v[1] for v in mod.values())
    gc = L.G2R[:3, 3]
    ctr = np.array([3400.0, 2600.0, 700.0])
    cam0 = mv.cam

    def orbit(a_deg, dist=9200.0, el=0.58):
        a = math.radians(a_deg)
        v = np.array([math.cos(a), math.sin(a), el])
        v /= np.linalg.norm(v)
        return ctr + v * dist, ctr

    lab_pts = lambda x: [  # noqa: E731
        ((gc[0] - 700, gc[1] - 100, 1900 + 300 * x), f"Growth module {krange(glo, ghi)}", (252, 228, 190)),
        ((gc[0] + 350, gc[1] + 600 + 500 * x, 1300 + 900 * x), f"In-situ {krange(ilo, ihi)}", (214, 234, 248)),
        ((3100, 600, 1300 + 700 * x), f"Mechanical {krange(mlo, mhi)}", (220, 230, 220)),
        ((last.t_robot[0, 3], last.t_robot[1, 3], 1500 + 700 * x), f"Robotics {krange(rlo, rhi)}", (230, 220, 240)),
    ] + [(item_labels([it])[0][0], txt, col) for it, txt, col in (
        ("cabinet", f"Safety {krange(slo, shi)}", (250, 215, 215)),
        ("panel", f"Control and panel {krange(clo, chi)}", (235, 235, 235)))] + opt_labels()

    def opt_labels():
        """The options' labels where they stand now (item_labels follows the explode offsets)."""
        its = ("g200x", "dma850")
        return [(q[0], q[1] + (": outside the room, no clear floor" if L.items[it]["where"] != "room" else ""), q[2])
                for it, q in zip(its, item_labels(list(its)))]

    def explode(x):
        for n, d in L.gparts.items():
            ex = np.array(d.get("explode", (0, 0, 0)), float)
            mv.set("g:" + n, offset=tuple(ex * 1.6 * x + np.array([0, 0, 260 * x])))
        for kk in [k for k in mv.actors if k.startswith("o:")]:
            mv.set(kk, offset=(0, 500 * x, 900 * x))
        for kk in [k for k in mv.actors if k.startswith("m:")]:
            mv.set(kk, offset=(0, 0, 700 * x))
        mv.set("riser", offset=(0, 0, 350 * x))
        for it, off in (("g200x", (0, 0, 600)), ("dma850", (0, 0, 600)), ("panel", (0, -500, 300)), ("cabinet", (0, -600, 0))):
            for kk in [k for k in mv.actors if k.startswith(f"x:{it}:")]:
                mv.set(kk, offset=tuple(x * np.array(off, float)))
        mv.set("enclosure", opacity=0.10 * (1 - x))
        mv.set("enclosure_edges", visible=x < 0.5)
        for kk in [k for k in mv.actors if k.startswith("st:encl_")]:
            mv.set(kk, opacity=0.18 * (1 - x))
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
    for k in range(int(1.5 * FPS)):
        mv.look(*blend(cam0, orbit(a0), (k + 1) / (1.5 * FPS)))
        for kk in outside:
            mv.set(kk, visible=True, opacity=mv.actors[kk]["op"] * ease((k + 1) / (1.5 * FPS)))
        mv.frame("C. The whole instrument", "", head, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                 labels=opt_labels() if outside else ())
    for k in range(nC + 1):
        x = ease(k / nC)
        explode(x)
        mv.look(*orbit(a0 + 40 * k / nC))
        mv.frame("C. Exploded by subsystem", "", None, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                 labels=lab_pts(x))
    for k in range(int(2.5 * FPS)):
        mv.look(*orbit(a0 + 40 + 12 * k / (2.5 * FPS)))
        img = mv.frame("C. Exploded by subsystem", "", None, f"Baseline parts: {krange(tot_lo, tot_hi)}",
                       labels=lab_pts(1.0))
        if img is not None and k == int(1.2 * FPS):
            stills["still_exploded.png"] = img
    for k in range(nC + 1):
        x = 1 - ease(k / nC)
        explode(x)
        mv.look(*orbit(a0 + 52 + 30 * k / nC))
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
    return stills


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    L = Layout()
    print(f"layout: {len(L.gparts)} growth parts, {len(L.opt)} optics parts, {len(L.mparts)} at-line parts, "
          f"{sum(len(d['parts']) for d in L.items.values())} room-item groups, {len(L.frames)} robot frames "
          f"({time.time() - t0:.0f} s)")
    first_fail, md, sweeps_ok = check(L)
    out = Path("/tmp/assembly_preview") if a.preview else OUT
    out.mkdir(parents=True, exist_ok=True)
    if not a.preview:
        (OUT / "motion_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(x for x in md if x.startswith(("**", "| camera", "| BA2", "| TR6", "| at-line", "TR6", "Lens",
                                                    "Panel working")) or any(x.startswith("| " + d["short"]) for d in L.items.values())))
    print(f"checks done ({time.time() - t0:.0f} s); first robot failure: {first_fail}")
    if a.check_only:
        return 0 if (first_fail is None and sweeps_ok) else 1
    if not sweeps_ok:
        print("an insertion sweep failed: not rendering")
        return 1
    stills = render(L, first_fail, a.preview, out)
    import imageio.v2 as imageio
    for n, img in stills.items():
        imageio.imwrite(out / n, img)
    print(f"rendered ({time.time() - t0:.0f} s): {sorted(stills)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
