"""Doumont-style figures for option C's Raman (issue 84): each plot beside the render it describes.

One claim per figure as a full-sentence title, direct labels (no legends), one emphasis color, gray otherwise, a gray
tag bottom left (RENDER for the left panel, SIMULATED for the right); 3600 x 1550 px (.claude/skills/doumont-figures).
Numbers come from out/snr.json and out/value.json; renders from cad/out/ (render_raman.py).

Run (after snr.py, value.py and cad/render_raman.py):  python design/in-situ/raman-c/figures.py
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "figures"
EMPH, GRAY, LIGHT = "#d1495b", "#555555", "#bbbbbb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 24, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GRAY, "axes.labelcolor": "#1a1a1a",
                     "xtick.color": GRAY, "ytick.color": GRAY})


def commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, text=True).strip()
    except Exception:
        return "uncommitted"


def render_panel(name: str) -> Image.Image:
    """The render without its own title band and tag (its direct labels stay)."""
    im = Image.open(HERE / "cad" / "out" / name)
    return im.crop((0, 240, im.width, im.height - 70))


def compose(title: str, render: str, plot_fn, out: str, left_frac: float = 0.47) -> None:
    import textwrap
    fig = plt.figure(figsize=(18, 7.75), dpi=200)
    lines = textwrap.wrap(title, 58)
    fig.text(0.02, 0.955, "\n".join(lines[:2]), fontsize=32, fontweight="bold", color="#1a1a1a", va="top",
             linespacing=1.15)
    top = 0.80 if len(lines) > 1 else 0.86
    axl = fig.add_axes([0.0, 0.06, left_frac, top - 0.06])
    axl.imshow(render_panel(render))
    axl.axis("off")
    axr = fig.add_axes([left_frac + 0.06, 0.18, 1 - left_frac - 0.09, top - 0.26])
    plot_fn(axr)
    fig.text(0.02, 0.022, f"Left: RENDER (CadQuery, PyVista)  |  right: SIMULATED (snr.py, value.py; published "
             f"constants, nothing measured)  |  agent-proposed, issue 84  |  commit {commit()}", fontsize=14, color="#8a8a8a")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / out)
    plt.close(fig)


def sig2(v: float) -> str:
    """Two significant figures, with thousands separators."""
    if v <= 0 or not math.isfinite(v):
        return str(v)
    d = 1 - int(math.floor(math.log10(v)))
    r = round(v, d)
    return f"{r:,.0f}" if r >= 10 else f"{r:g}"


def fig_wavelength(snr: dict):
    lam = ["457", "532", "633", "785"]
    def plot(ax):
        for k, l in enumerate(lam):
            r = snr["wavelengths"][l]
            lo, mid, hi = r["high"]["glow_to_G"], r["mid"]["glow_to_G"], r["low"]["glow_to_G"]
            c = EMPH if l == "532" else GRAY
            ax.plot([k, k], [lo, hi], color=c if l == "532" else LIGHT, lw=8, solid_capstyle="butt")
            ax.plot([k], [mid], "o", color=c, ms=18)
            ax.text(k + 0.13, mid, sig2(mid), color=c, va="center", fontsize=24)
        ax.set_yscale("log")
        ax.set_xticks(range(4), [f"{l} nm" for l in lam])
        ax.set_xlim(-0.4, 3.8)
        ax.axhline(1.0, color=LIGHT, lw=2, ls="--")
        ax.text(3.75, 1.25, "glow = signal", color=GRAY, ha="right", fontsize=20)
        ax.text(0.12, 0.0016, "fights the camera's\n470 nm backlight", color=GRAY, ha="left", va="bottom", fontsize=19)
        ax.set_ylim(1e-3, 3e7)
        ax.set_ylabel("glow / G signal, under the G band")
        ax.text(2.2, 0.004, "bars: spread of the\npublished constants", color=GRAY, fontsize=18, ha="left")
    compose("At 532 nm the forest's own glow is 44 times its G band; at 633 nm, 3,700 times",
            "raman_section.png", plot, "fig_wavelength.png")


def fig_time(val: dict):
    rows = [("In situ, 1 in. optics\nG/D to \u00b110 %", val["insitu_1in"], "t_gd10_s", True),
            ("In situ, 2 in. optics\nG/D to \u00b110 %", val["insitu_2in"], "t_gd10_s", False),
            ("After growth (at-line)\nG/D to \u00b15 %, one point", val["atline"], "t_gd5_s", False)]
    def plot(ax):
        for k, (lab, d, key, emph) in enumerate(rows):
            y = len(rows) - 1 - k
            lo, mid, hi = (d[c][key] for c in ("high", "mid", "low"))
            c = EMPH if emph else GRAY
            ax.plot([lo, hi], [y, y], color=c if emph else LIGHT, lw=8, solid_capstyle="butt")
            ax.plot([mid], [y], "o", color=c, ms=18)
            ax.text(mid, y - 0.16, f"{mid:.0f} s" if mid >= 1 else f"{mid:.1f} s", color=c, ha="center", va="top",
                    fontsize=24)
            ax.text(1.15e-2, y + 0.14, lab.replace("\n", ", "), ha="left", va="bottom", fontsize=21, color="#1a1a1a")
        ax.set_xscale("log")
        ax.set_xlim(1e-2, 3e4)
        ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        for x, t, yy, ha, f in ((60, "POC gate:\n60 s", -0.62, "right", 1 / 1.15), (600, "a 10 min\ngrowth", -0.62, "left", 1.15)):
            ax.axvline(x, color=LIGHT, lw=2, ls="--")
            ax.text(x * f, yy, t, color=GRAY, fontsize=19, va="bottom", ha=ha)
        ax.set_xlabel("seconds per reading at 750 \u00b0C (bar: published spread)")
    compose("In situ, G/D to \u00b110 % takes 27 s in the middle case; after growth, \u00b15 % takes 0.3 s",
            "raman_closeup.png", plot, "fig_time.png", left_frac=0.42)


def fig_fouling(snr: dict):
    def plot(ax):
        ends = {}
        for key, emph in (("soot-like|low", False), ("soot-like|mid", True), ("soot-like|high", False),
                          ("graphite-like|mid", False)):
            rows = snr["fouling"][key]
            x = [r["runs"] for r in rows]
            y = [r["t_gd5_s"] for r in rows]
            ax.plot(x, y, "-o", color=EMPH if emph else LIGHT, lw=5, ms=10)
            ends[key] = (x[-1], y[-1])
        n = lambda k: ends[k][0]  # noqa: E731
        ax.text(ends["soot-like|mid"][0] + 0.5, ends["soot-like|mid"][1], f"soot, middle: {n('soot-like|mid')} runs",
                color=EMPH, va="center", fontsize=20)
        ax.text(ends["soot-like|low"][0] + 0.5, ends["soot-like|low"][1], f"soot, low:\n{n('soot-like|low')} runs",
                color=GRAY, va="center", fontsize=20)
        for k, txt in (("soot-like|high", f"soot, high:\n{n('soot-like|high')} run"),
                       ("graphite-like|mid", f"graphite-like film,\nmiddle: {n('graphite-like|mid')} runs")):
            ax.text(ends[k][0] - 0.35, ends[k][1], txt, color=GRAY, fontsize=19, va="center", ha="right")
        ax.set_xlim(-9.5, 24)
        ax.text(9.0, 108.0, "low, middle, high: deposition rates\nfrom the transient run (0.6, 2, 6 nm\nper run); bake when the backlight\nthrough both flats falls to half",
                color=GRAY, fontsize=17, va="bottom", ha="left")
        ax.spines["bottom"].set_bounds(0, 20)
        ax.set_xticks([0, 5, 10, 15, 20])
        ax.set_xlabel("runs since the flats were last baked")
        ax.set_ylabel("seconds for G/D to \u00b15 %")
    compose("Carbon on the flats adds about 7 % per run to each in-situ reading, until the bake",
            "raman_overview.png", plot, "fig_fouling.png", left_frac=0.42)


def main() -> int:
    snr = json.loads((HERE / "out" / "snr.json").read_text())
    val = json.loads((HERE / "out" / "value.json").read_text())
    fig_wavelength(snr)
    fig_time(val)
    fig_fouling(snr)
    print("\n".join(str(p) for p in sorted(OUT.glob("*.png"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
