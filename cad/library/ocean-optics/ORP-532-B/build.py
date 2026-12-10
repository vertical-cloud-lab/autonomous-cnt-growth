"""Ocean Optics ORP-532-B Raman probe (with its two armored fibers) and the ORP-LWD-47 lens barrel.

Part frame (part.yaml `frame`): +Z along the probe's optical axis toward the sample; origin on that
axis at the boss's front face, the shoulder that the standard 3/8 in. shaft or the ORP-LWD-47 barrel
screws against (M7 x 0.5); +Y toward the top face (the face with the two screws, the engraved warning
and the COLLECTION / EXCITATION labels); +X = Y x Z, toward the body's straight (unchamfered) side.
Units: mm.

Geometry comes from Ocean's own customer drawings (vector SolidWorks PDFs, measured edge by edge by
recon/measure_drawings.py): CD_ORP-XXX for the body, boss, shaft and FC receptacles, CD_ORP-LWD-47 for
the barrel. Features the drawings do not show (the FC/PC plugs, crimp sleeves and armored cables of the
-B fiber set, the shaft's tip window, the barrel's lens recess, the engraving and the video unit's kit
label on the top face) were fitted to Ocean's photos and video (recon/fit_views.py, recon/plug_profile.py,
recon/plug_detail.py); P below records each value's source and uncertainty.

    build(source="auto", barrel="lwd47", fibers=True, markings=True) -> (cadquery.Workplane, source)
    parts(barrel=..., fibers=..., markings=...) -> {name: (cadquery.Shape, color, material)}

barrel: "lwd47" (BOM line C22b: ORP-532-B with ORP-LWD-47), "standard" (the 2 in. shaft with the
10 mm lens) or "none" (the boss bare).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

# ------------------------------------------------------------------------------------------------
# Parameters: name -> (value mm, +/- mm, source, note). Sources: CD = Ocean customer drawing printed
# dimension; CDm = measured from the drawing's vectors (about 0.02 mm); PS = product sheet;
# FIT = fitted to Ocean's photos and video (recon/fit_report.json); STD = connector standard;
# EST = estimated, not measured.
P = {
    # body (black hard-anodized aluminum), drawing CD_ORP-XXX
    "body_w": (23.238, 0.0, "CD", "0.915 in.; the product sheet's 0.96 in. is not the drawn width"),
    "body_h": (14.738, 0.0, "CD", "0.580 in."),
    "body_len": (54.00, 0.03, "CDm", "rear face to front face, without the boss"),
    "rear_to_boss_front": (66.530, 0.0, "CD", "2.619 in., rear end of the FC threads to the boss's front face"),
    "fc_thread_proud": (8.04, 0.03, "CDm", "rear end of the FC threads to the body's rear face"),
    "axis_off_x": (4.86, 0.02, "CDm", "shaft axis from the body's width center, toward the straight side"),
    "axis_off_y": (0.74, 0.02, "CDm", "shaft axis above the body's mid-height"),
    "chamfer_leg": (10.02, 0.03, "CDm", "45 deg chamfer on one front corner"),
    "r_vertical": (2.00, 0.02, "CDm", "fillets on the vertical front edges (arc fit, residual 0.006)"),
    "r_edge": (0.50, 0.02, "CDm", "edge break on every edge of the top and bottom faces except the rear"),
    "cover_t": (1.48, 0.02, "CDm", "bottom cover plate; seam 1.48 above the bottom on all sides"),
    "wall_side": (1.62, 0.02, "CDm", "side walls, read in the rear view"),
    "wall_top": (1.48, 0.02, "CDm", "top wall, read in the rear view"),
    "rear_gap_h": (1.36, 0.03, "CDm", "slot under the connector plate, rear view"),
    "screw_z": ((14.53, 38.53), 0.03, "CDm", "screw centers from the rear end of the FC threads, on the body's width center; the bottom cover has two more at the same X and Z (the drawing's second isometric, a view from below: recon/drawing_bottom_view.py)"),
    "screw_head_d": (4.40, 0.03, "CDm", "flat Phillips heads, flush"),
    # boss and standard shaft
    "boss_d": (9.50, 0.02, "CDm", "black boss, part of the body"),
    "boss_len": (4.49, 0.02, "CDm", "front face to the boss's front face (4.12 straight + 0.37 chamfer)"),
    "boss_chamfer": (0.37, 0.02, "CDm", ""),
    "shaft_d": (9.525, 0.0, "CD", "3/8 in., 316 SS"),
    "shaft_len": (50.801, 0.0, "CD", "2.000 in."),
    "shaft_chamfer": (0.38, 0.02, "CDm", "both ends"),
    "shaft_window_d": (6.2, 0.3, "FIT", "clear bore at the tip: dark ring at r 3.08 on the tip plane, P1 (recon/window_profile.py; the outer rise at r 4.40 lands on the drawn chamfer)"),
    "shaft_window_recess": (0.5, 0.25, "FIT", "window set back from the tip face: in P1 the bore's far wall shows as a dark band 8.45 px wide along the projected axis (17.7 px per mm of depth), 0.48 mm (recon/window_recess.py). The near side has a dark band at the bore's mouth too, so part of the far band may be an edge break: +-0.25. Was 0.6 +- 0.4, estimated"),
    "wd_standard": (7.0, 0.5, "PS", "working distance of the standard lens, from the tip"),
    # FC receptacles (two, stainless)
    "fc_x": ((-5.50, 5.50), 0.02, "CDm", "receptacle centers from the body's width center (EXCITATION on the chamfered side)"),
    "fc_base_d": (9.00, 0.02, "CDm", ""),
    "fc_base_len": (3.20, 0.02, "CDm", ""),
    "fc_neck_d": (6.98, 0.02, "CDm", ""),
    "fc_neck_len": (1.10, 0.02, "CDm", ""),
    "fc_thread_d": (8.00, 0.02, "CDm", "M8 x 0.75 (IEC 61754-13)"),
    "fc_thread_len": (3.74, 0.02, "CDm", ""),
    "fc_bore_d": (6.08, 0.02, "CDm", ""),
    "fc_key_w": (2.15, 0.0, "STD", "keyway, IEC 61754-13"),
    # FC/PC plugs, sleeves and armored cables (the -B fiber set); FIT values from P1 and P2, V2 as a check
    "plug_nut_d": (8.49, 0.16, "FIT", "knurled grip; r_exc + r_col outer limbs, P1 8.50 +- 0.05 (fit) +- 0.13 (P1's f, +-3 %); V2 8.59 (P2, the P1 photograph at 0.4 scale, 8.27)"),
    "plug_nut_front_d": (9.3, 0.4, "EST", "plain threaded front band; must clear M8 x 0.75 (so >= 9.0); the body hides it in every view"),
    "plug_nut_front_len": (4.4, 0.5, "FIT", "plain front band: the seated (collection) nut's knurl ends at z -67.0 (P1, unwrapped onto the model surface)"),
    "plug_knurl_len": (9.5, 0.7, "FIT", "knurl between its chamfer highlights, P1: collection z -76.5 to -67.0, excitation -80 to -71 (that nut sits 3.5 mm further back); a plain ring of about 2.1 follows it (collection 2.05, excitation 2.2 to the step; P5 1.2 at 1.25 mm/px)"),
    "plug_nut_len": (16.0, 0.5, "FIT", "nut face at the receptacle neck (seated) to the step onto the sleeve: the collection plug's step at z -78.55 (P1, local fit with sloped levels, window spread 0.09; P2 -78.97), recon/plug_detail.py. In P1 the excitation nut steps at -82.18, 3.6 mm further back like its knurl, so it is nearly unscrewed (the thread is 3.74 long)"),
    "plug_knurl_n": (30, 2, "FIT", "straight flutes: theta periodogram of the unwrapped knurl, P1 collection 30 (29 to 32 per 0.5 mm slice), excitation 28 to 32 (two or three usable slices)"),
    "plug_sleeve_d": (6.76, 0.12, "FIT", "smooth connector sleeve (strain relief), P1 6.75 +- 0.04 (fit) +- 0.11 (P1's f, +-3 %) (P2, the P1 photograph at 0.4 scale, 6.85); the video unit's sleeve is hexagonal (V2 projected width 6.68)"),
    "plug_sleeve_len": (23.3, 1.0, "FIT", "step to the start of the armor, taper included: collection z -78.55 (nut step, local fit) to -101.89 (armor start, taper fit) in P1, recon/plug_detail.py; the excitation's armor starts about 2.9 mm further back while its sleeve hole is level with the collection's, so its connector body is about 3 mm longer at the rear"),
    "plug_taper_len": (3.4, 1.0, "FIT", "the sleeve's rear end as a linear ramp blurred like the same plug's nut step: P1 collection 3.39 +- 0.29 (fit), rms within 5 % of its minimum from 2.5 to 4.5 (recon/plug_detail.py taper_fit); the excitation plug's nut-step blur (2.7 mm) is too wide to separate a taper"),
    "plug_hole_d": (1.5, 0.5, "FIT", "radial hole in the sleeve (set screw or potting port): dark spots 1.2 and 2.0 long in z (P1)"),
    "plug_hole_from_step": (14.9, 0.7, "FIT", "hole center behind the seated nut's step: z -93.44 (collection, step -78.55) and -93.35 (excitation), P1; both holes sit 34.9 behind the body's rear face"),
    "plug_hole_theta_excitation": (171.0, 5.0, "FIT", "hole angle about the plug axis from +X (+Y = 90), P1; the sleeves turn with the cable, so this is the photographed state"),
    "plug_hole_theta_collection": (73.0, 5.0, "FIT", "as above, collection plug, P1"),
    "cable_d": (5.0, 0.15, "PS", "stainless-steel BX armor over the ridges: Ocean's jacket table (optical-fiber technical information page) gives 5.0 mm (fully interlocked BX 7.0, silicone monocoil 5.6). P1, each cable between its own two outlines on white background (recon/armor_check.py): 4.93 (excitation, 29 positions over 14.5 mm) and 4.89 (collection, 14), 4.87 +- 0.15 after the closed loop (the model's Ø4.00 render reads 4.03 to 4.04). The earlier 4.00 summed the two plugs' outer outlines, which cancels only a sideways drift common to both cables; near the boots the excitation cable sits 0.6 mm and the collection cable 0.3 mm inward"),
    "armor_pitch": (2.45, 0.2, "FIT", "ridge period along z on the armor unwrapped at Ø5.0, P1: collection 2.38, excitation 2.55 (2.37 and 2.52 at the earlier Ø4.0; 10 mm window from 1.4 mm behind the armor start; on the model's own render the method returns the model's pitch to 0.2 %); two crests per period (the half period, 1.2, dominates at some angles), as in interlocked BX armor, a helically wound strip (drawn as rings: the hand isn't resolved). The video unit's finer armor reads 2.0 (V2)"),
    "cable_stub": (120.0, 0.0, "EST", "length of armored cable drawn behind each plug; route the rest in the assembly"),
    "cable_min_bend_r": (50.0, 20.0, "EST", "typical for stainless-armored 600 um fiber; not published for the ORP"),
    # ORP-LWD-47, drawing CD_ORP-LWD-47 (x from the barrel's front face)
    "lwd_total": (98.370, 0.0, "CD", "3.873 in., front face to the stalk's shoulder"),
    "lwd_thread": (6.0, 0.0, "CD", "M7 x 0.5 external, into the boss"),
    "lwd_d": (25.400, 0.0, "CD", "1.000 in."),
    "lwd_collar_d": (28.575, 0.0, "CD", "1.125 in."),
    "lwd_collar_from_front": (10.20, 0.02, "CDm", "printed 10.168 to the collar edge; 10.20 where its chamfer starts"),
    "lwd_collar_len": (11.11, 0.02, "CD", "0.438 in. (11.113)"),
    "lwd_chamfer": (0.78, 0.02, "CDm", "front edge and both collar edges, 45 deg"),
    "lwd_barrel_len": (66.39, 0.02, "CDm", "front face to the barrel's rear face"),
    "lwd_rear_chamfer": (1.00, 0.03, "CDm", "rear edge, 1.02 x 0.99"),
    "lwd_stalk_d": (9.52, 0.02, "CDm", "3/8 in. stalk, 32.0 long"),
    "lwd_aperture_d": (20.10, 0.05, "CDm", "front bore (two circles, 20.02 and 20.12, in the front view)"),
    "lwd_lens_recess": (3.0, 2.0, "EST", "lens set back from the front face; P3 shows the bore wall but its edge picks scatter 1.25 to 12.27 mm (recon/lwd_bore_picks.py)"),
    "wd_lwd": (47.0, 1.0, "PS", "working distance (20 to 100 mm available): lens-barrel page, Oct 2025 brochure p. 9 and Feb 2026 Raman applications brochure p. 6; none of them, nor CD_ORP-LWD-47 (dimensions only), names the reference face. Measured from the barrel's front face (assumed)"),
}


def v(name):
    return P[name][0]


def _derive():
    """Frame numbers derived from P (drawing x runs from the rear end of the FC threads)."""
    global Z_THREAD_END, Z_REAR, Z_FRONT, X_STRAIGHT, X_CHAMF, Y_TOP, Y_BOT, X_BODY_C, FC_X, Z_LWD_FRONT, Z_SHAFT_TIP, DATUMS
    Z_THREAD_END = -v("rear_to_boss_front")                     # -66.53
    Z_REAR = Z_THREAD_END + v("fc_thread_proud")                # -58.49, body rear face
    Z_FRONT = Z_REAR + v("body_len")                            # -4.49, body front face
    X_STRAIGHT = v("body_w") / 2 - v("axis_off_x")              # +6.759, straight side
    X_CHAMF = -v("body_w") / 2 - v("axis_off_x")                # -16.479, chamfered side
    Y_TOP = v("body_h") / 2 - v("axis_off_y")                   # +6.629
    Y_BOT = -v("body_h") / 2 - v("axis_off_y")                  # -8.109
    X_BODY_C = -v("axis_off_x")                                 # body width center
    FC_X = {"excitation": X_BODY_C - v("fc_x")[1], "collection": X_BODY_C + v("fc_x")[1]}   # -10.36, +0.64
    Z_LWD_FRONT = v("lwd_total")                                # 98.37
    Z_SHAFT_TIP = v("shaft_len")                                # 50.80
    DATUMS = {
        "focus": {"origin": (0.0, 0.0, Z_LWD_FRONT + v("wd_lwd")), "normal": (0.0, 0.0, 1.0),
                  "note": "ORP-LWD-47 focus, WD 47 from the barrel's front face (BOM C22b configuration)"},
        "focus_standard": {"origin": (0.0, 0.0, Z_SHAFT_TIP + v("wd_standard")), "normal": (0.0, 0.0, 1.0),
                           "note": "standard 2 in. shaft and lens, WD 7 from the tip"},
        "shaft": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": v("shaft_d"),
                  "note": "probe axis; the boss's front face, where a shaft or barrel seats (M7 x 0.5)"},
        "lwd_barrel": {"origin": (0.0, 0.0, Z_LWD_FRONT - v("lwd_barrel_len")), "normal": (0.0, 0.0, 1.0),
                       "diameter": v("lwd_d"), "length": v("lwd_barrel_len"),
                       "note": "1.000 in. clamping surface; origin at the barrel's rear face"},
        "lwd_collar_rear": {"origin": (0.0, 0.0, Z_LWD_FRONT - v("lwd_collar_from_front") - v("lwd_collar_len")),
                            "normal": (0.0, 0.0, 1.0), "diameter": v("lwd_collar_d"),
                            "note": "rear shoulder of the 1.125 in. collar: an axial stop for a 1 in. bore mount"},
        "lwd_front": {"origin": (0.0, 0.0, Z_LWD_FRONT), "normal": (0.0, 0.0, 1.0), "diameter": v("lwd_d")},
        "body_bottom": {"origin": (X_BODY_C, Y_BOT, (Z_REAR + Z_FRONT) / 2), "normal": (0.0, -1.0, 0.0),
                        "note": "bottom cover plate; flat 54.0 x 23.2 face with two flush screws (no photo shows it; the drawing's view from below does)"},
        "body_top": {"origin": (X_BODY_C, Y_TOP, (Z_REAR + Z_FRONT) / 2), "normal": (0.0, 1.0, 0.0)},
        "fiber_excitation": {"origin": (FC_X["excitation"], 0.0, Z_THREAD_END), "normal": (0.0, 0.0, -1.0),
                             "note": "FC/PC receptacle, 105 um excitation fiber to the laser (FC/PC)"},
        "fiber_collection": {"origin": (FC_X["collection"], 0.0, Z_THREAD_END), "normal": (0.0, 0.0, -1.0),
                             "note": "FC/PC receptacle, 600 um collection fiber to the spectrometer (SMA 905)"},
    }


def set_params(**kw):
    """Override parameter values (used by the photo fits), keeping each entry's provenance fields."""
    for k, val in kw.items():
        old = P[k]
        P[k] = (val,) + tuple(old[1:])
    _derive()


