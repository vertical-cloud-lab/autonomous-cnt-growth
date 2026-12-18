#!/usr/bin/env python3
"""Figures for the coupled model, in ping C's Doumont frame (media/figures-v3/style.py: one message as the title,
direct labels, gray plus one emphasis color, 1920 x 1080 at display size, a REAL/RENDER/SIMULATED tag). Each key
result is paired with a close-up of the cell: the coupon's own temperature map, a section through the gas, the
viewport glass.

    python viz/figures.py coupon byua_950_coarse_bare
    python viz/figures.py section byua_950_coarse_bare
    python viz/figures.py heatup heatup_h2ar60
    python viz/figures.py stress
    python viz/figures.py doe
    python viz/figures.py zones

Writes out/figures/<name>.png and .json (sources, every number shown, the style checks).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.tri import Triangulation  # noqa: E402

import style as S  # noqa: E402

S.HERE = ROOT          # save() prints paths relative to HERE and reads the commit from it
OUT = ROOT / "out" / "figures"
CMAP = LinearSegmentedColormap.from_list("emph", ["#F4F4F4", S.EMPH_LIGHT, S.EMPH, "#0B2A4A"])
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/{path}", what=what)  # noqa: E731


def _tag_text(fig, x, y, s, size=None, color=None, **kw):
    return fig.text(x, y, s, fontsize=size or S.TEXT, color=color or S.DARK, **kw)


# ------------------------------------------------------------------------------------------------- coupon map
def coupon(case: str, title: str | None = None, name: str | None = None):
    z = np.load(ROOT / "out" / "cht" / f"{case}_coupon.npz")
    js = json.loads((ROOT / "out" / "cht" / f"{case}.json").read_text())
    gx, gy, T = z["gx"] * 1e3, z["gy"] * 1e3, z["T"]
    if T.max() > 400 + 273:            # stored in K
        T = T - 273.15
    ct = js["coupon_top"]
    uz = js["uniform_zone_coupon"]
    tc = ct["center_C"]
    title = title or (f"The coupon's middle {uz['square_pm5K_mm']:g} mm stays within 5 K; its corners run "
                      f"{ct['range_K']:.0f} K below the center")
    fig, ax = S.frame(title, tag="SIMULATED, 3D heat and gas flow model (OpenFOAM CHT)", rect=(0.09, 0.24, 0.29, 0.52))
    ax.set_aspect("equal")
    im = ax.pcolormesh(gx, gy, T, cmap=CMAP, shading="auto", vmin=T.min(), vmax=T.max())
    for half, lab, ly in ((uz["square_pm5K_mm"] / 2, f"±5 K: {uz['square_pm5K_mm']:g} mm", 1.5),
                          (uz["square_pm10K_mm"] / 2, f"±10 K: {uz['square_pm10K_mm']:g} mm", 4.5),
                          (uz["square_pm20K_mm"] / 2, f"±20 K: {uz['square_pm20K_mm']:g} mm", 7.5)):
        ax.add_patch(plt.Rectangle((-half, -half), 2 * half, 2 * half, fill=False, ec="white", lw=3, zorder=3))
        ly = min(ly, half - 0.3)
        ax.plot([half, 10.6], [ly, ly], color=S.DARK, lw=2, clip_on=False, zorder=4)
        ax.text(10.9, ly, lab, fontsize=S.TEXT, color=S.INK, ha="left", va="center", clip_on=False)
    ax.set_xticks([-10, 0, 10])
    ax.set_yticks([-10, 0, 10])
    ax.set_xlabel("mm, gas flows →", fontsize=S.TEXT, color=S.DARK)
    ax.tick_params(labelsize=S.TEXT)
    # profile along the flow (y = 0) and across it (x = 0)
    ax2 = fig.add_axes((0.66, 0.24, 0.19, 0.52))
    S.style_axes(ax2)
    iy = int(np.argmin(np.abs(gy)))
    ix = int(np.argmin(np.abs(gx)))
    ax2.plot(gx, T[iy, :], color=S.EMPH, lw=S.LW)
    ax2.plot(gy, T[:, ix], color=S.GRAY, lw=S.LW * 0.7)
    ax2.axhspan(tc - 5, tc + 5, color=S.FAINT, zorder=0)
    S.end_label(ax2, gx[-1], T[iy, -1], "along\nthe flow", color=S.EMPH, va="top")
    S.end_label(ax2, gy[-1], T[-1, ix], "across", color=S.GRAY, va="bottom")
    ax2.text(gx[0], tc + 6, "center ±5 K", fontsize=S.TEXT, color=S.DARK, va="bottom")
    ax2.set_xlabel("mm from the center", fontsize=S.TEXT, color=S.DARK)
    ax2.set_ylabel("°C", fontsize=S.TEXT, color=S.DARK, rotation=0, ha="right")
    ax2.set_xlim(gx[0], gx[-1])
    nums = dict(center_C=tc, min_C=ct["min_C"], max_C=ct["max_C"], range_K=ct["range_K"], **uz,
                heater_W=js.get("heater_W"))
    S.save(fig, name or f"coupon_{case}", out=OUT, numbers=nums,
           sources=[SRC(f"out/cht/{case}.json", "coupon field summary"), SRC(f"out/cht/{case}_coupon.npz", "map")])


def coupons(cases, title: str, name: str = "coupon_sizes", vmin=None, vmax=None):
    """Coupon top-face fields side by side at true scale and on one color scale, with the heater element's edge
    (9.15 mm radius) and the button's edge (12.7 mm) drawn."""
    data = []
    for case, lab in cases:
        z = np.load(ROOT / "out" / "cht" / f"{case}_coupon.npz")
        js = json.loads((ROOT / "out" / "cht" / f"{case}.json").read_text())
        T = z["T"] - 273.15 if np.nanmax(z["T"]) > 673 else z["T"]
        data.append((case, lab, z["gx"] * 1e3, z["gy"] * 1e3, T, js))
    lo = vmin if vmin is not None else min(np.nanmin(d[4]) for d in data)
    hi = vmax if vmax is not None else max(np.nanmax(d[4]) for d in data)
    n = len(data)
    w = 0.25
    x0 = (1 - n * w - (n - 1) * 0.04) / 2
    fig, ax0 = S.frame(title, tag="SIMULATED, 3D heat and gas flow model, BYU recipe A, heater at 950 °C",
                       rect=(x0, 0.27, w, w * 16 / 9))
    axes = [ax0] + [fig.add_axes((x0 + i * (w + 0.04), 0.27, w, w * 16 / 9)) for i in range(1, n)]
    nums = {}
    th = np.linspace(0, 2 * np.pi, 200)
    for ax, (case, lab, gx, gy, T, js) in zip(axes, data):
        ax.set_aspect("equal")
        ax.pcolormesh(gx, gy, T, cmap=CMAP, shading="auto", vmin=lo, vmax=hi)
        for r, ls in ((9.15, "-"), (12.7, "--")):
            ax.plot(r * np.cos(th), r * np.sin(th), color=S.GRAY, lw=3.5, ls=ls, zorder=4)
        ax.set_xlim(-13.5, 13.5)
        ax.set_ylim(-13.5, 13.5)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ct = js["coupon_top"]
        ax.text(0, -15.5, f"{lab}: {ct['range_K']:.1f} K" if ct["range_K"] < 10 else f"{lab}: {ct['range_K']:.0f} K",
                ha="center", va="top", fontsize=S.TEXT, color=S.INK)
        ax.text(0, -19.5, f"{ct['min_C']:.0f} to {ct['max_C']:.0f} °C", ha="center", va="top", fontsize=S.TEXT,
                color=S.DARK)
        nums[case] = dict(range_K=ct["range_K"], min_C=ct["min_C"], max_C=ct["max_C"], center_C=ct["center_C"])
    fig.text(0.5, 0.27 + w * 16 / 9 + 0.03, "circles: edge of the heater element (solid) and of the button (dashed); gas flows →",
             fontsize=S.TEXT, color=S.DARK, va="bottom", ha="center")
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC(f"out/cht/{c}.json", "coupon summary") for c, _ in cases])


