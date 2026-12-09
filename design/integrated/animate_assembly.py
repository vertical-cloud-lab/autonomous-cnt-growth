#!/usr/bin/env python3
"""Animated assembly of the integrated instrument (issue 9), rendered from the subsystems' own CAD.

Part A builds the growth module from its 19 checked steps (design/growth/build/steps.json). Each part
slides in along the `insert` direction that check_assembly.py replays (400 mm, exact booleans); a part
with no insert direction fades in. Each step shows its title and BOM callouts with prices from
bom/bom.csv, and a running total of what has been fitted.

Part B puts the module in the robotics task's cell (room, benches, stations; design/robotics). The
in-situ camera train (design/in-situ) drops onto its post at the side viewport, the mechanical at-line
station (design/mechanical) drops onto a riser on its isolation table, and the UR12e arm on its MiR250
base runs the robotics task's planned sample path (rob.plan). Part C explodes the instrument by
subsystem with each one's parts cost, then collapses it.

Nothing is drawn before the motion is checked. The robot's planned frames are replayed against the
integrated geometry (growth module, camera train, at-line station, stations, room) at the robotics
task's 1.5 mm threshold, and the camera train, post, riser and at-line station are swept along their
insertion paths (exact overlap, as check_assembly.py). The robot path is animated only up to the
start of the drive that leads to the first failing frame; motion_check.md says where and why.

Integration placements (agent-proposed, for this render and the checks; docs/interfaces.md):
- growth module: cell center in line with the robot's load-lock tray (x = tray x), gate-valve face
  GATE_GAP behind the enclosure face, bench feet on the floor; the robotics task's placeholder
  enclosure is re-centered on the bench (same size), because the cell sits off-center on its bench;
- camera train: the in-situ task's optics() on the cell's +y viewport, focused on the forest, but
  moved out until the lens clears the filters by min_standoff (the lens is short of focus, IF-05); no
  backlight (no window opposite, IF-04); the post under the rail is a placeholder for the C8 mount;
- at-line station: the mechanical task's 'transfer' configuration turned 180 degrees so its seat is
  at the robot's mechanical hand-off point, on a placeholder riser; the robot's carrier replaces the
  station's own disc carrier (carrier formats differ, IF-01).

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
        # camera train on the +y viewport (in-situ optics(), forest at x = 0, camera on -x)
        ip = ins.Params()
        glass_t = bb["viewport_glass"][3] - bb["viewport_glass"][2]
        shift = glass_t * (1 - 1 / ip.n_fs) + ip.kg3_t * (1 - 1 / ip.n_kg3) + ip.bp_t * (1 - 1 / ip.n_bp)
        flange_face = bb["viewport_flange"][3] - self.fy
        lens_front = ip.lens_wd + shift
        need = flange_face + ip.filt_len + ip.min_standoff
        self.lens_short = need - lens_front
        axis_z = bb["substrate"][5] - ip.bottom_margin + ip.fov_z / 2
        ipo = replace(ip, lens_offset=max(0.0, self.lens_short))
        opt = {}
        ins.optics(ipo, opt, zax=axis_z, vp_face=flange_face, shift=shift)
        for k in ("backlight", "backlight_bracket"):
            opt.pop(k)
        rb = bbox(opt["optics_rail"]["shape"])
        # placeholder post from the deck to the rail, under the rail's end nearest the viewport
        deck_top = bb["deck"][5]
        x_near = rb[1]
        post = ins.box(x_near - 40, x_near, -15, 15, deck_top - axis_z, rb[4] - axis_z).translate((0, 0, axis_z))
        opt["optics_post"] = dict(shape=post, material="aluminum 6061", color="#7f8a96", opacity=1.0,
                                  bom="placeholder (C8 mount)")
        self.opt = opt
        self.O2G = T((0, self.fy, 0), -90)
        self.O2R = self.G2R @ self.O2G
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
        self.extra = rob.static_boxes()
        # robot
        self.arm = rob.Arm("ur12e")
        self.parts_tm = {k: rob.to_trimesh(v) for k, v in rob.cq_parts().items()}
        self.robot = rob.Robot(self.arm, self.parts_tm)
        self.frames, _ = rob.plan(self.arm, self.sts)
        self.P = P


# ---------------------------------------------------------------------------------------------
# Checks before any frame is drawn
# ---------------------------------------------------------------------------------------------
def tm_of(shape, M=None, tol=0.4):
    m = rob.to_trimesh(shape, tol)
    if M is not None:
        m.apply_transform(M)
    return m


def check(L: Layout) -> tuple[int | None, list[str]]:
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
    for n, d in L.opt.items():
        env["insitu:" + n] = tm_of(d["shape"], L.O2R)
    for n, d in L.mparts.items():
        env["mech:" + n] = tm_of(d["shape"], L.M2R)
    cm = trimesh.collision.CollisionManager()
    for n, m in env.items():
        cm.add_object(n, m)
    seat_ok = {"pads_growth", "pads_balance", "bench_west", "microscope_base", "mech:kinematic_base"}
    first_fail, fails, worst = None, [], {}
    t0 = time.time()
    for i, f in enumerate(L.frames):
        for name, m in L.robot.posed(f.t_robot, f.q, f.opening, f.carrier_in_hand).items():
            d, pair = cm.min_distance_single(m, return_name=True)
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
           f"## Robot path against the integrated cell ({len(L.frames)} planned frames, threshold {thr} mm, {dt:.0f} s)", "",
           "The robotics task's planned frames (`rob.plan`), replayed against the growth module, the in-situ camera "
           "train, the at-line station on its riser, the stations' and room's boxes, and the re-centered growth "
           "enclosure. The carrier may touch the surface it is set on. The robotics task's own check "
           "(`design/robotics/out/checks.md`) covers self-collision, reach, tipping and the route on the same frames.", ""]
    if fails:
        md += [f"**{len(fails)} frame-part contacts below {thr} mm; the first at frame {first_fail}.**", "",
               "| Frame | Caption | Robot part | Object | Distance (mm) |", "|---|---|---|---|---|"]
        md += [f"| {i} | {c} | {n} | {p} | {d:.1f} |" for i, c, n, p, d in fails[:25]]
        md += [""]
    else:
        md += ["**Pass: no robot part comes within the threshold of the integrated geometry.**", ""]
    md += ["Closest approaches (the 15 smallest):", "", "| Robot part | Object | Distance (mm) | Frame |", "|---|---|---|---|"]
    for (a, b), (d, i) in sorted(worst.items(), key=lambda kv: kv[1][0])[:15]:
        md += [f"| {a} | {b} | {d:.1f} | {i} |"]
    md += [""]
    # insertion sweeps for the parts Part B adds (exact overlap of the tessellated parts, as check_assembly.py)
    md += ["## Insertion sweeps (Part B)", "", "| Parts | Path | Against | Result |", "|---|---|---|---|"]
    grow = trimesh.collision.CollisionManager()
    for n, d in L.gparts.items():
        grow.add_object(n, env["growth:" + n])
    sweeps_ok = True

    def sweep(label, meshes, axis, dist, against, against_label):
        nonlocal sweeps_ok
        hit = None
        for t in np.linspace(dist, 1.0, int(dist // 5) + 1):
            for n, m in meshes.items():
                mm_ = m.copy()
                mm_.apply_translation(np.array(axis) * t)
                c, names = against.in_collision_single(mm_, return_names=True)
                if c:
                    hit = (n, sorted(names), t)
                    break
            if hit:
                break
        sweeps_ok &= hit is None
        res = "clear" if hit is None else f"{hit[0]} hits {', '.join(hit[1])} {hit[2]:.0f} mm before seating"
        md.append(f"| {label} | down {dist:.0f} mm | {against_label} | {res} |")

    post = {"optics_post": env["insitu:optics_post"]}
    sweep("optics post", post, (0, 0, 1), OPTICS_DROP, grow, "growth module")
    grow.add_object("optics_post", env["insitu:optics_post"])
    train = {n: env["insitu:" + n] for n in L.opt if n != "optics_post"}
    sweep("camera train (filter tube, lens, camera, rail, mount)", train, (0, 0, 1), OPTICS_DROP, grow,
          "growth module and post")
    table = trimesh.collision.CollisionManager()
    for b in L.sts["mechanical"].boxes:
        if b.name == "isolation_table":
            table.add_object(b.name, rob.box_mesh(b))
    sweep("at-line riser (placeholder)", {"riser": rob.box_mesh(L.riser)}, (0, 0, 1), MECH_DROP, table, "isolation table")
    table.add_object("riser", rob.box_mesh(L.riser))
    sweep("at-line station", {n: env["mech:" + n] for n in L.mparts}, (0, 0, 1), MECH_DROP, table,
          "isolation table and riser (enclosure panels fitted after)")
    md += ["", f"Lens moved {L.lens_short:.1f} mm out from focus so it clears the filters by the in-situ task's "
               f"standoff (IF-05). At-line riser {L.riser_h:.1f} mm (placeholder). Growth enclosure re-centered "
               f"{L.enc_shift:+.0f} mm in x on the bench.", ""]
    if not sweeps_ok:
        md += ["**An insertion sweep failed; Part B does not render until it is fixed.**", ""]
    return (first_fail, md, sweeps_ok)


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
    steps_doc = __import__("json").loads((ROOT / "design/growth/build/steps.json").read_text())
    co = steps_doc["callouts"]
    cm = commit()
    tag = (f"Render, not a photo. Concept CAD at {cm} (growth, in-situ, mechanical, robotics models); "
           f"paths checked before rendering: motion_check.md")
    size = (640, 360) if preview else (1280, 720)
    mv = Movie(L, size, preview, out, tag)
    pl = mv.pl
    tmp = Path(tempfile.mkdtemp())

    def pvm(shape, name):
        f = tmp / f"{name}.stl"
        cq.exporters.export(shape, str(f), tolerance=0.1, angularTolerance=0.25)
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
    for n, d in L.opt.items():
        mv.add("o:" + n, pvm(d["shape"], "o_" + n), d["color"], d["opacity"], M=L.O2R)
    for n, d in L.mparts.items():
        mv.add("m:" + n, pvm(d["shape"], "m_" + n), d["color"], d["opacity"], M=L.M2R)
    R = L.robot
    rparts = {"mir250_base": R.base_mesh, "top_module": R.module_mesh, "transport_pod": R.pod_mesh,
              "arm_base": R.link_meshes["base"], "gripper": R.gripper, "camera": R.camera, "bracket": R.bracket,
              "finger_0": R.finger, "finger_1": R.finger, "carrier": R.carrier}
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
        for i, sgn in enumerate((-1, 1)):
            mv.set(f"r:finger_{i}", M=t0 @ T((0, sgn * (f.opening / 2 + 4), P["gripper_body_h"] - 10)))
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

    def frame_cam(keys, min_size=450.0, t=0.0, tilt=1.0):
        bs = np.array([mv.bounds(k) for k in keys])
        lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
        ctr, sz = (lo + hi) / 2, max(float((hi - lo).max()), min_size)
        a = math.radians(16.0 * math.sin(2 * math.pi * t / 32.0))
        v = np.array([view[0] * math.cos(a) - view[1] * math.sin(a), view[0] * math.sin(a) + view[1] * math.cos(a),
                      view[2] * tilt])
        v /= np.linalg.norm(v)
        return ctr + v * sz * 2.4, ctr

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
                       ("B. The cell: in-situ camera, mechanical at-line station, UR12e arm on a MiR250 base", 0),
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
    # in-situ camera train: post, then the train, dropped in
    ocam = frame_cam(["g:cell_cross", "g:viewport_flange"], min_size=700.0, t=t_sec())
    o_ids = []
    for n, d in L.opt.items():
        for bid in ids_of(d.get("bom", "")):
            if bid in bom and bid not in [x[1] for x in o_ids]:
                o_ids.append((bid, bid, bom[bid]["item"], num(bom[bid]["qty"])))
    rows, olo, ohi = callout_rows(o_ids, bom)
    ilo, ihi = mod.get("in-situ", (0, 0))
    cam0 = mv.cam
    no = int(2.6 * FPS)
    for k in range(int(0.8 * FPS)):
        mv.look(*blend(cam0, ocam, (k + 1) / (0.8 * FPS)))
        mv.frame("B. In-situ: side camera at the growth cell's viewport", "design/in-situ",
                 dict(head="In-situ camera train (bom/bom.csv)", rows=rows), f"Shown: {money(olo)} to {money(ohi)}",
                 caption=f"Lens {L.lens_short:.0f} mm short of focus through the viewport and filters (IF-05); no window opposite for the backlight (IF-04)")
    for part_keys, dz in ((["o:optics_post"], OPTICS_DROP), ([k for k in mv.actors if k.startswith("o:") and k != "o:optics_post"], OPTICS_DROP)):
        for k in range(no // 2 + 1):
            x = ease(k / (no // 2))
            for kk in part_keys:
                mv.set(kk, visible=True, offset=(0, 0, (1 - x) * dz))
            mv.frame("B. In-situ: side camera at the growth cell's viewport", "design/in-situ",
                     dict(head="In-situ camera train (bom/bom.csv)", rows=rows), f"Shown: {money(olo)} to {money(ohi)}",
                     caption=f"Lens {L.lens_short:.0f} mm short of focus through the viewport and filters (IF-05); no window opposite for the backlight (IF-04)",
                     labels=[(((mv.bounds("o:camera")[0] + mv.bounds("o:camera")[1]) / 2,
                               (mv.bounds("o:camera")[2] + mv.bounds("o:camera")[3]) / 2,
                               mv.bounds("o:camera")[5] + 20), "C2 camera", (255, 224, 138))])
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
                      foot=f"First 12 of {len(m_ids)} lines in the model"),
                 f"Mechanical module: {krange(mlo, mhi)}",
                 caption=f"Placeholder riser {L.riser_h:.0f} mm puts the seat at the robot's hand-off height")
    for keys, dz in ((["riser"], MECH_DROP), ([k for k in mv.actors if k.startswith("m:")], MECH_DROP)):
        for k in range(int(1.0 * FPS) + 1):
            x = ease(k / (1.0 * FPS))
            for kk in keys:
                mv.set(kk, visible=True, offset=(0, 0, (1 - x) * dz))
            mv.frame("B. Mechanical testing: at-line indentation station", "design/mechanical",
                     dict(head="At-line station (bom/bom.csv)", rows=rows_m,
                          foot=f"First 12 of {len(m_ids)} lines in the model"),
                     f"Mechanical module: {krange(mlo, mhi)}",
                     caption=f"Placeholder riser {L.riser_h:.0f} mm puts the seat at the robot's hand-off height")
    for k in range(int(0.8 * FPS)):
        for kk in [kk for kk in mv.actors if kk.startswith("st:encl_")]:
            mv.set(kk, visible=True, opacity=0.18 * ease((k + 1) / (0.8 * FPS)))
        mv.frame("B. Mechanical testing: enclosure panels on", "design/mechanical", None,
                 f"Mechanical module: {krange(mlo, mhi)}")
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
                 caption="R1 is a quote placeholder (60 % of the parts total); the arm and base are general-purpose equipment")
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
        if img is not None and f.station == "growth" and f.phase == "arm" and f.carrier_in_hand is False \
                and f.opening > 35 and "still_cell.png" not in stills:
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
        ((6600, 4700, 2100), f"Safety {krange(slo, shi)}", (250, 215, 215)),
        ((gc[0] - 560, gc[1] - 200, 700), f"Control {krange(clo, chi)}", (235, 235, 235)),
    ]

    def explode(x):
        for n, d in L.gparts.items():
            ex = np.array(d.get("explode", (0, 0, 0)), float)
            mv.set("g:" + n, offset=tuple(ex * 1.6 * x + np.array([0, 0, 260 * x])))
        for kk in [k for k in mv.actors if k.startswith("o:")]:
            mv.set(kk, offset=(0, 500 * x, 900 * x))
        for kk in [k for k in mv.actors if k.startswith("m:")]:
            mv.set(kk, offset=(0, 0, 700 * x))
        mv.set("riser", offset=(0, 0, 350 * x))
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
        dict(id="R", text="Robotics (R1 quote placeholder)", price=krange(rlo, rhi)),
        dict(id="S", text="Safety and facility", price=krange(slo, shi)),
        dict(id="E", text="Control and data", price=krange(clo, chi)),
        dict(id="All", text="Baseline parts total", price=krange(tot_lo, tot_hi), hl=True)])
    nC = int(3.5 * FPS)
    for k in range(int(1.5 * FPS)):
        mv.look(*blend(cam0, orbit(a0), (k + 1) / (1.5 * FPS)))
        mv.frame("C. The whole instrument", "", head, f"Baseline parts: {krange(tot_lo, tot_hi)}")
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
    for _ in range(int(4.0 * FPS)):
        mv.frame(card=[("Integrated concept, December 2026", 1),
                       (f"Baseline parts {money(tot_lo)} to {money(tot_hi)} (bom/cost.md; robotics 60 %, a quote placeholder)", 0),
                       ("MRI request, science case: about $0.70M to $1.06M with placeholder personnel rates (under $1.4M)", 0),
                       ("Open interfaces before design freeze: one carrier format (IF-01), the transfer into the cell (IF-02),", 0),
                       ("hand-off height (IF-03), a window opposite the viewport (IF-04), the lens working distance (IF-05),", 0),
                       ("the top port (IF-07), one room (IF-08), interlock inputs and run-record keys (IF-10, IF-11), purge volume (IF-12).", 0),
                       ("Details: docs/interfaces.md and docs/overview.md.", 0),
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
          f"{len(L.frames)} robot frames ({time.time() - t0:.0f} s)")
    first_fail, md, sweeps_ok = check(L)
    out = Path("/tmp/assembly_preview") if a.preview else OUT
    out.mkdir(parents=True, exist_ok=True)
    if not a.preview:
        (OUT / "motion_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(x for x in md if x.startswith(("**", "| optics", "| camera", "| at-line"))))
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
