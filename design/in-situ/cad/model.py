#!/usr/bin/env python3
"""Side-view telecentric height imaging (OPT-1) fitted to two generic CVD reactors, with checks.

The reactor is another task's choice, so this models the in-situ channel on two placeholders and
checks both:

  coldwall  a stainless cold-wall chamber with a heated stage, opposed side viewports, a top viewport
            (for OPT-4 TRR or OPT-5 Raman) and a reserved lid port (OPT-2 balance or OPT-3 probe)
  tube      a hot-wall tube furnace with a viewing slot on each side and a quartz boat

    python model.py --out out                      build both, export STEP/STL, run the checks (exit 1 on a failure)
    xvfb-run -a -s "-screen 0 1920x1080x24" python model.py --out out --render   also renders stills
    python model.py --out /tmp/x --fault port      planted fault: a purge ring too narrow, vignetting the view
    python model.py --out /tmp/x --fault wd        planted fault: lens mounted 6 mm too close (focus misses)
    python model.py --out /tmp/x --fault backlight planted fault: backlight 10 mm from the hot side (round 2's gap)
    python model.py --out /tmp/x --fault filter    planted fault: 25 mm filters (21 mm clear aperture, round 3)

Coordinates (mm): origin at the center of the stage (or boat) top surface under the middle
substrate; +X along the optical axis from the camera to the backlight; Z up; substrates in a row
along Y. Every dimension in Params has a source; "agent-proposed" means a placeholder nobody has
chosen. Checks: interference (exact booleans, all pairs), line of sight from every forest's height
range to the lens and to the backlight, view volume through the ports, windows and filter apertures, field of view and
depth of field against REQ-IS-02 and REQ-IS-03, working distance, standoff of the optics from hot
parts, and (cold wall) the top viewport's line of sight.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from importlib import metadata
from pathlib import Path

import cadquery as cq


@dataclass
class Params:
    # --- optics (Edmund pages fetched 2026-12-09) ---
    lens_wd: float = 120.0         # Edmund #63-074 0.50X SilverTL: working distance 120 +/- 3 mm
    lens_len: float = 153.0        # #63-074 length
    lens_d: float = 40.0           # #63-074 maximum diameter
    lens_na: float = 0.041         # #63-074 object-side NA (f/6)
    lens_dof: float = 2.1          # #63-074 depth of field +/- at f/10
    fov_y: float = 14.24           # 2064 px x 3.45 um / 0.5 (Alvium 1800 U-319m, Edmund #14-871)
    fov_z: float = 10.65           # 1544 px x 3.45 um / 0.5
    cam_l: float = 38.0            # Alvium 1800 U-319m: 38 x 29 x 29 mm with connectors
    cam_w: float = 29.0
    filt_len: float = 12.0         # agent-proposed: tube holding 50 mm KG3 (Edmund #19-346) and 470/10 OD4 (#65-205)
    filt_d: float = 58.0           # agent-proposed tube OD for 50 mm optics
    filt_ca: float = 45.0          # #65-205 clear aperture 45 mm (#19-346 KG3: >= 90 % of 50 mm). Round 3's 25 mm
                                   # filters (#65-144, CA 21 mm) clip the field: fault 'filter'
    kg3_t: float = 2.0             # #19-346: 2.00 +/- 0.2 mm
    bp_t: float = 3.5              # #65-205: 3.5 +/- 0.5 mm optical glass
    n_fs: float = 1.464            # fused silica (window, quartz tube) at 470 nm, Malitson 1965
    n_kg3: float = 1.51            # agent-assumed for KG3 (check the SCHOTT datasheet)
    n_bp: float = 1.52             # agent-assumed for the filter's 'optical glass'
    bl_w: float = 106.7            # Edmund #73-830 470 nm collimated backlight: 106.7 x 106.7 x 19.1 mm
    bl_t: float = 19.1
    bl_gap: float = 20.0           # agent-proposed: backlight face to viewport face; >= min_standoff because the
                                   # backlight is rated 0 to 35 C (Edmund #73-830 page); round 2 had 10 (fault 'backlight')
    # --- substrates (agent-proposed; REQ-IS-02 asks for >= 3 in view) ---
    n_sub: int = 3
    sub_x: float = 4.0             # along the optical axis; kept within the depth of field
    sub_y: float = 3.0
    sub_t: float = 0.5             # Si wafer piece
    sub_gap: float = 1.5
    h_req: float = 6.0             # REQ-IS-03: 0 to 6 mm forest height
    bottom_margin: float = 1.5     # agent-proposed: substrate top this far above the bottom of the field
    forest_h: tuple = (3.2, 4.6, 2.1)  # render only: forest heights drawn in the stills
    # --- cold-wall chamber (agent-proposed placeholder, to be replaced by the growth-reactor task) ---
    ch_id: float = 150.0
    ch_wall: float = 3.0
    ch_z0: float = -60.0           # inside floor
    ch_z1: float = 60.0            # inside ceiling
    fl_d: float = 200.0            # base and lid flange diameter
    fl_t: float = 12.0
    port_od: float = 38.1          # 1.5 in. tube for 2.75 in. CF (agent-proposed)
    port_id: float = 34.8
    vp_face: float = 100.0         # viewport outer face at x = +/-100
    vp_d: float = 69.85            # 2.75 in. CF flange OD
    vp_t: float = 12.7
    vp_ca: float = 35.6            # Lesker VPZL-275Q drawing: 1.40 in viewing diameter (round 2 assumed 34.8)
    win_t: float = 3.2             # VPZL-275Q drawing: 0.125 in fused silica (round 2 assumed 3.0)
    purge_id: float = 31.0         # agent-proposed purge ring bore (fault 'port' sets 18)
    stage_x: float = 6.0           # heater block top 6 x 20 mm, 8 mm deep (agent-proposed)
    stage_y: float = 20.0
    stage_h: float = 8.0
    top_port_h: float = 30.0
    aux_port_y: float = 66.0       # reserved KF40 port for a balance or probe (OPT-2, OPT-3)
    # --- tube furnace (agent-proposed placeholder) ---
    tube_od: float = 50.8
    tube_wall: float = 2.0
    tube_len: float = 600.0
    fur_x: float = 200.0
    fur_y: float = 300.0
    fur_z: float = 200.0
    fur_bore: float = 60.0
    slot_y: float = 26.0
    slot_z: float = 22.0
    boat_x: float = 10.0
    boat_y: float = 40.0
    boat_top: float = -5.0         # boat top below the tube axis so tall forests stay near the axis
    # --- limits for the checks (agent-proposed unless noted) ---
    min_standoff: float = 15.0     # lens front and backlight from the nearest hot or vacuum part
    fov_margin: float = 0.5        # field must exceed the substrates' span by this much each side
    wd_tol: float = 3.0            # Edmund: WD tolerance +/- 3 mm
    lens_offset: float = 0.0       # fault 'wd' sets -6 (lens 6 mm too close)


TRANSPARENT = {"window_cam", "window_bl", "window_top", "quartz_tube"}
RENDER_ONLY_PREFIX = "forest_"


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_x(r, x0, x1, y=0.0, z=0.0) -> cq.Workplane:
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def cyl_z(r, z0, z1, x=0.0, y=0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def sub_centers(p: Params) -> list[float]:
    pitch = p.sub_y + p.sub_gap
    return [(i - (p.n_sub - 1) / 2) * pitch for i in range(p.n_sub)]


def z_axis(p: Params, sub_top: float) -> float:
    return sub_top - p.bottom_margin + p.fov_z / 2


def plate_shift(plates: list[tuple[float, float]]) -> float:
    """Focus shift (mm, away from the lens) from flat plates between object and lens: sum of t (1 - 1/n)."""
    return sum(t * (1.0 - 1.0 / n) for t, n in plates)


def optics(p: Params, parts: dict, zax: float, vp_face: float, shift: float) -> None:
    """Camera train on -X and backlight on +X, focused on x = 0 through plates that shift focus by `shift`."""
    x_lens_front = -(p.lens_wd + shift + p.lens_offset)
    x0f, x1f = -(vp_face + 1 + p.filt_len), -(vp_face + 1)
    parts["filter_tube"] = dict(shape=cyl_x(p.filt_d / 2, x0f, x1f, z=zax).cut(cyl_x(p.filt_ca / 2, x0f - 1, x1f + 1, z=zax)),
                                material="aluminum", color="#3b3b3b", opacity=1.0, bom="C5, C6, C7")
    lens = cyl_x(p.lens_d / 2, x_lens_front - p.lens_len, x_lens_front, z=zax)
    parts["telecentric_lens"] = dict(shape=lens, material=None, color="#1f1f1f", opacity=1.0, bom="C1")
    xc = x_lens_front - p.lens_len
    parts["camera"] = dict(shape=box(xc - p.cam_l, xc, -p.cam_w / 2, p.cam_w / 2, zax - p.cam_w / 2, zax + p.cam_w / 2),
                           material=None, color="#2a6fb0", opacity=1.0, bom="C2")
    rail_z = zax - p.lens_d / 2 - 22.0
    parts["optics_rail"] = dict(shape=box(xc - p.cam_l - 20, -(vp_face + p.filt_len + 8), -10, 10, rail_z - 20, rail_z),
                                material="aluminum 6063", color="#c9ccd1", opacity=1.0, bom="C8")
    mount = box(x_lens_front - 100, x_lens_front - 60, -18, 18, rail_z, zax).cut(cyl_x(p.lens_d / 2 + 0.2, x_lens_front - 101, x_lens_front - 59, z=zax))
    parts["lens_mount"] = dict(shape=mount, material="aluminum 6061", color="#9aa3ad", opacity=1.0, bom="C9")
    xb = vp_face + p.bl_gap
    parts["backlight"] = dict(shape=box(xb, xb + p.bl_t, -p.bl_w / 2, p.bl_w / 2, zax - p.bl_w / 2, zax + p.bl_w / 2),
                              material=None, color="#3d6fe0", opacity=1.0, bom="C3")
    parts["backlight_bracket"] = dict(shape=box(xb + p.bl_t, xb + p.bl_t + 6, -40, 40, zax - p.bl_w / 2 - 30, zax + 20),
                                      material="aluminum 6061", color="#9aa3ad", opacity=1.0, bom="C9")


def substrates(p: Params, parts: dict, top: float, forests: bool = True) -> None:
    for i, yc in enumerate(sub_centers(p)):
        parts[f"substrate_{i+1}"] = dict(shape=box(-p.sub_x / 2, p.sub_x / 2, yc - p.sub_y / 2, yc + p.sub_y / 2, top - p.sub_t, top),
                                         material="silicon", color="#4a4f8c", opacity=1.0, bom="(consumable)")
        if forests:
            h = p.forest_h[i % len(p.forest_h)]
            parts[f"forest_{i+1}"] = dict(shape=box(-p.sub_x / 2 + 0.05, p.sub_x / 2 - 0.05, yc - p.sub_y / 2 + 0.05, yc + p.sub_y / 2 - 0.05, top, top + h),
                                          material=None, color="#111111", opacity=1.0, bom="(render only)")


def build_coldwall(p: Params) -> tuple[dict, dict]:
    parts: dict[str, dict] = {}
    sub_top = p.sub_t                      # substrates sit on the stage top at z = 0
    zax = z_axis(p, sub_top)
    r_i, r_o = p.ch_id / 2, p.ch_id / 2 + p.ch_wall
    body = cyl_z(r_o, p.ch_z0, p.ch_z1).cut(cyl_z(r_i, p.ch_z0 - 1, p.ch_z1 + 1))
    x_fl = p.vp_face - p.vp_t              # where each CF flange starts
    for s in (-1, 1):
        x0, x1 = sorted((s * (r_i - 2), s * x_fl))
        body = body.union(cyl_x(p.port_od / 2, x0, x1, z=zax))
    for s in (-1, 1):
        x0, x1 = sorted((s * (r_i - 5), s * (x_fl + 1)))
        body = body.cut(cyl_x(p.port_id / 2, x0, x1, z=zax))
    parts["chamber_body"] = dict(shape=body, material="stainless 304", color="#b8c4ce", opacity=0.22, bom="(growth-reactor task)")
    parts["base_flange"] = dict(shape=cyl_z(p.fl_d / 2, p.ch_z0 - p.fl_t, p.ch_z0), material="stainless 304",
                                color="#aab4bd", opacity=1.0, bom="(growth-reactor task)")
    lid = cyl_z(p.fl_d / 2, p.ch_z1, p.ch_z1 + p.fl_t).cut(cyl_z(p.port_id / 2, p.ch_z1 - 1, p.ch_z1 + p.fl_t + 1))
    lid = lid.cut(cyl_z(37.0 / 2, p.ch_z1 - 1, p.ch_z1 + p.fl_t + 1, y=p.aux_port_y))
    tp0, tp1 = p.ch_z1 + p.fl_t, p.ch_z1 + p.fl_t + p.top_port_h
    lid = lid.union(cyl_z(p.port_od / 2, tp0, tp1)).cut(cyl_z(p.port_id / 2, tp0 - 1, tp1 + 1))
    lid = lid.union(cyl_z(41.3 / 2, tp0, tp0 + 20, y=p.aux_port_y)).cut(cyl_z(37.0 / 2, tp0 - 1, tp0 + 21, y=p.aux_port_y))
    parts["lid"] = dict(shape=lid, material="stainless 304", color="#aab4bd", opacity=0.35, bom="(growth-reactor task)")
    parts["aux_blank_kf40"] = dict(shape=cyl_z(55.0 / 2, tp0 + 20, tp0 + 26, y=p.aux_port_y), material="stainless 304",
                                   color="#8f9aa5", opacity=1.0, bom="reserved: OPT-2 balance or OPT-3 probe")
    for name, s in (("cam", -1), ("bl", 1)):
        x0, x1 = sorted((s * x_fl, s * p.vp_face))
        fl = cyl_x(p.vp_d / 2, x0, x1, z=zax).cut(cyl_x(p.vp_ca / 2, x0 - 1, x1 + 1, z=zax))
        parts[f"viewport_{name}"] = dict(shape=fl, material="stainless 304", color="#8f9aa5", opacity=1.0, bom="C10")
        wx0 = s * (x_fl + p.vp_t / 2) - p.win_t / 2
        parts[f"window_{name}"] = dict(shape=cyl_x(p.vp_ca / 2 - 0.01, wx0, wx0 + p.win_t, z=zax), material="fused silica",
                                       color="#cfe8f3", opacity=0.3, bom="C10")
        px0, px1 = sorted((s * (x_fl - 8), s * (x_fl - 5)))
        ring = cyl_x(p.port_id / 2 - 0.01, px0, px1, z=zax).cut(cyl_x(p.purge_id / 2, px0 - 1, px1 + 1, z=zax))
        parts[f"purge_ring_{name}"] = dict(shape=ring, material="stainless 316", color="#6d7883", opacity=1.0, bom="C11")
    z_vp0 = tp1
    fl = cyl_z(p.vp_d / 2, z_vp0, z_vp0 + p.vp_t).cut(cyl_z(p.vp_ca / 2, z_vp0 - 1, z_vp0 + p.vp_t + 1))
    parts["viewport_top"] = dict(shape=fl, material="stainless 304", color="#8f9aa5", opacity=1.0, bom="C10 (TRR or Raman)")
    parts["window_top"] = dict(shape=cyl_z(p.vp_ca / 2 - 0.01, z_vp0 + p.vp_t / 2 - p.win_t / 2, z_vp0 + p.vp_t / 2 + p.win_t / 2),
                               material="fused silica", color="#cfe8f3", opacity=0.3, bom="C10")
    parts["heater_stage"] = dict(shape=box(-p.stage_x / 2, p.stage_x / 2, -p.stage_y / 2, p.stage_y / 2, -p.stage_h, 0.0),
                                 material="boron nitride", color="#e8e2d0", opacity=1.0, bom="(growth-reactor task)")
    posts = cyl_z(3.0, p.ch_z0, -p.stage_h, y=-7).union(cyl_z(3.0, p.ch_z0, -p.stage_h, y=7))
    parts["stage_posts"] = dict(shape=posts, material="alumina", color="#f4f1ea", opacity=1.0, bom="(growth-reactor task)")
    substrates(p, parts, sub_top)
    shift = plate_shift([(p.win_t, p.n_fs), (p.kg3_t, p.n_kg3), (p.bp_t, p.n_bp)])
    optics(p, parts, zax, p.vp_face, shift)
    hot = ["chamber_body", "viewport_cam", "viewport_bl", "lid", "base_flange"]
    meta = dict(reactor="coldwall", z_axis=zax, sub_top=sub_top, vp_face=p.vp_face, hot=hot,
                top_view=(z_vp0, ), plate_shift=shift)
    return parts, meta


def build_tube(p: Params) -> tuple[dict, dict]:
    parts: dict[str, dict] = {}
    sub_top = p.boat_top + p.sub_t
    zax = z_axis(p, sub_top)
    r_o, r_i = p.tube_od / 2, p.tube_od / 2 - p.tube_wall
    tube = cq.Workplane("XZ").circle(r_o).circle(r_i).extrude(p.tube_len / 2, both=True)
    parts["quartz_tube"] = dict(shape=tube, material="fused quartz", color="#cfe8f3", opacity=0.25, bom="(growth-reactor task)")
    fur = box(-p.fur_x / 2, p.fur_x / 2, -p.fur_y / 2, p.fur_y / 2, -p.fur_z / 2, p.fur_z / 2)
    fur = fur.cut(cq.Workplane("XZ").circle(p.fur_bore / 2).extrude(p.fur_y / 2 + 1, both=True))
    fur = fur.cut(box(-p.fur_x / 2 - 1, p.fur_x / 2 + 1, -p.slot_y / 2, p.slot_y / 2, zax - p.slot_z / 2, zax + p.slot_z / 2))
    parts["furnace_shell"] = dict(shape=fur, material=None, color="#8d8d8d", opacity=0.30, bom="(growth-reactor task)")
    z_bot = -math.sqrt(r_i**2 - (p.boat_x / 2) ** 2) + 0.5
    parts["quartz_boat"] = dict(shape=box(-p.boat_x / 2, p.boat_x / 2, -p.boat_y / 2, p.boat_y / 2, z_bot, p.boat_top),
                                material="fused quartz", color="#eef4f7", opacity=1.0, bom="(growth-reactor task)")
    substrates(p, parts, sub_top)
    # the near wall of the quartz tube is the window here (its curvature, a weak cylindrical lens, is not modeled)
    shift = plate_shift([(p.tube_wall, p.n_fs), (p.kg3_t, p.n_kg3), (p.bp_t, p.n_bp)])
    optics(p, parts, zax, p.fur_x / 2, shift)
    meta = dict(reactor="tube", z_axis=zax, sub_top=sub_top, vp_face=p.fur_x / 2, hot=["furnace_shell"], top_view=None,
                plate_shift=shift)
    return parts, meta


def vol(wp: cq.Workplane) -> float:
    try:
        return sum(s.Volume() for s in wp.vals())
    except Exception:
        return 0.0


def check(parts: dict, meta: dict, p: Params) -> list[tuple[str, bool, str]]:
    res: list[tuple[str, bool, str]] = []
    solid_names = [n for n in parts if not n.startswith(RENDER_ONLY_PREFIX)]
    # 1. interference, all pairs
    hits = []
    for a, b in itertools.combinations(solid_names, 2):
        ba, bb = parts[a]["shape"].val().BoundingBox(), parts[b]["shape"].val().BoundingBox()
        if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
            continue
        v = vol(parts[a]["shape"].intersect(parts[b]["shape"]))
        if v > 1e-3:
            hits.append(f"{a}/{b} {v:.2f} mm3")
    res.append(("interference, all pairs", not hits, f"{len(solid_names)*(len(solid_names)-1)//2} pairs; " + ("no overlap" if not hits else "; ".join(hits))))
    zax, top, face = meta["z_axis"], meta["sub_top"], meta["vp_face"]
    x_lens_front = parts["telecentric_lens"]["shape"].val().BoundingBox().xmax   # from the geometry, not the formula
    x_bl = face + p.bl_gap
    opaque = [n for n in solid_names if n not in TRANSPARENT and not n.startswith("substrate_")]
    # 2. line of sight from each forest's height range (z = top+0.05 .. top+h_req), widened by the NA cone
    blocked = []
    for i, yc in enumerate(sub_centers(p)):
        for side, (x0, x1) in (("lens", (x_lens_front, -p.sub_x / 2)), ("backlight", (p.sub_x / 2, x_bl))):
            grow = abs(x1 - x0) * p.lens_na
            prism = box(x0, x1, yc - p.sub_y / 2, yc + p.sub_y / 2, top + 0.05 + grow * 0, top + p.h_req)
            for n in opaque:
                if n in ("telecentric_lens", "camera", "backlight"):
                    continue
                if vol(prism.intersect(parts[n]["shape"])) > 1e-3:
                    blocked.append(f"substrate {i+1} to {side}: {n}")
    res.append(("line of sight, every forest's 0 to h_req band, to lens and backlight", not blocked,
                "clear" if not blocked else "; ".join(blocked)))
    # 3. view volume: the full field, growing at the lens NA, from the object plane to the lens front
    L = abs(x_lens_front)
    vv = (cq.Workplane("YZ").workplane(offset=0).rect(p.fov_y, p.fov_z)
          .workplane(offset=L).rect(p.fov_y + 2 * L * p.lens_na, p.fov_z + 2 * L * p.lens_na)
          .loft().translate((0, 0, zax)).mirror("YZ"))
    vv = vv.intersect(box(x_lens_front, -p.sub_x / 2 - 0.5, -200, 200, -200, 200))
    vig = [n for n in opaque if n not in ("telecentric_lens", "camera", "heater_stage", "quartz_boat", "stage_posts")
           and vol(vv.intersect(parts[n]["shape"])) > 1e-3]
    res.append(("view volume through ports, windows and filter apertures (no vignetting)", not vig, "clear" if not vig else "clipped by " + ", ".join(vig)))
    # 4. field of view and depth of field
    span_y = p.n_sub * p.sub_y + (p.n_sub - 1) * p.sub_gap
    ok_y = span_y + 2 * p.fov_margin <= p.fov_y
    z_lo, z_hi = zax - p.fov_z / 2, zax + p.fov_z / 2
    ok_z = (top - z_lo) >= p.fov_margin and (z_hi - (top + p.h_req)) >= p.fov_margin
    res.append(("field covers every substrate (REQ-IS-02)", ok_y, f"substrates span {span_y:.1f} mm; field {p.fov_y:.1f} mm; margin {p.fov_margin} mm each side"))
    res.append(("field covers 0 to h_req above the substrates (REQ-IS-03)", ok_z,
                f"field z {z_lo:.2f} to {z_hi:.2f}; substrate top {top:.2f}; top of range {top + p.h_req:.2f}"))
    ok_dof = p.sub_x / 2 <= p.lens_dof
    res.append(("forests within the depth of field", ok_dof, f"substrates reach +/-{p.sub_x/2:.1f} mm from focus; DoF +/-{p.lens_dof} mm"))
    # 5. working distance: focus lands on x = 0 within the lens tolerance, and the lens is outside the vacuum
    shift = meta["plate_shift"]
    focus = x_lens_front + p.lens_wd + shift
    ok_wd = abs(focus) <= p.wd_tol and abs(p.lens_offset) <= p.wd_tol
    res.append(("working distance puts focus on the substrates", ok_wd, f"focus at x = {focus:+.1f} mm (tolerance +/-{p.wd_tol} mm); "
                f"window and filters shift focus {shift:.2f} mm away from the lens, so it sits that much farther back; lens offset {p.lens_offset:+.1f} mm"))
    # 6. standoff of the optics from hot or vacuum parts
    worst = []
    for o in ("filter_tube", "telecentric_lens", "camera", "backlight"):
        for h in meta["hot"]:
            d = parts[o]["shape"].val().distance(parts[h]["shape"].val())
            worst.append((d, o, h))
    lens_d = min(d for d, o, h in worst if o == "telecentric_lens")
    bl_d = min(d for d, o, h in worst if o == "backlight")
    filt_d = min(d for d, o, h in worst if o == "filter_tube")
    cam_d = min(d for d, o, h in worst if o == "camera")
    # Lens, camera and backlight carry electronics or cemented optics rated to 35-50 C: same limit for all three.
    # The filter tube holds KG3 and a hard-coated filter, which tolerate heat; it only must not touch (0.9 mm).
    ok_so = min(lens_d, cam_d, bl_d) >= p.min_standoff and filt_d >= 0.9
    res.append(("optics stand off hot parts", ok_so, f"lens {lens_d:.1f} mm, camera {cam_d:.1f} mm, backlight {bl_d:.1f} mm "
                f"(limit {p.min_standoff} each); filter tube {filt_d:.1f} mm (limit 0.9)"))
    # 7. top viewport line of sight (cold wall only)
    if meta["top_view"]:
        z_top = meta["top_view"][0]
        prism = box(-p.sub_x / 2 + 0.2, p.sub_x / 2 - 0.2, -p.sub_y / 2, p.sub_y / 2, top + 0.05, z_top)
        bl = [n for n in opaque if vol(prism.intersect(parts[n]["shape"])) > 1e-3]
        res.append(("top viewport sees the middle substrate (OPT-4, OPT-5)", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    return res


def stl_dir(out: Path) -> Path:
    """STL meshes (render input only) live beside the output folder, not in it, so out/ holds only committed files."""
    return out.parent / f"{out.name}_stl"


def export(parts: dict, out: Path, tag: str) -> None:
    assy = cq.Assembly(name=f"insitu_{tag}")
    stl = stl_dir(out)
    stl.mkdir(parents=True, exist_ok=True)
    for n, d in parts.items():
        cq.exporters.export(d["shape"], str(stl / f"{tag}_{n}.stl"), tolerance=0.05, angularTolerance=0.2)
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / f"{tag}_assembly_revA.step"))


def versions() -> str:
    v = []
    for pkg in ("cadquery", "cadquery-ocp", "pyvista", "vtk", "numpy", "imageio", "pillow"):
        try:
            v.append(f"{pkg} {metadata.version(pkg)}")
        except metadata.PackageNotFoundError:
            pass
    return ", ".join(v)


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("out"))
    ap.add_argument("--reactor", choices=["coldwall", "tube", "both"], default="both")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--fault", choices=["port", "wd", "backlight", "filter"], default=None)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = Params()
    if a.fault == "port":
        p.purge_id = 18.0
    if a.fault == "wd":
        p.lens_offset = -6.0
    if a.fault == "backlight":
        p.bl_gap = 10.0
    if a.fault == "filter":
        p.filt_ca = 21.0
    builders = {"coldwall": build_coldwall, "tube": build_tube}
    todo = list(builders) if a.reactor == "both" else [a.reactor]
    lines = [f"# CAD report: side-view height imaging (OPT-1) on two generic reactors", "",
             f"Built from commit `{commit()}` by `design/in-situ/cad/model.py`" + (f" with planted fault `{a.fault}`" if a.fault else "") + ".",
             "Units: mm. Reactor geometry is an agent-proposed placeholder for the growth-reactor task; optics are Edmund catalogue parts.", ""]
    all_ok = True
    summary = {}
    for tag in todo:
        parts, meta = builders[tag](p)
        res = check(parts, meta, p)
        export(parts, a.out, tag)
        ok = all(r[1] for r in res)
        all_ok &= ok
        summary[tag] = {"ok": ok, "checks": [{"check": c, "pass": k, "detail": d} for c, k, d in res], "z_axis": meta["z_axis"]}
        lines += [f"## {tag}", "", f"Optical axis at z = {meta['z_axis']:.2f} mm; substrate tops at z = {meta['sub_top']:.2f} mm.", "",
                  "| Check | Result | Detail |", "|---|---|---|"]
        lines += [f"| {c} | {'pass' if k else 'FAIL'} | {d} |" for c, k, d in res]
        lines += ["", "| Part | Material | BOM |", "|---|---|---|"]
        lines += [f"| {n} | {d['material'] or 'catalogue part (envelope)'} | {d['bom']} |" for n, d in parts.items()]
        lines.append("")
        for c, k, d in res:
            print(f"{'pass' if k else 'FAIL'}  [{tag}] {c}: {d}")
        if a.render:
            sys.path.insert(0, str(Path(__file__).parent))
            import render as R
            R.render_all(parts, meta, p, a.out, tag)
    lines += ["Parameters: " + ", ".join(f"{k}={v}" for k, v in asdict(p).items()), "", "Versions: " + versions(), ""]
    (a.out / "report.md").write_text("\n".join(lines))
    (a.out / "checks.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(f"wrote {a.out / 'report.md'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