# ------------------------------------------------------------------------------------------------- section cut
def sample_section(z, h=0.5, xlim=(-175, 175), zlim=(-60, 70), far_mm=9.0):
    """Nearest cell center (3D) for every pixel of the y = 0 plane: region index, T, gas velocity."""
    from scipy.spatial import cKDTree
    regs = sorted({k[:-2] for k in z.files if k.endswith("_x")})
    P, T, R = [], [], []
    for i, r in enumerate(regs):
        P.append(np.c_[z[f"{r}_x"], z[f"{r}_y"], z[f"{r}_z"]])
        T.append(z[f"{r}_T"])
        R.append(np.full(len(T[-1]), i))
    P, T, R = np.vstack(P), np.concatenate(T), np.concatenate(R)
    xs = np.arange(xlim[0], xlim[1] + h, h)
    zs = np.arange(zlim[0], zlim[1] + h, h)
    X, Z = np.meshgrid(xs, zs)
    q = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]
    d, k = cKDTree(P).query(q)
    reg = R[k].reshape(X.shape)
    Tg = T[k].reshape(X.shape)
    far = (d > far_mm).reshape(X.shape)
    gi = regs.index("gas")
    g0 = sum(len(z[f"{r}_x"]) for r in regs[:gi])
    U = np.full(X.shape, np.nan)
    W = np.full(X.shape, np.nan)
    isg = (reg == gi) & ~far
    U[isg] = z["gas_u"][k.reshape(X.shape)[isg] - g0]
    W[isg] = z["gas_w"][k.reshape(X.shape)[isg] - g0]
    return dict(X=X, Z=Z, reg=reg, T=Tg, far=far, U=U, W=W, regs=regs, xs=xs, zs=zs)


