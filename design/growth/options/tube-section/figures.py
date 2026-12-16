#!/usr/bin/env python3
"""Figures for the tube-section study, Doumont-style (.claude/skills/doumont-figures): one claim per figure as a
full-sentence title, direct labels, one emphasis color, labeled reference lines, 1920 x 1080 px with titles about
64 px and other text 48 px or more, and a REAL / RENDER / SIMULATED tag at the bottom left.

    python figures.py imaging      # out/fig_imaging_front_back.png (from imaging/out/frames_f8_bl0.5deg.json)
    python figures.py stress       # out/fig_stress_vacuum.png (from stress/out/<section>.json)
    python figures.py frames       # out/fig_frames.png and out/frames_crops.npz (re-renders front- and back-tall frames)
    python figures.py all
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
W, H, DPI = 19.2, 10.8, 100
PT = 72 / DPI                       # points per pixel at this dpi
TITLE = 64 * PT                     # 64 px
TEXT = 48 * PT                      # 48 px
ACCENT = "#D55E00"                  # Okabe-Ito vermillion
GRAY = "#8C8C8C"
DARK = "#222222"
LIGHT = "#BDBDBD"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": TEXT, "axes.edgecolor": GRAY,
                     "axes.labelcolor": DARK, "xtick.color": DARK, "ytick.color": DARK})


def frame(title: str, tag: str, note: str | None = None):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.text(0.035, 0.94, title, fontsize=TITLE, color=DARK, va="top", ha="left", wrap=True)
    fig.text(0.035, 0.03, tag, fontsize=TEXT, color=GRAY, ha="left", va="bottom")
    if note:
        fig.text(0.965, 0.03, note, fontsize=TEXT, color=GRAY, ha="right", va="bottom")
    return fig


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def imaging():
    d = json.loads((HERE / "imaging" / "out" / "frames_f8_bl0.5deg.json").read_text())["walls"]
    rows = [("1  round wall", "S1_round", True),
            ("2  inset windows", "S2_dflat_polished", False),
            ("3, 4  drawn flats", "flat_drawn_10um", False),
            ("5  polished square", "flat_polished", False)]
    rows = [r for r in rows if r[1] in d]
    vals = [abs(d[k]["front_minus_back_um"]) for _, k, _ in rows]
    fig = frame("Through a round wall, a 3 mm forest reads 39 µm taller when its tall side faces the camera"
                if rows and rows[0][1] == "S1_round" else "Front-tall against back-tall forests through each wall",
                "SIMULATED", "ray trace, 62-932 lens, f/8, 0.5° backlight")
    ax = fig.add_axes([0.40, 0.19, 0.52, 0.52])
    y = np.arange(len(rows))[::-1]
    for yi, (lab, k, emph), v in zip(y, rows, vals):
        ax.barh(yi, v, height=0.6, color=ACCENT if emph else LIGHT)
        ax.text(v + 0.6, yi, f"{v:.1f} µm", va="center", ha="left", fontsize=TEXT, color=ACCENT if emph else DARK)
        ax.text(-0.015, yi, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=TEXT,
                color=DARK)
    ax.axvline(20, color=DARK, lw=2, ls=(0, (6, 4)))
    ax.text(20.5, y.max() + 0.55, "20 µm target", fontsize=TEXT, color=DARK, va="bottom")
    ax.set_xlim(0, max(48, max(vals) * 1.25))
    ax.set_ylim(-0.6, len(rows) - 0.1)
    ax.set_yticks([])
    ax.set_xlabel("height change, tall side front vs back (µm)", fontsize=TEXT)
    clean(ax)
    ax.spines["left"].set_visible(False)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "fig_imaging_front_back.png")
    plt.close(fig)


SECTIONS = [  # key, label
    ("round_slots", "1  round"),
    ("dflat", "2  inset windows"),
    ("rect", "3  rectangle"),
    ("rrect", "4  rounded rectangle"),
    ("sq_fused", "5  square (PR 87)"),
]


def stress():
    res = {}
    for k, lab in SECTIONS:
        f = HERE / "stress" / "out" / f"{k}.json"
        if f.exists():
            c = json.loads(f.read_text())["cases"]
            tv = c.get("thermal+vacuum") or {}
            res[k] = dict(label=lab, tv=tv.get("max_principal_MPa"), vac=c["vacuum"]["max_principal_MPa"],
                          field=tv.get("camera_field_max_MPa"))
    keys = [k for k, _ in SECTIONS if k in res]
    worst = max(keys, key=lambda k: res[k]["tv"] or res[k]["vac"])
    n_over = sum((res[k]["tv"] or res[k]["vac"]) > 6.8 for k in keys)
    title = ("Under vacuum at 750 °C, the 44 mm flats pass fused quartz's 6.8 MPa design tension" if n_over else
             "Every section stays under fused quartz's 6.8 MPa design tension")
    fig = frame(title, "SIMULATED", "CalculiX with the CHT temperatures")
    ax = fig.add_axes([0.40, 0.19, 0.52, 0.52])
    y = np.arange(len(keys))[::-1]
    for yi, k in zip(y, keys):
        v = res[k]["tv"] if res[k]["tv"] is not None else res[k]["vac"]
        over = v > 6.8
        ax.barh(yi, v, height=0.6, color=ACCENT if over else LIGHT)
        ax.text(v + 0.25, yi, f"{v:.1f} MPa", va="center", ha="left", fontsize=TEXT, color=ACCENT if over else DARK)
        ax.text(-0.015, yi, res[k]["label"], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=TEXT, color=DARK)
    ax.axvline(6.8, color=DARK, lw=2, ls=(0, (6, 4)))
    ax.text(6.95, y.max() + 0.55, "6.8 MPa design limit", fontsize=TEXT, color=DARK, va="bottom")
    vmax = max((res[k]["tv"] or res[k]["vac"]) for k in keys)
    ax.set_xlim(0, max(10, vmax * 1.3))
    ax.set_ylim(-0.6, len(keys) - 0.1)
    ax.set_yticks([])
    ax.set_xlabel("largest tension, vacuum plus heat (MPa)", fontsize=TEXT)
    clean(ax)
    ax.spines["left"].set_visible(False)
    fig.savefig(OUT / "fig_stress_vacuum.png")
    plt.close(fig)
    return res


def frames():
    """Front-tall and back-tall 3 mm forests through four walls at f/8 with a 0.5 deg backlight: crops at the
    forest's top edge with the edge finder's trace, and the end-on view's static gas shift."""
    sys.path.insert(0, str(HERE / "imaging"))
    import frames as F
    import optics as O
    walls = F.side_walls(HERE / "cht" / "out" / "ts_round_slots_Tf750_Q1500_r1.4_poff_window.npz",
                         (HERE / "cht" / "out" / "ts_dflat_Tf750_Q1500_r1.4_poff_window.npz")
                         if (HERE / "cht" / "out" / "ts_dflat_Tf750_Q1500_r1.4_poff_window.npz").exists() else None)
    na, theta_b = O.NA["f/8"], math.radians(0.5)
    x, z, zsub = F.grids()
    kern = F.lsf(na, O.PX_UM / F.SUB)
    need = F.band_rows(zsub)
    h = 3.0
    slope = 0.02 * h / (2 * F.HALF_F)
    top0 = F.Z_COUPON + h + slope * F.HALF_F
    crops, traces = {}, {}
    zc = (z > top0 - 0.42) & (z < top0 + 0.30)
    xc = x > 3.2
    cam = F.H.Cam(z_axis_mm=F.Z_AXIS)
    for key in ("S1_round", "S2_dflat_polished", "flat_drawn_10um"):
        w = walls[key]
        yf, _ = O.best_focus(w, F.Z_AXIS, 0.0, na, guess=1.0)
        tr, lit = F.trace_rows(w, yf, zsub[need], na, 1200, theta_b)
        ux, uz = O.pupil(na, 1200)
        k_ref = int((np.hypot(ux, uz) <= math.sin(theta_b) * w.air_n).sum())
        bg = float(lit.sum(axis=1).max()) / k_ref
        for tag, s in (("front", slope), ("back", -slope)):
            rng = np.random.default_rng(84)
            rough = F.H.smooth(rng.normal(0, 1, F.NX), 15) * math.sqrt(15) * F.ROUGH_UM / 1000
            Tb = F.transmission(tr, lit, top0, s, rough, x, k_ref)
            T_sub = F.full_T(Tb, need, zsub, x, top0 + slope * F.HALF_F, bg)
            img = F.render(T_sub, zsub, kern, rng)
            e = F.H.edges(img, cam)
            crops[f"{key}_{tag}"] = img[np.ix_(zc, xc)]
            traces[f"{key}_{tag}"] = e[xc]
            print(key, tag, "height", round(F.measure(img, x), 5), flush=True)
    # end-on: a flat cold viewport (no lens, no cold spot) and the hot gas's static shift (imaging/out/endon.json)
    eo = json.loads((HERE / "imaging" / "out" / "endon.json").read_text())["main"]["camera_downstream_+x"]
    w = O.Wall("end-on viewport", "flat", T_glass_C=25.0, gas_n=1.000127)
    yf, _ = O.best_focus(w, F.Z_AXIS, 0.0, na, guess=1.0)
    tr, lit = F.trace_rows(w, yf, zsub[need], na, 1200, theta_b)
    ux, uz = O.pupil(na, 1200)
    k_ref = int((np.hypot(ux, uz) <= math.sin(theta_b) * w.air_n).sum())
    bg = float(lit.sum(axis=1).max()) / k_ref
    shift_top = eo["shift_at_coupon_top_um"] / 1000 + eo["height_error_h3_um"] / 1000
    for tag, s in (("front", slope), ("back", -slope)):
        rng = np.random.default_rng(84)
        rough = F.H.smooth(rng.normal(0, 1, F.NX), 15) * math.sqrt(15) * F.ROUGH_UM / 1000
        Tb = F.transmission(tr, lit, top0 - shift_top, s, rough, x, k_ref)
        T_sub = F.full_T(Tb, need, zsub, x, top0 - shift_top + slope * F.HALF_F, bg)
        img = F.render(T_sub, zsub, kern, rng)
        crops[f"endon_{tag}"] = img[np.ix_(zc, xc)]
        traces[f"endon_{tag}"] = F.H.edges(img, cam)[xc]
    np.savez_compressed(OUT / "frames_crops.npz", x=x[xc], z=z[zc], top0=top0, shift_top=shift_top,
                        **{f"crop_{k}": v for k, v in crops.items()}, **{f"edge_{k}": v for k, v in traces.items()})
    plot_frames()


