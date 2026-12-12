"""The forests-a-year card, built one row at a time, and the two v4 clips.

    python operations/figures/cards_and_clips.py            # cards (PNG) and clips (MP4) in figures/out/
    python operations/figures/cards_and_clips.py --no-clips

The card uses ping D's Card class (media/narrated/2026-12-12-v3/cards.py), which measures every text box and
refuses a card that breaks the doumont-figures rules. Clips:
  - fpy_card.mp4: the card's rows appear one at a time (2.6 s each), for the narration to walk through;
  - typical_week.mp4: the typical week (figures/out/typical_week.png's data) plays from Monday to Sunday with a
    clock, the cell's state, the hotel's stock and each person's task as it happens.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OPS = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(REPO / "media" / "narrated" / "2026-12-12-v3"))
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
sys.path.insert(0, str(HERE))
import cards as D  # noqa: E402  (ping D's card rules)

RES = json.loads((OPS / "out" / "results.json").read_text())
DP = RES["design_pockets"]
DESIGN = f"hotel {DP}, unattended"


def r100(x):
    return int(round(x / 100.0) * 100)


def fpy_rows():
    from make_figures import losses
    case = RES["scenarios"][DESIGN]
    cyc_base = RES["inputs"]["cycle"]["base_min"]
    cyc = cyc_base * (1 + RES["inputs"]["cycle"]["spread_frac"] / 2)
    year_h = case["year_h"]
    ideal = year_h * 60 / cyc
    L = losses(case, cyc)
    f = case["forests_tested"]
    as_drawn = RES["scenarios"]["base: hotel 24, unattended"]["forests_tested"]["mean"]
    att = RES["scenarios"]["attended hours only"]["forests_tested"]["mean"]
    wkn = RES["scenarios"][f"hotel {DP}, weeknights only"]["forests_tested"]["mean"]
    order = ["a fault waits for a person", "a part is on order",
             "planned maintenance, self-tests, cylinder changes", "repairs and the pump-down after them",
             "the hotel is empty", "runs stopped by a fault"]
    words = {"a fault waits for a person": "Lost: a fault waits for a person (nights, weekends)",
             "a part is on order": "Lost: a spare part is on order",
             "planned maintenance, self-tests, cylinder changes": "Lost: maintenance, self-tests, cylinder swaps",
             "repairs and the pump-down after them": "Lost: repairs and pump-downs",
             "the hotel is empty": f"Lost: the {DP}-pocket hotel is empty",
             "runs stopped by a fault": "Lost: runs cut short by a fault"}
    rows = [(f"One run: {cyc_base:.0f} min, the carrier cooled to 60 °C", f"{cyc:.1f} min avg", D.DARK),
            (f"Nonstop, {year_h:,.0f} h in {RES['inputs']['year']} would hold", f"{r100(ideal):,} runs", D.DARK)]
    for k in order:
        rows.append((words[k], f"− {r100(L[k]['runs']):,}" if L[k]["runs"] >= 50 else f"− {L[k]['runs']:.0f}", D.DARK))
    rows.append(("Tested forests a year, 9 years in 10:", f"{r100(f['mean']):,} ({r100(f['p5']):,} to {r100(f['p95']):,})", D.EMPH))
    rows.append((f"Hotel as drawn (24): {r100(as_drawn):,}. Weeknights only: {r100(wkn):,}. Attended only: {r100(att):,}",
                 "", D.GRAY))
    nums = dict(cycle_min=cyc_base, cycle_mean_min=round(cyc, 2), year_h=year_h, ideal_runs=round(ideal),
                losses={k: round(v["runs"]) for k, v in L.items()}, forests=f, as_drawn=as_drawn,
                weeknights=wkn, attended=att, design_pockets=DP)
    return rows, nums


def fpy_card():
    rows, nums = fpy_rows()
    f = nums["forests"]
    title = (f"With a {DP}-pocket hotel the cell tests about {r100(f['mean']):,} forests a year; "
             f"faults left waiting cost most")
    OUT.mkdir(parents=True, exist_ok=True)
    cards = OUT / "cards"
    cards.mkdir(exist_ok=True)
    stages = list(range(2, len(rows) + 1))
    paths = []
    for k, n in enumerate(stages, 1):
        c = D.Card(title, "SIMULATED year, operations model; fault rates mostly assumed (operations/data)")
        y = c.top + 4
        step = 76
        for i, (label, val, col) in enumerate(rows[:n]):
            if i in (2, len(rows) - 2):
                c.d.line((D.M, y - 10, D.W - D.M, y - 10), fill=D.LIGHT, width=3)
            c.text((D.M, y), label, D.TEXT_PX, col, bold=(col == D.EMPH))
            if val:
                c.text((D.W - D.M, y), val, D.TEXT_PX, col, bold=(col == D.EMPH), anchor="ra")
            y += step
        p = cards / f"forests_per_year_{k}.png"
        c.save(p)
        paths.append(p)
    shutil.copy(paths[-1], OUT / "forests_per_year.png")
    (OUT / "forests_per_year.json").write_text(json.dumps(dict(title=title, rows=[r[:2] for r in rows], numbers=nums),
                                                          indent=1, ensure_ascii=False, default=float))
    print("ok forests_per_year (", len(paths), "stages )")
    return paths


def ffmpeg_slideshow(paths, durations, out):
    lst = out.with_suffix(".txt")
    with open(lst, "w") as f:
        for p, d in zip(paths, durations):
            f.write(f"file '{p.resolve()}'\nduration {d}\n")
        f.write(f"file '{paths[-1].resolve()}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                    "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-movflags", "+faststart", str(out)],
                   check=True)
    lst.unlink()


# --- the week clip ------------------------------------------------------------------------------------------
def week_clip(fps=25, seconds=24):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    import style as S
    import make_figures as MF
    st, pp, hh = MF.load_year("design")
    run_h, a, monday = MF.pick_week(st, 0)
    b = a + 7 * 1440
    X = lambda t: (t - a) / 1440.0  # noqa: E731
    cap = DP
    frames = OUT / "week_frames"
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir(parents=True)
    states = [(max(t0, a), min(t1, b), s) for t0, t1, s in st if t1 > a and t0 < b and s in MF.SHOW]
    tasks = [(max(t0, a), min(t1, b), task) for t0, t1, task, k in pp if t1 > a and t0 < b]
    hx = [(t, n) for t, n in hh if a - 1440 <= t <= b]
    runs_week = sum(1 for t0, t1, s in st if s == "growth run" and a <= t0 < b)
    people_min = sum(t1 - t0 for t0, t1, task, k in pp if a <= t0 < b)
    title = (f"In a typical week the cell runs {runs_week} times; people work {people_min / 60:.0f} h, "
             f"all between 8 am and 5 pm")
    n = fps * seconds
    short = {"restock the hotel (swap carriers)": "restock the hotel",
             "carrier prep (unbox forest to archive, clean carrier, load coupon)": "carrier prep",
             "coupon making (catalyst film, dicing, cleaning)": "make coupons",
             "morning check (alarms, log, gauges)": "morning check",
             "data review and next campaign": "review runs"}
    checked = []
    for i in range(n + 1):
        tc = a + (b - a) * i / n
        fig, ax = S.frame(title, f"SIMULATED week of the operations model (hotel {DP}, nights and weekends allowed)",
                          rect=(0.17, 0.20, 0.80, 0.50))
        for d in range(5):
            ax.add_patch(Rectangle((d + 8 / 24, -0.2), 9 / 24, 3.4, color=S.FAINT, lw=0, zorder=0))
        for t0, t1, s in states:
            if t0 >= tc:
                continue
            lab, col = MF.SHOW[s]
            ax.add_patch(Rectangle((X(t0), 1.7), X(min(t1, tc)) - X(t0), 0.8, color=col, lw=0))
        now_task = None
        for t0, t1, task in tasks:
            if t0 >= tc:
                continue
            ax.add_patch(Rectangle((X(t0), 0.4), max(X(min(t1, tc)) - X(t0), 0.012), 0.8, color=S.EMPH, lw=0))
            if t0 <= tc <= max(t1, t0 + 40):
                now_task = task
        xs, ys, prev = [], [], None
        for t, k in hx:
            if t > tc:
                break
            if prev is not None:
                xs.append(X(t))
                ys.append(prev)
            xs.append(X(t))
            ys.append(k)
            prev = k
        if prev is not None:
            xs.append(X(tc))
            ys.append(prev)
            ax.plot(np.clip(xs, 0, 7), 2.75 + 0.45 * np.array(ys) / cap, color=S.DARK, lw=3)
        ax.axvline(X(tc), color=S.DARK, lw=2)
        ax.set_xlim(0, 7)
        ax.set_ylim(-0.2, 3.3)
        ax.set_yticks([0.8, 2.1, 2.97])
        ax.set_yticklabels(["people", "cell", "hotel stock"], fontsize=S.TEXT, color=S.DARK)
        ax.set_xticks(np.arange(7) + 0.5)
        ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], fontsize=S.TEXT, color=S.DARK)
        ax.tick_params(axis="both", length=0)
        for s_ in ("left", "bottom"):
            ax.spines[s_].set_visible(False)
        clock = (dt.datetime.combine(monday, dt.time()) + dt.timedelta(minutes=tc - a))
        fig.text(0.17, 0.80, clock.strftime("%a %-I:%M %p"), fontsize=S.TEXT, color=S.INK, ha="left")
        if now_task:
            fig.text(0.97, 0.80, "now: " + short.get(now_task, now_task.replace("maintenance: ", "")[:40]),
                     fontsize=S.TEXT, color=S.EMPH, ha="right")
        if i % 60 == 0 or i == n:
            probs = S.check(fig)
            checked.append((i, probs))
            if probs:
                raise SystemExit(f"week clip frame {i}: " + "; ".join(probs))
        fig.savefig(frames / f"f{i:05d}.png", dpi=S.DPI)
        plt.close(fig)
    hold = fps * 3
    last = frames / f"f{n:05d}.png"
    for k in range(1, hold + 1):
        shutil.copy(last, frames / f"f{n + k:05d}.png")
    out = OUT / "typical_week.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(frames / "f%05d.png"),
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
                   check=True)
    shutil.copy(frames / f"f{n // 2:05d}.png", OUT / "typical_week_midclip.png")
    shutil.rmtree(frames)
    print("ok typical_week.mp4", len(checked), "frames checked")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-clips", action="store_true")
    a = ap.parse_args()
    paths = fpy_card()
    if a.no_clips:
        return
    ffmpeg_slideshow(paths, [3.0] + [2.6] * (len(paths) - 2) + [6.0], OUT / "fpy_card.mp4")
    print("ok fpy_card.mp4")
    week_clip()


if __name__ == "__main__":
    main()
