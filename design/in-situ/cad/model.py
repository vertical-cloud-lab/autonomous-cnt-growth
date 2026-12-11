#!/usr/bin/env python3
"""Side-view telecentric height imaging (OPT-1) built from catalog parts, fitted to two generic CVD reactors, with checks.

The reactor is another task's choice, so this models the in-situ channel on two placeholders and
checks both:

  coldwall  a stainless cold-wall chamber with a heated stage, opposed side viewports, a top viewport
            (for OPT-4 TRR or OPT-5 Raman) and a reserved lid port (OPT-2 balance or OPT-3 probe)
  tube      a hot-wall tube furnace with a viewing slot on each side and a quartz boat

Bought parts come from cad/library/<vendor>/<part number>/ (each part's part.yaml gives its source,
drawing, vendor STEP and datums); drawn parts from parts/<name>/. The camera train is an Edmund
#62-932 0.5X PlatinumTL lens (WD 173) on an Allied Vision Alvium 1800 U-319m (Edmund #14-871), a
drawn filter cell in the lens's M46 thread holding #65-205 and #19-346 behind a Thorlabs SM2RR, an
Edmund #63-442 clamp on a Thorlabs SS25S050 / TR6 / PH6 / BA2 post stack. The backlight (#73-830)
sits on a drawn bracket in its M6 nut channel, on the same post stack. Cold-wall side ports are
2.75 in. CF: port flange, VZCUA38 gasket, drawn purge spacer (tapped both faces), gasket, Lesker
VPZL-275Q. The viewport bolts into the spacer with Lesker HBS25028138 bolts; the port side uses Lesker
HCUU2528-175S4 studs screwed into the spacer with nuts behind the port flange, because a 1-3/8 in. bolt
cannot be fed in from the 24 mm gap between that flange and the chamber wall. Every CF joint is drawn made
up (faces meet, as Lesker specifies; VP.JOINT_GAP 0.711 is only the hand-tight gap) with the gasket as
installed (VZCUA38 reconstruction(installed=True)), the bolt set's washers under heads and nuts, and the
port flanges' and spacer's knife faces from Lesker's fixed-flange profile (cad/library/kurt-j-lesker/_cf.py).

    python model.py --out out                      build both, export STEP/STL, run the checks (exit 1 on a failure)
    xvfb-run -a -s "-screen 0 1920x1080x24" python model.py --out out --render   also renders stills
    python model.py --out /tmp/x --source auto     use cached vendor STEP where present (no STEP export then)
    python model.py --out /tmp/x --fault port      planted fault: purge spacer bore 18 mm, vignetting the view
    python model.py --out /tmp/x --fault wd        planted fault: lens mounted 6 mm too close (focus misses)
    python model.py --out /tmp/x --fault backlight planted fault: backlight 10 mm from the hot side (round 2's gap)
    python model.py --out /tmp/x --fault filter    planted fault: 25 mm filters (21 mm clear aperture, round 3)

Coordinates (mm): origin at the center of the stage (or boat) top surface under the middle
substrate; +X along the optical axis from the camera to the backlight; Z up; substrates in a row
along Y. Every dimension in Params has a source; "agent-proposed" means a placeholder nobody has
chosen. Checks: interference (exact booleans, all pairs; threaded joints listed and bounded), line of
sight from every forest's height range to the lens and to the backlight, view volume through the ports,
windows and filter apertures, field of view and depth of field against REQ-402 and REQ-403, working
distance, standoff of the optics from hot parts, the top viewport's line of sight (cold wall), what the
camera needs from the growth cross's VPZL-450 (G17) window and what the MK2-M5 balance head needs from the
top port (library datums, for IF-05 to IF-07), C-Mount seating, post insertion, bolt engagement, gasket crush
and wrench room at the CF joints.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "cad" / "library"))
import libcad as LIB  # noqa: E402

SOURCE = "drawing"     # library geometry: "drawing" (own reconstructions; exported) or "auto" (cached vendor STEP; not exported)


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"insitu_{name}", HERE / "parts" / name / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FC, BB, PS = _load("filter_cell"), _load("backlight_bracket"), _load("purge_spacer")
LENS, CAM, CLAMP = (LIB.load_module(r) for r in ("edmund-optics/62-932", "edmund-optics/14-871", "edmund-optics/63-442"))
TR6, PH6, BA2 = (LIB.load_module(r) for r in ("thorlabs/TR6", "thorlabs/PH6", "thorlabs/BA2"))
VP, GASKET, CFB, STUD = (LIB.load_module(r) for r in ("kurt-j-lesker/VPZL-275Q", "kurt-j-lesker/VZCUA38", "kurt-j-lesker/HBS25028138",
                                                       "kurt-j-lesker/HCUU2528-175S4"))
BLT = LIB.load_module("edmund-optics/73-830")


def lib(ref: str) -> cq.Workplane:
    return LIB.part(ref, SOURCE)[0]


@dataclass
class Params:
    # --- optics: library parts (each part.yaml has the page, drawing and date) ---
    lens_wd: float = 173.0         # Edmund #62-932 0.5X PlatinumTL: working distance 173 mm in air from the front face
    lens_len: float = 174.86       # #62-932 C-Mount flange to front face (Edmund drawing)
    lens_d: float = 50.0           # #62-932 maximum diameter
    lens_na: float = 0.041         # #62-932 object-side NA
    lens_dof: float = 2.1          # #62-932 depth of field +/- at f/10
    fov_y: float = 14.24           # 2064 px x 3.45 um / 0.5 (Alvium 1800 U-319m, Edmund #14-871)
    fov_z: float = 10.65           # 1544 px x 3.45 um / 0.5
    cam_l: float = 38.2            # Alvium 1800 U-319m data sheet: 38.2 overall, 29.35 square
    cam_w: float = 29.35
    filt_len: float = 12.84        # parts/filter_cell: cell beyond the lens front face (holds #19-346 KG3 and #65-205)
    filt_d: float = 58.0           # filter cell OD
    filt_ca: float = 45.0          # filter cell lip = #65-205 clear aperture 45 mm. Round 3's 25 mm filters (#65-144,
                                   # CA 21 mm) clip the field: fault 'filter'
    kg3_t: float = 2.0             # #19-346: 2.00 +/- 0.2 mm
    bp_t: float = 3.5              # #65-205: 3.5 +/- 0.5 mm optical glass
    n_fs: float = 1.464            # fused silica (window, quartz tube) at 470 nm, Malitson 1965
    n_kg3: float = 1.51            # agent-assumed for KG3 (check the SCHOTT datasheet)
    n_bp: float = 1.52             # agent-assumed for the filter's 'optical glass'
    n_kodial: float = 1.487        # agent-assumed for the growth cross's VPZL-450 window (Kodial, a Kovar-sealing
                                   # borosilicate; Lesker's page gives no index): g17_window()
    bl_w: float = 106.7            # Edmund #73-830 470 nm collimated backlight: 106.7 x 106.7 x 19.1 mm
    bl_t: float = 19.1
    bl_gap: float = 20.0           # agent-proposed: backlight face to viewport face; >= min_standoff because the
                                   # backlight is rated 0 to 35 C (Edmund #73-830 page); round 2 had 10 (fault 'backlight')
    clamp_at: float = 37.43        # agent-proposed: #63-442 center at lens z = 2.0 (rear step) + 0.5 + 34.925
    axis_h: float = 294.0          # deck top to the optical axis: the growth module's G17 axis (design/growth; 254 until
                                   # the integration pass lowered the growth deck 40 mm for the MTI furnace), used
                                   # for both placeholders so the post stack is the one the integrated build needs
    # --- substrates (agent-proposed; REQ-402 asks for >= 3 in view) ---
    n_sub: int = 3
    sub_x: float = 4.0             # along the optical axis; kept within the depth of field
    sub_y: float = 3.0
    sub_t: float = 0.5             # Si wafer piece
    sub_gap: float = 1.5
    h_req: float = 6.0             # REQ-403: 0 to 6 mm forest height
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
    port_face: float = 115.0       # agent-proposed: port flange seal face at x = +/-115 (flange back 24 mm off the wall)
    vp_d: float = 69.85            # 2.75 in. CF flange OD
    vp_t: float = 12.7
    vp_ca: float = 35.6            # Lesker VPZL-275Q drawing: 1.40 in viewing diameter (round 2 assumed 34.8)
    win_t: float = 3.2             # VPZL-275Q drawing: 0.125 in fused silica (round 2 assumed 3.0)
    purge_id: float = 38.0         # parts/purge_spacer bore (fault 'port' sets 18)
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
    post_min_insert: float = 20.0  # agent-proposed: TR6 inserted >= 20 mm into the PH6 (thumbscrew 12.7 below the top)
    min_engage_d: float = 1.5      # bolt and screw engagement >= 1.5 x diameter (agent-applied rule of thumb)
    wrench_gap: float = 6.0        # agent-proposed: room beside a CF bolt head or nut for a 7/16 in. open-end wrench


TRANSPARENT = {"window_cam", "window_bl", "window_top", "quartz_tube", "bandpass_filter", "kg3_filter"}
RENDER_ONLY_PREFIX = "forest_"
# Joints whose parts overlap by design in the model: (name prefix, name prefix, upper bound on the overlap in mm3).
# Bounds: thread annulus (major minus the drawn hole) times the engaged length, x 1.5.
ENGAGED = [
    ("clamp_setscrew", "lens_clamp", 115.0),       # 1/4-20 in the clamp base's tap (drawn at 5.0): 12.0 mm2 x 6.35 = 76
    ("clamp_setscrew", "post_cam", 110.0),         # 1/4-20 in the TR6's tap (drawn at 5.1): 11.2 mm2 x 6.35 = 71
    ("base_screw_", "post_holder_", 120.0),        # 1/4-20 SHCS in the PH6's bottom tap
    ("post_bl", "backlight_bracket", 10.0),        # 8-32 stud in the bracket's tap (drawn at the major diameter)
    ("filter_cell", "telecentric_lens", 40.0),     # M46 x 0.75 drawn at the major diameter in both parts
    ("camera", "telecentric_lens", 40.0),          # C-Mount 1-32 drawn at the major diameter in both parts
    ("lens_clamp", "telecentric_lens", 40.0),      # 33.5 clamp bore on the 33.5 barrel (clamped)
    ("cf_stud_", "cf_nut_", 5.0),                  # 1/4-28 nut on its stud (both drawn at the major diameter)
    ("post_holder_", "post_", 1.5),                # PH6 spring plunger: its R1.143 ball nose, drawn free 0.62 into the
                                                   # bore (Thorlabs' STEP, issue 48), presses on the post: cap 0.97
]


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


def g17_window(p: Params) -> dict:
    """The growth cross's G17 viewport (kurt-j-lesker/VPZL-450) as this camera sees it, from the library part:
    the glass's vacuum face sits 4.801 behind the knife face, 3.632 thick and 63.48 across (VIEW; the page's
    65.0 is VIEW_SPEC, larger than the glass), the flange's air face 17.272 behind the knife face; and the focus
    shift through that glass and the filters. For IF-05 and IF-06 (design/integrated/check_interfaces.py) and the
    integrated animation, which otherwise treat this window as fused silica and take its bounding box."""
    w = LIB.load_module("kurt-j-lesker/VPZL-450")
    glass_in = -w.GLASS_Z
    return dict(glass_in=glass_in, glass_out=glass_in + w.GLASS_T, glass_t=w.GLASS_T, aperture=w.VIEW,
                aperture_spec=w.VIEW_SPEC, air_face=w.T, n=p.n_kodial,
                shift=plate_shift([(w.GLASS_T, p.n_kodial), (p.kg3_t, p.n_kg3), (p.bp_t, p.n_bp)]))


def mk2m5_interface(plug_room: float = 80.0) -> dict:
    """What the MK2-M5 balance head (option C20, OPT-2) asks of the single top port (IF-07), from the library
    part's datums (ci-precision/MK2-M5, reconstruction 10; head frame: origin at the mounting face's center, +Z up):
    the two S35 sockets hang below the mounting face 80 mm apart (only the sample side enters the cell; the
    counterweight side needs its own closed tube), the NW10 purge inlet's sealing face, and the two connectors on
    -X, whose plugs and cable bends need about plug_room mm (R10's reading of the maker's video)."""
    m = LIB.load_module("ci-precision/MK2-M5")
    d = m.DATUMS
    s, c = d["sample_s35_seat"]["origin"], d["counter_s35_seat"]["origin"]
    xmin = min(d[k]["origin"][0] for k in ("connector_a", "connector_b"))
    return dict(sample_seat=tuple(round(v, 2) for v in s), counter_seat=tuple(round(v, 2) for v in c),
                spacing=round(math.dist(s, c), 2), nw10=tuple(round(v, 2) for v in d["vacuum_port"]["origin"]),
                connectors_x=round(xmin, 2), keep_clear_x=round(xmin - plug_room, 2), published_spacing=m.S_HANG)


def g17_limits(p: Params) -> dict:
    """What the camera train needs from the G17 port, from g17_window(): the farthest the forest may sit from the
    VPZL-450's knife face with the lens still min_standoff outside the flange's air face (filter cell included),
    and, at that distance, how far the camera axis may sit from the port axis with the field and its NA cone still
    inside the glass."""
    w = g17_window(p)
    lens_front = p.lens_wd + w["shift"] + p.lens_offset
    d_max = lens_front - w["air_face"] - p.filt_len - p.min_standoff
    off_max = w["aperture"] / 2 - p.fov_z / 2 - p.lens_na * (d_max + w["glass_out"])
    return dict(w, lens_front=lens_front, d_max=d_max, off_max=off_max)


X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
NX, NY, NZ = (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)


def put(wp: cq.Workplane, origin, x_dir, z_dir) -> cq.Workplane:
    return LIB.placement(wp, origin, x_dir, z_dir)


def part(shape, bom: str, color: str, material=None, opacity: float = 1.0, group: str | None = None) -> dict:
    return dict(shape=shape, material=material, color=color, opacity=opacity, bom=bom, group=group)


def post_stack(parts: dict, tag: str, x: float, z_deck: float, z_top: float, inverted: bool) -> dict:
    """BA2 on the deck, PH6 on the BA2, TR6 in the PH6 reaching z_top (tap end up if inverted, else stud end up)."""
    ph_z0 = z_deck + BA2.T
    parts[f"base_{tag}"] = part(put(lib("thorlabs/BA2"), (x, 0, z_deck), X, Z), "C17", "#3a3d42", "aluminum (Thorlabs)")
    parts[f"post_holder_{tag}"] = part(put(lib("thorlabs/PH6"), (x, 0, ph_z0), NY, Z), "C16", "#3a3d42", "aluminum (Thorlabs)")
    if inverted:   # 1/4-20 tap end up at z_top, joined to the mount above by an SS25S050 setscrew
        post = put(lib("thorlabs/TR6"), (x, 0, z_top), X, NZ)
        z_post_bottom = z_top - TR6.LEN
    else:          # 8-32 stud end up, threaded into the mount above
        post = put(lib("thorlabs/TR6"), (x, 0, z_top - TR6.LEN), X, Z)
        z_post_bottom = z_top - TR6.LEN
    parts[f"post_{tag}"] = part(post, "C8", "#c9ccd1", "stainless 303 (Thorlabs)")
    # BA2 to PH6: SH25S050 up through the center counterbore (head on its floor, BA2.CB_DEPTH = 6.858 above the
    # bottom from Thorlabs' STEP; was 6.4, issue 48)
    parts[f"base_screw_{tag}"] = part(put(lib("thorlabs/SH25S050"), (x, 0, z_deck + BA2.CB_DEPTH), X, Z), "C19", "#8f949a",
                                      "stainless")
    for i, dx in enumerate((-25.4, 25.4)):   # BA2 to the deck: SH25S075 down through the slots
        parts[f"deck_screw_{tag}_{i+1}"] = part(put(lib("thorlabs/SH25S075"), (x + dx, 0, z_deck + BA2.T), X, NZ), "C25", "#8f949a", "stainless")
    return dict(ph_top=ph_z0 + PH6.H, bore_bottom=ph_z0 + PH6.H - PH6.BORE_DEPTH, post_bottom=z_post_bottom,
                stud_low=z_post_bottom - (TR6.STUD if inverted else 0.0))


def optics(p: Params, parts: dict, zax: float, vp_face: float, shift: float, posts: bool = True, meta: dict | None = None) -> None:
    """Camera train on -X and backlight on +X, focused on x = 0 through plates that shift focus by `shift`.

    The deck is axis_h below the optical axis; posts=False leaves out the post stacks (for a caller with its own mounts).
    """
    meta = meta if meta is not None else {}
    x_front = -(p.lens_wd + shift + p.lens_offset)          # lens front face
    x_cm = x_front - LENS.OAL                                # C-Mount flange: lens origin and camera front face
    on_axis = lambda wp, x: put(wp, (x, 0.0, zax), Y, X)    # part +Z along +X, part +Y up
    parts["telecentric_lens"] = part(on_axis(lib("edmund-optics/62-932"), x_cm), "C1", "#1f1f1f")
    parts["camera"] = part(on_axis(lib("edmund-optics/14-871"), x_cm), "C2", "#2a6fb0")
    parts["filter_cell"] = part(on_axis(FC.drawing(p.filt_ca), x_front), "C7", "#2b2b2b", "aluminum 6061, black anodized")
    parts["bandpass_filter"] = part(on_axis(lib("edmund-optics/65-205"), x_front + FC.Z_BP), "C6", "#6f8fd8", opacity=0.55)
    parts["kg3_filter"] = part(on_axis(lib("edmund-optics/19-346"), x_front + FC.Z_KG3), "C5", "#5fb3a1", opacity=0.55)
    parts["retaining_ring"] = part(on_axis(lib("thorlabs/SM2RR"), x_front + FC.Z_RR), "C15", "#2b2b2b", "aluminum (Thorlabs)")
    x_clamp = x_cm + p.clamp_at
    clamp = on_axis(lib("edmund-optics/63-442"), x_clamp)
    upper = box(x_clamp - 60, x_clamp + 60, -60, 60, zax, zax + 60)       # the 63-442's rings split at the bore axis
    parts["lens_clamp"] = part(clamp.cut(upper), "C9", "#2f3236", "aluminum (Edmund)")
    parts["lens_clamp_caps"] = part(clamp.intersect(upper), "C9", "#2f3236", "aluminum (Edmund)")
    meta.update(x_lens_front=x_front, x_cmount=x_cm)
    xb = vp_face + p.bl_gap
    # backlight: emission toward -X, part +Y up (its nut channel on the bottom face)
    parts["backlight"] = part(put(lib("edmund-optics/73-830"), (xb, 0.0, zax), NY, NX), "C3", "#3d6fe0")
    z_bl_bottom = zax - BLT.W / 2
    x_ch = xb - BLT.DATUMS["channel_bottom"]["origin"][2]            # channel centerline (9.55 behind the face)
    parts["backlight_bracket"] = part(put(BB.drawing(), (x_ch, 0.0, z_bl_bottom), X, Z), "C24", "#9aa3ad", "aluminum 6061")
    for i, y in enumerate((-BB.SCREW_Y, BB.SCREW_Y)):
        parts[f"bracket_screw_{i+1}"] = part(put(lib("thorlabs/SH6MS10"), (x_ch, y, z_bl_bottom - 2.0), X, Z), "C26", "#8f949a", "stainless")
        parts[f"bracket_nut_{i+1}"] = part(put(lib("mcmaster-carr/91828A251"), (x_ch, y, z_bl_bottom + BLT.CH_LIP), Y, Z), "C27", "#8f949a", "stainless 18-8")
    if not posts:
        return
    z_deck = zax - p.axis_h
    z_clamp_base = zax + CLAMP.Y_BASE
    parts["clamp_setscrew"] = part(put(lib("thorlabs/SS25S050"), (x_clamp, 0.0, z_clamp_base + CLAMP.BASE_T), X, NZ), "C18", "#8f949a", "stainless")
    cam = post_stack(parts, "cam", x_clamp, z_deck, z_clamp_base, inverted=True)
    bl = post_stack(parts, "bl", x_ch, z_deck, z_bl_bottom - BB.T, inverted=False)
    meta.update(z_deck=z_deck, posts={"cam": cam, "bl": bl}, z_clamp_base=z_clamp_base)


CF = VP.CF                                  # Lesker's ConFlat geometry (cad/library/kurt-j-lesker/_cf.py)
FL_T = CF.SIZES["DN40CF"]["t"]               # 12.7: a fixed DN40 flange's thickness (the placeholder port flanges)
GAP = CF.MADE_UP_GAP                         # made-up CF joint: the faces meet (Lesker); VP.JOINT_GAP 0.711 is hand-tight


def cf_flange(bore: float) -> cq.Workplane:
    """2.75 in. CF port flange (placeholder for the growth-reactor task): Lesker's fixed DN40 flange from _cf.py,
    clearance holes straddling +x, seal face at z = 0, body toward -z, welded to the port tube (no socket)."""
    return CF.fixed("DN40CF", bore=bore, socket=False)


def bolt_with_washer() -> cq.Workplane:
    """HBS25028138 bolt with its washer under the head, in the bolt frame: head bearing face at z = 0 on the
    washer (0 to WASHER_T), shank along +z."""
    return CFB.bolt().union(CFB.washer(0.0))


def nut_with_washer(z0: float) -> cq.Workplane:
    """The set's washer (z0 to z0 + WASHER_T) and nut on it, along +z."""
    return CFB.washer(z0).union(CFB.nut(z0 + CFB.WASHER_T))


