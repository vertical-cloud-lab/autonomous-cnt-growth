#!/usr/bin/env python3
"""Clip of the two-way coupled heat-up: a section through the gas path (y = 0) with solids and gas colored by
temperature, beside the coupon's and the glass's temperatures drawing themselves, at 1920 x 1080.

    python viz/clip.py heatup_h2ar60 [--seconds 24] [--fps 30]

Solids: CalculiX's nodal temperatures (solid.frd, every 60 s). Gas: OpenFOAM's cell temperatures (every 20 s).
Between outputs the fields are blended linearly in time (said on screen). Each pixel shows the nearest solid node or
gas cell center within 9 mm of the plane. Writes out/clips/<run>/<run>.mp4 (gitignored), a contact sheet
(contact_sheet.jpg) and clip.json (sources, timing, the style checks of the first and last frames).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "cht"))
sys.path.insert(0, str(ROOT / "precice"))
import figures as FG  # noqa: E402  (sets up ping C's style module)
from figures import CMAP, S, plt  # noqa: E402
from case import RUNS, docker  # noqa: E402
from post import _parse_list  # noqa: E402
import ccx  # noqa: E402
from post_coupled import read_mesh  # noqa: E402

XL, ZL, H = (-175.0, 175.0), (-60.0, 70.0), 0.5


def fluid_times(fd: Path):
    ts = []
    for d in fd.iterdir():
        try:
            ts.append((float(d.name), d))
        except ValueError:
            pass
    return sorted(ts)


def internal(path: Path, vec=False):
    txt = path.read_text()
    i = txt.index("internalField")
    line = txt[i: txt.index("\n", i)]
    if "nonuniform" not in line:
        return float(line.split()[-1].rstrip(";"))
    return _parse_list(txt, i, vec=vec)


def build(run: str):
    rd = RUNS / run
    xyz, parts = read_mesh(rd / "solid" / "all.msh")
    gap = set(parts.get("GAP", []))
    frames = ccx.read_frd(rd / "solid" / "solid.frd")["NDTEMP"]
    have = frames[0][1]  # CalculiX writes only nodes that belong to elements
    sid = np.array([n for n in sorted(xyz) if abs(xyz[n][1]) < 4.0 and n not in gap and n in have])
    SP = np.array([xyz[n] for n in sid])
    st = np.array([0.0] + [t for t, _ in frames])
    T0 = 295.15
    sT = np.array([np.full(len(sid), T0)] + [np.array([v[n][0] for n in sid]) for _, v in frames]) - 273.15
    fd = rd / "fluid"
    if not (fd / "0" / "C").exists():
        docker(fd, "postProcess -func writeCellCentres -time 0", "log.cc", check=False)
    C = internal(fd / "0" / "C", vec=True) * 1e3
    m = np.abs(C[:, 1]) < 7.0
    GP = C[m]
    ft, fT = [], []
    for t, d in fluid_times(fd):
        if (d / "T").exists():
            v = internal(d / "T")
            fT.append((np.full(m.sum(), v) if np.isscalar(v) else v[m]) - 273.15)
            ft.append(t)
    from scipy.spatial import cKDTree
    xs = np.arange(XL[0], XL[1] + H, H)
    zs = np.arange(ZL[0], ZL[1] + H, H)
    X, Z = np.meshgrid(xs, zs)
    q = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]
    P = np.vstack([SP, GP])
    d, k = cKDTree(P).query(q)
    far = (d > 9.0).reshape(X.shape)
    return dict(xs=xs, zs=zs, k=k.reshape(X.shape), ns=len(SP), far=far, st=st, sT=sT, ft=np.array(ft),
                fT=np.array(fT), nsolid=len(sid), ngas=int(m.sum()), solid_frames=len(frames), gas_frames=len(ft))


def blend(ts, arr, t):
    i = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2))
    w = float(np.clip((t - ts[i]) / max(ts[i + 1] - ts[i], 1e-9), 0, 1))
    return (1 - w) * arr[i] + w * arr[i + 1]


def render(run: str, seconds=24.0, fps=30, vmax=1000.0):
    b = build(run)
    hist = json.loads((ROOT / "out" / "coupled" / f"{run}.json").read_text())["history"]
    ht = np.array([0.0] + [h["t_s"] for h in hist])
    hc = np.array([22.0] + [h["substrate"]["center"] for h in hist])
    hg = np.array([22.0] + [h["glass"]["max"] for h in hist])
    t_end = float(min(b["st"][-1], b["ft"][-1]))
    n = int(seconds * fps)
    out = ROOT / "out" / "clips" / run
    out.mkdir(parents=True, exist_ok=True)
    mp4 = out / f"{run}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           "1920x1080", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf",
                           "18", "-preset", "medium", str(mp4)], stdin=subprocess.PIPE)
    sheet, checks = [], {}
    for i in range(n):
        t = t_end * i / (n - 1)
        Ts = blend(b["st"], b["sT"], t)
        Tg = blend(b["ft"], b["fT"], t)
        allT = np.concatenate([Ts, Tg])
        img = np.ma.masked_where(b["far"], np.clip(allT[b["k"]], 0, vmax))
        mm, ss = divmod(int(round(t)), 60)
        fig, ax = S.frame(f"Heat-up coupled both ways: gas and solids, minute {mm}:{ss:02d}",
                          tag="SIMULATED, OpenFOAM gas + CalculiX solids via preCICE; fields blended between 20 to 60 s outputs",
                          rect=(0.03, 0.17, 0.60, 0.62), title_lines=1)
        ax.set_aspect("equal")
        ax.imshow(img, origin="lower", extent=(XL[0], XL[1], ZL[0], ZL[1]), cmap=CMAP, vmin=0, vmax=vmax,
                  interpolation="nearest")
        ax.set_axis_off()
        lab = dict(fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
        ax.text(-120, 32, "gas in", **lab)
        ax.text(130, 32, "to exhaust", **lab)
        ax.annotate("coupon", xy=(0, -9.5), xytext=(55, 50), fontsize=S.TEXT, color=S.INK,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2))
        ax.annotate("heater", xy=(0, -20), xytext=(-75, -52), fontsize=S.TEXT, color=S.INK, ha="center",
                    va="center", arrowprops=dict(arrowstyle="-", color=S.INK, lw=2))
        cax = fig.add_axes((0.08, 0.13, 0.30, 0.022))
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax), cmap=CMAP), cax=cax,
                          orientation="horizontal")
        cb.set_ticks([0, 500, 1000])
        cb.ax.tick_params(labelsize=S.TEXT, colors=S.GRAY, labelcolor=S.DARK)
        cb.outline.set_visible(False)
        cax.text(1.04, 0.5, "°C", transform=cax.transAxes, ha="left", va="center", fontsize=S.TEXT, color=S.DARK)
        a2 = fig.add_axes((0.70, 0.22, 0.20, 0.52))
        S.style_axes(a2)
        sel = ht <= t + 1e-9
        tt = np.r_[ht[sel], t] / 60
        a2.plot(tt, np.r_[hc[sel], np.interp(t, ht, hc)], color=S.EMPH, lw=S.LW)
        a2.plot(tt, np.r_[hg[sel], np.interp(t, ht, hg)], color=S.GRAY, lw=S.LW)
        a2.set_xlim(0, t_end / 60)
        a2.set_ylim(0, 850)
        a2.set_xticks([0, 5, 10, 15])
        a2.set_yticks([0, 400, 800])
        a2.text(t_end / 60, 790, "coupon", color=S.EMPH, fontsize=S.TEXT, ha="right", va="bottom")
        a2.text(t_end / 60, 120, "viewport glass", color=S.GRAY, fontsize=S.TEXT, ha="right", va="bottom")
        a2.set_xlabel("minutes", fontsize=S.TEXT, color=S.DARK)
        a2.set_title("°C", fontsize=S.TEXT, color=S.DARK, loc="left", pad=16)
        if i in (0, n - 1):
            checks[f"frame_{i}"] = S.check(fig) or "pass"
        fig.canvas.draw()
        rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
        if rgb.shape[:2] != (1080, 1920):
            raise SystemExit(f"frame size {rgb.shape}")
        ff.stdin.write(rgb.tobytes())
        if i in np.linspace(0, n - 1, 6).astype(int):
            sheet.append(rgb[::2, ::2].copy())
        plt.close(fig)
    ff.stdin.close()
    ff.wait()
    from PIL import Image
    rows = [np.concatenate(sheet[j:j + 3], axis=1) for j in (0, 3)]
    Image.fromarray(np.concatenate(rows, axis=0)).save(out / "contact_sheet.jpg", quality=85)
    info = dict(run=run, seconds=seconds, fps=fps, frames=n, t_end_s=t_end, solid_frames=b["solid_frames"],
                gas_frames=b["gas_frames"], solid_nodes_in_slab=b["nsolid"], gas_cells_in_slab=b["ngas"],
                checks=checks, mp4=str(mp4.relative_to(ROOT)), sources=["out/coupled/%s.json" % run,
                                                                      "<runs>/%s/solid/solid.frd" % run,
                                                                      "<runs>/%s/fluid/<time>/T" % run])
    (out / "clip.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--seconds", type=float, default=24.0)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    print(json.dumps(render(a.run, a.seconds, a.fps), indent=1))