def section(case: str, title: str | None = None, name: str | None = None, vmax=None):
    z = np.load(ROOT / "out" / "viz" / f"{case}_section.npz")
    meta = json.loads(str(z["meta"]))
    spec = json.loads((Path(ROOT / "out" / "cht" / f"{case}.json")).read_text()).get("spec", {}) \
        if (ROOT / "out" / "cht" / f"{case}.json").exists() else {}
    vmax = vmax or 1000.0
    title = title or "Gas reaches the stage under 100 °C and heats near the coupon: 600 °C at 5 mm above it"
    fig, ax = S.frame(title, tag="SIMULATED, 3D heat and gas flow model, section through the gas path",
                      rect=(0.08, 0.20, 0.86, 0.58))
    ax.set_aspect("equal")
    sm = sample_section(z)
    img = np.ma.masked_where(sm["far"], np.clip(sm["T"], 0, vmax))
    ax.imshow(img, origin="lower", extent=(sm["xs"][0], sm["xs"][-1], sm["zs"][0], sm["zs"][-1]), cmap=CMAP,
              vmin=0, vmax=vmax, interpolation="nearest", zorder=2)
    # solid outlines: where the region changes between neighboring pixels
    edge = np.zeros(sm["reg"].shape, bool)
    edge[1:, :] |= sm["reg"][1:, :] != sm["reg"][:-1, :]
    edge[:, 1:] |= sm["reg"][:, 1:] != sm["reg"][:, :-1]
    edge &= ~sm["far"]
    ax.contour(sm["X"], sm["Z"], edge.astype(float), levels=[0.5], colors=[S.DARK], linewidths=0.8, zorder=3)
    ax.streamplot(sm["X"], sm["Z"], np.nan_to_num(sm["U"], nan=0.0), np.nan_to_num(sm["W"], nan=0.0),
                  color=S.GRAY, linewidth=1.6, density=1.4, arrowsize=1.6, zorder=4,
                  start_points=None, broken_streamlines=True)
    ax.set_xlim(-175, 175)
    ax.set_ylim(-60, 70)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)
    # labels on the parts (direct)
    lab = dict(fontsize=S.TEXT, color=S.INK, ha="center", zorder=5)
    ax.text(-130, 30, "quartz preheat\ntube (gas in)", va="bottom", **lab)
    ax.annotate("HeatWave 102746 heater", xy=(0, -20), xytext=(-95, -52), fontsize=S.TEXT, color=S.INK,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=S.INK, lw=2), zorder=5)
    ax.text(140, 30, "to exhaust", va="bottom", **lab)
    ax.annotate("coupon", xy=(0, -9.5), xytext=(40, 45), fontsize=S.TEXT, color=S.INK,
                arrowprops=dict(arrowstyle="-", color=S.INK, lw=2), zorder=5)
    # color key as a direct scale bar (no legend box)
    cax = fig.add_axes((0.64, 0.135, 0.28, 0.025))
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax), cmap=CMAP), cax=cax, orientation="horizontal")
    cb.set_ticks([0, vmax / 2, vmax])
    cb.ax.tick_params(labelsize=S.TEXT, colors=S.GRAY, labelcolor=S.DARK)
    cb.outline.set_visible(False)
    cax.text(-0.02, 0.5, "°C", transform=cax.transAxes, ha="right", va="center", fontsize=S.TEXT, color=S.DARK)
    S.save(fig, name or f"section_{case}", out=OUT, numbers=dict(case=case, time=meta["time"], vmax_C=vmax),
           sources=[SRC(f"out/viz/{case}_section.npz", "y = 0 section, cell centers within 1.5 mm")])


