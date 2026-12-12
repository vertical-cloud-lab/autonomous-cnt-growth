"""Before/after pairs: each old figure next to its v3 replot, for the README table and the PR report.

The old figures are kept in before/ as 960 px wide JPEG copies, named after the replot that replaces them.
Each came from a committed file at the commit the narrated video used (PR 65's SOURCES.md: 09c3963 and PR 42's
7820f96; the files are byte-identical at 604c598 and 299882d, which the replots read), except PR 65's charts:
charts.py at 41e91ec draws them while the video builds and PR 65 never committed the PNGs, so they were made
by running that charts.py unchanged (in a worktree of 41e91ec) and copying its output.

Run from this folder:  python compare.py            (writes compare/<name>.jpg, 1920 x 600)
                       python compare.py --before DIR  (first refresh before/ from full-size PNGs in DIR)
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# replot name: (old file as saved under DIR, where the old figure lives)
BEFORE = {
    "baseline_run": ("02b_baseline-still.png", "09c3963:control/viz/out/baseline-still.png"),
    "insitu_height_error": ("05_growth_sim_3s.png", "09c3963:design/in-situ/cad/out/growth_sim.mp4, frame at 3 s"),
    "gas_alarm": ("08_gas-alarm-still.png", "09c3963:control/viz/out/gas-alarm-still.png"),
    "thermal_cut_950": ("09a_cut_h2ar60_950_bare.png",
                        "7820f96:simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png"),
    "preheat_methane": ("09d_dose_vs_preheat.png", "7820f96:simulation/gas-chemistry/out/figures/dose_vs_preheat.png"),
    "indent_lu2012": ("11a_indent_lu2012.png", "7820f96:simulation/forest-mechanics/figures/indent_lu2012.png"),
    "infiltration_limit": ("11b_fig_fill_map.png", "7820f96:simulation/infiltration/out/fig_fill_map.png"),
    "md_activation": ("12a_fig_arrhenius.png", "7820f96:simulation/md/runner/out/fig_arrhenius.png"),
    "termination_discrimination": ("12b_discrimination.png",
                                   "7820f96:simulation/mesoscale/out/termination/discrimination.png"),
    "mlip_ranking": ("12c_benchmark_heatmap.png", "7820f96:simulation/mlip/results/benchmark_heatmap.png"),
    "closed_loop_vs_grid": ("16_closed_loop.png", "09c3963:simulation/growth-kinetics/out/closed_loop.png"),
    "preheat_residence": ("charts/residence.png", "41e91ec:media/narrated/2026-12-12/charts.py, residence()"),
    "offset": ("charts/offset.png", "41e91ec:media/narrated/2026-12-12/charts.py, offset()"),
    "cooldown": ("charts/cooldown.png", "41e91ec:media/narrated/2026-12-12/charts.py, cooldown()"),
    "runs_per_day": ("charts/runs_per_day.png", "41e91ec:media/narrated/2026-12-12/charts.py, runs_per_day()"),
    "fidelity": ("charts/fidelity.png", "41e91ec:media/narrated/2026-12-12/charts.py, fidelity()"),
    "modules": ("charts/modules.png", "41e91ec:media/narrated/2026-12-12/charts.py, modules()"),
    "request": ("charts/request.png", "41e91ec:media/narrated/2026-12-12/charts.py, request()"),
    "used": ("charts/used.png", "41e91ec:media/narrated/2026-12-12/charts.py, used()"),
    "gpu_hours": ("charts/gpu_hours.png", "41e91ec:media/narrated/2026-12-12/charts.py, gpu_hours()"),
}

HALF_W, HALF_H, HEAD = 960, 540, 60


def fit(im: Image.Image, w: int, h: int) -> Image.Image:
    """Whole image, scaled to fit w x h on white, centered (never cropped)."""
    im = im.convert("RGB")
    s = min(w / im.width, h / im.height)
    r = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    out = Image.new("RGB", (w, h), "white")
    out.paste(r, ((w - r.width) // 2, (h - r.height) // 2))
    return out


def refresh_before(src_dir: Path) -> None:
    (HERE / "before").mkdir(exist_ok=True)
    for name, (fn, _) in BEFORE.items():
        im = Image.open(src_dir / fn).convert("RGB")
        s = HALF_W / im.width
        im = im.resize((HALF_W, round(im.height * s)), Image.LANCZOS)
        im.save(HERE / "before" / f"{name}.jpg", quality=88)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", type=Path, help="folder of full-size old figures to copy into before/ first")
    a = ap.parse_args()
    if a.before:
        refresh_before(a.before)
    (HERE / "compare").mkdir(exist_ok=True)
    f = ImageFont.truetype(FONT, 36)
    for name in BEFORE:
        old = Image.open(HERE / "before" / f"{name}.jpg")
        new = Image.open(HERE / "out" / f"{name}.png")
        img = Image.new("RGB", (2 * HALF_W, HEAD + HALF_H), "white")
        img.paste(fit(old, HALF_W - 20, HALF_H), (10, HEAD))
        img.paste(fit(new, HALF_W - 20, HALF_H), (HALF_W + 10, HEAD))
        d = ImageDraw.Draw(img)
        d.line((HALF_W, 0, HALF_W, HEAD + HALF_H), fill=(200, 200, 200), width=2)
        d.text((20, 12), "Before (PR 65's cut)", font=f, fill=(140, 140, 140))
        d.text((HALF_W + 20, 12), "After (figures v3)", font=f, fill=(0, 114, 178))
        img.save(HERE / "compare" / f"{name}.jpg", quality=82)
    print(f"{len(BEFORE)} pairs in compare/")


if __name__ == "__main__":
    main()