_derive()

BLACK = (0.10, 0.10, 0.11)
STEEL = (0.74, 0.75, 0.77)
MARK = (0.80, 0.80, 0.80)
LABEL = (0.96, 0.96, 0.95)
GLASS = (0.55, 0.70, 0.80)


# ------------------------------------------------------------------------------------------------
def _plan_outline() -> cq.Workplane:
    """Body plan (X, Z) with the chamfer and R2 vertical fillets, extruded over the full height (Y)."""
    c, r = v("chamfer_leg"), v("r_vertical")
    pts = [(X_STRAIGHT, Z_REAR), (X_STRAIGHT, Z_FRONT), (X_CHAMF + c, Z_FRONT), (X_CHAMF, Z_FRONT - c), (X_CHAMF, Z_REAR)]
    # sketch on XZ: local x = X, local y = Z only if we use a plane with xDir=X and normal=-Y
    pl = cq.Plane(origin=(0, Y_BOT, 0), xDir=(1, 0, 0), normal=(0, 1, 0))   # local (x, y) -> (X, -Z)
    loc = [(x, -z) for x, z in pts]
    w = cq.Workplane(pl).polyline(loc).close().extrude(v("body_h"))
    w = w.edges("|Y").edges(cq.selectors.BoxSelector((X_STRAIGHT - 30, Y_BOT - 1, Z_FRONT - c - 1),
                                                     (X_STRAIGHT + 1, Y_TOP + 1, Z_FRONT + 1))).fillet(r)
    return w