def inlet(case: str = "byua_950_pre", title: str | None = None, name: str = "inlet_seals", vmax: float = 800.0):
    """Close-up of the inlet at y = 0 with the preheater on: the quartz tube in the QF40XVC100 coupling, the KF40
    centering ring and the CF-to-KF40 adapter, with the hottest cell of each part from cht/post.py."""
    z = np.load(ROOT / "out" / "viz" / f"{case}_section.npz")
    meta = json.loads(str(z["meta"]))
    res = json.loads((ROOT / "out" / "cht" / f"{case}.json").read_text())
    parts = res["parts"]
    t_in = res["spec"]["T_inlet"] - 273.15
    pk = {k: parts[k]["max_C"] for k in ("IN_COUPLING", "IN_KFRING", "IN_ADAPTER", "QUARTZ_TUBE")}
    r0 = {k: int(v + 0.5) for k, v in pk.items()}   # round half up, as the README's tables do (238.5 -> 239)
    title = title or (f"The inlet coupling reaches {r0['IN_COUPLING']} °C with {t_in:.0f} °C gas; "
                      "its FKM O-ring is rated to 204 °C")
    fig, ax = S.frame(title, tag="SIMULATED, 3D heat and gas flow model, BYU recipe A, section through the inlet",
                      rect=(0.05, 0.19, 0.56, 0.60))
    ax.set_aspect("equal")
    xl, zl = (-212.0, -20.0), (-62.0, 62.0)
    sm = sample_section(z, h=0.25, xlim=xl, zlim=zl, far_mm=6.5)
    img = np.ma.masked_where(sm["far"], np.clip(sm["T"], 0, vmax))
    ax.imshow(img, origin="lower", extent=(sm["xs"][0], sm["xs"][-1], sm["zs"][0], sm["zs"][-1]), cmap=CMAP,
              vmin=0, vmax=vmax, interpolation="nearest", zorder=2)
    edge = np.zeros(sm["reg"].shape, bool)
    edge[1:, :] |= sm["reg"][1:, :] != sm["reg"][:-1, :]
    edge[:, 1:] |= sm["reg"][:, 1:] != sm["reg"][:, :-1]
    edge &= ~sm["far"]
    ax.contour(sm["X"], sm["Z"], edge.astype(float), levels=[0.5], colors=[S.DARK], linewidths=0.8, zorder=3)
    ax.streamplot(sm["X"], sm["Z"], np.nan_to_num(sm["U"], nan=0.0), np.nan_to_num(sm["W"], nan=0.0),
                  color=S.GRAY, linewidth=1.4, density=1.2, arrowsize=1.4, zorder=4, broken_streamlines=True)
    ax.set_xlim(*xl)
    ax.set_ylim(*zl)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)
    # direct labels in a column to the right, each with a leader to its part (upper half of the section)
    xr0 = (xl[1] - xl[0])
    lab = [("QF40XVC100 coupling\n(FKM O-ring): " + f"{r0['IN_COUPLING']} °C", (-185.0, 18.0), 0.71),
           ("inlet KF40 centering\nring (FKM): " + f"{r0['IN_KFRING']} °C", (-155.5, 19.0), 0.57),
           ("CF-to-KF40 adapter: " + f"{r0['IN_ADAPTER']} °C", (-128.0, 18.0), 0.45),
           (f"quartz tube: {r0['QUARTZ_TUBE']} °C", (-70.0, -11.5), 0.32)]
    for text, xy, fy in lab:
        ax.annotate(text, xy=xy, xycoords="data", xytext=(0.64, fy), textcoords="figure fraction",
                    fontsize=S.TEXT, color=S.INK, ha="left", va="center", linespacing=1.15,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2, shrinkA=6, shrinkB=0), zorder=6)
    ax.annotate(f"gas in, {t_in:.0f} °C", xy=(-209.0, -4.0), xytext=(-200.0, -50.0), fontsize=S.TEXT, color=S.INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=S.INK, lw=2), zorder=6)
    cax = fig.add_axes((0.08, 0.125, 0.30, 0.025))
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax), cmap=CMAP), cax=cax, orientation="horizontal")
    cb.set_ticks([0, vmax / 2, vmax])
    cb.ax.tick_params(labelsize=S.TEXT, colors=S.GRAY, labelcolor=S.DARK)
    cb.outline.set_visible(False)
    cax.text(1.03, 0.5, "°C", transform=cax.transAxes, ha="left", va="center", fontsize=S.TEXT, color=S.DARK)
    S.save(fig, name, out=OUT, numbers=dict(case=case, time=meta["time"], T_inlet_C=round(t_in, 1), **pk,
                                            FKM_continuous_C=204.0),
           sources=[SRC(f"out/viz/{case}_section.npz", "y = 0 section, cell centers within the slab"),
                    SRC(f"out/cht/{case}.json", "cht/post.py parts: hottest cell of each part")],
           notes="Upper bound for a preheater whose hot zone ends at the coupling: the 750 C gas starts at the "
                 "coupling's upstream face, which radiates into the tube as a black disc at 750 C")


# ------------------------------------------------------------------------------------------------- heat-up, both ways
def _run1():
    """Run 1's one-way heat-up history (same recipe), as embedded in precice/post_coupled.py."""
    sys.path.insert(0, str(ROOT / "precice"))
    from post_coupled import RUN1_HEATUP
    t = sorted(RUN1_HEATUP)
    col = list(zip(*[RUN1_HEATUP[k] for k in t]))
    return dict(t=t, coupon=list(col[0]), glass=list(col[1]), heater=list(col[2]), peek=list(col[3]),
                glass_dT=list(col[4]))