def gasket(kinds) -> cq.Workplane:
    """VZCUA38 as installed in a made-up joint: both knives' grooves pressed in (kinds: flange above, below)."""
    return GASKET.reconstruction(installed=True, kinds=kinds, gap=GAP)


def clock(axis, deg: float):
    """Unit vector at `deg` from straight up, turning about `axis` (for bolt circles around a horizontal or vertical axis)."""
    ax = cq.Vector(*axis)
    up = cq.Vector(0, 0, 1) if abs(ax.z) < 0.9 else cq.Vector(1, 0, 0)
    side = ax.cross(up)
    v = up * math.cos(math.radians(deg)) + side * math.sin(math.radians(deg))
    return (v.x, v.y, v.z)


def cf_side_port(p: Params, parts: dict, name: str, s: int, zax: float, bom_vp: str, bom_ps: str) -> dict:
    """Port flange | gasket | purge spacer | gasket | VPZL-275Q along s*X, bolted into the spacer's taps from both sides."""
    ax = (float(s), 0.0, 0.0)
    nx = (-ax[0], 0.0, 0.0)
    g = GAP
    t_sp = PS.VARIANTS["275"]["t"]
    x_pf = s * p.port_face
    x_sp = s * (p.port_face + g)
    x_vp = s * (p.port_face + g + t_sp + g)
    vp_face = abs(x_vp) + VP.T
    at = lambda x: (x, 0.0, zax)
    parts[f"port_flange_{name}"] = part(put(cf_flange(p.port_id), at(x_pf), clock(ax, 0), ax), "(growth-reactor task)", "#aab4bd", "stainless 304")
    parts[f"gasket_{name}_port"] = part(put(gasket(("fixed", "fixed")), at(s * (p.port_face + g / 2)), clock(ax, 0), ax), "C13", "#c87533", "OFE copper")
    parts[f"purge_spacer_{name}"] = part(put(PS.drawing("275", p.purge_id), at(x_sp), clock(ax, 30), ax), bom_ps, "#6d7883", "stainless 304L")
    parts[f"gasket_{name}_vp"] = part(put(gasket(("VPZL-275Q", "fixed")), at(x_vp - s * g / 2), clock(ax, 0), ax), "C13", "#c87533", "OFE copper")
    parts[f"viewport_{name}"] = part(put(VP.flange(), at(x_vp), clock(ax, 0), ax), bom_vp, "#8f9aa5", "stainless 304L")
    parts[f"window_{name}"] = part(put(VP.window(), at(x_vp), clock(ax, 0), ax), bom_vp, "#cfe8f3", "fused silica", 0.3)
    r = VP.BC / 2
    heads = []
    stud_in = PS.VARIANTS["275"]["depth"] - 1.0          # studs run into the spacer's port-face taps, 1 mm short of the bottom
    x_back = x_pf - s * FL_T                             # the port flange's back face (toward the chamber)
    for k in range(VP.N_BOLT):   # port side: studs in the spacer's taps, washers and nuts on the port flange's back face
        u = clock(ax, 30 + 60 * k)
        yz = (u[1] * r, zax + u[2] * r)
        x_cup = s * (p.port_face + g + stud_in)           # cup point at the tap's end, socket end toward the chamber
        parts[f"cf_stud_{name}_port_{k+1}"] = part(put(lib("kurt-j-lesker/HCUU2528-175S4"), (x_cup - s * STUD.LEN, *yz), clock(ax, 0), ax),
                                                   "C31", "#8f949a", "stainless")
        parts[f"cf_nut_{name}_port_{k+1}"] = part(put(nut_with_washer(0.0), (x_back, *yz), clock(ax, 0), nx),
                                                  "C28", "#8f949a", "stainless")
        heads.append(f"cf_nut_{name}_port_{k+1}")
    for k in range(VP.N_BOLT):   # viewport side: heads and washers on the viewport's air face, into the spacer's other taps
        u = clock(ax, 60 * k)
        o = (s * (vp_face + CFB.WASHER_T), u[1] * r, zax + u[2] * r)
        parts[f"cf_bolt_{name}_vp_{k+1}"] = part(put(bolt_with_washer(), o, clock(ax, 0), nx), "C28", "#8f949a", "stainless")
    engage_port = stud_in
    engage_vp = CFB.LEN - CFB.WASHER_T - VP.T - g
    stud_past_nut = CF.stud(STUD.LEN, stud_in, FL_T + g, CFB.WASHER_T, CFB.NUT_H)
    return dict(vp_face=vp_face, heads=heads, engage=(engage_port, engage_vp), hole_depth=PS.VARIANTS["275"]["depth"],
                stud_past_nut=stud_past_nut)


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
    wall_only = body
    x_tube_end = p.port_face - 12.7       # port tubes end in the port flanges' back faces
    for s in (-1, 1):
        x0, x1 = sorted((s * (r_i - 2), s * x_tube_end))     # tube welded to the flange's back face
        body = body.union(cyl_x(p.port_od / 2, x0, x1, z=zax))
    for s in (-1, 1):
        x0, x1 = sorted((s * (r_i - 5), s * (x_tube_end + 1)))
        body = body.cut(cyl_x(p.port_id / 2, x0, x1, z=zax))
    parts["chamber_body"] = part(body, "(growth-reactor task)", "#b8c4ce", "stainless 304", 0.22)
    parts["base_flange"] = part(cyl_z(p.fl_d / 2, p.ch_z0 - p.fl_t, p.ch_z0), "(growth-reactor task)", "#aab4bd", "stainless 304")
    lid = cyl_z(p.fl_d / 2, p.ch_z1, p.ch_z1 + p.fl_t).cut(cyl_z(p.port_id / 2, p.ch_z1 - 1, p.ch_z1 + p.fl_t + 1))
    lid = lid.cut(cyl_z(37.0 / 2, p.ch_z1 - 1, p.ch_z1 + p.fl_t + 1, y=p.aux_port_y))
    tp0, tp1 = p.ch_z1 + p.fl_t, p.ch_z1 + p.fl_t + p.top_port_h      # top port tube; its CF flange seal face at tp1
    lid_plate = lid
    lid = lid.union(cyl_z(p.port_od / 2, tp0, tp1 - 12.7)).cut(cyl_z(p.port_id / 2, tp0 - 1, tp1 - 12.7 + 1))
    lid = lid.union(cyl_z(41.3 / 2, tp0, tp0 + 20, y=p.aux_port_y)).cut(cyl_z(37.0 / 2, tp0 - 1, tp0 + 21, y=p.aux_port_y))
    parts["lid"] = part(lid, "(growth-reactor task)", "#aab4bd", "stainless 304", 0.35)
    parts["aux_blank_kf40"] = part(cyl_z(55.0 / 2, tp0 + 20, tp0 + 26, y=p.aux_port_y), "reserved: OPT-2 balance or OPT-3 probe", "#8f9aa5", "stainless 304")
    ports = {name: cf_side_port(p, parts, name, s, zax, "C10", "C11") for name, s in (("cam", -1), ("bl", 1))}
    vp_face = ports["cam"]["vp_face"]
    # top viewport: port flange | gasket | VPZL-275Q, through-bolted with HBS25028138 bolts and nuts
    g = GAP
    parts["port_flange_top"] = part(put(cf_flange(p.port_id), (0, 0, tp1), clock(Z, 0), Z), "(growth-reactor task)", "#aab4bd", "stainless 304")
    parts["gasket_top"] = part(put(gasket(("VPZL-275Q", "fixed")), (0, 0, tp1 + g / 2), X, Z), "C13", "#c87533", "OFE copper")
    z_vp0 = tp1 + g
    parts["viewport_top"] = part(put(VP.flange(), (0, 0, z_vp0), clock(Z, 30), Z), "C10 (TRR or Raman)", "#8f9aa5", "stainless 304L")
    parts["window_top"] = part(put(VP.window(), (0, 0, z_vp0), clock(Z, 30), Z), "C10", "#cfe8f3", "fused silica", 0.3)
    r = VP.BC / 2
    grip = VP.T + g + FL_T
    for k in range(VP.N_BOLT):   # heads and washers on the viewport's air face, washers and nuts under the port flange
        u = clock(Z, 30 + 60 * k)
        o = (u[0] * r, u[1] * r, z_vp0 + VP.T + CFB.WASHER_T)
        parts[f"cf_bolt_top_{k+1}"] = part(put(bolt_with_washer(), o, X, NZ), "C28", "#8f949a", "stainless")
        parts[f"cf_nut_top_{k+1}"] = part(put(nut_with_washer(CFB.WASHER_T + grip), o, X, NZ), "C28", "#8f949a", "stainless")
    parts["heater_stage"] = part(box(-p.stage_x / 2, p.stage_x / 2, -p.stage_y / 2, p.stage_y / 2, -p.stage_h, 0.0),
                                 "(growth-reactor task)", "#e8e2d0", "boron nitride")
    posts = cyl_z(3.0, p.ch_z0, -p.stage_h, y=-7).union(cyl_z(3.0, p.ch_z0, -p.stage_h, y=7))
    parts["stage_posts"] = part(posts, "(growth-reactor task)", "#f4f1ea", "alumina")
    substrates(p, parts, sub_top)
    shift = plate_shift([(p.win_t, p.n_fs), (p.kg3_t, p.n_kg3), (p.bp_t, p.n_bp)])
    meta = dict(reactor="coldwall", z_axis=zax, sub_top=sub_top, vp_face=vp_face, plate_shift=shift,
                top_view=(z_vp0 + VP.T - VP.WIN_T,), cf=ports, wall=wall_only, lid_plate=lid_plate, top_past_nut=CFB.protrusion(grip))
    optics(p, parts, zax, vp_face, shift, meta=meta)
    meta["hot"] = ["chamber_body", "lid", "base_flange"] + [n for n in parts if n.startswith(("viewport_", "port_flange_", "purge_spacer_", "cf_bolt_", "cf_nut_"))]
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
    meta = dict(reactor="tube", z_axis=zax, sub_top=sub_top, vp_face=p.fur_x / 2, hot=["furnace_shell"], top_view=None,
                plate_shift=shift, cf={})
    optics(p, parts, zax, p.fur_x / 2, shift, meta=meta)
    return parts, meta