def plot_frames():
    d = np.load(OUT / "frames_crops.npz")
    x, z = d["x"], d["z"]
    fr = json.loads((HERE / "imaging" / "out" / "frames_f8_bl0.5deg.json").read_text())["walls"]
    panels = [("S1_round", "1  round tube"), ("S2_dflat_polished", "2  inset polished windows"),
              ("flat_drawn_10um", "3, 4  flats as drawn"), ("endon", "6  end-on, through 250 mm of hot gas")]
    fig = frame("The round wall moves the forest's edge with its shape; flat windows do not",
                "SIMULATED", "3 mm forest, f/8, 0.5° backlight; color: tall side front, gray: tall side back")
    for i, (k, lab) in enumerate(panels):
        ax = fig.add_axes([0.04 + (i % 2) * 0.48, 0.12 + (1 - i // 2) * 0.37, 0.44, 0.27])
        img = d[f"crop_{k}_front"].astype(float)
        ax.imshow(img, cmap="gray", extent=[x[0], x[-1], z[-1], z[0]], aspect="auto", vmin=0, vmax=img.max())
        ef, eb = d[f"edge_{k}_front"], d[f"edge_{k}_back"]
        m = x < 6.4
        ax.plot(x[m], ef[m], color=ACCENT, lw=3)
        ax.plot(x[m], eb[m], color=LIGHT, lw=3, ls=(0, (4, 3)))
        if k in fr:
            v = fr[k]["front_minus_back_um"]
            txt = f"{lab}: {abs(v):.0f} µm apart" if abs(v) >= 1 else f"{lab}: under 1 µm apart"
        else:
            txt = f"{lab}: edge moved {abs(float(d['shift_top'])) * 1e3:.0f} µm by the gas"
        ax.set_title(txt, fontsize=TEXT, color=DARK, loc="left")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.savefig(OUT / "fig_frames.png")
    plt.close(fig)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(exist_ok=True)
    if what in ("imaging", "all"):
        imaging()
    if what in ("stress", "all"):
        print(json.dumps(stress(), indent=1))
    if what in ("frames", "all"):
        frames()
    if what == "plot_frames":
        plot_frames()
