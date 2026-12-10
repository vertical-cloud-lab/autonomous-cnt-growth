"""Renders for the mechanical-testing module (imported by model.py --render; needs xvfb-run).

Stills: overview, in-situ hot-end cutaway, in-situ cold end (KF chain, bellows, DRV225), the load
cell inside the KF50 tee (cutaway), at-line station. Animation: the forest growing against the
in-situ punch with the reeds vibrating (motion exaggerated), an at-line compression and oscillation,
and the robot transfer along the corridor that model.py checks. Turntable: the in-situ cold end and
the at-line station. Every frame says it is a render, not a photo.
"""
from __future__ import annotations

import math
import os
import tempfile
from pathlib import Path

import numpy as np

CUT = {"reactor_tube", "reactor_furnace", "reactor_end_cap", "probe_sheath", "probe_spider",
       "probe_heat_shield", "probe_bellows", "probe_kf_tee", "probe_reducer_reactor", "probe_reducer_bellows",
       "probe_reducer_branch"}
CUT_PREFIX = ("kf_ring_", "kf_oring_", "kf_clamp_")
TAG = "Render, not a photo: revision B, bought parts from cad/library (reconstructed from the makers' drawings)"


def _is_cut(n):
    return n in CUT or n.startswith(CUT_PREFIX)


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


def _plot(parts, meshes, cam, size, labels=None, cut=False, override=None, hide=(), normal=(0, 1, 0)):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for n, d in parts.items():
        if n in hide:
            continue
        m = (override or {}).get(n, meshes[n])
        if m is None:
            continue
        if cut and _is_cut(n):
            m = m.clip(normal=normal, origin=(0, 0, 0), invert=False)
            if m.n_points == 0:
                continue
        op = d["opacity"] if not (cut and _is_cut(n) and n != "reactor_furnace") else max(d["opacity"], 0.6)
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