def heatup(run: str, title: str | None = None, name: str | None = None):
    d = json.loads((ROOT / "out" / "coupled" / f"{run}.json").read_text())
    h = d["history"]
    R = _run1()
    t = np.array([x["t_s"] for x in h])
    tc = np.array([x["substrate"]["center"] for x in h])
    gd = np.array([x["glass"]["max"] - x["glass"]["min"] for x in h])
    i = len(t) - 1
    j = R["t"].index(int(round(t[i]))) if int(round(t[i])) in R["t"] else int(np.argmin(np.abs(np.array(R["t"]) - t[i])))
    title = title or (f"Coupled both ways, the glass's hot-to-cold difference is {gd[i]:.0f} K at "
                      f"{t[i] / 60:.0f} min; run 1 had {R['glass_dT'][j]:.0f} K")
    fig, ax = S.frame(title, tag="SIMULATED, OpenFOAM gas + CalculiX solids through preCICE; run 1: CalculiX alone",
                      rect=(0.10, 0.22, 0.34, 0.50))
    rt = np.array(R["t"]) / 60
    ax.plot(rt, R["coupon"], color=S.GRAY, lw=S.LW)
    ax.plot(t / 60, tc, color=S.EMPH, lw=S.LW)
    S.end_label(ax, rt[-1], R["coupon"][-1], "run 1", color=S.GRAY, va="bottom")
    ax.text(t[i] / 60 + 0.8, tc[i] - 60, f"both ways:\n{tc[i]:.0f} °C at\n{t[i] / 60:.0f} min; run 1,\n"
            f"{R['coupon'][j]:.0f} °C", color=S.EMPH, fontsize=S.TEXT, va="top")
    ax.set_xlabel("minutes from heater on", fontsize=S.TEXT, color=S.DARK)
    ax.set_title("coupon center, °C", fontsize=S.TEXT, color=S.DARK, loc="left", pad=20)
    ax.set_xlim(0, 31)
    ax2 = fig.add_axes((0.56, 0.22, 0.30, 0.50))
    S.style_axes(ax2)
    ax2.plot(rt, R["glass_dT"], color=S.GRAY, lw=S.LW)
    ax2.plot(t / 60, gd, color=S.EMPH, lw=S.LW)
    S.end_label(ax2, rt[-1], R["glass_dT"][-1], "run 1", color=S.GRAY)
    S.end_label(ax2, t[i] / 60, gd[i], "both ways", color=S.EMPH)
    ax2.set_xlabel("minutes from heater on", fontsize=S.TEXT, color=S.DARK)
    ax2.set_title("viewport glass, max − min, K", fontsize=S.TEXT, color=S.DARK, loc="left", pad=20)
    ax2.set_xlim(0, 31)
    S.save(fig, name or f"heatup_{run}", out=OUT,
           numbers=dict(t_s=t.tolist(), coupon_C=tc.tolist(), glass_dT_K=gd.round(1).tolist(), run1=R),
           sources=[SRC(f"out/coupled/{run}.json", "two-way history (precice/post_coupled.py)"),
                    dict(commit="f041611", path="simulation/thermal-fea/out/cell/coarse/heatup_950_dt20.json",
                         what="run 1's one-way heat-up, same recipe")])


# ------------------------------------------------------------------------------------------------- viewport stress
def glass_face_s1(work: Path, mount="sleeve", level=1):
    """Max principal stress on the glass's vacuum face (MPa) at its nodes: x, z (mm), s1."""
    sys.path.insert(0, str(ROOT / "mesh"))
    import geometry as G
    y_vac = G.C + G.VP_GLASS_Z0
    z = np.load(work / f"{mount}_L{level}_S.npz")
    ids, St = z["GLASS_ids"], z["GLASS_S"]
    xyz = {}
    with open(work / f"{mount}_L{level}_mesh.inp") as fh:
        sec = False
        for line in fh:
            if line.startswith("*"):
                sec = line.upper().startswith("*NODE")
                continue
            if sec:
                v = line.split(",")
                xyz[int(v[0])] = (float(v[1]) * 1e3, float(v[2]) * 1e3, float(v[3]) * 1e3)
    P = np.array([xyz[int(i)] for i in ids])
    face = np.abs(P[:, 1] - y_vac) < 0.02
    t = np.empty((len(St), 3, 3))
    t[:, 0, 0], t[:, 1, 1], t[:, 2, 2] = St[:, 0], St[:, 1], St[:, 2]
    t[:, 0, 1] = t[:, 1, 0] = St[:, 3]
    t[:, 0, 2] = t[:, 2, 0] = St[:, 4]
    t[:, 1, 2] = t[:, 2, 1] = St[:, 5]
    s1 = np.linalg.eigvalsh(t)[:, -1] / 1e6
    return P[face, 0], P[face, 2], s1[face]


RUN1_STRESS = [("CalculiX alone, steady\n(run 1)", 8.3, "section 7: steady 950 C, opaque glass"),
               ("CalculiX alone, 20 min\n(run 1's heat-up peak)", 9.3, "section 7: 20 min into the heat-up")]


