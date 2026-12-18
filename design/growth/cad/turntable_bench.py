#!/usr/bin/env python3
"""Turntable clip of the growth bench: frame, plates, stands, riser and the controls (fidelity task 3), with the
rest of the growth module in light gray for context. Renders of the reconstructions, not vendor CAD.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/cad/turntable_bench.py /tmp/bench.mp4 [frames]

The clip is not committed (YouTube upload, unlisted); a still goes to /tmp/bench_still.png.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model  # noqa: E402

MINE = {"frame", "frame_top", "shelf", "shelf_screws", "deck", "deck_screws", "gas_panel_posts", "gas_panel", "gas_panel_screws",
        "cell_stand", "cell_stand_screws", "furnace_riser", "furnace_riser_screws", "furnace_riser_screws_low",
        "controls_hangers", "controls_hanger_screws", "controls_box", "controls_subpanel", "controls_din", "contactors",
        "breakers", "psu_24v", "terminal_blocks", "limit_controllers", "limit_controller_adapters", "heater_supply", "daq", "daq_screws"}
# on the floor beside the growth enclosure, not on the bench (DEC-361): left out so the bench fills the frame
OFF_BENCH = {"chiller", "water_hoses"}


def mesh(shape, tol=0.4, ang=0.3) -> pv.PolyData:
    pts, tris, off = [], [], 0
    for sol in shape.vals():
        vs, ts = sol.tessellate(tol, ang)
        pts += [(v.x, v.y, v.z) for v in vs]
        tris += [(3, a + off, b + off, c + off) for a, b, c in ts]
        off += len(vs)
    return pv.PolyData(np.array(pts), np.array(tris).ravel()) if pts else pv.PolyData()


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/bench.mp4")
    frames = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    sha = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
    parts = model.build(model.Params(), hose="full")
    pl = pv.Plotter(off_screen=True, window_size=(1280, 720))
    pl.set_background("white")
    for name, p in parts.items():
        if name in OFF_BENCH:
            continue
        m = mesh(p["shape"])
        if m.n_points == 0:
            continue
        if name in MINE:
            op = 0.35 if name == "controls_box" else 1.0
            pl.add_mesh(m, color=p.get("color", "#b0b0b0"), opacity=op, smooth_shading=False)
        else:
            pl.add_mesh(m, color="#dcdcdc", opacity=0.45, smooth_shading=False)
    pl.camera_position = "iso"
    pl.reset_camera()
    pl.camera.zoom(1.3)
    tmp = out.with_suffix("")
    tmp.mkdir(exist_ok=True)
    cam0 = np.array(pl.camera.position)
    focal = np.array(pl.camera.focal_point)
    r = np.hypot(*(cam0 - focal)[:2])
    a0 = np.arctan2(*(cam0 - focal)[1::-1])
    for i in range(frames):
        a = a0 + 2 * np.pi * i / frames
        pl.camera.position = (focal[0] + r * np.cos(a), focal[1] + r * np.sin(a), cam0[2])
        pl.camera.focal_point = tuple(focal)
        pl.camera.up = (0.0, 0.0, 1.0)
        pl.renderer.ResetCameraClippingRange()
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        d = ImageDraw.Draw(img)
        d.text((14, 12), "Growth bench and controls: McMaster 30 mm T-slot frame, Saginaw enclosure with DIN rows (door shown clear)",
               fill=(20, 20, 20))
        d.text((14, 696), f"autonomous-cnt-growth {sha}; renders of the reconstructions, not vendor CAD; other subsystems in gray",
               fill=(80, 80, 80))
        img.save(tmp / f"f{i:04d}.png")
        if i == frames // 8:
            img.save("/tmp/bench_still.png")
    pl.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(tmp / "f%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", str(out)], check=True)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
