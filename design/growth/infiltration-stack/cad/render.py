#!/usr/bin/env python3
"""Renders of the infiltration stack with the robot at the upper tube and at the lock's lid (issue 119).

Render from CAD, not a photo; nothing built. Agent-proposed geometry. Every part comes from model.py (option C's
growth side imported from model_c.py, the MTI furnace reconstruction from cad/library); the robot is ping A's model
posed at the joint angles robot_path.py solved (out/robot_path.json, the chosen parking spot). No vendor file is read.

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/render.py

Writes out/render_overview.png (both furnaces, the hood cut open, the robot placing at the upper tube),
out/render_side.png (elevation from +x with the heights) and out/render_lid.png (the robot at the lock's lid).
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import robot_path as RP  # noqa: E402  (loads ping A's model and model.py)

S, R = RP.S, RP.R
OUT = HERE / "out"
W, H, TOP, BOT = 1920, 1080, 70, 56
pv.OFF_SCREEN = True
FZ = RP.FZ


def pv_of(shape, tol=0.8) -> pv.PolyData:
    m = RP.to_tm(shape, tol)
    f = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()
    return pv.PolyData(np.asarray(m.vertices), f)


def tm_pv(m) -> pv.PolyData:
    f = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()
    return pv.PolyData(np.asarray(m.vertices), f)


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=HERE).stdout.strip()
    except Exception:
        return "unknown"


def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def bands(path: Path, title: str, bottom: str):
    img = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, TOP], fill=(255, 255, 255))
    d.rectangle([0, H - BOT, W, H], fill=(255, 255, 255))
    d.text((24, 16), title, fill=(20, 20, 20), font=font(30))
    d.text((24, H - BOT + 16), bottom, fill=(60, 60, 60), font=font(19))
    tag = "RENDER (from CAD, not a photo)"
    tw = d.textlength(tag, font=font(22))
    d.rectangle([W - tw - 44, TOP + 14, W - 14, TOP + 50], fill=(30, 30, 30))
    d.text((W - tw - 29, TOP + 19), tag, fill=(255, 255, 255), font=font(22))
    img.save(path)


def scene(p, state, target, res, cut_hood=True):
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    pl.set_background("white")
    P = S.build(S.P0, state)
    for k, v in P.items():
        if v["bom"] is None:
            continue
        if cut_hood and k in ("hood_walls", "hood_door") and target == "upper tube":
            op = 0.12
        else:
            op = v.get("opacity", 1.0)
        col = v["color"] or "#9aa4ad"
        try:
            pl.add_mesh(pv_of(v["shape"], 1.0 if "furnace" in k else 0.6), color=col, opacity=op, smooth_shading=False)
        except Exception as e:                       # a part that does not tessellate is reported, not hidden
            print("skip", k, e)
    for k, m in RP.enclosure_boxes(S.P0).items():
        pl.add_mesh(tm_pv(m), color="#e0b080", opacity=0.18)
    # floor
    pl.add_mesh(pv.Plane(center=(300, -600, 0), direction=(0, 0, 1), i_size=4200, j_size=2600), color="#f2f2f2")
    # robot, posed at the hand-off
    t = res["targets"][target]
    dock = res["dock"]
    arm = R.Arm("ur12e")
    parts_tm = {k: R.to_trimesh(v) for k, v in R.cq_parts().items()}
    robot = R.Robot(arm, parts_tm)
    q = np.radians(t["q_hand_deg"])
    ms = robot.posed(R.robot_base_tf(tuple(dock)), q, RP.CARRIER["grip_gap"], True, visual=True)
    ms.update({k: c.copy().apply_transform(robot.arm.frames(q, R.arm_base_tf(R.robot_base_tf(tuple(dock))))[-1]
                                           @ robot.arm.t_tool0) for k, c in RP.cable_meshes().items()})
    colors = dict(R.COLORS)
    for k, m in ms.items():
        col = colors.get(k, "#3d6fb6" if k.startswith("arm_") else "#2b2b2b")
        if k.startswith("arm_"):
            col = "#9aa4ad"
        if k.startswith("cable"):
            col = "#111111"
        if k == "carrier":
            col = "#dfeff6"
        pl.add_mesh(tm_pv(m), color=col, smooth_shading=True)
    return pl


def main() -> int:
    doc = json.loads((OUT / "robot_path.json").read_text())
    res = doc["result"]
    for k, v in RP.CARRIER.items():           # the same carrier as robot_path.py's check
        R.P[k] = v
    R.CARR.C.update(RP.CARR_PART)
    c = commit()
    tu, tl = res["targets"]["upper tube"], res["targets"]["lid"]
    # 1. overview: robot placing at the upper tube, hood walls faint
    pl = scene(S.P0, "load", "upper tube", res)
    pl.camera_position = [(2700.0, -3300.0, 2500.0), (150.0, -250.0, 1150.0), (0, 0, 1)]
    pl.camera.view_angle = 30
    f1 = OUT / "render_overview.png"
    pl.screenshot(str(f1))
    pl.close()
    bands(f1, "Infiltration furnace 5.5 ft up, 12 in. in front of the growth tube; the robot places a forest on its drawer",
          f"Upper tube {S.P0.axis_above_floor:,.0f} mm above the floor; carrier {S.P0.d_out:.0f} mm past the tube's sealed "
          f"end, outside the hood; arm at {tu['vias'][-1]['shoulder_to_wrist_mm']:,.0f} of 1,125 mm reach, wrist 3.9 mm "
          "from the hood wall. Hood walls drawn faint.")
    # 2. side elevation from +x, parallel projection, with heights
    pl = scene(S.P0, "park", "lid", res, cut_hood=False)
    pl.enable_parallel_projection()
    pl.camera_position = [(4000.0, -300.0, 1300.0), (0.0, -300.0, 1300.0), (0, 0, 1)]
    pl.camera.parallel_scale = 1250
    L = S.layout(S.P0)
    for z, lab in ((0.0, "floor"), (FZ, "growth tube axis 1,067 mm"), (L["z_u"] + FZ, "upper tube axis 1,676 mm (5.5 ft)"),
                   (S.P0.hood_top + FZ, f"hood top {S.P0.hood_top + FZ:,.0f} mm"), (3000.0, "ceiling 3.0 m")):
        pl.add_mesh(pv.Line((1200, -1500, z), (1200, 900, z)), color="#c0392b", line_width=2)
        pl.add_point_labels([(1200, 700, z + 25)], [lab], font_size=22, text_color="#c0392b", shape=None,
                            show_points=False, always_visible=True)
    pl.add_mesh(pv.Line((1200, 0, FZ - 60), (1200, L["y_u"], FZ - 60)), color="#1f4e79", line_width=3)
    pl.add_point_labels([(1200, L["y_u"] / 2, FZ - 120)], ["305 mm (12 in.)"], font_size=22, text_color="#1f4e79",
                        shape=None, show_points=False, always_visible=True)
    f2 = OUT / "render_side.png"
    pl.screenshot(str(f2))
    pl.close()
    bands(f2, "Seen from the lock's end (+x): the upper furnace sits 610 mm above and 305 mm in front of the growth tube",
          f"The hood's floor (12.7 mm aluminum) is the shield between the furnaces; the growth lid swings clear by 50 mm. "
          f"Robot at the lock's lid, {tl['vias'][-1]['shoulder_to_wrist_mm']:,.0f} of 1,125 mm reach.")
    # 3. robot at the lock's lid (furnace parked, drawer shut)
    pl = scene(S.P0, "park", "lid", res)
    pl.camera_position = [(2600.0, -2600.0, 2300.0), (700.0, -200.0, 1200.0), (0, 0, 1)]
    pl.camera.view_angle = 30
    f3 = OUT / "render_lid.png"
    pl.screenshot(str(f3))
    pl.close()
    bands(f3, "The same parking spot serves the shared lock's lid: the robot takes a forest off the lift's fork",
          f"Lid visit: fingers {tl['min_mm']} mm from the carrier as they close, camera cable 49 mm from the top "
          "flange; the lock's lid drawn as an envelope from CONCEPT.md.")
    print("wrote", f1, f2, f3)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