def stress(cases: list[tuple[str, str]], title: str | None = None, name: str = "viewport_stress", close: str = "",
           emph: tuple[str, ...] = ()):
    """cases: (label, out/stress/<name>.json stem); emph: stems drawn in the emphasis color; close: the stem whose
    glass face is drawn as the close-up. Run 1's two FE results (8.3 and 9.3 MPa) are added in gray."""
    vals = []
    for lab, stem in cases:
        d = json.loads((ROOT / "out" / "stress" / f"{stem}.json").read_text())
        hl = d["headline"]["sleeve"]
        vals.append((lab, hl["peak_s1_MPa"], d["thermal_model_glass_C"]["max"], stem in emph))
    vals += [(lab, v, None, False) for lab, v, _ in RUN1_STRESS]
    title = title or "The glass's peak stress depends on how radiation reaches it"
    fig, ax = S.frame(title, tag="SIMULATED, CalculiX on run 1's VPZL-450 viewport model (Kovar sleeve mount)",
                      rect=(0.40, 0.23, 0.27, 0.50))
    y = np.arange(len(vals))[::-1]
    ax.axvspan(4.0, 6.0, color=S.FAINT, zorder=0)
    ax.text(5.0, 1.02, "4 to 6 MPa\nallowable", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK,
            transform=ax.get_xaxis_transform())
    for yi, (lab, v, g, e) in zip(y, vals):
        ax.barh(yi, v, color=S.EMPH if e else S.LIGHT, height=0.55)
        ax.text(v + 0.15, yi, f"{v:.1f}", va="center", fontsize=S.TEXT, color=S.INK)
        ax.text(-0.3, yi, lab, va="center", ha="right", fontsize=S.TEXT, color=S.INK, linespacing=1.15)
    ax.set_yticks([])
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 5, 10])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("peak tension in the glass, MPa", fontsize=S.TEXT, color=S.DARK)
    nums = {lab.replace("\n", " "): dict(peak_MPa=v, glass_max_C=g) for lab, v, g, _ in vals}
    if close:
        x, zz, s1 = glass_face_s1(ROOT / "out" / "stress" / close)
        ax3 = fig.add_axes((0.77, 0.24, 0.19, 0.34))
        ax3.set_aspect("equal")
        ax3.tricontourf(x, zz, s1, levels=30, cmap=CMAP)
        ax3.set_axis_off()
        ax3.set_title("glass, vacuum side:\ntension peaks\nat the rim", fontsize=S.TEXT, color=S.DARK)
        ax3.text(0.5, -0.08, f"{max(s1.min(), 0):.0f} to {s1.max():.1f} MPa", transform=ax3.transAxes, ha="center",
                 va="top", fontsize=S.TEXT, color=S.DARK)
        nums["closeup"] = dict(stem=close, s1_min=round(float(s1.min()), 2), s1_max=round(float(s1.max()), 2))
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC(f"out/stress/{stem}.json", lab.replace("\n", " ")) for lab, stem in cases]
           + [dict(commit="f041611", path="simulation/thermal-fea/README.md", what=f"run 1: {v} MPa, {w}")
              for _, v, w in RUN1_STRESS])


# ------------------------------------------------------------------------------------------------- design variants
VARIANTS = [("byua_950_coarse_bare", "now: 1 in. button,\nquartz carrier"), ("byua_950_sic", "SiC carrier"),
            ("byua_950_btn2_sic", "2 in. button, 1 in.\nheated field, SiC"),
            ("byua_950_btn2e_sic", "2 in. button and\nheated field, SiC"),
            ("byua_950_sub10", "10 mm coupon,\nquartz carrier")]


def zones(title: str | None = None, name: str = "uniform_zone_variants"):
    rows = {r["case"]: r for r in csv.DictReader(open(ROOT / "out" / "uniform_zone_summary.csv"))}
    vals = [(lab, rows[c]) for c, lab in VARIANTS if c in rows]
    fig, ax = S.frame(title or "", tag="SIMULATED, 3D heat and gas flow model, BYU recipe A at a 950 °C set point",
                      rect=(0.30, 0.20, 0.28, 0.50))
    y = np.arange(len(vals))[::-1]
    for yi, (lab, r) in zip(y, vals):
        rng = float(r["coupon_range_K"])
        ax.barh(yi, rng, color=S.EMPH if "now" not in lab else S.LIGHT, height=0.55)
        ax.text(rng + 1.0, yi, f"{rng:.1f} K" if rng < 10 else f"{rng:.0f} K", va="center", fontsize=S.TEXT, color=S.INK)
        ax.text(-2.0, yi, lab, va="center", ha="right", fontsize=S.TEXT, color=S.INK)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 70)
    ax.set_xticks([0, 30, 60])
    ax.set_title("coldest to hottest point", fontsize=S.TEXT, color=S.DARK, loc="left", pad=16)
    ax2 = fig.add_axes((0.66, 0.20, 0.15, 0.50))
    S.style_axes(ax2)
    for yi, (lab, r) in zip(y, vals):
        z5 = float(r["coupon_square_pm5K_mm"])
        side = float(r["coupon_mm"].split("x")[0])
        ax2.barh(yi, side, color=S.FAINT, height=0.55)
        ax2.barh(yi, z5, color=S.EMPH if "now" not in lab else S.LIGHT, height=0.55)
        ax2.text(max(z5, side) + 0.6, yi, f"{z5:g} mm", va="center", fontsize=S.TEXT, color=S.INK)
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    ax2.set_xlim(0, 22)
    ax2.set_xticks([0, 10, 20])
    ax2.set_title("square within ±5 K", fontsize=S.TEXT, color=S.DARK, loc="left", pad=16)
    nums = {lab.replace("\n", " "): dict(range_K=float(r["coupon_range_K"]), zone5_mm=float(r["coupon_square_pm5K_mm"]),
                                          heater_W=float(r["heater_W"]), center_C=float(r["coupon_center_C"]))
            for lab, r in vals}
    S.save(fig, name, out=OUT, numbers=nums, sources=[SRC("out/uniform_zone_summary.csv", "cht/zone_table.py")])