def _edge_break(solid: cq.Shape) -> cq.Shape:
    """R0.5 on the edges of the top and bottom faces, except along the rear face."""
    edges = []
    for e in solid.Edges():
        bb = e.BoundingBox()
        on_cap = abs(bb.ymax - Y_TOP) < 1e-3 and abs(bb.ymin - Y_TOP) < 1e-3 or \
            abs(bb.ymax - Y_BOT) < 1e-3 and abs(bb.ymin - Y_BOT) < 1e-3
        at_rear = abs(bb.zmax - Z_REAR) < 1e-3 and abs(bb.zmin - Z_REAR) < 1e-3
        if on_cap and not at_rear:
            edges.append(e)
    try:
        return solid.fillet(v("r_edge"), edges)
    except Exception:  # pragma: no cover - keep the sharp body if OCC cannot fillet
        return solid


def body_parts(markings: bool = True) -> dict:
    outer = _edge_break(_plan_outline().val())
    y_seam = Y_BOT + v("cover_t")
    big = 200.0
    housing = outer.cut(L.box(-big, big, Y_BOT - 1, y_seam, -big, big).val())
    cover = outer.intersect(L.box(-big, big, Y_BOT - 1, y_seam, -big, big).val())
    # rear: the connector plate's outline (0.15 groove) and the slot under it
    x_in0, x_in1 = X_CHAMF + v("wall_side"), X_STRAIGHT - v("wall_side")
    y_plate_top = Y_TOP - v("wall_top")
    y_plate_bot = y_seam + v("rear_gap_h")
    slot = L.box(x_in0, x_in1, y_seam, y_plate_bot, Z_REAR - 1, Z_REAR + 1.0).val()
    housing = housing.cut(slot)
    for (a0, a1, b0, b1) in [(x_in0, x_in0 + 0.15, y_plate_bot, y_plate_top), (x_in1 - 0.15, x_in1, y_plate_bot, y_plate_top),
                             (x_in0, x_in1, y_plate_top - 0.15, y_plate_top)]:
        housing = housing.cut(L.box(a0, a1, b0, b1, Z_REAR - 1, Z_REAR + 0.3).val())
    # boss (part of the housing): straight, then a 45 deg chamfer to the shoulder at Z = 0
    rb, cb = v("boss_d") / 2, v("boss_chamfer")
    boss = L.revolve_profile([(0, Z_FRONT - 0.5), (rb, Z_FRONT - 0.5), (rb, -cb), (rb - cb, 0.0), (0, 0.0)]).val()
    housing = housing.fuse(boss)
    # flat-head Phillips screws, flush with the top, on the body's width center
    screws = []
    for zd in v("screw_z"):
        z = Z_THREAD_END + zd
        rh = v("screw_head_d") / 2
        housing = housing.cut(_ycyl(rh + 0.05, Y_TOP - 0.4, Y_TOP + 1, X_BODY_C, z))
        screw = _ycyl(rh, Y_TOP - 0.4, Y_TOP - 0.01, X_BODY_C, z)
        for ang in (45.0, 135.0):
            slot = L.box(-1.2, 1.2, Y_TOP - 0.7, Y_TOP + 1, -0.28, 0.28).val()
            slot = slot.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang).translate(cq.Vector(X_BODY_C, 0, z))
            screw = screw.cut(slot)
        screws.append(screw)
    # the same two screws, flush, in the bottom cover: CD_ORP-XXX's second isometric is a view from below
    # (recon/drawing_bottom_view.py), and their heads sit at the top screws' X and Z to 0.13 mm
    bottom = []
    for zd in v("screw_z"):
        z = Z_THREAD_END + zd
        rh = v("screw_head_d") / 2
        cover = cover.cut(_ycyl(rh + 0.05, Y_BOT - 1, Y_BOT + 0.4, X_BODY_C, z))
        screw = _ycyl(rh, Y_BOT + 0.01, Y_BOT + 0.4, X_BODY_C, z)
        for ang in (45.0, 135.0):
            slot = L.box(-1.2, 1.2, Y_BOT - 1, Y_BOT + 0.7, -0.28, 0.28).val()
            slot = slot.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang).translate(cq.Vector(X_BODY_C, 0, z))
            screw = screw.cut(slot)
        bottom.append(screw)
    out = {"body_housing": (housing, BLACK, "aluminum, hard anodized"),
           "body_cover": (cover, BLACK, "aluminum, hard anodized")}
    for i, s in enumerate(screws):
        out[f"cover_screw_{i + 1}"] = (s, STEEL, "stainless steel")
    for i, s in enumerate(bottom):
        out[f"bottom_screw_{i + 1}"] = (s, STEEL, "stainless steel")
    if markings:
        out.update(_markings("label" if markings == "label" else "engraved"))
    return out


