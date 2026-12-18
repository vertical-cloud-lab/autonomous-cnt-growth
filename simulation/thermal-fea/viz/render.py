"""Render the cell's temperature field: a half cut through the stage, the viewport and the gate valve (plane x = 0),
gas hidden, two color ranges side by side (the full 20 to 1000 C, and 20 to 150 C for walls, glass and seals).

    xvfb-run -a /tmp/venv312/bin/python simulation/thermal-fea/viz/render.py --still h2ar60_950_bare
    xvfb-run -a /tmp/venv312/bin/python simulation/thermal-fea/viz/render.py --movie heatup_950_dt20,cooldown_950_ar_dt30

Needs out/cell/coarse/vizmesh_<hash>.npz (viz/export_mesh.py) and the case's _T.npz (still) or .frd (movie).
Every image is labeled "simulation". Python 3.12 with pyvista 0.49.3 (VTK 9.6.2).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fea"))
import ccx  # noqa: E402

D = HERE.parent / "out" / "cell" / "coarse"
FIG = HERE.parent / "out" / "figures"
LABELS = {"VP_GLASS": "viewport glass", "CONNECTOR": "PEEK connector", "SI": "substrate on carrier",
          "STAGE_FLANGE": "stage feedthrough flange", "GV_GATE": "gate valve", "TOP_BLANK": "top port blank",
          "CROSS": "6-way cross (coil outside)"}


def load_mesh():
    f = sorted(D.glob("vizmesh_*.npz"), key=lambda p: p.stat().st_mtime)[-1]
    z = np.load(f)
    parts = list(z["parts"])
    keep = z["pid"] != parts.index("GAS")
    tets = z["tets"][keep]
    cells = np.hstack([np.full((len(tets), 1), 4), tets]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(tets), pv.CellType.TETRA, dtype=np.uint8), z["xyz"])
    grid.cell_data["part"] = z["pid"][keep]
    return grid, z["ids"], parts


def label_points(grid, parts):
    pts, txt = [], []
    for p, t in LABELS.items():
        if p not in parts:
            continue
        sub = grid.extract_cells(np.where(grid.cell_data["part"] == parts.index(p))[0])
        c = np.array(sub.center)
        if p == "CROSS":
            c = np.array([0.0, -45.0, 62.0])
        pts.append([0.0, c[1], c[2]])
        txt.append(t)
    return np.array(pts), txt


def frame(pl_args, grid_cut, scal, title, labels, path):
    pl = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(2000, 1040), border=False)
    b = grid_cut.bounds                                         # frame the whole cut, parallel projection
    width = (b[3] - b[2]) / 0.8                                 # leave the right 20 % for the color bar
    fy = b[2] - 0.03 * width + 0.5 * width                      # +Y is to the right seen from +X
    fz = 0.5 * (b[4] + b[5])
    half = max(0.5 * width * 1040 / 1000, 0.55 * (b[5] - b[4]))
    for col, (clim, bar) in enumerate((((20, 1000), "T (C), full range"), ((20, 150), "T (C), 20 to 150 C"))):
        pl.subplot(0, col)
        pl.set_background("white")
        pl.add_mesh(grid_cut, scalars=scal, cmap="inferno", clim=clim, show_edges=False,
                    scalar_bar_args=dict(title=bar, color="#191919", title_font_size=15, label_font_size=13,
                                         n_labels=5, fmt="%.0f", vertical=True, position_x=0.86, position_y=0.2,
                                         width=0.06, height=0.6),
                    above_color="#f7f7f7" if col == 1 else None)
        if col == 1:
            pl.add_point_labels(labels[0], labels[1], font_size=14, text_color="#191919", point_color="#257de0",
                                point_size=8, shape_opacity=0.75, always_visible=True)
        pl.camera_position = [(800.0, fy, fz), (0.0, fy, fz), (0.0, 0.0, 1.0)]
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = half
    pl.subplot(0, 0)
    pl.add_text(title, position="upper_left", font_size=11, color="#191919")
    pl.subplot(0, 1)
    pl.add_text("simulation (CalculiX 2.21, coarse mesh); white = above 150 C", position="upper_left", font_size=9,
                color="#666666")
    pl.screenshot(str(path))
    pl.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("--movie")
    a = ap.parse_args()
    FIG.mkdir(parents=True, exist_ok=True)
    grid, ids, parts = load_mesh()
    labels = label_points(grid, parts)
    pos = {int(n): i for i, n in enumerate(ids)}
    if a.still:
        z = np.load(D / f"{a.still}_T.npz")
        T = np.full(len(ids), np.nan)
        T[[pos[int(n)] for n in z["ids"]]] = z["T"] - 273.15
        grid.point_data["T"] = T
        cut = grid.clip(normal=(1, 0, 0), origin=(0, 0, 0), invert=True)
        info = json.loads((D / f"{a.still}.json").read_text())["inputs"]
        title = (f"Reaction cell, heater at {info['T_set_C']:.0f} C, gas {info['gas']}, coil {info['coil']}: "
                 f"half cut at x = 0")
        frame(None, cut, "T", title, labels, FIG / f"cut_{a.still}.png")
        print(FIG / f"cut_{a.still}.png")
    if a.movie:
        fdir = Path("/tmp/run1frames")
        fdir.mkdir(exist_ok=True)
        for old in fdir.glob("*.png"):
            old.unlink()
        k = 0
        for case in a.movie.split(","):
            frames = ccx.read_frd(D / f"{case}.frd")["NDTEMP"]
            names = []
            for i, (t, vals) in enumerate(frames):
                T = np.full(len(ids), np.nan)
                for n, v in vals.items():
                    T[pos[n]] = v[0] - 273.15
                grid.point_data[f"T{i}"] = T
                names.append((t, f"T{i}"))
            cut = grid.clip(normal=(1, 0, 0), origin=(0, 0, 0), invert=True)
            phase = "heat-up at 100 C/min to 950 C, H2/Ar" if case.startswith("heatup") else "cool-down, heater off, Ar purge"
            for t, nm in names:
                frame(None, cut, nm, f"{phase}: t = {t / 60:.0f} min", labels, fdir / f"f{k:04d}.png")
                k += 1
            for nm in [n for _, n in names]:
                del grid.point_data[nm]
        out = FIG / "cell_heatup_cooldown.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "4", "-i", str(fdir / "f%04d.png"),
                        "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out)],
                       check=True)
        print(out, k, "frames")


if __name__ == "__main__":
    main()
