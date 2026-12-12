#!/usr/bin/env python3
"""The custom at-line indenter (DEC-524) and its frame, built on its breadboard (PR 70, ping B).

Every part and screw is the mechanical model's (design/mechanical/cad/model.py, build_atline): the 6061 C-frame
column, crosshead arm, brackets, cradle, riser and bend fixture and the 304 punch holder are custom (XM1, from
the M12 bar and M29 rod stock); the stage, piezo, load cell, laser sensor, camera, lens and LED are bought.
Screws are driven along their own axes (the head is the wider end). Hex key sizes are the standard ones for
each socket head (M6: 5 mm, M4: 3 mm, M3: 2.5 mm, 6-32: 7/64 in.); the repo gives no torques for this station,
so none is shown. The specimen riser is drawn as the model has it; ping A's IF-17 load shuttle (Zaber
X-LSM150A, in the BOM) is not in the mechanical model yet.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/atline_indenter.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

KEY = {"SH6MS": "5 mm hex key", "SH4MS": "3 mm hex key", "91292A113": "2.5 mm hex key", "92196A": "7/64 in. hex key"}


def main(quick: bool) -> dict:
    c = E.Clip("atline-indenter", "At-line indenter: the custom frame and its stack", quick=quick)
    m = c.load("mechanical")
    names = [n for n in m if (n.startswith("atline") or n.startswith("screw_") or n in (
        "iso_feet", "specimen_riser", "kinematic_base", "specimen_carrier", "substrate_atline", "forest_atline",
        "laser_bracket", "camera_mount", "lens_mount", "backlight_mount", "backlight_cap", "bend_fixture",
        "bend_rollers", "bend_foil", "forest_bend"))]
    names = [n for n in names if not any(k in n for k in ("insitu", "drv", "collar", "hub", "lug"))]
    c.parts("mechanical", names)
    c.ground = {"atline_base", "iso_feet"}

    def scr(*keys):
        return [n for n in names if n.startswith("screw_") and any(k in n for k in keys)]

    def drive(screws, title, line1, line2="Snug; no torque given", **kw):
        ax = c.screw_dir(screws[0])
        c.fasten(screws, [], ax, title, line1, line2, star=False, thread=10.0, each=0.5, **kw)

    # ---------------------------------------------------------------- stock: the custom 6061 and 304 parts
    custom = ["atline_column", "atline_arm", "laser_bracket", "camera_mount", "lens_mount", "backlight_mount",
              "backlight_cap", "specimen_riser", "atline_cell_bracket", "atline_tip_holder"]
    blanks, lay, x = [], {}, -40.0
    for n in custom:
        b = np.array(c.items[n].mesh.bounds)
        w = b[1] - b[0]
        off = np.array([x + w / 2 - (b[0] + b[1]) / 2, -700.0 - (b[2] + b[3]) / 2, -150.0 - b[4]])
        lay[n] = off
        a = 2.0                                         # stock allowance per side
        col = "#b4bcc4" if n == "atline_tip_holder" else "#cfd4d9"
        if n == "atline_tip_holder":                    # 304 rod (M29)
            r = max(b[1] - b[0], b[3] - b[2]) / 2 + a
            nm = c.rod(f"stock_{n}", ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[4] - a), (0, 0, 1), r, b[5] - b[4] + 2 * a,
                       color=col)
        else:
            nm = c.box(f"stock_{n}", (b[0] - a, b[1] + a, b[2] - a, b[3] + a, b[4] - a, b[5] + a), color=col)
        lay[nm] = off
        blanks.append(nm)
        x += w + 30.0
    c.card("At-line indenter: the custom frame and its stack",
           ["The custom indenter (DEC-524) on a Thorlabs breadboard: a machined aluminum C-frame column and "
            "crosshead carry a stage, a piezo and a 1 N load cell over the specimen.",
            "A laser sensor, a telecentric camera and an LED backlight watch the punch."])
    c.show(["atline_base", "iso_feet"])
    c.stock(custom, blanks, "Machine the frame, brackets and holder",
            "Column and crosshead from 2 x 4 in. 6061 bar (BOM M12)",
            "Brackets from the same bar; punch holder from 304 rod (M29)", prefer=(250, 30), layout=lay,
            keep=False, seconds=1.6, hold=1.0)

    # ---------------------------------------------------------------- frame and drive
    c.fit(["atline_column"], (0, 0, -1), 160, "Stand the C-frame column on the breadboard",
          "Machined 6061 column on the Thorlabs MB3060/M", "Sorbothane AV4/M feet under the breadboard",
          focus=["atline_column", "atline_base"], prefer=(240, 25), spread=60)
    drive(scr("atline_column"), "Bolt the column from under the breadboard",
          "4 M6 x 16 socket heads · " + KEY["SH6MS"], focus=["atline_column"] + scr("atline_column"),
          prefer=(240, -10), spread=70)
    c.fit(["atline_z_stage"], (0, 1, 0), 120, "Mount the Z stage on the column face",
          "Thorlabs MTS25 motorized stage, 25 mm travel", "It drives the punch down onto the forest",
          focus=["atline_z_stage", "atline_column"], prefer=(210, 20), spread=60)
    drive(scr("screw_stage_"), "Screw the stage to the column", "8 M3 x 10 socket heads · " + KEY["91292A113"],
          focus=["atline_z_stage"] + scr("screw_stage_"), prefer=(240, 20), spread=60)
    c.fit(["atline_arm"], (0, 1, 0), 120, "Fit the crosshead arm on the stage carriage",
          "Machined 6061 arm reaching out over the specimen", "4 M3 x 10 into the carriage's tapped holes",
          focus=["atline_arm", "atline_z_stage"], prefer=(220, 25), spread=60)
    drive(scr("screw_arm_"), "Screw the arm to the carriage", "4 M3 x 10 socket heads · " + KEY["91292A113"],
          focus=["atline_arm"] + scr("screw_arm_"), prefer=(220, 20), spread=60)

    # ---------------------------------------------------------------- force path: piezo, bracket, load cell, punch
    c.fit(["atline_piezo"], (0, 0, 1), 70, "Hang the piezo actuator under the arm",
          "Thorlabs PAS005 piezo: fine, fast steps", "6-32 x 1/2 in. down through the arm into its base",
          focus=["atline_piezo", "atline_arm"], prefer=(240, 15), spread=60)
    drive(scr("piezo_base"), "Screw the piezo to the arm", "1 6-32 x 1/2 in. socket head · " + KEY["92196A"],
          focus=["atline_piezo", "atline_arm"] + scr("piezo_base"), prefer=(240, 30), spread=60)
    c.fit(["atline_cell_bracket"], (0, 0, 1), 50, "Screw the load-cell bracket to the piezo tip",
          "Machined 6061 bracket · 6-32 x 3/8 in. up into the tip",
          "A 1 mm pad carries the cell's fixed end", focus=["atline_cell_bracket", "atline_piezo"], prefer=(240, 15),
          spread=60)
    drive(scr("piezo_tip"), "Screw the bracket to the piezo tip", "1 6-32 x 3/8 in. socket head · " + KEY["92196A"],
          focus=["atline_cell_bracket"] + scr("piezo_tip"), prefer=(240, 0), spread=60)
    c.fit(["atline_load_cell_1n"], (0, 0, 1), 50, "Fit the 1 N load cell under the bracket",
          "Transducer Techniques GSO-100, 100 g capacity", "Mount face up; the load point faces the specimen",
          focus=["atline_load_cell_1n", "atline_cell_bracket"], prefer=(240, 15), spread=60)
    drive(scr("cell_atline"), "Screw the load cell to its bracket", "1 6-32 socket head, up through the cell · "
          + KEY["92196A"], focus=["atline_load_cell_1n"] + scr("cell_atline"), prefer=(240, 0), spread=60)
    c.fit(["atline_tip_holder", "atline_flag"], (0, 0, 1), 50, "Thread the punch holder into the load point",
          "Turned 304 holder with a bonded 6061 flag", "The laser reads the flag: the punch's true travel",
          focus=["atline_tip_holder", "atline_load_cell_1n"], prefer=(240, 15), spread=60,
          spin=((0, 0, 1), c.center(["atline_tip_holder"]), 720))
    c.fit(["atline_punch"], (0, 0, 1), 40, "Press the alumina punch into the holder",
          "2 mm flat alumina punch, cut from 5/64 in. rod (M25)", "Ground flat on the end",
          focus=["atline_punch", "atline_tip_holder"], prefer=(240, 15), spread=60)

    # ---------------------------------------------------------------- sensing: laser, backlight, lens, camera
    c.fit(["laser_bracket"], (0, 1, 0), 80, "Bolt the laser bracket to the column",
          "Machined 6061 bracket · 2 M4 x 16", "It holds the sensor over the flag",
          focus=["laser_bracket", "atline_column"], prefer=(200, 20), spread=60)
    drive(scr("laser_bracket"), "Screw the laser bracket on", "2 M4 x 16 socket heads · " + KEY["SH4MS"],
          focus=["laser_bracket"] + scr("laser_bracket"), prefer=(220, 20), spread=60)
    c.fit(["atline_laser_sensor"], (0, 1, 0), 80, "Fit the laser displacement sensor",
          "Panasonic HL-G1 laser sensor on 2 M4 x 30", "Class 2 laser: never look into the beam",
          focus=["atline_laser_sensor", "laser_bracket"], prefer=(220, 20), spread=60)
    drive(scr("screw_laser_1", "screw_laser_2"), "Screw the sensor to its bracket",
          "2 M4 x 30 socket heads · " + KEY["SH4MS"], focus=["atline_laser_sensor"] + scr("screw_laser_1",
                                                                                       "screw_laser_2"),
          prefer=(220, 20), spread=60)
    bl = ["backlight_mount", "atline_collimator", "atline_backlight", "backlight_cap"]
    c.fit(["backlight_mount"], (0, 0, -1), 80, "Set the backlight cradle on the breadboard",
          "Machined 6061 cradle · 2 M6 x 16 from below", "It lines the LED up with the camera's axis",
          focus=["backlight_mount"], prefer=(240, 25), spread=60)
    drive(scr("backlight_mount"), "Bolt the cradle from under the breadboard",
          "2 M6 x 16 socket heads · " + KEY["SH6MS"], focus=["backlight_mount"] + scr("backlight_mount"),
          prefer=(240, -10), spread=70)
    c.fit(["atline_collimator", "atline_backlight"], (1, 0, 0), 90, "Lay the LED and its collimator in the cradle",
          "Thorlabs M530L LED with its collimator", "Green backlight: the forest shows in silhouette",
          focus=bl, prefer=(240, 25), spread=60)
    c.fit(["backlight_cap"], (0, 0, -1), 60, "Cap the cradle", "Machined 6061 cap · 2 M4 x 16",
          "Snug only: don't pinch the LED housing", focus=bl, prefer=(240, 25), spread=60)
    drive(scr("backlight_cap"), "Screw the cap down", "2 M4 x 16 socket heads · " + KEY["SH4MS"],
          focus=["backlight_cap"] + scr("backlight_cap"), prefer=(240, 30), spread=60)
    c.fit(["lens_mount"], (0, 0, -1), 80, "Set the lens clamp on the breadboard",
          "Machined 6061 clamp, slit for the lens barrel", "2 M6 x 16 from below", focus=["lens_mount"],
          prefer=(250, 25), spread=60)
    drive(scr("lens_mount"), "Bolt the lens clamp from below", "2 M6 x 16 socket heads · " + KEY["SH6MS"],
          focus=["lens_mount"] + scr("lens_mount"), prefer=(250, -10), spread=70)
    c.fit(["atline_lens"], (-1, 0, 0), 120, "Slide the telecentric lens into the clamp",
          "Edmund telecentric lens", "Close the slit with one M4 x 16", focus=["atline_lens", "lens_mount"],
          prefer=(250, 25), spread=60)
    drive(scr("lens_clamp"), "Close the lens clamp", "1 M4 x 16 socket head · " + KEY["SH4MS"],
          focus=["lens_mount", "atline_lens"] + scr("lens_clamp"), prefer=(250, 25), spread=60)
    c.fit(["camera_mount"], (0, 0, -1), 80, "Set the camera bracket on the breadboard",
          "Machined 6061 bracket · 2 M6 x 16 from below", "The camera sits behind the lens", focus=["camera_mount"],
          prefer=(280, 25), spread=60)
    drive(scr("camera_mount"), "Bolt the camera bracket from below", "2 M6 x 16 socket heads · " + KEY["SH6MS"],
          focus=["camera_mount"] + scr("camera_mount"), prefer=(280, -10), spread=70)
    c.fit(["atline_camera"], (-1, 0, 0), 90, "Fit the camera to the lens",
          "Thorlabs CS165 camera, one M6 into its base", "C-mount threaded onto the lens",
          focus=["atline_camera", "camera_mount", "atline_lens"], prefer=(280, 25), spread=60)
    drive(scr("screw_camera"), "Screw the camera to its bracket", "1 M6 socket head · " + KEY["SH6MS"],
          focus=["atline_camera", "camera_mount"] + scr("screw_camera"), prefer=(280, 25), spread=60)

    # ---------------------------------------------------------------- specimen seat and bend fixture
    c.fit(["specimen_riser"], (0, 0, -1), 80, "Bolt the specimen riser under the punch",
          "Machined 6061 riser · 2 M6 x 20 from below", "It sets the specimen at the optical axis",
          focus=["specimen_riser", "atline_punch"], prefer=(240, 25), spread=60)
    drive(scr("specimen_riser"), "Bolt the riser from under the breadboard", "2 M6 x 20 socket heads · "
          + KEY["SH6MS"], focus=["specimen_riser"] + scr("specimen_riser"), prefer=(240, -10), spread=70)
    c.fit(["kinematic_base"], (0, 0, -1), 50, "Screw the kinematic base onto the riser",
          "Thorlabs KB25/M magnetic base, 1 M4 x 10", "The robot places specimens on it",
          focus=["kinematic_base", "specimen_riser"], prefer=(240, 30), spread=60)
    drive(scr("kb_base"), "Screw the kinematic base down", "1 M4 x 10 socket head · " + KEY["SH4MS"],
          focus=["kinematic_base"] + scr("kb_base"), prefer=(240, 35), spread=60)
    c.fit(["specimen_carrier", "substrate_atline", "forest_atline"], (0, 0, -1), 60,
          "Set a specimen carrier on the base",
          "KB25/M top plate with a turned 304 disc and an 8 mm chip", "Three balls in three grooves: it seats the "
          "same way every time", focus=["specimen_carrier", "kinematic_base", "atline_punch"], prefer=(240, 25),
          spread=60)
    c.fit(["bend_fixture", "bend_rollers", "bend_foil", "forest_bend"], (0, 0, -1), 50,
          "Set the three-point bend fixture beside it",
          "Machined 6061 fixture, two 2 mm dowel-pin rollers", "Foil specimens for bending tests",
          focus=["bend_fixture", "bend_rollers"], prefer=(240, 30), spread=60)
    c.orbit("The at-line indenter, ready for its first specimen", "Stage, piezo and 1 N cell over a kinematic seat",
            "Laser on the flag; camera and LED across the punch", seconds=7.0, degrees=120, el=22, az0=215,
            names=["atline_column", "atline_arm", "atline_camera", "atline_backlight", "specimen_riser",
                   "atline_laser_sensor", "bend_fixture"])
    return c.close(dict(source="design/mechanical/cad/model.py (build_atline)", decision="DEC-524"))


if __name__ == "__main__":
    main(E.args_quick())