def _ycyl(r, y0, y1, x, z):
    """Cylinder along +Y."""
    return cq.Workplane(cq.Plane(origin=(x, y0, z), xDir=(1, 0, 0), normal=(0, 1, 0))).circle(r).extrude(y1 - y0).val()


# Text on the top face, read from behind the probe (the reader at -Z looking toward +Z): baseline along -X,
# letter tops toward +Z. TOP_PLANE has normal +Y, local x = +X, local y = -Z; a 180 deg turn about Y gives that.
def _text_top(s, size, x, z, y, thick=0.03):
    w = cq.Workplane(cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))).text(
        s, size, thick, kind="regular", halign="center", valign="center")
    return w.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180.0).translate(cq.Vector(x, y, z))


# Text read along the body on the top face (letter tops toward +X, reading toward +Z): the kit label.
def _text_top_axial(s, size, x, z, y, thick=0.03):
    w = cq.Workplane(cq.Plane(origin=(x, y, z), xDir=(0, 0, 1), normal=(0, 1, 0))).text(
        s, size, thick, kind="regular", halign="center", valign="center")
    return w.val()


MARK_POS = {   # top face, mm in the part frame: engraving mapped from P1, label from V2 (recon/top_face_map.py)
    "labels_z": -56.9, "labels_size": 1.1,                       # COLLECTION / EXCITATION over each receptacle
    "warn_title_z": -34.75, "warn_title_size": 1.9,              # WARNING
    "warn_z0": -39.0, "warn_pitch": 2.7, "warn_size": 1.6,       # five lines, AVOID EXPOSURE (front) to PROBE APERTURE (rear)
    "warn_x": -4.6,
    "word_z": -23.8, "word_size": 2.9, "word_x": -4.55,          # wordmark, 17.7 mm long in P1
    "logo_xz": (-4.0, -17.0), "logo_d": 7.5,                     # spiral logo (a stand-in ring of the same size)
    "kit_label_x": (-13.9, 4.9), "kit_label_z": (-57.2, -14.0),  # the kit label seen on the video unit (V2 0:06.5)
    "kit_text_x": (0.0, -5.4, -10.9), "kit_text_size": 4.1,
}


