#!/usr/bin/env python3
"""The clip's moving part (issue 84 tube-section study): a forest growing from 0.3 to 3.5 mm, seen through the
round wall (section 1) and through the inset windows (section 2), f/8 with a 0.5 deg backlight. Each frame shows
the camera's view at the forest's top edge and the edges the in-situ edge finder reads for a front-tall and a
back-tall top (the top 2 % higher at one end); the panel titles give the gap between the two readings.

Uses imaging/frames.py's tracer and renderer: one ray trace per wall, then each height is re-rendered with noise
(SIMULATED). The round wall's window field is the slotted round tube's CHT run, section 2's its own.

    python anim_growth.py          # out/anim_growth.json, out/anim_growth.npz, out/anim_growth.mp4
    python anim_growth.py --plot   # redraw the frames and the mp4 from out/anim_growth.npz
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE / "imaging"))
sys.path.insert(0, str(HERE))
import frames as F  # noqa: E402
import optics as O  # noqa: E402
import figures as G  # noqa: E402

plt = G.plt
HS = np.linspace(0.3, 3.5, 40)          # forest heights, mm
WALLS = [("S1_round", "1  round"), ("S2_dflat_polished", "2  inset windows")]
FPS_IN, HOLD_S = 8, 2.5


def simulate() -> None:
    win = HERE / "cht" / "out"
    walls = F.side_walls(win / "ts_round_slots_Tf750_Q1500_r1.4_poff_window.npz",
                         win / "ts_dflat_Tf750_Q1500_r1.4_poff_window.npz")
    na, theta_b = O.NA["f/8"], math.radians(0.5)
    x, z, zsub = F.grids()
    kern = F.lsf(na, O.PX_UM / F.SUB)
    need = F.band_rows(zsub, span=(float(HS.min()), float(HS.max())))
    cam = F.H.Cam(z_axis_mm=F.Z_AXIS)
    xc = x > 3.2
    store, res = {"x": x[xc], "h": HS}, {}
    for key, _ in WALLS:
        w = walls[key]
        yf, _ = O.best_focus(w, F.Z_AXIS, 0.0, na, guess=1.0)
        tr, lit = F.trace_rows(w, yf, zsub[need], na, 1200, theta_b)
        ux, uz = O.pupil(na, 1200)
        k_ref = int((np.hypot(ux, uz) <= math.sin(theta_b) * w.air_n).sum())
        bg = float(lit.sum(axis=1).max()) / k_ref
        meas = {"front": [], "back": []}
        crops, ef, eb, z0 = [], [], [], []
        for i, h in enumerate(HS):
            s = 0.02 * h / (2 * F.HALF_F)
            top0 = F.Z_COUPON + h + s * F.HALF_F
            i0 = int(np.where((z > top0 - 0.42) & (z < top0 + 0.30))[0][0])
            zc = slice(i0, i0 + 104)                     # 104 rows (0.72 mm) at every height
            for shape, slope in (("front", s), ("back", -s)):
                rng = np.random.default_rng(840 + i)
                rough = F.H.smooth(rng.normal(0, 1, F.NX), 15) * math.sqrt(15) * F.ROUGH_UM / 1000
                Tb = F.transmission(tr, lit, top0, slope, rough, x, k_ref)
                T_sub = F.full_T(Tb, need, zsub, x, top0 + s * F.HALF_F, bg)
                img = F.render(T_sub, zsub, kern, rng)
                meas[shape].append(F.measure(img, x))
                e = F.H.edges(img, cam)[xc]
                if shape == "front":
                    crops.append(img[zc][:, xc].astype(np.float32))
                    ef.append(e)
                    z0.append(z[zc])
                else:
                    eb.append(e)
            print(key, f"h {h:.2f}", "front - back um", round((meas["front"][-1] - meas["back"][-1]) * 1e3, 2),
                  flush=True)
        store[f"{key}_crop"] = np.array(crops)
        store[f"{key}_ef"] = np.array(ef)
        store[f"{key}_eb"] = np.array(eb)
        store[f"{key}_z"] = np.array(z0)
        res[key] = dict(front_mm=[round(v, 5) for v in meas["front"]], back_mm=[round(v, 5) for v in meas["back"]],
                        front_minus_back_um=[round((a - b) * 1e3, 2) for a, b in zip(meas["front"], meas["back"])])
    np.savez_compressed(OUT / "anim_growth.npz", **store)
    (OUT / "anim_growth.json").write_text(json.dumps(dict(
        heights_mm=[round(float(h), 3) for h in HS], fnum="f/8", backlight_half_angle_deg=0.5,
        tilt="top 2 % higher at the camera end (front) or the far end (back)", walls=res), indent=1))


def plot() -> Path:
    d = np.load(OUT / "anim_growth.npz")
    r = json.loads((OUT / "anim_growth.json").read_text())["walls"]
    x = d["x"]
    m = x < 6.4
    fdir = OUT / "anim"
    shutil.rmtree(fdir, ignore_errors=True)
    fdir.mkdir()
    for i, h in enumerate(d["h"]):
        fig = G.frame("As the forest grows, the round wall makes its height depend on its shape",
                      "SIMULATED", "f/8, 0.5° backlight, each view 3.9 x 0.72 mm")
        for j, (key, lab) in enumerate(WALLS):
            ax = fig.add_axes([0.04 + j * 0.48, 0.34, 0.44, 0.34])
            img, zz = d[f"{key}_crop"][i], d[f"{key}_z"][i]
            ax.imshow(img, cmap="gray", extent=[x[0], x[-1], zz[-1], zz[0]], aspect="auto", vmin=0,
                      vmax=float(img.max()))
            ax.plot(x[m], d[f"{key}_ef"][i][m], color=G.ACCENT, lw=3)
            ax.plot(x[m], d[f"{key}_eb"][i][m], color=G.LIGHT, lw=3, ls=(0, (4, 3)))
            gap = r[key]["front_minus_back_um"][i]
            txt = f"{lab}: {abs(gap):.0f} µm apart" if abs(gap) >= 1 else f"{lab}: under 1 µm"
            ax.set_title(txt, fontsize=G.TEXT, color=G.ACCENT if abs(gap) >= 10 else G.DARK, loc="left")
            ax.set_xticks([])
            ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if j == 0:
                ax.text(x[4], float(np.nanmedian(d[f"{key}_ef"][i][m])) + 0.035, "tall side front",
                        color=G.ACCENT, fontsize=G.TEXT, va="bottom", ha="left")
                ax.text(x[4], float(np.nanmedian(d[f"{key}_eb"][i][m])) - 0.04, "tall side back",
                        color=G.LIGHT, fontsize=G.TEXT, va="top", ha="left")
        fig.text(0.5, 0.215, f"forest height {h:.1f} mm", fontsize=G.TITLE, color=G.DARK, ha="center",
                 va="center")
        fig.savefig(fdir / f"frame_{i:03d}.png")
        plt.close(fig)
    out = OUT / "anim_growth.mp4"
    n = len(d["h"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS_IN), "-i", str(fdir / "frame_%03d.png"),
                    "-vf", f"tpad=stop_mode=clone:stop_duration={HOLD_S},fps=30,format=yuv420p", "-c:v", "libx264",
                    "-crf", "20", "-movflags", "+faststart", str(out)], check=True)
    print(out, f"{n / FPS_IN + HOLD_S:.1f} s")
    return out


if __name__ == "__main__":
    if "--plot" not in sys.argv:
        simulate()
    plot()