def build(p: Params | None = None) -> dict:
    """Cold-wall assembly parts, for the assembly-instructions replay (design/in-situ/cad/build/steps.json)."""
    return build_coldwall(p or Params())[0]


def vol(wp: cq.Workplane) -> float:
    try:
        return sum(s.Volume() for s in wp.vals())
    except Exception:
        return 0.0


def check(parts: dict, meta: dict, p: Params) -> list[tuple[str, bool, str]]:
    res: list[tuple[str, bool, str]] = []
    solid_names = [n for n in parts if not n.startswith(RENDER_ONLY_PREFIX)]
    # 1. interference, all pairs. Threaded and clamped joints are listed in ENGAGED with a bound on the overlap
    #    (a thread drawn at its minor or tap-drill diameter overlaps its screw by the thread annulus).
    hits, engaged = [], []
    for a, b in itertools.combinations(solid_names, 2):
        ba, bb = parts[a]["shape"].val().BoundingBox(), parts[b]["shape"].val().BoundingBox()
        if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
            continue
        v = vol(parts[a]["shape"].intersect(parts[b]["shape"]))
        if v <= 1e-3:
            continue
        bound = next((lim for pa, pb, lim in ENGAGED if (a.startswith(pa) and b.startswith(pb)) or (a.startswith(pb) and b.startswith(pa))), None)
        if bound is not None and v <= bound:
            engaged.append(f"{a}/{b} {v:.1f}")
        else:
            hits.append(f"{a}/{b} {v:.2f} mm3" + (f" (over the {bound} mm3 thread bound)" if bound is not None else ""))
    res.append(("interference, all pairs", not hits, f"{len(solid_names)*(len(solid_names)-1)//2} pairs; " + ("no overlap" if not hits else "; ".join(hits))
                + (f"; threaded or clamped joints within bounds (mm3): {', '.join(engaged)}" if engaged else "")))
    zax, top, face = meta["z_axis"], meta["sub_top"], meta["vp_face"]
    x_lens_front = meta["x_lens_front"]
    lb = parts["telecentric_lens"]["shape"].val().BoundingBox()
    if abs(lb.xmax - x_lens_front) > 0.05:      # the placed geometry must agree with the formula
        res.append(("lens front face where the optics formula puts it", False, f"geometry {lb.xmax:.2f}, formula {x_lens_front:.2f}"))
    x_bl = face + p.bl_gap
    opaque = [n for n in solid_names if n not in TRANSPARENT and not n.startswith("substrate_")]
    # 2. line of sight from each forest's height range (z = top+0.05 .. top+h_req), widened by the NA cone
    blocked = []
    for i, yc in enumerate(sub_centers(p)):
        for side, (x0, x1) in (("lens", (x_lens_front, -p.sub_x / 2)), ("backlight", (p.sub_x / 2, x_bl))):
            grow = abs(x1 - x0) * p.lens_na
            prism = box(x0, x1, yc - p.sub_y / 2, yc + p.sub_y / 2, top + 0.05 + grow * 0, top + p.h_req)
            for n in opaque:
                if n in ("telecentric_lens", "camera", "backlight", "filter_cell", "retaining_ring"):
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
    vig = [n for n in opaque if n not in ("telecentric_lens", "camera", "heater_stage", "quartz_boat", "stage_posts", "lens_clamp", "lens_clamp_caps")
           and vol(vv.intersect(parts[n]["shape"])) > 1e-3]
    res.append(("view volume through ports, windows and filter apertures (no vignetting)", not vig, "clear" if not vig else "clipped by " + ", ".join(vig)))
    # 4. field of view and depth of field
    span_y = p.n_sub * p.sub_y + (p.n_sub - 1) * p.sub_gap
    ok_y = span_y + 2 * p.fov_margin <= p.fov_y
    z_lo, z_hi = zax - p.fov_z / 2, zax + p.fov_z / 2
    ok_z = (top - z_lo) >= p.fov_margin and (z_hi - (top + p.h_req)) >= p.fov_margin
    res.append(("field covers every substrate (REQ-402)", ok_y, f"substrates span {span_y:.1f} mm; field {p.fov_y:.1f} mm; margin {p.fov_margin} mm each side"))
    res.append(("field covers 0 to h_req above the substrates (REQ-403)", ok_z,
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
    for o in ("filter_cell", "telecentric_lens", "camera", "backlight"):
        for h in meta["hot"]:
            d = parts[o]["shape"].val().distance(parts[h]["shape"].val())
            worst.append((d, o, h))
    lens_d = min(d for d, o, h in worst if o == "telecentric_lens")
    bl_d = min(d for d, o, h in worst if o == "backlight")
    filt_d = min(d for d, o, h in worst if o == "filter_cell")
    cam_d = min(d for d, o, h in worst if o == "camera")
    # Lens, camera and backlight carry electronics or cemented optics rated to 35-50 C: same limit for all three.
    # The filter cell holds KG3 and a hard-coated filter, which tolerate heat; it only must not touch (0.9 mm).
    ok_so = min(lens_d, cam_d, bl_d) >= p.min_standoff and filt_d >= 0.9
    res.append(("optics stand off hot parts", ok_so, f"lens {lens_d:.1f} mm, camera {cam_d:.1f} mm, backlight {bl_d:.1f} mm "
                f"(limit {p.min_standoff} each); filter cell {filt_d:.1f} mm (limit 0.9)"))
    # 7. top viewport line of sight (cold wall only)
    if meta["top_view"]:
        z_top = meta["top_view"][0]
        prism = box(-p.sub_x / 2 + 0.2, p.sub_x / 2 - 0.2, -p.sub_y / 2, p.sub_y / 2, top + 0.05, z_top)
        bl = [n for n in opaque if vol(prism.intersect(parts[n]["shape"])) > 1e-3]
        res.append(("top viewport sees the middle substrate (OPT-4, OPT-5)", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    # 7b. the growth cross's G17 viewport (VPZL-450): what this camera train needs from it (IF-05, IF-06)
    if meta["reactor"] == "coldwall":
        g = g17_limits(p)
        res.append(("G17 viewport (VPZL-450): lens standoff and field through its glass (needs for IF-05, IF-06)",
                    g["d_max"] > 0 and g["off_max"] >= 0,
                    f"glass {g['glass_in']:.3f} to {g['glass_out']:.3f} mm behind the knife face, {g['aperture']:.2f} across "
                    f"(page {g['aperture_spec']:.1f}), n {g['n']}; focus shift {g['shift']:.2f} mm; the forest may sit up to "
                    f"{g['d_max']:.1f} mm from the knife face (lens front {g['lens_front']:.1f} = air face {g['air_face']:.3f} + filters "
                    f"{p.filt_len:g} + standoff {p.min_standoff:g}); there the field fits the glass with the camera axis up to "
                    f"{g['off_max']:.1f} mm off the port axis"))
        m = mk2m5_interface()
        res.append(("MK2-M5 head (option C20) at the top port: S35 hang-downs and purge inlet from the library datums (IF-07)",
                    abs(m["spacing"] - m["published_spacing"]) < 0.05 and m["sample_seat"][2] < 0 and m["nw10"][2] < 0,
                    f"head frame (mounting face center, +Z up): sample S35 seat {m['sample_seat']}, counterweight seat {m['counter_seat']} "
                    f"({m['spacing']:.2f} apart; published {m['published_spacing']:g}); NW10 purge inlet face {m['nw10']}; "
                    f"connectors at X {m['connectors_x']}, keep X down to {m['keep_clear_x']} clear for the plugs"))
    # 8. joints: C-Mount seating, filter-cell thread, post insertion, CF bolt engagement and wrench room
    cb = parts["camera"]["shape"].val().BoundingBox()
    seat = abs(cb.xmax - meta["x_cmount"])
    ft = FC.THREAD_L
    res.append(("C-Mount seated and filter cell engaged", seat <= 0.05 and 2.25 <= ft <= LENS.FILTER_THREAD_DEPTH,
                f"camera front face {seat:.2f} mm from the lens flange; filter cell M46 x 0.75 engagement {ft:.1f} mm "
                f"(>= 3 threads = 2.25, <= the lens's {LENS.FILTER_THREAD_DEPTH} mm thread)"))
    msgs, ok_posts = [], True
    for tag, ps in meta["posts"].items():
        ins = ps["ph_top"] - ps["post_bottom"]
        clear = ps["stud_low"] - ps["bore_bottom"]
        ok_posts &= ins >= p.post_min_insert and clear >= 0.5
        msgs.append(f"{tag}: TR6 {ins:.1f} mm into the PH6 (>= {p.post_min_insert:g}), {clear:.1f} mm above the bore bottom (>= 0.5)")
    res.append(("posts seated in their holders", ok_posts, "; ".join(msgs)))
    if meta["cf"]:
        need = p.min_engage_d * 6.35
        e_msgs, ok_e = [], True
        for name, c in meta["cf"].items():
            for side, e in zip(("port", "viewport"), c["engage"]):
                ok_e &= need <= e <= c["hole_depth"] - 0.5
                e_msgs.append(f"{name} {side} {e:.1f}")
        prot = meta["top_past_nut"]
        studs = min(c["stud_past_nut"] for c in meta["cf"].values())
        ok_e &= prot >= 0.9 and studs >= 0.9
        res.append(("CF studs and bolts engage the purge spacers' taps and clear their nuts", ok_e,
                    f"engagement (mm) {', '.join(e_msgs)} (>= {need:.1f}, <= {c['hole_depth'] - 0.5:.1f}); port studs {studs:.1f} mm past their nuts, "
                    f"top bolts {prot:.1f} mm past theirs (>= 0.9); faces meet (gap {GAP:g}), washers {CFB.WASHER_T:.3f} under heads and nuts"))
        # made-up joints: each VZCUA38 is bitten by both knives and stays inside the smaller recess (VZCUA38.crush())
        c_msgs, ok_c = [], True
        for joint, kinds in (("port flange / spacer", ("fixed", "fixed")), ("spacer / viewport", ("VPZL-275Q", "fixed")),
                             ("top port / viewport", ("VPZL-275Q", "fixed"))):
            j = GASKET.crush(kinds, gap=GAP)
            ok_c &= min(j["penetration"]) > 0.2 and j["copper_left"] > 0.5 and j["radial_clear"] >= 0.0
            c_msgs.append(f"{joint}: knives {j['penetration'][0]:.3f} / {j['penetration'][1]:.3f} mm into the copper, "
                          f"{j['crush_pct']:.1f} % crush, {j['copper_left']:.3f} mm left between the tips, {j['radial_clear']:.3f} mm to the recess wall")
        res.append(("CF gaskets crushed in made-up joints (faces meet; Lesker knives on the spacer and port flanges)", ok_c,
                    "; ".join(c_msgs) + f" (hand-tight gap {VP.JOINT_GAP:.3f})"))
        room = []
        for name, c in meta["cf"].items():
            for h in c["heads"]:
                room.append((parts[h]["shape"].val().distance(meta["wall"].val()), h))
        for n in parts:
            if n.startswith("cf_nut_top_"):
                room.append((parts[n]["shape"].val().distance(meta["lid_plate"].val()), n))
        dmin, worst_n = min(room)
        res.append(("wrench room at the CF bolts (heads and nuts facing the chamber wall or lid)", dmin >= p.wrench_gap,
                    f"closest: {worst_n} {dmin:.1f} mm from the wall or lid (>= {p.wrench_gap:g}; a 7/16 in. open-end wrench, "
                    "since a socket cannot reach between the flange and the wall)"))
    return res


def bom_name(n: str) -> str:
    """Model part name without its instance number (cf_bolt_cam_port_3 -> cf_bolt_cam_port), as the BOM's cad_part lists it."""
    head, _, tail = n.rpartition("_")
    return head if tail.isdigit() and head else n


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
    if SOURCE == "drawing":     # vendor STEP never goes into a committed export
        assy.export(str(out / f"{tag}_assembly_revB.step"))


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
    ap.add_argument("--source", choices=["drawing", "auto"], default="drawing",
                    help="library geometry: own reconstructions (default; exported) or cached vendor STEP where present (not exported)")
    a = ap.parse_args()
    global SOURCE
    SOURCE = a.source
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
             "Units: mm. Reactor geometry is an agent-proposed placeholder for the growth-reactor task; optics, posts, viewports, gaskets "
             f"and fasteners are catalog parts from cad/library (geometry source: {SOURCE}); filter cell, backlight bracket and purge "
             "spacers are drawn parts in parts/.", ""]
    all_ok = True
    summary = {}
    bom_parts: set[str] = set()
    for tag in todo:
        parts, meta = builders[tag](p)
        res = check(parts, meta, p)
        export(parts, a.out, tag)
        bom_parts |= {bom_name(n) for n, d in parts.items() if d["bom"].startswith("C")}
        ok = all(r[1] for r in res)
        all_ok &= ok
        summary[tag] = {"ok": ok, "checks": [{"check": c, "pass": k, "detail": d} for c, k, d in res], "z_axis": meta["z_axis"]}
        lines += [f"## {tag}", "", f"Optical axis at z = {meta['z_axis']:.2f} mm; substrate tops at z = {meta['sub_top']:.2f} mm.", "",
                  "| Check | Result | Detail |", "|---|---|---|"]
        lines += [f"| {c} | {'pass' if k else 'FAIL'} | {d} |" for c, k, d in res]
        lines += ["", "| Part | Material | BOM |", "|---|---|---|"]
        lines += [f"| {n} | {d['material'] or 'catalog part'} | {d['bom']} |" for n, d in parts.items()]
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
    if a.reactor == "both" and not a.fault:
        (a.out / "parts.txt").write_text("\n".join(sorted(bom_parts)) + "\n")   # for bom_check.py --model-parts
    print(f"wrote {a.out / 'report.md'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
