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
            pk = lambda r: r.get("fine_mesh_max_MPa", r.get("max_principal_MPa"))  # noqa: E731
            res[k] = dict(label=lab, tv=pk(tv), vac=pk(c["vacuum"]),
                          field=tv.get("camera_field_max_MPa"))
    keys = [k for k, _ in SECTIONS if k in res]
    worst = max(keys, key=lambda k: res[k]["tv"] or res[k]["vac"])
    n_over = sum((res[k]["tv"] or res[k]["vac"]) > 6.8 for k in keys)
    title = ("Under vacuum at 750 °C, walls with 44 mm flats exceed fused quartz's 6.8 MPa design tension"
             if n_over else "Every section stays under fused quartz's 6.8 MPa design tension")
    fig = frame(title, "SIMULATED", "CalculiX with the CHT temperatures")
    ax = fig.add_axes([0.40, 0.19, 0.52, 0.52])
    y = np.arange(len(keys))[::-1]
    for yi, k in zip(y, keys):
        v = res[k]["tv"] if res[k]["tv"] is not None else res[k]["vac"]
        over = v > 6.8
        ax.barh(yi, v, height=0.6, color=ACCENT if over else LIGHT, zorder=1)
        ax.text(v - 0.2, yi, f"{v:.1f} MPa", va="center", ha="right", fontsize=TEXT, color="white" if over else DARK)
        ax.text(-0.015, yi, res[k]["label"], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=TEXT, color=DARK)
    ax.axvline(6.8, color=DARK, lw=2, ls=(0, (6, 4)), zorder=0.5)
    ax.text(6.65, y.max() + 0.55, "6.8 MPa design limit", fontsize=TEXT, color=DARK, va="bottom", ha="right")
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
    panels = [("S1_round", "1  round"), ("S2_dflat_polished", "2  inset windows"),
              ("flat_drawn_10um", "3, 4  drawn flats"), ("endon", "6  end-on")]
    fig = frame("The round wall moves the forest's edge with its shape; flat windows do not",
                "SIMULATED", "3 mm forest, f/8, 0.5° backlight, in-situ edge finder")
    for i, (k, lab) in enumerate(panels):
        ax = fig.add_axes([0.04 + (i % 2) * 0.48, 0.11 + (1 - i // 2) * 0.355, 0.44, 0.25])
        img = d[f"crop_{k}_front"].astype(float)
        ax.imshow(img, cmap="gray", extent=[x[0], x[-1], z[-1], z[0]], aspect="auto", vmin=0, vmax=img.max())
        ef, eb = d[f"edge_{k}_front"], d[f"edge_{k}_back"]
        m = x < 6.4
        ax.plot(x[m], ef[m], color=ACCENT, lw=3)
        ax.plot(x[m], eb[m], color=LIGHT, lw=3, ls=(0, (4, 3)))
        if k in fr:
            v = fr[k]["front_minus_back_um"]
            txt = f"{lab}: {abs(v):.0f} µm apart" if abs(v) >= 1 else f"{lab}: under 1 µm"
        else:
            txt = f"{lab}: gas moves it {abs(float(d['shift_top'])) * 1e3:.0f} µm"
        ax.set_title(txt, fontsize=TEXT, color=DARK, loc="left")
        if i == 0:
            ax.text(x[4], float(np.nanmedian(ef[m])) + 0.035, "tall side front", color=ACCENT, fontsize=TEXT,
                    va="bottom", ha="left")
            ax.text(x[4], float(np.nanmedian(eb[m])) - 0.04, "tall side back", color=LIGHT, fontsize=TEXT,
                    va="top", ha="left")
        if k == "endon":   # where the edge would be without the hot gas's shift
            st = float(d["shift_top"])
            ax.plot(x[m], ef[m] + st, color="white", lw=3, ls=(0, (1, 2)))
            ax.text(x[4], float(np.nanmedian(ef[m])) + st - 0.03, "without the gas", color="white", fontsize=TEXT,
                    va="top", ha="left")
        if i == 3:
            x0 = x[0] + 1.90
            y0 = z[-1] + 0.08
            ax.plot([x0, x0 + 0.5], [y0, y0], color="white", lw=6)
            ax.text(x0 + 0.25, y0 + 0.03, "0.5 mm", color="white", fontsize=TEXT, ha="center", va="bottom")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.savefig(OUT / "fig_frames.png")
    plt.close(fig)


def _rounded_square(half: float, r: float, n: int = 24):
    """Outline (y, z) of a square of half-width `half` with corner radius r."""
    c = half - r
    pts = []
    for cy, cz, a0 in ((c, c, 0), (-c, c, 90), (-c, -c, 180), (c, -c, 270)):
        t = np.radians(np.linspace(a0, a0 + 90, n))
        pts.append(np.column_stack([cy + r * np.cos(t), cz + r * np.sin(t)]))
    P = np.vstack(pts)
    return np.vstack([P, P[:1]])


def _circle(R: float, ycut: float | None = None, n: int = 361):
    t = np.radians(np.linspace(0, 360, n))
    y, z = R * np.cos(t), R * np.sin(t)
    if ycut is not None:
        y = np.clip(y, -ycut, ycut)
    return np.column_stack([y, z])


def sections():
    """The six cross-sections at the coupon (geometry of cht/ts_mesh.py and ../cad/model_c.py), with the coupon,
    the sled's outline and the camera's light path."""
    from matplotlib.patches import Polygon, Rectangle
    shapes = [("1  round", _circle(25), _circle(22), False),
              ("2  inset windows", _circle(25, 22.5), _circle(22, 19.5), True),
              ("3  rectangle", _rounded_square(25, 3.5), _rounded_square(22, 0.5), False),
              ("4  rounded rectangle", _rounded_square(25, 12), _rounded_square(22, 9), False),
              ("5  square (PR 87)", _rounded_square(25, 0.01), _rounded_square(22, 0.01), False),
              ("6  end-on (along the axis)", _circle(25), _circle(22), False)]
    fig = frame("Sections 2 to 5 give the camera flat glass; the round tube does not", "RENDER",
                "sections at the coupon, from the CAD and meshes")
    for i, (lab, outer, inner, emph) in enumerate(shapes):
        ax = fig.add_axes([0.03 + (i % 3) * 0.325, 0.10 + (1 - i // 3) * 0.345, 0.29, 0.25])
        if i < 5:
            ax.add_patch(Rectangle((-55, -9.33), 110, 10.66, color="#F2C49B", alpha=0.6, lw=0, zorder=0))
        ax.add_patch(Polygon(outer, closed=True, facecolor=ACCENT if emph else "#CFD8DC", edgecolor=DARK, lw=2,
                             zorder=1))
        ax.add_patch(Polygon(inner, closed=True, facecolor="white", edgecolor=DARK, lw=2, zorder=2))
        if i < 5:
            ax.add_patch(Rectangle((-55, -9.33), 110, 10.66, color="#F2C49B", alpha=0.35, lw=0, zorder=3))
        ax.add_patch(Rectangle((-7.5, -6.3), 15, 0.5, color=DARK, zorder=4))            # coupon
        ax.add_patch(Polygon([(-14.6, -6.3), (14.6, -6.3), (14.6, -14), (4, -21.6), (-4, -21.6), (-14.6, -14)],
                             closed=True, facecolor="#9E9E9E", edgecolor="none", zorder=4))   # sled (outline)
        if i == 5:
            ax.plot([0], [-4], marker="o", ms=26, mfc="none", mec=ACCENT, mew=4, zorder=5)
            ax.plot([0], [-4], marker="x", ms=18, mec=ACCENT, mew=4, zorder=5)
        ax.set_xlim(-55, 55)
        ax.set_ylim(-29, 29)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(lab, fontsize=TEXT, color=ACCENT if emph else DARK, loc="center")
        if i == 0:
            ax.text(-55, 2.2, "light\npath", fontsize=TEXT, color="#B5651D", ha="left", va="bottom", linespacing=1.0)
            ax.text(0, -12.5, "sled", fontsize=TEXT, color="white", ha="center", va="center", zorder=6)

    fig.savefig(OUT / "fig_sections.png")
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
    if what in ("sections", "all"):
        sections()
