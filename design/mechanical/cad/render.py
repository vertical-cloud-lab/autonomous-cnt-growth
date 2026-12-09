"""Renders for the mechanical-testing module (imported by model.py --render; needs xvfb-run).

Stills: overview, in-situ hot-end cutaway, in-situ cold-end cutaway, at-line station. Animation:
the forest growing against the in-situ punch with the reeds vibrating (motion exaggerated), an
at-line compression and oscillation, and the robot transfer along the corridor that model.py
checks. Every frame is tagged as a render of a concept, not a photo.
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import numpy as np

CUT = {"reactor_tube", "reactor_furnace", "reactor_end_cap", "probe_sheath", "probe_spider",
       "probe_heat_shield", "probe_bellows"}
TAG = "Render of a concept (round 2, KF40), not a photo; bought parts are envelopes"


def _meshes(build, p, config, tmp: Path):
    import cadquery as cq
    import pyvista as pv
    parts = build(p, config)
    meshes = {}
    for n, d in parts.items():
        f = tmp / f"{config}_{n}.stl"
        cq.exporters.export(d["shape"], str(f), tolerance=0.01, angularTolerance=0.1)
        meshes[n] = pv.read(str(f))
    return parts, meshes


def _plot(parts, meshes, cam, size, labels=None, cut=False, override=None, hide=()):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for n, d in parts.items():
        if n in hide:
            continue
        m = (override or {}).get(n, meshes[n])
        if m is None:
            continue
        if cut and n in CUT:
            m = m.clip(normal=(0, 1, 0), origin=(0, 0, 0), invert=False)
            if m.n_points == 0:
                continue
        op = d["opacity"] if not (cut and n in CUT and n != "reactor_furnace") else max(d["opacity"], 0.6)
        pl.add_mesh(m, color=d["color"], opacity=op, smooth_shading=True, split_sharp_edges=True)
    if labels:
        pts = np.array([xyz for xyz, _ in labels], dtype=float)
        pl.add_point_labels(pts, [t for _, t in labels], font_size=max(11, size[1] // 70), point_size=6,
                            point_color="#c0392b", shape_opacity=0.75, always_visible=True,
                            show_points=True, margin=2)
    pl.camera_position = cam
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def _caption(img, lines):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img)
    W, H = im.size
    f = ImageFont.load_default(size=max(13, H // 42))
    dr = ImageDraw.Draw(im)
    y = H - (len(lines) * (H // 34)) - 8
    for ln in lines:
        dr.text((16, y), ln, fill=(40, 40, 40), font=f)
        y += H // 34
    return np.asarray(im)


def render_all(build, p, out: Path) -> list[str]:
    import imageio.v2 as imageio
    import pyvista as pv
    tmp = Path(tempfile.mkdtemp(prefix="mech-render-"))
    parts, meshes = _meshes(build, p, "retracted", tmp)
    bb = {n: d["shape"].val().BoundingBox() for n, d in parts.items()}
    c = lambda n: ((bb[n].xmin + bb[n].xmax) / 2, (bb[n].ymin + bb[n].ymax) / 2, (bb[n].zmin + bb[n].zmax) / 2)
    top = lambda n: ((bb[n].xmin + bb[n].xmax) / 2, (bb[n].ymin + bb[n].ymax) / 2, bb[n].zmax)
    ox, oy, oz = p.atline_at
    written = []

    # 1. overview
    lab = [(top("reactor_furnace"), "growth reactor (placeholder, growth child)"),
           (c("probe_bellows"), "in-situ probe: bellows feedthrough"),
           (top("probe_stage"), "probe stage"),
           (top("atline_column"), "at-line test station"),
           (top("reed_sensor"), "reed readout (laser)")]
    img = _plot(parts, meshes, [(-250, -1650, 950), (230, -180, -20), (0, 0, 1)], (1600, 900), lab)
    imageio.imwrite(out / "overview.png", _caption(img, [TAG]))
    written.append("overview.png")

    # 2. in-situ hot end, cutaway at y = 0
    lab = [(c("forest_insitu"), "forest (1 mm)"), (c("probe_tip"), "1 mm flat punch"),
           (c("probe_pushrod"), "quartz pushrod"), ((-10, 12, 8), "quartz reference sheath and sample cup"),
           (c("reed_active"), "foil reed with forest patch"), (c("reed_reference"), "reference reed"),
           (c("substrate_insitu"), "substrate")]
    cam = [(22, -80, 38), (-12, 0, -2), (0, 0, 1)]
    img = _plot(parts, meshes, cam, (1600, 900), lab, cut=True)
    imageio.imwrite(out / "insitu_hot_end.png", _caption(img, ["In-situ probe, hot end, cut at the tube axis", TAG]))
    written.append("insitu_hot_end.png")

    # 3. in-situ cold end
    lab = [(c("probe_load_cell"), "load cell (inside the gas, cold end)"), (c("probe_spider"), "sheath mount"),
           (c("probe_heat_shield"), "radiation shield"), (c("probe_bellows"), "bellows feedthrough (KF40)"),
           (c("probe_feedthrough"), "electrical feedthrough (load cell, thermocouple)"),
           (c("probe_kf_tee"), "KF40 tee"),
           (top("probe_stage"), "stage outside the gas"), (c("reactor_end_cap"), "end cap (placeholder)")]
    cam = [(520, -700, 300), (560, 0, -10), (0, 0, 1)]
    img = _plot(parts, meshes, cam, (1600, 900), lab, cut=True)
    imageio.imwrite(out / "insitu_cold_end.png", _caption(img, ["In-situ probe, cold end, cut at the tube axis", TAG]))
    written.append("insitu_cold_end.png")

    # 4. at-line station
    lab = [(c("atline_z_stage"), "Z stage"), (c("atline_load_cell_1n"), "load cell"), (c("atline_piezo"), "piezo"),
           (c("atline_lens"), "telecentric lens"), (c("atline_backlight"), "backlight"),
           (c("atline_laser_sensor"), "displacement sensor"), (c("specimen_carrier"), "carrier on kinematic mount"),
           (top("bend_fixture"), "four-point bend fixture"), (c("atline_punch"), "flat punch")]
    cam = [(ox - 330, oy - 420, oz + 260), (ox + 10, oy, oz + 60), (0, 0, 1)]
    not_atline = {n for n, d in parts.items() if d["group"] != "atline"}
    img = _plot(parts, meshes, cam, (1600, 900), lab, hide=not_atline)
    imageio.imwrite(out / "atline_station.png", _caption(img, ["At-line test station beside the reactor", TAG]))
    written.append("atline_station.png")

    # 5. animation
    frames = []
    size = (960, 540)
    sub_top = bb["substrate_insitu"].xmax
    f2 = p.forest_side / 2
    full_top = bb["forest_insitu"].xmax
    cl_x0 = bb["reed_clamp"].xmin
    reed_names = ("reed_active", "reed_reference", "forest_reed")
    cam1 = [(22, -80, 38), (-12, 0, -2), (0, 0, 1)]
    probe_moving = [n for n, d in parts.items() if d.get("moves") == "probe"]
    for i in range(48):
        s = i / 47
        h = 0.1 + 0.9 * s
        top_x = sub_top + h
        ov = {"forest_insitu": pv.Box((sub_top, top_x, -f2, f2, -f2, f2))}
        shift = top_x - (full_top + p.tip_gap)          # punch rides on the forest top
        for n in probe_moving:
            ov[n] = meshes[n].translate((shift, 0, 0), inplace=False)
        th = 6.0 * math.sin(2 * math.pi * 2.5 * s * 4)
        for n in reed_names:
            m = meshes[n]
            if n == "forest_reed":
                rb = bb[n]
                m = pv.Box((rb.xmin, rb.xmax, rb.ymin, rb.ymax, rb.zmin, rb.zmin + 0.05 + 0.45 * s))
            if n != "reed_reference":
                m = m.rotate_y(th, point=(cl_x0, 0, -3), inplace=False)
            else:
                m = m.rotate_y(th * 0.9, point=(cl_x0, 0, -3), inplace=False)
            ov[n] = m
        img = _plot(parts, meshes, cam1, size, cut=True, override=ov)
        frames.append(_caption(img, [f"In-situ: forest grows against a force-controlled punch ({h:.2f} mm); reeds vibrate (exaggerated)", TAG]))
    at_moving = [n for n, d in parts.items() if d.get("moves") == "atline"]
    robot = [n for n, d in parts.items() if d.get("moves") == "robot"]
    pb = bb["forest_atline"]
    cam2 = [(ox - 70, oy - 95, oz + 75), (ox, oy, oz + 50), (0, 0, 1)]
    for i in range(48):
        if i < 16:
            dz, hh, msg = -p.atline_gap * i / 15, p.pillar_h, "approach"
        elif i < 28:
            k = (i - 16) / 11
            dz, hh, msg = -p.atline_gap - p.atline_squash * k, p.pillar_h - p.atline_squash * k, "compress 50 %"
        elif i < 40:
            a = 0.12 * math.sin(2 * math.pi * (i - 28) / 6)
            dz, hh, msg = -p.atline_gap - p.atline_squash + a, p.pillar_h - p.atline_squash + a, "oscillate (exaggerated)"
        else:
            k = (i - 40) / 7
            dz = (-p.atline_gap - p.atline_squash) * (1 - k) + p.atline_park * k
            hh, msg = p.pillar_h - p.atline_squash * (1 - k) * 0.4, "retract and park"
        ov = {n: meshes[n].translate((0, 0, dz), inplace=False) for n in at_moving}
        ov["forest_atline"] = pv.Box((pb.xmin, pb.xmax, pb.ymin, pb.ymax, pb.zmin, pb.zmin + hh))
        img = _plot(parts, meshes, cam2, size, override=ov, hide=not_atline)
        frames.append(_caption(img, [f"At-line: flat-punch test, {msg}", TAG]))
    cam3 = [(ox - 330, oy - 420, oz + 260), (ox + 10, oy - 60, oz + 50), (0, 0, 1)]
    for i in range(48):
        k = i / 47
        lift = p.robot_lift * min(1.0, k * 4)
        slide = -p.robot_reach * max(0.0, (k - 0.25) / 0.75)
        ov = {n: meshes[n].translate((0, 0, p.atline_park), inplace=False) for n in at_moving}
        for n in robot:
            ov[n] = meshes[n].translate((0, slide, lift), inplace=False)
        ov["forest_atline"] = ov["forest_atline"]
        img = _plot(parts, meshes, cam3, size, override=ov, hide=not_atline)
        frames.append(_caption(img, ["Robot transfer: carrier lifts 3 mm, leaves along the checked corridor (gripper not drawn)", TAG]))
    with imageio.get_writer(out / "animation.mp4", fps=12, codec="libx264", quality=7) as w:
        for fr in frames:
            w.append_data(fr)
    written.append("animation.mp4")
    small = [np.asarray(__import__("PIL.Image", fromlist=["Image"]).fromarray(fr).resize((640, 360)))
             for fr in frames[::2]]
    imageio.mimsave(out / "animation.gif", small, duration=160, loop=0)
    written.append("animation.gif")
    return written
