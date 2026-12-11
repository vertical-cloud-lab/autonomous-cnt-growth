#!/usr/bin/env python3
"""Renders of the growth module from cad/model.py (pyvista, headless).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/cad/render.py --out design/growth/cad/img
    ... --only stills          # overview, cutaway, exploded
    ... --frames 0             # skip the animation

Writes overview.png (labeled), cutaway.png (cell in section), exploded.png, and load-grow.gif/.mp4:
the gate valve opens, the robot's fork (an envelope; the arm is issue 23's) brings a carrier in along
the path the model's checks replay (model.load_pose), sets it on the stage and leaves, the gate shuts,
the forest grows (height drawn x5) and the probe envelope (issue 21's) comes down to its top. Every
image is a render of a concept model, not a photo, and says so.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("growth_model", HERE / "model.py")
M = importlib.util.module_from_spec(spec)
sys.modules["growth_model"] = M
spec.loader.exec_module(M)

FOREST_SCALE = 5.0   # forest height drawn 5x so a 1 mm forest shows in the close-up
CELL = {"cell_cross", "gate_adapter", "gate_valve", "gate_valve_gate", "viewport_flange", "viewport_glass", "cooling_coil",
        "top_reducer", "top_nipple", "top_blank", "stage_flange", "inlet_adapter", "exhaust_adapter", "tube_seal",
        "cell_stand"}
LABELS = {
    "furnace": "hot-wall preheater\n(tube furnace, 1100 C)",
    "preheat_tube": "1 in. quartz tube",
    "cell_cross": "cold-wall cell\n(4.5 in. CF cross)",
    "gate_valve": "gate valve:\nrobot load port",
    "top_blank": "top port: probe or laser",
    "camera_envelope": "side camera (issue 20)",
    "mfc_h2": "MFCs: C2H4, H2, Ar, He, 1 % O2",
    "hygrometer": "hygrometer",
    "pressure_gauge": "pressure gauge",
    "pump": "dry pump",
    "controls_box": "controls",
    "gas_valves_deck": "run/vent valves",
    "gas_manual_valves": "lockable manual valves",
}


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return "unknown"


def meshes_for(parts: dict, tmp: Path, tag: str) -> dict:
    out = {}
    for n, d in parts.items():
        f = tmp / f"{tag}_{n}.stl"
        M.cq.exporters.export(d["shape"], str(f), tolerance=0.1, angularTolerance=0.25)
        out[n] = pv.read(str(f))
    return out


def caption(img: np.ndarray, lines: list[str]) -> np.ndarray:
    im = Image.fromarray(img)
    h = im.size[1]
    font = ImageFont.load_default(size=max(13, h // 42))
    d = ImageDraw.Draw(im)
    y = h - (len(lines) + 0.6) * (h // 36)
    d.rectangle([0, y - 6, im.size[0], h], fill=(255, 255, 255))
    for ln in lines:
        d.text((18, y), ln, fill=(55, 55, 55), font=font)
        y += h // 36
    return np.asarray(im)


def plotter(size):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add(pl, mesh, d, opacity=None):
    pl.add_mesh(mesh, color=d["color"], opacity=d["opacity"] if opacity is None else opacity,
                smooth_shading=True, split_sharp_edges=True)


def overview(parts, meshes, out: Path, tagline: str):
    pl = plotter((1920, 1080))
    for n, m in meshes.items():
        add(pl, m, parts[n])
    pts, txt = [], []
    for n, t in LABELS.items():
        if n in meshes:
            b = meshes[n].bounds
            pts.append(((b[0] + b[1]) / 2, b[2] - 20, min(b[5], 300) + 25))
            txt.append(t)
    pl.add_point_labels(np.array(pts), txt, font_size=15, point_size=6, shape_opacity=0.75,
                        always_visible=True, text_color="black", shape_color="#f2f2f2")
    pl.camera_position = [(-1500, -2300, 1000), (-330, 0, -200), (0, 0, 1)]
    pl.camera.zoom(1.15)
    img = pl.screenshot(return_img=True)
    pl.close()
    imageio.imwrite(out / "overview.png", caption(img, ["Growth module, concept model: render, not a photo. Bought parts are "
                                                         "reconstructions from the makers' drawings, STEP files and photos "
                                                         "(cad/library).", tagline]))


def cutaway(parts, meshes, out: Path, tagline: str, name="cutaway.png", size=(1920, 1080), extra=None):
    pl = plotter(size)
    for n, m in meshes.items():
        if n in CELL:
            m = m.clip(normal=(0, -1, 0), origin=(0, -1.0, 0), invert=True)
            if m.n_points == 0:
                continue
        b = m.bounds
        if b[0] > 420 or b[1] < -380 or b[4] > 420 or b[5] < -250:
            continue
        add(pl, m, parts[n])
    if extra:
        extra(pl)
    pl.camera_position = [(160, -330, 150), (-15, 0, -8), (0, 0, 1)]
    pl.camera.zoom(1.0)
    img = pl.screenshot(return_img=True)
    pl.close()
    imageio.imwrite(out / name, caption(img, ["Reaction cell cut through at the forest: preheated gas leaves the quartz "
                                              "tube 10 mm upstream of the carrier; forest height drawn x5.",
                                              "Render of a concept model, not a photo. " + tagline]))


def exploded(parts, meshes, out: Path, tagline: str):
    pl = plotter((1920, 1080))
    for n, m in meshes.items():
        e = parts[n]["explode"]
        add(pl, m.translate(e, inplace=False), parts[n])
    pl.camera_position = [(-1500, -2300, 1100), (-330, 0, -200), (0, 0, 1)]
    pl.camera.zoom(1.2)
    img = pl.screenshot(return_img=True)
    pl.close()
    imageio.imwrite(out / "exploded.png", caption(img, ["Exploded along the assembly paths (concept model, render).", tagline]))


def animate(p, out: Path, tmp: Path, tagline: str, frames: int):
    run = M.build(p, envelopes=True, config="run", hose="full")
    ld = M.build(p, envelopes=True, config="load", load_t=0.8, hose="full")   # carrier and fork over the stage, lifted
    mr = meshes_for(run, tmp, "run")
    fork0 = meshes_for({"fork_envelope": ld["fork_envelope"]}, tmp, "fork")["fork_envelope"]
    fork_lift = M.load_pose(p, 0.8)[2]
    forest0 = mr["forest"]
    zf0 = forest0.bounds[4]
    probe0 = mr["probe_envelope"]
    gate_lift = p.gv_open_lift
    size = (1280, 720)

    def clip_cell(n, m):
        if n in CELL:
            m = m.clip(normal=(0, -1, 0), origin=(0, -1.0, 0), invert=True)
        return m

    static = {n: clip_cell(n, m) for n, m in mr.items()
              if n not in {"carrier", "substrate", "forest", "probe_envelope", "gate_valve_gate"}}
    gate0 = mr["gate_valve_gate"]

    # timeline (fractions of the frames): open, load, leave, shut, grow, probe
    def state(f):
        u = f / max(frames - 1, 1)
        s = dict(gate=0.0, load=1.0, fork_out=1.0, grow=0.0, probe=1.0, show_fork=False, label="")
        if u < 0.10:
            s.update(gate=u / 0.10, load=0.0, show_fork=True, fork_out=0.0, label="gate valve opens")
        elif u < 0.40:
            s.update(gate=1.0, load=(u - 0.10) / 0.30, show_fork=True, fork_out=0.0,
                     label="robot fork carries the carrier in (path replayed by the model's checks)")
        elif u < 0.50:
            s.update(gate=1.0, load=1.0, show_fork=True, fork_out=(u - 0.40) / 0.10, label="fork drops and leaves")
        elif u < 0.58:
            s.update(gate=1.0 - (u - 0.50) / 0.08, load=1.0, label="gate shuts; pump-and-backfill purge, stage to 750 C")
        elif u < 0.85:
            s.update(load=1.0, grow=(u - 0.58) / 0.27, label="C2H4/H2 on: forest grows (height drawn x5)")
        else:
            s.update(load=1.0, grow=1.0, probe=1.0 - (u - 0.85) / 0.15,
                     label="probe envelope comes down the top port to the forest top")
        return s

    imgs = []
    for f in range(frames):
        s = state(f)
        pl = plotter(size)
        for n, m in static.items():
            b = m.bounds
            if b[0] > 420 or b[1] < -380 or b[4] > 420 or b[5] < -250:
                continue
            add(pl, m, run[n])
        g = gate0.translate((0, 0, gate_lift * s["gate"]), inplace=False)
        add(pl, clip_cell("gate_valve_gate", g), run["gate_valve_gate"])
        # carrier and fork poses from the same load_pose() the model's checks replay
        if s["fork_out"] == 0:
            t = 0.8 * s["load"] if s["load"] < 1.0 else 1.0
            y_c, z_c, z_fk = M.load_pose(p, t)
            y_fk = y_c
        else:
            t = 0.8 + 0.2 * min(1.0, 2 * s["fork_out"])
            y_c, z_c, z_fk = M.load_pose(p, t)
            y_fk = -M.LOAD_TRAVEL * max(0.0, 2 * s["fork_out"] - 1)
        for n in ("carrier", "substrate"):
            add(pl, mr[n].translate((0, y_c, z_c), inplace=False), run[n])
        if s["show_fork"]:
            fm = fork0.translate((0, y_fk, z_fk - fork_lift), inplace=False)
            pl.add_mesh(fm, color="#59a14f", opacity=0.85, smooth_shading=True)
        h = forest0.bounds[5] - zf0
        top = zf0
        if s["grow"] > 0:
            fm = forest0.scale((1, 1, max(1e-3, FOREST_SCALE * s["grow"])), inplace=False)
            fm = fm.translate((0, 0, zf0 - fm.bounds[4]), inplace=False)
            add(pl, fm, run["forest"])
            top = zf0 + FOREST_SCALE * s["grow"] * h
        z_probe = top + 0.5 + 60 * s["probe"]
        pm = probe0.translate((0, 0, z_probe - probe0.bounds[4]), inplace=False)
        pl.add_mesh(pm, color="#e15759", opacity=0.8, smooth_shading=True)
        pl.camera_position = [(200, -420, 190), (-15, -40, 0), (0, 0, 1)]
        img = pl.screenshot(return_img=True)
        pl.close()
        imgs.append(caption(img, [s["label"], "Concept model, render (not a photo); fork and probe are other tasks' "
                                              "envelopes. " + tagline]))
    gif = out / "load-grow.gif"
    imageio.mimsave(gif, imgs[::2], duration=120, loop=0)
    with imageio.get_writer(out / "load-grow.mp4", fps=15, codec="libx264", quality=7) as w:
        for im in imgs:
            w.append_data(im)
    subprocess.run(["gifsicle", "-O3", "--lossy=60", "--colors", "128", "-b", str(gif)], check=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "img")
    ap.add_argument("--frames", type=int, default=150)
    ap.add_argument("--only", choices=["stills", "anim", "all"], default="all")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = M.Params()
    rep = (HERE / "out" / "report.md").read_text() if (HERE / "out" / "report.md").exists() else ""
    n_pass, n_fail = rep.count("| pass |"), rep.count("| FAIL |")    # from the model's last run (cad/out/report.md)
    tag = (f"Model at commit {commit()} ({n_pass} of {n_pass + n_fail} model checks pass; see cad/out/report.md)."
           if rep else f"Model at commit {commit()} (see cad/out/report.md).")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        if a.only in ("stills", "all"):
            run = M.build(p, envelopes=True, config="run", hose="full")
            # forest drawn x5 in the stills too
            mr = meshes_for(run, tmp, "s")
            fo = mr["forest"]
            z0 = fo.bounds[4]
            fo = fo.scale((1, 1, FOREST_SCALE), inplace=False)
            mr["forest"] = fo.translate((0, 0, z0 - fo.bounds[4]), inplace=False)
            pe = mr["probe_envelope"]   # probe drawn parked 0.5 mm above the x5 forest's top
            mr["probe_envelope"] = pe.translate((0, 0, mr["forest"].bounds[5] + 0.5 - pe.bounds[4]), inplace=False)
            overview(run, mr, a.out, tag)
            cutaway(run, mr, a.out, tag)
            hw = {n: d for n, d in run.items() if n not in M.ENVELOPES}
            exploded(hw, {n: mr[n] for n in hw}, a.out, tag)
        if a.only in ("anim", "all") and a.frames > 0:
            animate(p, a.out, tmp, tag, a.frames)
    print("wrote", sorted(x.name for x in a.out.iterdir()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