CHEM_SPECIES = (("C2H2", "acetylene, C₂H₂"), ("C4H4", "vinylacetylene, C₄H₄"), ("CH4", "methane, CH₄"),
                ("C3H6", "propene, C₃H₆"), ("C2H6", "ethane, C₂H₆"))


def chem_preheat(off: str = "byua_950_coarse_bare", on: str = "byua_950_pre_it2", title: str | None = None,
                 name: str = "chem_preheat"):
    """Species reaching the catalyst with the preheater off and on (Cantera on the coupled model's gas field)."""
    a = json.loads((ROOT / "out" / "chem" / f"{off}.json").read_text())
    b = json.loads((ROOT / "out" / "chem" / f"{on}.json").read_text())
    ca, cb = a["carbon_species_ppm"], b["carbon_species_ppm"]
    fig, ax = S.frame(title or "", tag="SIMULATED, Cantera (CRECK) on the 3D heat and gas flow model, BYU recipe A",
                      rect=(0.36, 0.25, 0.42, 0.47))
    S.style_axes(ax)
    y = np.arange(len(CHEM_SPECIES))[::-1]
    nums = {}
    for yi, (sp, lab) in zip(y, CHEM_SPECIES):
        va, vb = max(ca.get(sp, 0.0), 0.1), max(cb.get(sp, 0.0), 0.1)
        ax.plot([va, vb], [yi, yi], color=S.LIGHT, lw=S.LW_REF, zorder=1)
        ax.plot([va], [yi], "o", ms=22, color=S.GRAY, zorder=2)
        ax.plot([vb], [yi], "o", ms=22, color=S.EMPH, zorder=3)
        ax.text(vb * 1.6, yi, f"{cb.get(sp, 0.0):,.0f}", va="center", ha="left", fontsize=S.TEXT, color=S.EMPH)
        v0 = ca.get(sp, 0.0)
        ax.text(va / 1.6, yi, "<0.1" if v0 < 0.1 else (f"{v0:,.1f}" if v0 < 10 else f"{v0:,.0f}"),
                va="center", ha="right", fontsize=S.TEXT, color=S.GRAY)
        ax.text(0.003, yi, lab, va="center", ha="right", fontsize=S.TEXT, color=S.INK)
        nums[sp] = dict(off_ppm=ca.get(sp, 0.0), on_ppm=cb.get(sp, 0.0))
    ax.set_xscale("log")
    ax.set_xlim(0.01, 3e6)
    ax.set_xticks([1, 1000, 1000000])
    ax.set_xticklabels(["1", "1,000", "1,000,000"])
    ax.tick_params(labelsize=S.TEXT)
    ax.set_xlabel("ppm at the catalyst", fontsize=S.TEXT, color=S.DARK)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.6, len(CHEM_SPECIES) - 0.3)
    sp0 = CHEM_SPECIES[0][0]
    ax.text(max(ca.get(sp0, 0.0), 0.1), y[0] + 0.42, "preheater off", color=S.GRAY, fontsize=S.TEXT, va="bottom",
            ha="right")
    ax.text(max(cb.get(sp0, 0.0), 0.1), y[0] + 0.42, "on, 750 °C", color=S.EMPH, fontsize=S.TEXT, va="bottom",
            ha="left")
    nums["chemical_heat_W"] = dict(off=a["chemical_heat_W"], on=b["chemical_heat_W"])
    nums["tube_residence_s"] = b["tube_residence_s"]
    S.save(fig, name, out=OUT, numbers=nums, sources=[SRC(f"out/chem/{off}.json", "preheater off"),
                                                       SRC(f"out/chem/{on}.json", "preheater on")])


DOE_LABEL = {"T_set_C": "set point 850 to 950 °C", "sccm": "flow 600 to 1200 sccm", "x_C2H4": "C₂H₄ 20 to 58 %",
             "x_He": "He 0 to 30 %", "ar_share": "Ar share 0 to 50 %", "h2o_ppm": "water 0 to 500 ppm",
             "T_inlet": "preheat off to 727 °C"}