def _markings(style: str = "engraved") -> dict:
    """Engraved warning, wordmark, logo and port labels on the top face; style "label" adds the white kit
    label that the unit in Ocean's videos carries over them (it covers the engraving and both screws)."""
    m = MARK_POS
    yt = Y_TOP
    shapes = [_text_top("COLLECTION", m["labels_size"], FC_X["collection"], m["labels_z"], yt),
              _text_top("EXCITATION", m["labels_size"], FC_X["excitation"], m["labels_z"], yt),
              _text_top("WARNING", m["warn_title_size"], m["warn_x"], m["warn_title_z"], yt)]
    warn = ["AVOID EXPOSURE", "VISIBLE/INVISIBLE", "LASER RADIATION", "IS EMITTED FROM", "PROBE APERTURE"]
    for i, line in enumerate(warn):
        shapes.append(_text_top(line, m["warn_size"], m["warn_x"], m["warn_z0"] - i * m["warn_pitch"], yt))
    shapes.append(_text_top("OceanOptics", m["word_size"], m["word_x"], m["word_z"], yt))
    lx, lz = m["logo_xz"]
    ro = m["logo_d"] / 2
    logo = L.ring(ro, ro - 1.1, 0, 0.03).val().fuse(L.ring(ro * 0.45, ro * 0.45 - 0.6, 0, 0.03).val())
    logo = logo.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90).translate(cq.Vector(lx, yt, lz))
    shapes.append(logo)
    out = {"markings": (cq.Compound.makeCompound(shapes), MARK, "engraving (color fill)")}
    if style == "label":
        (x0, x1), (z0, z1) = m["kit_label_x"], m["kit_label_z"]
        out["kit_label"] = (L.box(x0, x1, yt, yt + 0.10, z0, z1).val(), LABEL, "printed label")
        zc = (z0 + z1) / 2
        txt = [_text_top_axial(t, m["kit_text_size"], x, zc, yt + 0.10) for t, x in
               zip(("ORP-532-B-KIT01", "ORP-532-B", "SN:ORP-XXXXXX"), m["kit_text_x"])]
        out["kit_label_text"] = (cq.Compound.makeCompound(txt), BLACK, "print")
    return out


