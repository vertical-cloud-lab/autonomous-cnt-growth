"""Memory against simulated days, before and after the fit releases what it replaces (issue 72, after PR 102).

    python twin/out/checks/memory/figure.py

Reads the probe traces in this folder (``probe.py``: resident memory at every fit and every fifth decision) and the
rows' own peak (``timing.maxrss_mb``), writes memory_vs_day.png and .json here in the Doumont frame of
media/figures-v3/style.py (one message as the title, direct labels, gray plus one emphasis color), and prints the
README's two tables (the pairs, and memory at matching fits) in Markdown.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "media" / "figures-v3"))
import style as S  # noqa: E402

FIG = [  # (trace stem, emphasized): the figure shows the qNIPV pairs
    ("before_qnipv_s0_120d", False),
    ("before_qnipv_s1_95d", False),
    ("after_qnipv_s0_120d", True),
    ("after_qnipv_s1_95d", True),
]
PAIRS = [  # (before stem, after stem, what)
    ("before_qnipv_s0_120d", "after_qnipv_s0_120d", "exact-GP qNIPV, daily plan, seed 0, to day 120"),
    ("before_qnipv_s1_95d", "after_qnipv_s1_95d", "exact-GP qNIPV, daily plan, seed 1, to day 95"),
]


def points(stem, kind=("fit", "decision")):
    return [p for p in map(json.loads, (HERE / f"{stem}.trace.jsonl").open()) if p["kind"] in kind]


def row(stem):
    return json.loads((HERE / f"{stem}.row.json").read_text())


def have(stem):
    return (HERE / f"{stem}.row.json").exists() and (HERE / f"{stem}.trace.jsonl").exists()


def save(fig, name, sources, numbers, notes=""):
    """As twin/figures/make_figures.py: style.check, then the PNG and its JSON here."""
    problems = S.check(fig)
    meta = dict(getattr(fig, "_v3", {}))
    meta.update(name=name, sources=sources, numbers=numbers, notes=notes,
                size_px=[int(fig.bbox.width), int(fig.bbox.height)], built_at_commit=S.git_rev(HERE),
                checks="pass" if not problems else problems)
    fig.savefig(HERE / f"{name}.png", dpi=S.DPI)
    plt.close(fig)
    (HERE / f"{name}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    if problems:
        raise SystemExit(f"FAILED {name}: " + "; ".join(problems))
    print("ok", name)


def figure():
    title = "Freeing each replaced model keeps an exact-GP qNIPV row near 1 GB instead of growing with every fit"
    fig, ax = S.frame(title, tag="SIMULATED  |  bench rows on the runner; same row hash before and after")
    numbers = {}
    for stem, emph in FIG:
        pts = points(stem)
        x, y = [p["day"] for p in pts], [p["rss_mb"] / 1024 for p in pts]
        r = row(stem)
        numbers[stem] = dict(last_day=round(x[-1], 1), last_rss_gb=round(y[-1], 2),
                             row_peak_gb=round(r["timing"]["maxrss_mb"] / 1024, 2), n_fits=r["timing"]["n_fits"],
                             row_sha256=r["row_sha256"])
        ax.plot(x, y, color=S.EMPH if emph else S.GRAY, lw=S.LW, solid_capstyle="round")
    ax.set_xlim(60, 121)
    ax.set_ylim(0, 13)
    ax.set_xlabel("simulated day", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("memory in use, GB", fontsize=S.TEXT, color=S.DARK)
    b0, b1 = numbers["before_qnipv_s0_120d"], numbers["before_qnipv_s1_95d"]
    a0, a1 = numbers["after_qnipv_s0_120d"], numbers["after_qnipv_s1_95d"]
    ax.set_yticks([0, 4, 8, 12])
    S.end_label(ax, b1["last_day"], b1["last_rss_gb"], "before, seed 1", color=S.DARK)
    S.end_label(ax, b0["last_day"], b0["last_rss_gb"] + 0.9, "before, seed 0", color=S.DARK, dx_px=0, ha="right",
                va="bottom")
    ax.text(88.5, max(a0["last_rss_gb"], a1["last_rss_gb"]) + 0.3, "after the fix,\nboth seeds", fontsize=S.TEXT,
            color=S.EMPH, ha="left", va="bottom", linespacing=1.1)
    save(fig, "memory_vs_day",
         sources=[dict(commit="file", path=f"twin/out/checks/memory/{s}.trace.jsonl",
                       what="probe.py: resident memory at every fit and every fifth decision") for s, _ in FIG],
         numbers=numbers,
         notes="Memory as sampled at every fit and every fifth decision; each row's own peak (timing.maxrss_mb, "
               "in the table) also counts the scoring at the end of the row.")
    return numbers


def tables():
    out = ["| Row | Fits, decisions | `row_sha256` before | after | Peak before | Peak after | CPU-s before, after |",
           "|---|---|---|---|---|---|---|"]
    mem = ["| Row | Fit | Day | Before: memory (live models) | After: memory (live models) |", "|---|---|---|---|---|"]
    for b, a, what in PAIRS:
        if not (have(b) and have(a)):
            out.append(f"| {what} | not run | | | | | |")
            continue
        rb, ra = row(b), row(a)
        tb, ta = rb["timing"], ra["timing"]
        same = "same" if rb["row_sha256"] == ra["row_sha256"] else "**differs**"
        out.append(f"| {what} | {tb['n_fits']}, {tb['n_decisions']} | `{rb['row_sha256'][:16]}` | {same} | "
                   f"{tb['maxrss_mb'] / 1024:.2f} GB | {ta['maxrss_mb'] / 1024:.2f} GB | "
                   f"{tb['cpu_s']:,.0f}, {ta['cpu_s']:,.0f} |")
        fb = {p["fits"]: p for p in points(b, ("fit",))}
        fa = {p["fits"]: p for p in points(a, ("fit",))}
        common = sorted(set(fb) & set(fa))
        last = common[-1] if common else None
        pick = [f for f in common if f == 1 or f % 10 == 0 or f == last] if len(common) > 6 else common
        for f in pick:
            def cell(p):
                g = f" ({p['live_gp']})" if "live_gp" in p else ""
                return f"{p['rss_mb'] / 1024:.2f} GB{g}"
            mem.append(f"| {what.split(', to')[0]} | {f} | {fb[f]['day']:.1f} | {cell(fb[f])} | {cell(fa[f])} |")
    return "\n".join(out), "\n".join(mem)


if __name__ == "__main__":
    figure()
    res, mem = tables()
    print("\n" + res + "\n\n" + mem)
