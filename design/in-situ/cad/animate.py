#!/usr/bin/env python3
"""Animation: three forests grow on the stage; the side camera measures them (simulation, not data).

Left: render of the checked cold-wall model's stage, substrates and forests (heights from a growth
model). Top right: the simulated camera frame with the detected edges. Bottom right: heights measured
from those frames (points) against the model's truth (lines).

Growth model, for illustration only (agent-proposed numbers): H(t) = beta * tau * (1 - exp(-(t - t0)/tau))
after an incubation t0 (Futaba et al. 2005 PRL's decay model), with an abrupt stop on substrate 3
(Meshot and Hart 2008 APL).

    xvfb-run -a -s "-screen 0 1920x1080x24" python animate.py --out out
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "analysis"))
import model as M  # noqa: E402
import height_from_image as HI  # noqa: E402

SUBS = [  # beta (um/s), tau (s), t0 (s), stop (s or None)
    dict(beta=8.0, tau=200.0, t0=30.0, stop=None),
    dict(beta=12.0, tau=350.0, t0=45.0, stop=None),
    dict(beta=6.0, tau=500.0, t0=20.0, stop=420.0),
]


def height_mm(t: float, s: dict) -> float:
    te = min(t, s["stop"]) if s["stop"] else t
    if te <= s["t0"]:
        return 0.0
    return s["beta"] * s["tau"] * (1 - np.exp(-(te - s["t0"]) / s["tau"])) / 1000.0


def main() -> int:
    import imageio.v2 as imageio
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pyvista as pv
    from PIL import Image, ImageDraw

    from render import _commit, _font

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--frames", type=int, default=60)
    ap.add_argument("--t_end", type=float, default=600.0)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = M.Params()
    parts, meta = M.build_coldwall(p)
    static = {n: d for n, d in parts.items() if n.startswith("substrate_") or n in ("heater_stage", "stage_posts")}
    import cadquery as cq
    tmp = a.out / "_anim_tmp"
    tmp.mkdir(exist_ok=True)
    ms = {}
    for n, d in static.items():
        f = tmp / f"{n}.stl"
        cq.exporters.export(d["shape"], str(f), tolerance=0.02, angularTolerance=0.2)
        ms[n] = pv.read(str(f))
    cam, scene = HI.Cam(), HI.Scene()
    rng = np.random.default_rng(11)
    cs = HI.centers(scene)
    times = np.linspace(0, a.t_end, a.frames)
    meas_t, meas_h = [], []
    W, H = 1280, 720
    frames = []
    commit = _commit()
    colors = ["#d9822b", "#2a6fb0", "#6a3d9a"]
    for k, t in enumerate(times):
        hs = [height_mm(t, s) for s in SUBS]
        img = HI.synth_frame(hs, cam, scene, rng)
        m = HI.measure(img, cam, scene)
        meas_t.append(t)
        meas_h.append([max(0.0, h) for h in m["heights_mm"]])
        # 3D
        pl = pv.Plotter(off_screen=True, window_size=(660, 640))
        pl.set_background("white")
        for n, d in static.items():
            pl.add_mesh(ms[n], color=d["color"], opacity=1.0, smooth_shading=(n == "stage_posts"))
        for i, (yc, h) in enumerate(zip(cs, hs)):
            if h > 0.002:
                pl.add_mesh(pv.Box(bounds=(-p.sub_x / 2 + 0.05, p.sub_x / 2 - 0.05, yc - p.sub_y / 2 + 0.05, yc + p.sub_y / 2 - 0.05,
                                           p.sub_t, p.sub_t + h)), color="#151515")
        zax = meta["z_axis"]
        fov = pv.Box(bounds=(-p.sub_x / 2 - 0.3, -p.sub_x / 2 - 0.2, -p.fov_y / 2, p.fov_y / 2, zax - p.fov_z / 2, zax + p.fov_z / 2))
        pl.add_mesh(fov.extract_all_edges(), color="#d9822b", line_width=3)
        pl.camera_position = [(-58, -42, 24), (0, 0, 2.8), (0, 0, 1)]
        pl.enable_anti_aliasing("ssaa")
        left = pl.screenshot(return_img=True)
        pl.close()
        # camera frame (right top)
        g = (img.astype(float) / (2**cam.bits - 1) * 255).clip(0, 255).astype(np.uint8)
        rgb = Image.fromarray(np.stack([g * 0.55, g * 0.75, g], axis=-1).astype(np.uint8))
        dr = ImageDraw.Draw(rgb)
        rows = (cam.z_axis_mm - m["edge_mm"]) / (cam.px_um / 1000) + (cam.ny - 1) / 2
        dr.point([(j, float(r)) for j, r in enumerate(rows) if np.isfinite(r)], fill=(255, 140, 0))
        camimg = rgb.resize((600, int(600 * cam.ny / cam.nx)))
        # plot (right bottom)
        fig, ax = plt.subplots(figsize=(6.0, 2.6), dpi=100)
        tt = np.linspace(0, a.t_end, 300)
        mh = np.array(meas_h)
        for i, s in enumerate(SUBS):
            ax.plot(tt, [height_mm(x, s) for x in tt], color=colors[i], lw=1, alpha=0.35)
            ax.plot(meas_t, mh[:, i], "o", ms=3, color=colors[i], label=f"substrate {i+1}")
        ax.axvline(t, color="#999999", lw=0.8)
        ax.set_xlim(0, a.t_end)
        ax.set_ylim(0, 5.2)
        ax.set_xlabel("time (s)")
        ax.set_ylabel("height (mm)")
        ax.legend(loc="upper left", fontsize=8, frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        plot = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
        # compose
        canvas = Image.new("RGB", (W, H), "white")
        canvas.paste(Image.fromarray(left), (0, 50))
        canvas.paste(camimg, (668, 52))
        canvas.paste(plot.resize((600, 260)), (668, 460))
        d = ImageDraw.Draw(canvas)
        d.text((14, 10), f"Side-view height imaging, simulated growth: t = {t:5.0f} s", fill=(20, 20, 20), font=_font(24))
        d.text((672, 30), "simulated camera frame; orange = detected edge", fill=(60, 60, 60), font=_font(14))
        d.text((14, H - 24), f"Simulation, not data: geometry from model.py at {commit}; growth curves are illustrative (Futaba 2005 form)",
               fill=(90, 90, 90), font=_font(14))
        frames.append(np.asarray(canvas))
        if k == len(times) - 1:
            canvas.save(a.out / "growth_sim_last.png")
    with imageio.get_writer(a.out / "growth_sim.mp4", fps=12, codec="libx264", quality=8) as w:
        for f in frames:
            w.append_data(f)
    small = [np.asarray(Image.fromarray(f).resize((800, 450))) for f in frames]
    imageio.mimsave(a.out / "growth_sim.gif", small, duration=120, loop=0)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print("wrote growth_sim.mp4, growth_sim.gif, growth_sim_last.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