def fc_receptacle(x: float) -> cq.Shape:
    z0 = Z_THREAD_END
    rt, rn, rb = v("fc_thread_d") / 2, v("fc_neck_d") / 2, v("fc_base_d") / 2
    z1 = z0 + v("fc_thread_len")
    z2 = z1 + v("fc_neck_len")
    prof = [(v("fc_bore_d") / 2, z0), (rt - 0.35, z0), (rt, z0 + 0.35), (rt, z1), (rn, z1), (rn, z2), (rb, z2), (rb, Z_REAR + 0.5),
            (v("fc_bore_d") / 2, Z_REAR + 0.5)]
    sh = L.revolve_profile(prof).val()
    # thread crests (M8 x 0.75) as shallow grooves, so renders read as a thread
    for k in range(4):
        zc = z0 + 0.6 + 0.75 * k
        sh = sh.cut(L.ring(rt + 1, rt - 0.25, zc, zc + 0.3).val())
    key = L.box(-v("fc_key_w") / 2, v("fc_key_w") / 2, 0, rt + 1, z0 - 1, z0 + 1.2).val()
    key = key.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -140.0)   # keyway at -50 deg (rear view)
    sh = sh.cut(key)
    sleeve = L.ring(1.78, 1.25, z0 + 0.8, Z_REAR).val()
    return sh.fuse(sleeve).translate(cq.Vector(x, 0, 0))


