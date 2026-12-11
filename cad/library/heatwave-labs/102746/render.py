#!/usr/bin/env python3
"""Renders of the HeatWave 102746 reconstruction and its stage (pyvista, headless).

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/heatwave-labs/102746/render.py
    ... --turntable /tmp/turntable.mp4   # also the turntable clip; its GIF goes to out/turntable.gif
    ... --ortho /tmp/hw-ortho            # bare orthographic views at 2:1 for the fidelity overlay (/tmp only)

Writes render.png (the heater, the library's thumbnail) into --out (default: this folder) and, below it,
out/stage.png (the heater on its stage in the cell's -Z port), out/connector_joint.png (half sections
through the feedthrough and connector), out/views.png and out/views_photo-2000.png (face and side views
with the dimensions as built), out/cutaway.png (the element's wire path) and out/p1_view.png (both
variants at the camera fitted to HeatWave's product photo). The turntable runs 36 s: the -01, its
cutaway, the photo-2000 variant, the stage building up and turning. Every image is a render of a
reconstruction, not a photo, and says so.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


H = _load("hw102746", "build.py")
S = _load("hw102746_stage", "stage.py")


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True,
                              cwd=HERE).stdout.strip()
    except Exception:
        return "unknown"


def mesh(wp, tol=0.02, ang=0.15) -> pv.PolyData:
    pts, tris, off = [], [], 0
    for sol in wp.vals():
        vs, ts = sol.tessellate(tol, ang)
        pts += [(v.x, v.y, v.z) for v in vs]
        tris += [(3, a + off, b + off, c + off) for a, b, c in ts]
        off += len(vs)
    if not pts:
        return pv.PolyData()
    return pv.PolyData(np.array(pts), np.array(tris).ravel())


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def wrap(d, text, f, width):
    words, line, out = text.split(), "", []
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > width and line:
            out.append(line)
            line = w
        else:
            line = t
    return out + [line]


def caption(img: Image.Image, lines: list[str], size=22) -> Image.Image:
    d = ImageDraw.Draw(img)
    y = 14
    for i, t in enumerate(lines):
        f = font(size if i == 0 else int(size * 0.72))
        for ln in wrap(d, t, f, img.size[0] - 36):
            d.text((18, y), ln, fill=(20, 20, 20) if i == 0 else (90, 90, 90), font=f)
            y += (size + 8) if i == 0 else int(size * 0.72) + 6
    return img


LOOK = dict(smooth_shading=True, specular=0.25, specular_power=20, ambient=0.28, diffuse=0.75)   # stills and clip


def plotter(w=1600, h=1000):
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def part_mesh(n, d, tol):
    """Mesh a part; the helical lead coils get a coarser angular tolerance (their 0.28 mm wire would otherwise
    take hundreds of thousands of triangles per lead)."""
    if n == "heater_leads":
        return mesh(d["shape"], tol=max(tol, 0.02), ang=0.45)
    return mesh(d["shape"], tol=tol)


def add_parts(pl, parts, opacity=None, tol=0.02):
    for n, d in parts.items():
        m = part_mesh(n, d, tol)
        if m.n_points == 0:
            continue
        op = opacity.get(n, d.get("opacity", 1.0)) if opacity else d.get("opacity", 1.0)
        pl.add_mesh(m, color=d["color"], opacity=op, **LOOK)


def render_heater(out: Path, dash="-01"):
    parts = H.heater(dash)
    tc = {k: dict(v, shape=v["shape"].translate((0, 0, H.datums(dash)["tc_bore"]["top_z"])))
          for k, v in H.thermocouple("-01", wire_tail=8).items()}
    parts.update(tc)
    pl = plotter(1600, 1200)
    add_parts(pl, parts, tol=0.01)
    pl.camera_position = [(62, -78, 52), (0, 0, -14), (0, 0, 1)]
    pl.camera.zoom(1.05)
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    caption(img, [f"HeatWave Labs 102746{dash}: 1.0 in. 1200 C O2/UHV button heater, with the 101689-01 thermocouple",
                  "Reconstruction from HeatWave's drawings 102746 rev A1 and 101275 rev K, and its product photo calibrated "
                  "for the recess depth (render, not a photo). Alumina button and stem, 14 Pt/Rh runs in grooves (one wire: "
                  "each run dives at one end and passes under the rim at the other), clip groove, coil-wrapped leads.",
                  f"cad/library/heatwave-labs/102746/build.py at {commit()}"], 26)
    img.save(out / "render.png")


def cell_context(s=S.S):
    """Translucent -Z arm of the 6-way cross, for context only (task 1 owns the cell)."""
    import cadquery as cq
    ro, ri = 63.5 / 2, 63.5 / 2 - 1.65
    arm = cq.Solid.makeCylinder(ro, -s.z_flange, cq.Vector(0, 0, s.z_flange), cq.Vector(0, 0, 1))
    arm = arm.cut(cq.Solid.makeCylinder(ri, 300, cq.Vector(0, 0, -200), cq.Vector(0, 0, 1)))
    # keep the +Y half (behind the stage from the camera) so the stage shows
    w = H.W(arm).cut(H.W(cq.Solid.makeBox(200, 200, 400, cq.Vector(-100, -200, -200))))
    return {"cross_arm": dict(shape=w, color="#b8c4ce", opacity=0.18)}


def render_stage(out: Path):
    parts = S.build(source="drawing")   # reconstructions only: Accu-Glass's STEP files are not ours to publish
    carrier = H.W(__import__("cadquery").Solid.makeBox(44, 32, 1.6, __import__("cadquery").Vector(-22, -16, -12)))
    parts["carrier (G30, for scale)"] = dict(shape=carrier, color="#dfeff6", opacity=0.45)
    parts.update(cell_context())
    pl = plotter(1600, 1300)
    add_parts(pl, parts, tol=0.03)
    pl.camera_position = [(210, -260, 60), (0, 0, -58), (0, 0, 1)]
    pl.camera.zoom(1.0)
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    caption(img, ["102746-01 on its stage in the growth cell's -Z port (cross cut away, carrier translucent)",
                  "Split 304 clamp on the stem's groove, Mo shields, 304 plate on vented 1/4 in. posts, Accu-Glass 15D-4TC2P-450 "
                  "flange (100800) and 100970 connector with its sockets, vented Accu-Glass screws, 101470-03 connectors, "
                  "beaded 16 AWG OFE copper and the Type K pair crimped into the sockets.",
                  f"Render of a reconstruction (HeatWave's and Accu-Glass's drawings), not a photo. stage.py at {commit()}; "
                  "custom parts agent-proposed."], 26)
    img.save(out / "out" / "stage.png")


def render_joint(out: Path):
    """Half sections through the feedthrough and connector: the power pins in their 101000 sockets (y = 0) and the
    Chromel pin in its 100980 socket (on that socket's axis), each conductor in its crimp barrel. Drafting rule:
    pins are not sectioned (those in front of the cut are left out); wires are cut 0.7 mm in front of it, so a wire
    on the section plane shows whole."""
    s, f = S.S, S.frame()
    parts = S.build(source="drawing")
    cut = ["stage_flange", "uhv_connector", "contacts", "beads", "power_wires", "tc_extension"]
    whole = ["feedthrough_pins"]
    zc = 0.5 * ((s.z_flange - s.cavity[2]) + f["z_conn_top"])
    panels = []
    for y0, xc, title in ((0.0, 0.0, "y = 0: power pins in the 101000 sockets, copper in the barrels"),
                          (s.tc_used[0][1], 1.0, f"y = {s.tc_used[0][1]}: Chromel pin in the 100980, collar at the PEEK split")):
        pl = plotter(1100, 1000)
        for n in cut + whole:
            for v in parts[n]["shape"].vals():
                for sol in (v.Solids() if hasattr(v, "Solids") else [v]):
                    bb = sol.BoundingBox()
                    if bb.ymax < y0 - 0.71 or (n in whole and (bb.ymin + bb.ymax) / 2 < y0 - 0.3):
                        continue
                    m = mesh(H.W(sol), 0.005, 0.1)
                    if n in cut:
                        y_cut = y0 - (0.7 if n in ("power_wires", "tc_extension") else 0.0)
                        m = m.clip(normal=(0, -1, 0), origin=(0, y_cut, 0), invert=True)
                    if m.n_points:
                        pl.add_mesh(m, color=parts[n]["color"], opacity=0.5 if n == "uhv_connector" else 1.0, **LOOK)
        pl.enable_parallel_projection()
        pl.camera_position = [(xc, y0 - 150, zc), (xc, y0, zc), (0, 0, 1)]
        pl.camera.parallel_scale = 14.0
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        pl.close()
        panels.append((img, title))
    band, strip = 120, 44
    W_ = sum(p.width for p, _ in panels)
    sheet = Image.new("RGB", (W_, band + strip + max(p.height for p, _ in panels)), "white")
    d = ImageDraw.Draw(sheet)
    x = 0
    for p, t in panels:
        sheet.paste(p, (x, band + strip))
        d.text((x + 18, band + 8), t, fill=(20, 20, 20), font=font(24))
        x += p.width
    t1 = (s.z_flange - s.tc_pin[1]) - f["z_t1"]
    t3 = (s.z_flange - s.power_pin[2]) - f["z_t3"]
    caption(sheet, [f"Accu-Glass 100800 feedthrough and 100970 connector (translucent), half sections. Pin tips {t3:.2f} mm "
                    f"(power) and {t1:.2f} mm (Type K) past the sockets' mating faces; copper {s.cu_in_barrel} mm and Type K "
                    f"{s.tc_in_barrel} mm into the barrels; connector underside on the insert's pocket floor.",
                    "Render of a reconstruction from Accu-Glass's outline drawings and STEP measurements, not a photo; the "
                    f"contact seats are estimates (stage.py t1_face, t3_face). stage.py at {commit()}."], 22)
    sheet.save(out / "out" / "connector_joint.png")


def ortho(parts, view: str, px_per_mm: float, size=(1400, 1000), center=(0, 0, 0)):
    """Parallel projection at a known scale: 'face' looks down -Z, 'side' looks along +X."""
    pl = plotter(*size)
    add_parts(pl, parts, tol=0.005)
    pl.enable_parallel_projection()
    c = np.array(center, float)
    if view == "face":
        pl.camera_position = [tuple(c + [0, 0, 300]), tuple(c), (0, 1, 0)]
    else:
        pl.camera_position = [tuple(c + [-300, 0, 0]), tuple(c), (0, 0, 1)]
    pl.camera.parallel_scale = size[1] / 2 / px_per_mm
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def render_views(out: Path, ortho_dir: Path | None, dash="-01"):
    parts = H.heater(dash)
    px = 20.0   # px per mm
    face = ortho(parts, "face", px, (900, 900))
    side = ortho(parts, "side", px, (900, 1300), center=(0, 0, -19))
    if ortho_dir:
        ortho_dir.mkdir(parents=True, exist_ok=True)
        face.save(ortho_dir / "face.png")
        side.save(ortho_dir / "side.png")
    W_, H_ = 1900, 1400
    img = Image.new("RGB", (W_, H_), "white")
    img.paste(face, (30, 220))
    img.paste(side, (980, 90))
    d = ImageDraw.Draw(img)
    f = font(22)
    dd = H.datums(dash)
    _, pp = H.spec(dash)
    lines = [f"Face view (looking down -Z), {px:.0f} px/mm",
             f"Ø{H.mm(pp.od):.2f} button; Ø{H.mm(pp.rim_id):.2f} element field, {H.mm(pp.recess_depth):.2f} mm deep",
             f"{pp.n_runs} runs of Ø{H.mm(pp.wire_d):.2f} Pt/Rh at {H.mm(pp.run_pitch):.3f} mm pitch in grooves",
             f"lead holes at x = ±{H.mm(pp.lead_x):.2f}, y = {H.mm(pp.lead_y):.2f} mm"]
    for i, t in enumerate(lines):
        d.text((40, 1130 + i * 30), t, fill=(40, 40, 40), font=f)
    cg = dd.get("clip_groove")
    lines = [f"Side view (looking along +X), {px:.0f} px/mm",
             f"button {-dd['back_face']['point'][2]:.2f} mm, stem Ø{dd['stem_axis']['diameter']:.2f} x "
             f"{dd['back_face']['point'][2] - dd['stem_end']['point'][2]:.2f} mm",
             (f"clip groove {cg['z'][0]:.2f} to {cg['z'][1]:.2f} mm, bottom Ø{cg['bottom_diameter']}" if cg else "no clip groove"),
             f"Ø{dd['tc_bore']['diameter']:.2f} thermocouple bore to z = {dd['tc_bore']['top_z']} mm; leads to z = "
             f"{dd['lead_end_+x']['point'][2]} mm"]
    for i, t in enumerate(lines):
        d.text((1000, 1260 - (3 - i) * 30 + 30), t, fill=(40, 40, 40), font=f)
    name = f"102746{dash}" if dash.startswith("-") else f"102746 {dash} variant"
    caption(img, [f"HeatWave {name} reconstruction: orthographic views at the drawing's 2:1 scale (20 px/mm here)",
                  "Dimensions as built in build.py (z = 0 at the heating surface). Render of a reconstruction, not a photo; "
                  "HeatWave's own drawing is cited by URL in part.yaml, not reproduced.",
                  f"build.py at {commit()}"], 26)
    img.save(out / "out" / ("views.png" if dash == "-01" else f"views_{dash.strip('-')}.png"))


def p1_camera(scale: int = 4) -> dict:
    """The camera fitted to HeatWave's 2000 product photo (recon/results/p1_calibration.json), scaled `scale` times:
    window size, position, focal point, view up and view angle for pyvista. The principal point is the crop center."""
    import json
    c = json.loads((HERE / "recon" / "results" / "p1_calibration.json").read_text())["camera"]
    W_, H_ = json.loads((HERE / "recon" / "results" / "p1_segmentation.json").read_text())["image_px"]
    from scipy.spatial.transform import Rotation
    Rm = Rotation.from_rotvec(c["rvec"]).as_matrix()
    C = -Rm.T @ np.array(c["tvec_mm"])
    d = Rm.T @ np.array([0.0, 0.0, 1.0])
    up = -(Rm.T @ np.array([0.0, 1.0, 0.0]))
    f = c["f_px"]
    return dict(size=(W_ * scale, H_ * scale), position=tuple(C), focal_point=tuple(C + d * np.linalg.norm(C)),
                up=tuple(up), view_angle=math.degrees(2 * math.atan(H_ / 2 / f)), f_px=f, scale=scale,
                pp=c["principal_point_px"], image_px=(W_, H_))


def render_at_p1(parts, scale: int = 4, background="white") -> Image.Image:
    cam = p1_camera(scale)
    pl = plotter(*cam["size"])
    pl.set_background(background)
    add_parts(pl, parts, tol=0.01)
    pl.camera_position = [cam["position"], cam["focal_point"], cam["up"]]
    pl.camera.view_angle = cam["view_angle"]
    W_, H_ = cam["image_px"]
    # principal point off the image center, in VTK's normalized window coordinates
    pl.camera.SetWindowCenter(-(cam["pp"][0] - (W_ - 1) / 2) / (W_ / 2), (cam["pp"][1] - (H_ - 1) / 2) / (H_ / 2))
    pl.camera.clipping_range = (50, 600)
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def render_p1view(out: Path):
    """Both variants at the camera fitted to HeatWave's product photo: what the photo would show of each."""
    panels = []
    for dash, title in (("photo-2000", "photo-2000 variant (as measured on the photo)"),
                        ("-01", "102746-01 (drawing D1)")):
        panels.append((render_at_p1(H.heater(dash), 4), title))
    band, strip = 150, 40
    W_ = sum(p.width for p, _ in panels) + 20
    sheet = Image.new("RGB", (W_, band + strip + max(p.height for p, _ in panels)), "white")
    d = ImageDraw.Draw(sheet)
    x = 0
    for p, t in panels:
        sheet.paste(p, (x, band + strip))
        d.text((x + 18, band + 6), t, fill=(20, 20, 20), font=font(24))
        x += p.width + 20
    cam = p1_camera(1)
    caption(sheet, ["HeatWave 102746 at the camera fitted to HeatWave's 2000 product photo",
                    f"f {cam['f_px']:.0f} px on the {cam['image_px'][0]} x {cam['image_px'][1]} px photo, "
                    f"{np.linalg.norm(cam['position']):.0f} mm away, 42.8 deg above the face (recon/results/p1_calibration.json). "
                    "Renders of the reconstruction, not the photo, which is cited by URL in part.yaml.",
                    f"build.py at {commit()}"], 24)
    sheet.save(out / "out" / "p1_view.png")


def cutaway_parts(dash: str = "-01") -> dict:
    """The heater with the -x, -y quarter of its alumina removed, so the wire's buried path shows; the element is
    drawn in a warm color here so it reads against the alumina."""
    import cadquery as cq
    parts = H.heater(dash)
    b = parts["heater_body"]["shape"].val()
    cut = b.cut(cq.Solid.makeBox(20, 20, 60, cq.Vector(-20, -20, -50)))
    parts["heater_body"] = dict(parts["heater_body"], shape=H.W(cut))
    parts["heater_element"] = dict(parts["heater_element"], color="#b8864b")
    return parts


def render_cutaway(out: Path, dash: str = "-01"):
    parts = cutaway_parts(dash)
    pl = plotter(1600, 1200)
    add_parts(pl, parts, tol=0.01)
    pl.camera_position = [(-40, -52, 30), (0, 0, -4), (0, 0, 1)]
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    d, p = H.spec(dash)
    wl = H.wire_length(dash)
    caption(img, [f"HeatWave 102746{dash} cut away: the element as one wire from lead to lead (wire drawn in a warm color)",
                  f"{p.n_runs} runs in grooves; each run dives into the alumina at one end and passes under the rim at the "
                  "other (as drawing 102746 rev A1's face view draws them), and buried turns join them. "
                  f"Wire {wl['element_mm']:.0f} mm plus {wl['leads_mm']:.0f} mm of lead core; leads close-wound with a "
                  "helical coil. The buried path is inferred (HeatWave draws no turns).",
                  f"Render of a reconstruction, not a photo. build.py at {commit()}"], 26)
    img.save(out / "out" / "cutaway.png")


def turntable(path: Path, seconds=36, fps=30, gif: Path | None = None):
    """The -01 with its thermocouple (one turn), a cutaway of its wire path, the photo-2000 variant, then the stage
    assembling from below and one turn of it.

    Every mesh is added once and its actor moved or hidden per frame: clearing the plotter each frame
    loses the light kit and renders the parts flat."""
    import imageio.v2 as imageio
    w, h = 1280, 720
    heater = H.heater("-01")
    tc = {k: dict(v, shape=v["shape"].translate((0, 0, H.datums("-01")["tc_bore"]["top_z"])))
          for k, v in H.thermocouple("-01", wire_tail=8).items()}
    heater.update(tc)
    cutaway = cutaway_parts("-01")
    photo = H.heater("photo-2000")
    stage = S.build(source="drawing")
    for k in list(heater):
        stage.pop(k, None)
    order = ["stage_flange", "feedthrough_pins", "uhv_connector", "contacts", "post_studs", "posts", "mount_plate", "shield_lower",
             "stem_clamp_px", "stem_clamp_mx", "screws_4_40", "shield_upper", "inline_connectors", "power_wires",
             "tc_extension", "beads"]
    assert sorted(order) == sorted(stage), set(order) ^ set(stage)
    pl = plotter(w, h)
    ha = [pl.add_mesh(part_mesh(n, d, 0.01), color=d["color"], **LOOK) for n, d in heater.items()]
    ca = [pl.add_mesh(part_mesh(n, d, 0.01), color=d["color"], **LOOK) for n, d in cutaway.items()]
    pa = [pl.add_mesh(part_mesh(n, d, 0.01), color=d["color"], **LOOK) for n, d in photo.items()]
    sa = {n: pl.add_mesh(mesh(stage[n]["shape"], 0.03), color=stage[n]["color"], **LOOK) for n in order}
    frac = (8, 6, 6, 8, 8)
    segs = [int(fps * seconds * f / sum(frac)) for f in frac]
    edges = [int(v) for v in np.cumsum([0] + segs)]
    writer = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=8, macro_block_size=16)
    frames_gif = []

    def show(group):
        for g, acts in (("heater", ha), ("cutaway", ca), ("photo", pa)):
            for act in acts:
                act.SetVisibility(bool(g == group))

    for i in range(edges[-1]):
        seg = int(np.searchsorted(edges, i, side="right") - 1)
        j, n = i - edges[seg], segs[seg]
        if seg == 0:     # heater alone, one turn, at its part frame (heating surface z = 0)
            show("heater")
            for act in ha:
                act.SetPosition(0, 0, 0)
            for act in sa.values():
                act.SetVisibility(False)
            a = 2 * math.pi * j / n
            r = 95
            pl.camera_position = [(r * math.cos(a - 1.1), r * math.sin(a - 1.1), 40), (0, 0, -18), (0, 0, 1)]
            label = "HeatWave 102746-01 button heater + 101689-01 thermocouple (reconstruction)"
        elif seg == 1:   # cutaway: swing across the removed quarter
            show("cutaway")
            a = math.radians(195 + 60 * j / n)
            r = 70
            pl.camera_position = [(r * math.cos(a), r * math.sin(a), 38), (0, 0, -5), (0, 0, 1)]
            label = "Cut away: one Pt/Rh wire, runs in grooves, dives and buried turns (wire in a warm color)"
        elif seg == 2:   # the photographed unit
            show("photo")
            a = -1.1 + math.pi * j / n
            r = 95
            pl.camera_position = [(r * math.cos(a), r * math.sin(a), 40), (0, 0, -18), (0, 0, 1)]
            label = "photo-2000 variant, as measured on HeatWave's 2000 photo: Ø18.3 mm field, 12 runs, open bore, bent leads"
        else:            # heater at the stage's z_face; stage parts rise into place in turn, then one turn
            show("heater")
            jj = i - edges[3]
            n2 = segs[3]
            k = min(1.0, jj / n2)
            for act in ha:
                act.SetPosition(0, 0, S.S.z_face)
            for idx, nm in enumerate(order):
                u = min(1.0, max(0.0, (k - idx / len(order)) * len(order) / 2.0))
                sa[nm].SetVisibility(bool(u > 0))
                sa[nm].SetPosition(0, 0, -120 * (1 - u) ** 2)
            a = -1.0 + (2 * math.pi * (jj - n2) / segs[4] if jj >= n2 else 0.0)
            r = 330   # the whole CF 4.5 flange (z down to -122) stays in frame below the caption
            pl.camera_position = [(r * math.cos(a), r * math.sin(a), 60), (0, 0, -66), (0, 0, 1)]
            label = ("Stage builds up: flange, posts, plate, shields, groove clamp, connectors, wiring" if jj < n2
                     else "102746-01 on its stage: Accu-Glass 15D-4TC2P-450 flange, groove clamp, Mo shields")
        pl.render()   # screenshot() renders only on its first call; actor moves need an explicit render
        img = Image.fromarray(pl.screenshot(return_img=True))
        caption(img, [label, f"Render of a reconstruction from HeatWave's and Accu-Glass's drawings and HeatWave's photo, "
                             f"not a photo. {commit()}"], 22)
        writer.append_data(np.asarray(img))
        if i % 3 == 0:
            frames_gif.append(img.resize((640, 360)))
    writer.close()
    pl.close()
    out_gif = gif or path.with_suffix(".gif")
    try:   # ffmpeg's palette keeps the GIF near 2 MB; PIL's quantizer makes it 3-4 times larger
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf",
                        "fps=8,scale=560:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];"
                        "[s1][p]paletteuse=dither=bayer:bayer_scale=4", str(out_gif)], check=True)
    except (OSError, subprocess.CalledProcessError):
        frames_gif[0].save(out_gif, save_all=True, append_images=frames_gif[1:], duration=100, loop=0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--only", choices=["heater", "stage", "joint", "views", "p1", "cutaway"], action="append")
    ap.add_argument("--ortho", type=Path, help="also save the bare orthographic views here (fidelity overlay)")
    ap.add_argument("--turntable", type=Path, help="write the turntable MP4 here (and a GIF next to it)")
    a = ap.parse_args()
    (a.out / "out").mkdir(parents=True, exist_ok=True)
    todo = a.only or ["heater", "stage", "joint", "views", "p1", "cutaway"]
    if "heater" in todo:
        render_heater(a.out)
    if "stage" in todo:
        render_stage(a.out)
    if "joint" in todo:
        render_joint(a.out)
    if "views" in todo:
        render_views(a.out, a.ortho)
        render_views(a.out, None, "photo-2000")
    if "p1" in todo:
        render_p1view(a.out)
    if "cutaway" in todo:
        render_cutaway(a.out)
    if a.turntable:
        turntable(a.turntable, gif=a.out / "out" / "turntable.gif")
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