def doe_effects(title: str | None = None, name: str = "doe_effects",
                panels=(("coupon_range_K", "coupon spread", "K"), ("c2h2_ppm", "acetylene at catalyst", "ppm"))):
    """Main effects from the 8-run fraction: each bar is the size of the response's change when one setting goes
    from its low to its high level; the label gives the sign."""
    eff = json.loads((ROOT / "out" / "doe" / "effects.json").read_text())
    fits = eff["fits"]
    names = list(DOE_LABEL)
    step = 0.64 / len(panels)
    fig, ax0 = S.frame(title or "", tag="SIMULATED, 3D heat and gas flow model, 8 runs changing 7 settings at once",
                       rect=(0.33, 0.13, step - 0.08, 0.55))
    axes = [ax0] + [fig.add_axes((0.33 + step * i, 0.13, step - 0.08, 0.55)) for i in range(1, len(panels))]
    y = np.arange(len(names))[::-1]
    nums = {}
    for ax, (resp, label, unit) in zip(axes, panels):
        S.style_axes(ax)
        e = fits[resp]["effects"]
        vals = np.array([e[n] for n in names])
        big = int(np.argmax(np.abs(vals)))
        m = float(np.abs(vals).max()) or 1.0
        for i, (yi, v) in enumerate(zip(y, vals)):
            ax.barh(yi, abs(v), color=S.EMPH if i == big else S.LIGHT, height=0.6)
            # round half up (Python's round-half-even would print 16.5 as 16 while the title says 17)
            txt = (("+" if v >= 0 else "-") + str(int(abs(v) + 0.5))) if abs(v) >= 10 else f"{v:+.1f}"
            if abs(v) < 0.05:
                txt = "0.0"   # no sign on a zero effect (it would print as -0.0)
            ax.text(abs(v) + 0.05 * m, yi, f"{txt.replace('-', '−')} {unit}", va="center", ha="left",
                    fontsize=S.TEXT, color=S.INK if i == big else S.DARK)
        ax.set_xlim(0, 1.9 * m)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ("left", "bottom"):
            ax.spines[sp].set_visible(False)
        ax.axvline(0, color=S.GRAY, lw=2)
        mean_unit = "°C" if resp.endswith("_C") else unit   # a temperature's change is in K, its level in °C
        ax.set_title(f"{label}, {unit}\naverage {fits[resp]['mean']:.0f} {mean_unit}", fontsize=S.TEXT, color=S.DARK,
                     loc="left", pad=20, linespacing=1.2)
        nums[resp] = dict(mean=fits[resp]["mean"], effects=e)
    for yi, n in zip(y, names):
        ax0.text(-0.06, (yi + 0.5) / len(names), DOE_LABEL[n], transform=ax0.transAxes, va="center", ha="right",
                 fontsize=S.TEXT, color=S.INK)
    ax0.set_ylim(-0.5, len(names) - 0.5)
    for ax in axes[1:]:
        ax.set_ylim(-0.5, len(names) - 0.5)
    S.save(fig, name, out=OUT, numbers=nums, sources=[SRC("out/doe/effects.json", "doe/fit.py")],
           notes="8-run resolution III fraction: each effect includes its aliased two-factor interactions; "
                 "bars show the size of the change from the low to the high level, labels its sign")


def stress_twoway(run: str = "heatup_h2ar60", title: str | None = None):
    j = json.loads((ROOT / "out" / "stress" / f"{run}_t900s.json").read_text())["headline"]["sleeve"]["peak_s1_MPa"]
    stress([("OpenFOAM alone,\nmapped one way, steady", "h2ar60_950_coarse_oneway"),
            ("both ways, 10 min", f"{run}_t600s"), ("both ways, 15 min", f"{run}_t900s")],
           title=title or f"Coupled both ways, the glass reaches {j:.1f} MPa at 15 min, above the 4 to 6 MPa allowable",
           name="viewport_stress", close=f"{run}_t900s", emph=(f"{run}_t600s", f"{run}_t900s"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what")
    ap.add_argument("case", nargs="?")
    ap.add_argument("--title", default=None)
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    {"coupon": lambda: coupon(a.case, a.title, a.name), "section": lambda: section(a.case, a.title, a.name),
     "heatup": lambda: heatup(a.case, a.title, a.name), "zones": lambda: zones(a.title),
     "stress": lambda: stress_twoway(a.case or "heatup_h2ar60", a.title),
     "doe": lambda: doe_effects(a.title, panels=(("coupon_range_K", "coupon spread", "K"),
                                                  ("c2h2_ppm", "acetylene", "ppm"),
                                                  ("zone5_mm", "±5 K square", "mm"))),
     "chem": lambda: chem_preheat(title=a.title),
     "inlet": lambda: inlet(a.case or "byua_950_pre", a.title),
     "coupons": lambda: coupons([(c.split(":")[0], c.split(":")[1]) for c in a.case.split(",")], a.title,
                                a.name or "coupon_sizes")}[a.what]()