def fc_plug_and_cable(x: float, stub: float, name: str = "collection") -> dict:
    """FC/PC plug on stainless armored cable, going -Z: coupling nut (plain front band, straight knurl, plain
    rear ring), smooth connector sleeve with a radial hole and a tapered rear end, then a straight stub of
    stainless-steel BX armor, Ø5.0 (two grooves per pitch; the real strip is wound as a helix of unknown
    hand, drawn here as rings). Modeled seated, as the collection plug in P1."""
    z_nut_front = Z_THREAD_END + v("fc_thread_len") + 0.2     # nut face just short of the neck
    z_nut_rear = z_nut_front - v("plug_nut_len")
    rn, rf, rt = v("plug_nut_d") / 2, v("plug_nut_front_d") / 2, v("fc_thread_d") / 2
    zb = z_nut_front - v("plug_nut_front_len")                 # end of the plain front band
    c = 0.35
    nut = L.revolve_profile([(rt, z_nut_front), (rf - c, z_nut_front), (rf, z_nut_front - c), (rf, zb + 0.3), (rn, zb),
                             (rn, z_nut_rear + c), (rn - c, z_nut_rear), (rt - 0.6, z_nut_rear), (rt - 0.6, zb), (rt, zb)]).val()
    n = int(v("plug_knurl_n"))
    zk1 = zb - 0.6                                             # straight knurl behind the band
    zk0 = max(zb - v("plug_knurl_len") + 0.4, z_nut_rear + 0.8)
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        nut = nut.cut(L.cyl(0.16, zk0, zk1, x=(rn + 0.04) * math.cos(a), y=(rn + 0.04) * math.sin(a)).val())
    if zk0 - 0.6 > z_nut_rear + 0.8:                           # chamfer groove at the knurl's rear end
        nut = nut.cut(L.ring(rn + 0.1, rn - 0.25, zk0 - 0.55, zk0 - 0.15).val())
    rs, ra = v("plug_sleeve_d") / 2, v("cable_d") / 2
    z_sl_rear = z_nut_rear - v("plug_sleeve_len")
    sleeve = L.revolve_profile([(0, z_nut_rear), (rs - 0.2, z_nut_rear), (rs, z_nut_rear - 0.2), (rs, z_sl_rear + v("plug_taper_len")),
                                (ra + 0.35, z_sl_rear), (0, z_sl_rear)]).val()
    zh = z_nut_rear - v("plug_hole_from_step")
    th = math.radians(v(f"plug_hole_theta_{name}") if f"plug_hole_theta_{name}" in P else 90.0)
    hole = cq.Workplane(cq.Plane(origin=(0, 0, zh), xDir=(0, 0, 1), normal=(math.cos(th), math.sin(th), 0))).circle(v("plug_hole_d") / 2).extrude(rs + 1).val()
    sleeve = sleeve.cut(hole)
    z_c0, z_c1 = z_sl_rear - stub, z_sl_rear
    cable = L.cyl(ra, z_c0, z_c1).val()
    pitch = v("armor_pitch")
    if stub > 2 * pitch:
        nr = int((z_c1 - z_c0) / pitch)
        rings = None
        for k in range(nr):
            z = z_c1 - (k + 0.5) * pitch
            g = L.ring(ra + 0.1, ra - 0.3, z - 0.45, z + 0.45).val()             # main groove (P1: wide, dark)
            g = g.fuse(L.ring(ra + 0.1, ra - 0.08, z - 0.5 * pitch - 0.1, z - 0.5 * pitch + 0.1).val())  # faint interlock lip
            rings = g if rings is None else rings.fuse(g)
        if rings is not None:
            cable = cable.cut(rings)
    t = cq.Vector(x, 0, 0)
    return {"nut": nut.translate(t), "plug": sleeve.translate(t), "cable": cable.translate(t)}


