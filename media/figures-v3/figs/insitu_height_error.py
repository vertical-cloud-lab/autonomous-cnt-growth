"""In-situ height: how far the camera-measured forest height is from the true height (scene 5).

Replots the bottom-right panel of design/in-situ/cad/out/growth_sim.mp4 (PR 65, scene 5). That panel
drew the heights measured from simulated camera frames (points) over the growth model's true heights
(lines), in mm, where a few-micrometer error is invisible. This figure shows the error itself, in µm,
against REQ-401's 2 µm (1 sigma).

The heights are recomputed, not read off the video: the three growth curves (SUBS and height_mm in
design/in-situ/cad/animate.py) and the measurement (synth_frame and measure in
design/in-situ/analysis/height_from_image.py) are loaded from the pinned commit and run with the
animation's own seed (11), 60 frames over 600 s, so the points match the video's. Only the 3-D render
of the left panel needed pyvista; the measurement is numpy alone.

    python figs/insitu_height_error.py [--recompute]   # about 1 to 2 min the first time
"""
import ast
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

ANIM = "design/in-situ/cad/animate.py"
HI_SRC = "design/in-situ/analysis/height_from_image.py"
REQS = "requirements/requirements.yaml"
DATA = Path(__file__).resolve().parents[1] / "data" / "growth_heights.csv"
SEED, FRAMES, T_END = 11, 60, 600.0  # animate.py: default_rng(11); argparse defaults --frames 60 --t_end 600


def load_hi():
    """height_from_image.py as a module, exactly as committed."""
    mod = types.ModuleType("height_from_image")
    sys.modules[mod.__name__] = mod  # its dataclasses look themselves up there
    exec(compile(S.git_show(MAIN, HI_SRC).decode(), HI_SRC, "exec"), mod.__dict__)
    return mod


def load_growth():
    """SUBS and height_mm from animate.py, taken from its syntax tree (the module itself imports
    CadQuery and the CAD model at import time, which this figure does not need)."""
    tree = ast.parse(S.git_show(MAIN, ANIM).decode())
    keep = [n for n in tree.body
            if (isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "SUBS" for t in n.targets))
            or (isinstance(n, ast.FunctionDef) and n.name == "height_mm")]
    ns = {"np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), ANIM, "exec"), ns)
    return ns["SUBS"], ns["height_mm"]


def compute() -> pd.DataFrame:
    HI = load_hi()
    subs, height_mm = load_growth()
    cam, scene = HI.Cam(), HI.Scene()
    rng = np.random.default_rng(SEED)
    rows = []
    for t in np.linspace(0, T_END, FRAMES):
        hs = [height_mm(t, s) for s in subs]
        m = HI.measure(HI.synth_frame(hs, cam, scene, rng), cam, scene)
        for i, (h, hm) in enumerate(zip(hs, m["heights_mm"])):
            rows.append(dict(time_s=round(float(t), 3), substrate=i + 1,
                             true_height_um=round(1000 * h, 4), measured_height_um=round(1000 * hm, 4)))
    df = pd.DataFrame(rows)
    DATA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA, index=False)
    return df


def req401() -> str:
    import yaml
    for r in yaml.safe_load(S.git_show(MAIN, REQS)):
        if isinstance(r, dict) and r.get("id") == "REQ-401":
            return " ".join(r["statement"].split())
    raise SystemExit("REQ-401 not found")


def main():
    df = compute() if ("--recompute" in sys.argv or not DATA.exists()) else pd.read_csv(DATA)
    subs, _ = load_growth()
    statement = req401()
    assert "2 um or better (1 sigma)" in statement, statement
    df["err_um"] = df.measured_height_um - df.true_height_um
    growing = df[df.true_height_um > 0]          # frames where the forest exists (after incubation)
    err = growing.err_um.to_numpy()
    rms = float(np.sqrt(np.mean(err ** 2)))
    worst = float(np.max(np.abs(err)))
    n_within = int(np.sum(np.abs(err) <= 2.0))
    per_sub = {int(k): float(np.sqrt(np.mean(g.err_um ** 2))) for k, g in growing.groupby("substrate")}
    tallest = float(df.true_height_um.max())
    bias = float(np.mean(err))
    dt_s = float(np.diff(np.sort(df.time_s.unique()))[0])

    fig, ax = S.frame(f"Heights read from the camera are off by {rms:.1f} µm (1σ); REQ-401 allows 2 µm",
                      tag="SIMULATED, camera frames of illustrative growth, not data",
                      rect=(0.17, 0.21, 0.53, 0.54))
    ax.set_xlim(0, 620)
    ax.set_ylim(-4.2, 4.2)
    ax.axhspan(-rms, rms, color=S.EMPH_LIGHT, alpha=0.5, lw=0, zorder=0)
    for y in (-2, 2):
        ax.axhline(y, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.plot(growing.time_s, growing.err_um, "o", ms=12, color=S.EMPH, alpha=0.85, zorder=3, clip_on=False)
    ax.set_xticks([0, 200, 400, 600])
    ax.set_yticks([-4, -2, 0, 2, 4])
    ax.set_yticklabels(["−4", "−2", "0", "2", "4"])
    ax.set_xlabel("growth time (s)", labelpad=12)
    ax.set_ylabel("measured − true height (µm)", labelpad=16)
    # direct labels on the right, level with what they name
    S.end_label(ax, 620, 2.0, "REQ-401: ±2 µm", color=S.DARK, dx_px=24)
    S.end_label(ax, 620, 0.0, f"camera: ±{rms:.1f} µm", color=S.EMPH, dx_px=24)
    ax.text(10, 4.1, f"3 forests, up to {tallest / 1000:.1f} mm tall, {len(err)} frames",
            ha="left", va="top", fontsize=S.TEXT, color=S.DARK)

    S.save(fig, "insitu_height_error",
           sources=[dict(commit=MAIN, path=ANIM, what="SUBS growth parameters and height_mm(t); seed 11, "
                                                      "60 frames over 600 s, as the animation ran"),
                    dict(commit=MAIN, path=HI_SRC, what="synth_frame and measure (the analysis OPT-1 will run), "
                                                        "run unchanged on the simulated frames"),
                    dict(commit=MAIN, path=REQS, what="REQ-401: " + statement),
                    dict(commit="file", path="data/growth_heights.csv", what="the recomputed series")],
           numbers=dict(rms_error_um=round(rms, 2), mean_error_um=round(bias, 2),
                        worst_abs_error_um=round(worst, 2), frame_interval_s=round(dt_s, 2),
                        frames_within_2um=n_within, frames_counted=len(err),
                        rms_error_um_by_substrate={k: round(v, 2) for k, v in per_sub.items()},
                        tallest_true_height_um=round(tallest, 1), req401_limit_um=2.0,
                        growth_params=subs),
           replaces="09c3963:design/in-situ/cad/out/growth_sim.mp4 (bottom-right panel)", scene="5",
           notes="Error = measured minus true height for every frame in which the forest exists "
                 "(true height above 0, after each substrate's incubation t0). Frames before t0 are left out: "
                 "there is no forest to measure, and the old panel clipped them at 0. The video drew the "
                 "measured points with max(0, h); the CSV keeps the unclipped measurement. Growth curves "
                 "are agent-proposed and illustrative (Futaba 2005 form; substrate 3 stops at 420 s). The "
                 "noise model's numbers (shimmer 1 µm, vibration 1 µm, blur 8 µm, roughness 3 µm) are "
                 "assumptions in height_from_image.py; POC-IS-01 measures the noise at temperature.")


if __name__ == "__main__":
    main()