def render_all(build, p, out: Path, options=None) -> list[str]:
    import imageio.v2 as imageio
    import pyvista as pv
    tmp = Path(tempfile.mkdtemp(prefix="mech-render-"))
    parts, meshes = _meshes(build, p, "retracted", tmp)
    bb = {n: d["shape"].val().BoundingBox() for n, d in parts.items()}
    c = lambda n: ((bb[n].xmin + bb[n].xmax) / 2, (bb[n].ymin + bb[n].ymax) / 2, (bb[n].zmin + bb[n].zmax) / 2)
    top = lambda n: ((bb[n].xmin + bb[n].xmax) / 2, (bb[n].ymin + bb[n].ymax) / 2, bb[n].zmax)
    ox, oy, oz = p.atline_at
    sx, sy, sz = ox + p.x_spec, oy + p.y_spec, oz + p.opt_z      # the at-line forest
    written = []

    # 1. overview
    lab = [(top("reactor_furnace"), "growth reactor (placeholder, growth child)"),
           (c("probe_kf_tee"), "in-situ probe: KF50 tee with the load cell"),
           (top("probe_stage"), "DRV225 actuator"),
           (top("atline_column"), "at-line test station"),
           (top("reed_sensor"), "reed readout (laser)")]
    img = _plot(parts, meshes, [(-150, -1900, 1100), (330, -200, -40), (0, 0, 1)], (1600, 900), lab)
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
    lab = [(top("kf_clamp_j2"), "QF50-200-C clamp, QF50-200-SRV ring"), (c("probe_feedthrough"), "9D-K40 feedthrough"),
           (top("probe_bellows"), "PHTL-K40-1 bellows push-pull"), (top("probe_return_spring"), "1986K22 return spring"),
           (top("probe_stage"), "DRV225 actuator"), (c("probe_air_cable"), "9D air cable"),
           (top("probe_frame"), "frame: collar on the PHTL body, cheeks for the DRV225"),
           (top("kf_clamp_j1"), "QF40-150-C on the end cap's KF40 port"), (c("reactor_end_cap"), "end cap (placeholder)")]
    cam = [(560, -760, 420), (760, -40, -10), (0, 0, 1)]
    img = _plot(parts, meshes, cam, (1600, 900), lab)
    imageio.imwrite(out / "insitu_cold_end.png", _caption(img, ["In-situ probe, cold end: KF chain, bellows, actuator", TAG]))
    written.append("insitu_cold_end.png")

    # 3b. the load cell inside the KF50 tee, cut at z = 0 (looking down)
    lab = [(c("probe_load_cell"), "GSO-100 (1 N) in the tee's branch"), (c("probe_cell_hub"), "hub on the PHTL shaft"),
           (c("probe_cell_plate"), "cell plate"), (c("probe_overload_cartridge"), "overload cartridge"),
           (c("probe_vac_cable"), "PEEK 9D cable"), (c("probe_thermocouple"), "thermocouple plug"),
           (c("probe_reducer_branch"), "QF50XQF40 reducer")]
    cam = [(560, -40, 330), (600, -45, 0), (0, 1, 0)]
    img = _plot(parts, meshes, cam, (1600, 900), lab, cut=True, normal=(0, 0, -1))
    imageio.imwrite(out / "insitu_tee_cell.png", _caption(img, ["In-situ probe: load cell in the KF50 tee, cut at the axis (top view)", TAG]))
    written.append("insitu_tee_cell.png")

    # 4. at-line station
    lab = [(c("atline_z_stage"), "MTS25/M-Z8 stage"), (c("atline_load_cell_1n"), "GSO-100 load cell"),
           (c("atline_piezo"), "PAS005 piezo"), (c("atline_lens"), "63-729 telecentric lens"),
           (c("atline_camera"), "CS165MU/M camera"), (c("atline_backlight"), "M530L4 LED + SM2F32-A"),
           (c("atline_laser_sensor"), "HL-G103-S-J displacement sensor"), (c("specimen_carrier"), "carrier on KB25/M"),
           (top("bend_fixture"), "four-point bend fixture"), (c("atline_base"), "MB3060/M breadboard")]
    cam = [(sx - 260, sy - 560, sz + 330), (sx + 90, sy + 20, sz - 20), (0, 0, 1)]
    not_atline = {n for n, d in parts.items() if d["group"] != "atline"}
    img = _plot(parts, meshes, cam, (1600, 900), lab, hide=not_atline)
    imageio.imwrite(out / "atline_station.png", _caption(img, ["At-line test station beside the reactor", TAG]))
    written.append("atline_station.png")

    # 4b. the custom station beside the commercial options it would replace (BOM M90, M91, qty 0), to scale on
    #     one base plane: a size comparison, not a layout (the room layout is design/integrated's)
    if options:
        import cadquery as cq

        def box(wp):
            return cq.Compound.makeCompound([v for v in wp.vals() if isinstance(v, cq.Shape)]).BoundingBox()

        atl = [n for n, d in parts.items() if d["group"] == "atline"]
        x1, z0 = max(bb[n].xmax for n in atl), min(bb[n].zmin for n in atl)
        yc = (min(bb[n].ymin for n in atl) + max(bb[n].ymax for n in atl)) / 2
        side, sm = {n: parts[n] for n in atl}, {n: meshes[n] for n in atl}
        lab = [(top("atline_column"), "custom at-line station (baseline, about $12k)")]
        names = {"option_nanoindenter": "KLA G200X (M90, option, qty 0)", "option_dma": "TA DMA 850 (M91, option, qty 0)"}
        for n, d in options.items():
            ob = box(d["shape"])
            shp = d["shape"].translate((x1 + 300.0 - ob.xmin, yc - (ob.ymin + ob.ymax) / 2, z0 - ob.zmin))
            f = tmp / f"option_{n}.stl"
            cq.exporters.export(shp, str(f), tolerance=0.05, angularTolerance=0.2)
            side[n], sm[n] = dict(d, shape=shp), pv.read(str(f))
            b2 = box(shp)
            lab.append((((b2.xmin + b2.xmax) / 2, (b2.ymin + b2.ymax) / 2, b2.zmax), names.get(n, n)))
            x1 = b2.xmax
        lo = np.min([m.bounds[0::2] for m in sm.values()], axis=0)
        hi = np.max([m.bounds[1::2] for m in sm.values()], axis=0)
        ctr, span = (lo + hi) / 2, float(np.max(hi - lo))
        aim = (ctr[0], ctr[1], ctr[2] - 0.05 * span)       # aim a little low so the caption clears the bases
        cam = [(ctr[0] - 0.25 * span, ctr[1] - 1.95 * span, ctr[2] + 0.5 * span), aim, (0, 0, 1)]
        img = _plot(side, sm, cam, (1600, 900), lab)
        imageio.imwrite(out / "atline_options.png", _caption(img, [
            "The custom at-line station beside the commercial options it would replace, to scale on one base plane "
            "(not a layout)", "G200X and DMA 850: reconstructions from the makers' renders and video (cad/library/kla, "
            "cad/library/ta-instruments); " + TAG.split(": ", 1)[0]]))
        written.append("atline_options.png")

    if os.environ.get("MECH_STILLS_ONLY"):       # quick look at the stills before the frames
        return written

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
    cam2 = [(sx - 75, sy - 110, sz + 40), (sx, sy, sz + 8), (0, 0, 1)]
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
    cam3 = [(sx - 260, sy - 520, sz + 260), (sx + 20, sy - 60, sz), (0, 0, 1)]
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

    # 6. turntable (for the design-progression video): in-situ cold end, then the at-line station
    frames = []
    insitu = {n for n, d in parts.items() if d["group"] == "insitu" and bb[n].xmin > 380}
    fc = (740.0, -40.0, 0.0)
    for i in range(72):
        a = 2 * math.pi * i / 72
        cam = [(fc[0] + 520 * math.cos(a), fc[1] + 520 * math.sin(a), 260), fc, (0, 0, 1)]
        img = _plot(parts, meshes, cam, size, hide=set(parts) - insitu)
        frames.append(_caption(img, ["In-situ probe cold end: KF50 tee, PHTL-K40-1, DRV225 (library parts)", TAG]))
    for i in range(72):
        a = 2 * math.pi * i / 72 - math.pi / 2
        cam = [(sx + 120 + 600 * math.cos(a), sy + 600 * math.sin(a), sz + 330), (sx + 120, sy, sz), (0, 0, 1)]
        img = _plot(parts, meshes, cam, size, hide=not_atline)
        frames.append(_caption(img, ["At-line station on the MB3060/M (library parts)", TAG]))
    with imageio.get_writer(out / "turntable.mp4", fps=24, codec="libx264", quality=7) as w:
        for fr in frames:
            w.append_data(fr)
    written.append("turntable.mp4")
    return written