def standard_shaft() -> cq.Shape:
    r, c, L0 = v("shaft_d") / 2, v("shaft_chamfer"), v("shaft_len")
    rw, rec = v("shaft_window_d") / 2, v("shaft_window_recess")
    tube = L.revolve_profile([(rw, 0.0), (r - c, 0.0), (r, c), (r, L0 - c), (r - c, L0), (rw, L0)]).val()
    window = L.cyl(rw, L0 - rec - 1.5, L0 - rec).val()
    return tube, window


def lwd47() -> tuple:
    zf = Z_LWD_FRONT
    R, Rc, c = v("lwd_d") / 2, v("lwd_collar_d") / 2, v("lwd_chamfer")
    zc0 = zf - v("lwd_collar_from_front")
    zc1 = zc0 - v("lwd_collar_len")
    zb = zf - v("lwd_barrel_len")
    rs, ra = v("lwd_stalk_d") / 2, v("lwd_aperture_d") / 2
    rec = v("lwd_lens_recess")
    cr = v("lwd_rear_chamfer")
    prof = [(ra, zf), (R - c, zf), (R, zf - c), (R, zc0), (Rc - c, zc0), (Rc, zc0 - c), (Rc, zc1 + c), (Rc - c, zc1),
            (R, zc1), (R, zb + cr), (R - cr, zb), (rs, zb), (rs, 0.0), (0.0, 0.0), (0.0, zf - rec - 4.0), (ra - 1.2, zf - rec - 4.0),
            (ra - 1.2, zf - rec), (ra, zf - rec)]
    barrel = L.revolve_profile(prof).val()
    lens = L.cyl(ra - 1.2, zf - rec - 3.0, zf - rec - 0.6).val()
    ring = L.ring(ra, ra - 1.2, zf - rec, zf - rec + 0.8).val()
    return barrel.fuse(ring), lens


def parts(barrel: str = "lwd47", fibers: bool = True, markings: bool = True, stub: float | None = None) -> dict:
    out = body_parts(markings=markings)
    for name, x in FC_X.items():
        out[f"fc_receptacle_{name}"] = (fc_receptacle(x), STEEL, "stainless steel")
        if fibers:
            p = fc_plug_and_cable(x, v("cable_stub") if stub is None else stub, name)
            out[f"fc_nut_{name}"] = (p["nut"], STEEL, "stainless steel")
            out[f"fc_plug_{name}"] = (p["plug"], STEEL, "stainless steel")
            out[f"armor_{name}"] = (p["cable"], (0.66, 0.67, 0.69), "stainless steel armor")
    if barrel == "standard":
        tube, window = standard_shaft()
        out["shaft"] = (tube, STEEL, "316 stainless steel")
        out["shaft_window"] = (window, GLASS, "sapphire window / lens")
    elif barrel == "lwd47":
        b, lens = lwd47()
        out["lwd47_barrel"] = (b, STEEL, "316 stainless steel")
        out["lwd47_lens"] = (lens, GLASS, "focusing lens")
    elif barrel != "none":
        raise ValueError(barrel)
    return out


def drawing(barrel: str = "lwd47", fibers: bool = True, markings: bool = True):
    shapes = [s for s, _, _ in parts(barrel, fibers, markings).values()]
    return cq.Workplane("XY").add(cq.Compound.makeCompound(shapes))


def build(source: str = "auto", barrel: str = "lwd47", fibers: bool = True, markings: bool = True):
    return L.choose(HERE, lambda: drawing(barrel, fibers, markings), source)


if __name__ == "__main__":
    import time
    t = time.time()
    for cfg in ("lwd47", "standard"):
        wp, used = build(barrel=cfg)
        bb = wp.val().BoundingBox()
        print(cfg, used, "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax),
              "valid", wp.val().isValid(), "%.1f s" % (time.time() - t))
