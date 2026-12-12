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


# ------------------------------------------------------------------------------------------------- section cut
def sample_section(z, h=0.5, xlim=(-175, 175), zlim=(-60, 70)):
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
    far = (d > 9.0).reshape(X.shape)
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


# ------------------------------------------------------------------------------------------------- heat-up, both ways
RUN1 = dict(t=[60, 300, 600, 900, 1200, 1800], coupon=[102.9, 449.9, 776.5, 778.2, 778.4, 778.5],
            glass=[22.1, 28.2, 59.9, 76.9, 80.6, 83.0], heater=[30.3, 75.3, 130.1, 125.7, 124.8, 124.4])


def heatup(run: str, title: str | None = None, name: str | None = None):
    d = json.loads((ROOT / "out" / "coupled" / f"{run}.json").read_text())
    h = d["history"]
    t = np.array([x["t_s"] for x in h])
    tc = np.array([x["substrate"]["center"] for x in h])
    gm = np.array([x["glass"]["max"] for x in h])
    i900 = int(np.argmin(np.abs(t - 900)))
    j900 = RUN1["t"].index(900)
    title = title or (f"Coupled both ways, the coupon reaches {tc[i900]:.0f} °C by 900 s; the glass is at "
                      f"{gm[i900]:.0f} °C, run 1 said {RUN1['glass'][j900]:.0f}")
    fig, ax = S.frame(title, tag="SIMULATED, OpenFOAM gas + CalculiX solids through preCICE; run 1: CalculiX alone",
                      rect=(0.10, 0.22, 0.36, 0.50))
    ax.plot(t / 60, tc, color=S.EMPH, lw=S.LW)
    ax.plot(np.array(RUN1["t"]) / 60, RUN1["coupon"], "o", color=S.GRAY, ms=14)
    S.end_label(ax, t[-1] / 60, tc[-1], "both ways", color=S.EMPH, va="bottom")
    ax.text(RUN1["t"][1] / 60 + 0.6, RUN1["coupon"][1], "run 1", color=S.GRAY, fontsize=S.TEXT, va="center")
    ax.set_xlabel("minutes from heater on", fontsize=S.TEXT, color=S.DARK)
    ax.set_title("coupon center, °C", fontsize=S.TEXT, color=S.DARK, loc="left", pad=20)
    ax.set_xlim(0, 31)
    ax2 = fig.add_axes((0.58, 0.22, 0.30, 0.50))
    S.style_axes(ax2)
    ax2.plot(t / 60, gm, color=S.EMPH, lw=S.LW)
    ax2.plot(np.array(RUN1["t"]) / 60, RUN1["glass"], "o", color=S.GRAY, ms=14)
    S.end_label(ax2, t[-1] / 60, gm[-1], "both ways", color=S.EMPH)
    S.end_label(ax2, RUN1["t"][-1] / 60, RUN1["glass"][-1], "run 1", color=S.GRAY)
    ax2.set_xlabel("minutes from heater on", fontsize=S.TEXT, color=S.DARK)
    ax2.set_title("viewport glass, hottest point, °C", fontsize=S.TEXT, color=S.DARK, loc="left", pad=20)
    ax2.set_xlim(0, 31)
    S.save(fig, name or f"heatup_{run}", out=OUT,
           numbers=dict(t_s=t.tolist(), coupon_C=tc.tolist(), glass_max_C=gm.tolist(), run1=RUN1),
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


def stress(cases: list[tuple[str, str]], title: str | None = None, name: str = "viewport_stress", close: str = ""):
    """cases: (label, out/stress/<name>.json stem); close: the stem whose glass face is drawn as the close-up."""
    vals = []
    for lab, stem in cases:
        d = json.loads((ROOT / "out" / "stress" / f"{stem}.json").read_text())
        hl = d["headline"]["sleeve"]
        vals.append((lab, hl["peak_s1_MPa"], d["thermal_model_glass_C"]["max"]))
    vals.append(("run 1 (one-way,\nassumed convection)", 8.3, None))
    title = title or "The glass's peak stress depends on how radiation reaches it"
    fig, ax = S.frame(title, tag="SIMULATED, CalculiX on run 1's VPZL-450 viewport model (Kovar sleeve)",
                      rect=(0.36, 0.20, 0.30, 0.52))
    y = np.arange(len(vals))[::-1]
    ax.axvspan(4.0, 6.0, color=S.FAINT, zorder=0)
    ax.text(5.0, 1.02, "4 to 6 MPa allowable", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK,
            transform=ax.get_xaxis_transform())
    for yi, (lab, v, g) in zip(y, vals):
        ax.barh(yi, v, color=S.EMPH if g is not None else S.LIGHT, height=0.55)
        ax.text(v + 0.15, yi, f"{v:.1f} MPa" + (f", glass {g:.0f} °C" if g is not None else ""), va="center",
                fontsize=S.TEXT, color=S.INK)
        ax.text(-0.3, yi, lab, va="center", ha="right", fontsize=S.TEXT, color=S.INK)
    ax.set_yticks([])
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 5, 10])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("peak tensile stress in the glass, MPa", fontsize=S.TEXT, color=S.DARK)
    nums = {lab: dict(peak_MPa=v, glass_max_C=g) for lab, v, g in vals}
    if close:
        x, zz, s1 = glass_face_s1(ROOT / "out" / "stress" / close)
        ax3 = fig.add_axes((0.74, 0.22, 0.22, 0.40))
        ax3.set_aspect("equal")
        ax3.tricontourf(x, zz, s1, levels=30, cmap=CMAP)
        ax3.set_axis_off()
        ax3.set_title("vacuum face,\nmax principal", fontsize=S.TEXT, color=S.DARK)
        nums["closeup"] = dict(stem=close, s1_min=round(float(s1.min()), 2), s1_max=round(float(s1.max()), 2))
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC(f"out/stress/{stem}.json", lab) for lab, stem in cases]
           + [dict(commit="f041611", path="simulation/thermal-fea/README.md", what="run 1: 8.3 MPa steady (section 7)")])


# ------------------------------------------------------------------------------------------------- design variants
VARIANTS = [("byua_950_coarse_bare", "now: 1 in. button,\nquartz carrier"), ("byua_950_sic", "SiC carrier"),
            ("byua_950_btn2_sic", "2 in. button,\nSiC carrier"), ("byua_950_sub10", "10 mm coupon,\nquartz carrier")]


def zones(title: str | None = None, name: str = "uniform_zone_variants"):
    rows = {r["case"]: r for r in csv.DictReader(open(ROOT / "out" / "uniform_zone_summary.csv"))}
    vals = [(lab, rows[c]) for c, lab in VARIANTS if c in rows]
    fig, ax = S.frame(title or "", tag="SIMULATED, 3D heat and gas flow model, BYU recipe A at a 950 °C set point",
                      rect=(0.30, 0.20, 0.28, 0.50))
    y = np.arange(len(vals))[::-1]
    for yi, (lab, r) in zip(y, vals):
        rng = float(r["coupon_range_K"])
        ax.barh(yi, rng, color=S.EMPH if "now" not in lab else S.LIGHT, height=0.55)
        ax.text(rng + 1.0, yi, f"{rng:.0f} K", va="center", fontsize=S.TEXT, color=S.INK)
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what")
    ap.add_argument("case", nargs="?")
    ap.add_argument("--title", default=None)
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    {"coupon": lambda: coupon(a.case, a.title, a.name), "section": lambda: section(a.case, a.title, a.name),
     "heatup": lambda: heatup(a.case, a.title, a.name), "zones": lambda: zones(a.title)}[a.what]()
