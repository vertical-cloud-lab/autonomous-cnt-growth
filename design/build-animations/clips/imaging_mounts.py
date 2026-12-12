#!/usr/bin/env python3
"""Imaging mounts: the purge spacers and viewports on the cell's side ports, the filter cell, the telecentric
camera on its post, and the backlight on its bracket (PR 70, ping B).

Parts are the in-situ module's model (design/in-situ/cad/model.py); its chamber is that model's placeholder for
the growth cell. The in-situ module has no written assembly instructions; the order follows its design review's assembly
row (design/in-situ/options.md: each purge ring slides in along the port axis before the viewport goes on; the
backlight drops onto its bracket; nothing needs flipping) and its BOM notes
(design/in-situ/bom.csv): studs in each purge spacer's port-face taps because a bolt can't be fed in from the
24 mm gap behind the port flange (C31); 1/4-28 bolts into the spacer's outer taps (C28); the filter cell's pocket
takes the bandpass filter, then the KG3 glass, held by an SM2 retaining ring (C7, C15); BA2 bases bolted to the
deck with two 1/4-20 x 3/4 in. screws (C17, C25); the backlight bracket's slotted counterbores (C24, C26, C27).
Custom pieces: the two purge spacers (C11), the filter cell (C7) and the backlight bracket (C24). No torques are
given in the in-situ documents; CF joints are closed in a star pattern until the flanges meet.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/imaging_mounts.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

M = "insitu"


def main(quick: bool) -> dict:
    c = E.Clip("imaging-mounts", "Imaging mounts: camera, backlight and purged viewports", quick=quick)
    c.load(M)
    ctx = c.parts(M, ["chamber_body", "base_flange", "lid", "aux_blank_kf40", "port_flange_cam", "port_flange_bl",
                      "port_flange_top", "heater_stage", "stage_posts", "substrate_1", "substrate_2",
                      "substrate_3"])
    c.parts(M, ["gasket_cam_port", "purge_spacer_cam", "gasket_cam_vp", "viewport_cam", "window_cam",
                "gasket_bl_port", "purge_spacer_bl", "gasket_bl_vp", "viewport_bl", "window_bl",
                "gasket_top", "viewport_top", "window_top",
                "filter_cell", "bandpass_filter", "kg3_filter", "retaining_ring", "telecentric_lens", "camera",
                "lens_clamp", "lens_clamp_caps", "clamp_setscrew", "base_cam", "post_holder_cam", "post_cam",
                "base_screw_cam", "deck_screw_cam_1", "deck_screw_cam_2",
                "backlight", "backlight_bracket", "bracket_screw_1", "bracket_nut_1", "bracket_screw_2",
                "bracket_nut_2", "base_bl", "post_holder_bl", "post_bl", "base_screw_bl", "deck_screw_bl_1",
                "deck_screw_bl_2"])
    side = {}
    for s in ("cam", "bl"):
        side[s] = dict(studs=[f"cf_stud_{s}_port_{k}" for k in range(1, 7)],
                       nuts=[f"cf_nut_{s}_port_{k}" for k in range(1, 7)],
                       bolts=[f"cf_bolt_{s}_vp_{k}" for k in range(1, 7)])
        for v in side[s].values():
            c.parts(M, v)
    top_bolts = c.parts(M, [f"cf_bolt_top_{k}" for k in range(1, 7)])
    top_nuts = c.parts(M, [f"cf_nut_top_{k}" for k in range(1, 7)])
    c.ground = set()

    c.card("Imaging mounts: camera, backlight and purged viewports",
           ["The forest is imaged in silhouette: a 470 nm backlight on one side port, a telecentric lens and "
            "camera on the other. Windows coat with carbon in a run, so each viewport sits on a purge spacer "
            "that flows gas past the glass.",
            "Parts are the in-situ model's; its chamber is a placeholder for the growth cell. "
            "The order follows the in-situ BOM's notes."])

    # ---------------------------------------------------------------- stock
    custom = ["purge_spacer_cam", "purge_spacer_bl", "filter_cell", "backlight_bracket"]
    blanks, lay, x = [], {}, -260.0
    for n in custom:
        b = np.array(c.items[n].mesh.bounds)
        w = b[1] - b[0]
        off = np.array([x + w / 2 - (b[0] + b[1]) / 2, -260.0 - (b[2] + b[3]) / 2, -60.0 - b[4]])
        lay[n] = off
        a = 2.0
        if n == "backlight_bracket":
            nm = c.box(f"stock_{n}", (b[0] - a, b[1] + a, b[2] - a, b[3] + a, b[4] - a, b[5] + a))
        else:
            r = max(b[3] - b[2], b[5] - b[4]) / 2 + a
            nm = c.rod(f"stock_{n}", (b[0] - a, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2), (1, 0, 0), r, w + 2 * a,
                       color="#b4bcc4" if "spacer" in n else "#cfd4d9")
        lay[nm] = off
        blanks.append(nm)
        x += max(w, 60.0) + 40.0
    c.stock(custom, blanks, "Turn the purge spacers and filter cell; mill the bracket",
            "Spacers: 304L bar, knife edges both faces · cell and bracket: 6061",
            "Each spacer's purge groove is fed by a welded 1/4 in. tube stub", prefer=(250, 35), layout=lay,
            keep=False)
    c.show(ctx, state="plain")              # the chamber comes in after the stock, so it can't crowd that frame

    # ---------------------------------------------------------------- camera port
    cam = side["cam"]
    c.fit(["gasket_cam_port", "purge_spacer_cam"] + cam["studs"], (1, 0, 0), 90,
          "Put the camera-side purge spacer on the port",
          "Copper gasket, then the spacer with six 1/4-28 studs",
          "Studs first, 22 mm into its taps · 1/8 in. hex key", focus=["purge_spacer_cam", "port_flange_cam"],
          prefer=(215, 20), margin=1.5)
    c.fasten([], cam["nuts"], (1, 0, 0), "Nut the studs behind the port flange",
             "1/4-28 nuts in the 24 mm gap · 7/16 in. wrench",
             "Star pattern in small steps until the flanges meet",
             focus=cam["nuts"] + ["port_flange_cam"], prefer=(200, 30), spread=70, margin=1.5)
    c.fit(["gasket_cam_vp", "viewport_cam", "window_cam"], (1, 0, 0), 60, "Fit the camera viewport",
          "Copper gasket, then the 2.75 in. fused-silica viewport", "Clean gloves: no fingerprints on the glass",
          focus=["viewport_cam", "purge_spacer_cam"], prefer=(215, 20), margin=1.5)
    c.fasten(cam["bolts"], [], (1, 0, 0), "Bolt the viewport to the spacer",
             "Six 1/4-28 x 1-3/8 in. bolts into the outer taps · 7/16 in. wrench",
             "Star pattern in small steps until the flanges meet", focus=cam["bolts"] + ["viewport_cam"],
             prefer=(215, 20), margin=1.5)

    # ---------------------------------------------------------------- backlight port
    bl = side["bl"]
    c.fit(["gasket_bl_port", "purge_spacer_bl"] + bl["studs"], (-1, 0, 0), 90,
          "Put the backlight-side purge spacer on the port",
          "Copper gasket, then the spacer with its six studs", "Same as the camera side",
          focus=["purge_spacer_bl", "port_flange_bl"], prefer=(325, 20), margin=1.5)
    c.fasten([], bl["nuts"], (-1, 0, 0), "Nut the studs behind the port flange",
             "1/4-28 nuts · 7/16 in. wrench", "Star pattern in small steps until the flanges meet",
             focus=bl["nuts"] + ["port_flange_bl"], prefer=(340, 30), spread=70, margin=1.5)
    c.fit(["gasket_bl_vp", "viewport_bl", "window_bl"], (-1, 0, 0), 60, "Fit the backlight viewport",
          "Copper gasket, then the fused-silica viewport", focus=["viewport_bl", "purge_spacer_bl"],
          prefer=(325, 20), margin=1.5)
    c.fasten(bl["bolts"], [], (-1, 0, 0), "Bolt the viewport to the spacer",
             "Six 1/4-28 x 1-3/8 in. bolts · 7/16 in. wrench", "Star pattern in small steps",
             focus=bl["bolts"] + ["viewport_bl"], prefer=(325, 20), margin=1.5)

    # ---------------------------------------------------------------- top port
    c.fit(["gasket_top", "viewport_top", "window_top"], (0, 0, -1), 60, "Fit the top viewport",
          "Copper gasket, then the viewport", "Kept for the Raman or reflectivity probe",
          focus=["viewport_top", "port_flange_top"], prefer=(240, 40), margin=1.5)
    c.fasten(top_bolts, top_nuts, (0, 0, -1), "Bolt the top viewport",
             "Six 1/4-28 x 1-3/8 in. bolts with nuts · two 7/16 in. wrenches",
             "Star pattern in small steps until the flanges meet", focus=top_bolts + ["viewport_top"],
             prefer=(240, 40), margin=1.4)

    # ---------------------------------------------------------------- camera port: filters, before the post stack
    c.show(["filter_cell"], state="plain")
    c.fit(["bandpass_filter", "kg3_filter"], (-1, 0, 0), 40, "Load the filter cell",
          "470 nm bandpass first, then the KG3 heat-absorbing glass",
          "The KG3 faces the cell and takes the infrared off", focus=["filter_cell"], prefer=(200, 25),
          margin=1.8)
    cc = c.center(["retaining_ring"])
    c.fit(["retaining_ring"], (-1, 0, 0), 30, "Lock the filters in", "SM2 retaining ring · SM2 spanner wrench",
          focus=["filter_cell"], prefer=(185, 15), spread=40, margin=1.8, spin=((1, 0, 0), cc, 360))

    # ---------------------------------------------------------------- camera: post stack, lens, camera
    c.fit(["base_cam"], (0, 0, -1), 60, "Set the camera's base on the deck", "Thorlabs BA2 mounting base",
          "Deck taps 25.4 mm either side of the optical axis", focus=["base_cam"], prefer=(225, 30), margin=1.6)
    c.fasten(["deck_screw_cam_1", "deck_screw_cam_2"], [], (0, 0, -1), "Bolt the base down",
             "Two 1/4-20 x 3/4 in. cap screws · 3/16 in. hex key", "Snug; no torque given",
             focus=["base_cam"], prefer=(225, 35), margin=1.6, star=False)
    c.fit(["post_holder_cam", "base_screw_cam"], (0, 0, -1), 80, "Fix the post holder to the base",
          "Thorlabs PH6, one 1/4-20 x 1/2 in. cap screw · 3/16 in. hex key", "Snug; no torque given",
          focus=["post_holder_cam", "base_cam"], prefer=(225, 25), margin=1.3)
    c.fit(["post_cam", "clamp_setscrew", "lens_clamp"], (0, 0, -1), 120, "Drop the post and lens clamp in",
          "1/2 in. post, inverted; a 1/4-20 set screw joins it to the clamp",
          "The holder's thumbscrew sets the height", focus=["lens_clamp", "post_holder_cam"], prefer=(225, 25),
          margin=1.2)
    cc = c.center(["telecentric_lens"])
    c.fit(["telecentric_lens"], (1, 0, 0), 60, "Thread the lens onto the filter cell",
          "Edmund 0.5x telecentric lens: M46 x 0.75 filter thread",
          "173 mm working distance: it focuses on the forest", focus=["telecentric_lens", "filter_cell"],
          prefer=(225, 25), margin=1.2, spin=((1, 0, 0), cc, 180))
    cc = c.center(["camera"])
    c.fit(["camera"], (1, 0, 0), 60, "Screw the camera onto the lens",
          "Allied Vision Alvium 1800 U-319m, C-mount", "Mono, 3.45 µm pixels, at least 50 frames a second",
          focus=["camera", "telecentric_lens"], prefer=(225, 25), margin=1.3, spin=((1, 0, 0), cc, 180))
    c.fit(["lens_clamp_caps"], (0, 0, -1), 50, "Close the clamp's split rings on the lens",
          "Lens clamp, 33.5 mm bore", focus=["lens_clamp_caps", "telecentric_lens"], prefer=(225, 25),
          margin=1.3)

    # ---------------------------------------------------------------- backlight: post stack, bracket, light
    c.fit(["base_bl"], (0, 0, -1), 60, "Set the backlight's base on the deck", "Thorlabs BA2 mounting base",
          focus=["base_bl"], prefer=(320, 30), margin=1.6)
    c.fasten(["deck_screw_bl_1", "deck_screw_bl_2"], [], (0, 0, -1), "Bolt the base down",
             "Two 1/4-20 x 3/4 in. cap screws · 3/16 in. hex key", "Snug; no torque given", focus=["base_bl"],
             prefer=(320, 35), margin=1.6, star=False)
    c.fit(["post_holder_bl", "base_screw_bl", "post_bl"], (0, 0, -1), 100, "Fix the post holder and post",
          "Thorlabs PH6 and a 1/2 in. post · 3/16 in. hex key",
          focus=["post_holder_bl", "base_bl", "post_bl"], prefer=(320, 25), margin=1.2)
    cc = c.center(["backlight_bracket"])
    c.fit(["backlight_bracket"], (0, 0, -1), 40, "Screw the bracket onto the post's stud",
          "Custom 6061 bracket, 8-32 tap for the post's stud",
          focus=["backlight_bracket", "post_bl", "post_holder_bl", "base_bl"], prefer=(320, 25), margin=1.2,
          spin=((0, 0, 1), cc, 180))
    c.fit(["backlight", "bracket_nut_1", "bracket_nut_2"], (0, 0, -1), 80, "Set the backlight on the bracket",
          "470 nm collimated LED backlight; two M6 nuts slid into its channel",
          focus=["backlight", "backlight_bracket"], prefer=(320, 20), margin=1.2)
    c.fasten(["bracket_screw_1", "bracket_screw_2"], [], (0, 0, 1), "Screw the light to the bracket",
             "Two M6 x 10 cap screws from below · 5 mm hex key",
             "Slotted counterbores: 6 mm either way to center the light",
             focus=["backlight_bracket", "backlight", "bracket_screw_1", "bracket_screw_2"],
             prefer=(320, -15), spread=60, margin=1.25, star=False)
    c.look(["camera", "telecentric_lens", "viewport_cam", "viewport_bl", "backlight"],
           "Line of sight: backlight, cell, lens, camera", "One axis through both viewports",
           "Focus on the forest by the post's height and the lens clamp", prefer=(250, 15), seconds=2.5,
           unmute=True)
    c.orbit("The imaging mounts, ready to align", "Camera and backlight on posts; purged viewports",
            "Purge flow and alignment come at commissioning", seconds=6.0, degrees=100, el=22, az0=210)
    return c.close(dict(source="design/in-situ/cad/model.py", instructions="design/in-situ/bom.csv notes "
                        "(C7, C11, C15, C17, C24 to C28, C31)"))


if __name__ == "__main__":
    main(E.args_quick())
