#!/usr/bin/env python3
"""The recommendation study's figures (issue 72, 2026-12-31), drawn with the doumont-figures rules (a full-sentence
title, direct labels, one emphasis color, a SIMULATED tag).

    python twin/report/rec/figures.py --out twin/report/out_rec/fig --logs /tmp/rec/rebuilt_full

1. ``gap.png``: per kept ``s30_sweep_rp`` row (16 seeds, year one), the best recipe tested (true height), the
   ceiling for a rule that reads only measurements (the tested recipe with the highest expected reading), the
   recommended recipe, and the best rule that spends no runs (from ``diagnosis.json`` and ``replay.json``).
2. ``slice.png``: on one seed, the true height, the expected reading and the sparse GP's mean along the preheat
   through that seed's ceiling recipe, with the readings taken near that line: the model's smoothing over the
   narrow peak (from the full data log).
3. ``online.png``: the recommended recipe at year one on the confirmation seeds, paired by seed: one factor at a
   time, the fix as kept, and the fix with the rule and the confirmation runs (from ``online_s4-15.json``).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
OUT = HERE.parent / "out_rec"
EMPH = "#0072B2"     # the one emphasis color (Okabe-Ito blue)
GRAY = "#7f7f7f"
LIGHT = "#c8c8c8"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def wrap(title, width=62):
    import textwrap
    return "\n".join(textwrap.wrap(title, width))


def tag(fig):
    fig.text(0.01, 0.01, "SIMULATED", color=GRAY, fontsize=10, ha="left", va="bottom")


def fig_gap(diag, replay_tab, rule, rule_label, title, out):
    """Dots per seed: best tested, ceiling, recommended (default), and ``rule`` replayed."""
    dg = {d["seed"]: d for d in diag}
    rt = replay_tab["rules"][rule]
    rr = dict(zip(rt["seeds"], rt["frac"]))
    seeds = sorted(dg, key=lambda s: dg[s]["best_tested"]["frac"])
    fig, ax = plt.subplots(figsize=(10, 6.4))
    for i, s in enumerate(seeds):
        d = dg[s]
        b, c, r = (100 * d[k]["frac"] for k in ("best_tested", "ceiling", "recommended"))
        ax.plot([r, b], [i, i], color=LIGHT, lw=1, zorder=1)
        ax.scatter([b], [i], s=55, facecolors="none", edgecolors=GRAY, zorder=3)
        ax.scatter([c], [i], s=22, color=GRAY, zorder=3)
        ax.scatter([r], [i], s=45, color="black", zorder=4)
        if s in rr:
            ax.scatter([100 * rr[s]], [i], s=45, color=EMPH, marker="D", zorder=5)
    # a key in the empty corner (left of every seed's points in the top rows)
    top = len(seeds) - 1
    keys = [(dict(s=55, facecolors="none", edgecolors=GRAY), "best recipe tested (true height, unseen)", GRAY),
            (dict(s=22, color=GRAY), "ceiling: best expected reading", GRAY),
            (dict(s=45, color="black"), "recommended now (highest mean)", "black"),
            (dict(s=45, color=EMPH, marker="D"), rule_label, EMPH)]
    for q, (kw, text, col) in enumerate(keys):
        y = top - 1 - q
        ax.scatter([67.6], [y], zorder=5, **kw)
        ax.text(68.4, y, text, color=col, fontsize=11, va="center")
    ax.axvline(95, color=GRAY, lw=0.8, ls=":")
    ax.text(95.2, -0.9, "within 5 %", color=GRAY, fontsize=11, va="top")
    ax.set_yticks(range(len(seeds)))
    ax.set_yticklabels([f"seed {s}" for s in seeds], fontsize=10)
    ax.set_xlabel("True height of the recipe, % of the tallest possible (year one)")
    ax.set_xlim(67, 101)
    ax.set_ylim(-1.6, len(seeds))
    ax.set_title(wrap(title), loc="left")
    tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "gap.png", dpi=150)
    plt.close(fig)


def fig_slice(log, diag_seed, title, out, n_mc=300):
    """The preheat line through the seed's ceiling recipe: truth, expected reading, sparse-GP mean, readings."""
    import torch
    import engine as E
    import virtual_lab as V
    from diagnose import expected_reading
    from replay import load
    d = load(log)
    g = diag_seed["ceiling"]
    Ue = d["Uend"]
    u0 = Ue[np.flatnonzero(np.isclose(d["htrue"] / float(d["meta"]["Hmax"]), g["frac"], atol=5e-6))[0]].copy()
    i_tp = V.NAMES.index("T_p")
    fits = d["fits"]
    i = len(fits) - 1
    gp = E.SparseGP(d[f"fit{i}_ls"], float(fits[i, 2]), float(fits[i, 3]), float(fits[i, 4]), d[f"fit{i}_Z"],
                    jitters=(1e-6, 1e-5, 1e-4, 1e-3))
    n_obs = int(d["d_n_obs"][-1])
    for a in range(0, n_obs, 50000):
        gp.add(d["UH"][a:a + 50000][: n_obs - a], d["yH"][a:a + 50000][: n_obs - a])
    tp = np.linspace(0, 1, 161)
    U = np.repeat(u0[None], len(tp), 0)
    U[:, i_tp] = tp
    mu, var = gp.predict(torch.as_tensor(U))
    mu, sd = mu.numpy(), np.sqrt(np.maximum(var.numpy(), 0))
    truth = V.Truth()
    X = V.from_unit(U)
    ln_true = np.log(truth.targets(X)["H"] + 1.0)
    rng = np.random.default_rng(7)
    ey = np.array([expected_reading(V, truth, x, n_mc, rng)[0] for x in X])
    T = X[:, i_tp]
    # readings within 0.02 of the line on every other input
    other = [j for j in range(U.shape[1]) if j != i_tp]
    near = np.max(np.abs(Ue[:, other] - u0[other][None]), 1) < 0.02
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(T, ln_true, color="black", lw=1.6)
    ax.plot(T, mu, color=EMPH, lw=2.6)
    ax.fill_between(T, mu - sd, mu + sd, color=EMPH, alpha=0.15, lw=0)
    Tn = V.from_unit(Ue[near])[:, i_tp]
    ax.scatter(Tn, d["yend"][near], s=14, color=GRAY, zorder=3)
    x_c = V.from_unit(u0[None])[0, i_tp]
    ax.axvline(x_c, color=LIGHT, lw=1, zorder=0)
    j_end = int(np.argmax(mu))
    jc = int(np.argmin(np.abs(T - x_c)))
    ax.text(T[-1] + 8, ln_true[-1], "true height", color="black", fontsize=11, va="center")
    ax.text(T[-1] + 8, mu[-1], "sparse GP's mean, ±1 sd", color=EMPH, fontsize=11, va="center")
    ax.scatter([x_c], [mu[jc]], s=40, color=EMPH, zorder=5)
    ax.text(x_c - 12, mu[jc], f"model: {np.expm1(mu[jc]):,.0f} µm", color=EMPH, fontsize=11, ha="right",
            va="center")
    ax.text(x_c - 12, ey[jc] + 0.12, f"readings would average {np.expm1(ey[jc]):,.0f} µm", color="black",
            fontsize=11, ha="right", va="bottom")
    ax.text(x_c + 6, ax.get_ylim()[0] + 0.05, f"best recipe tested ({100 * g['frac']:.1f} %)", color=GRAY,
            fontsize=11)
    own = np.flatnonzero(np.all(np.isclose(Ue, u0[None], atol=1e-9), 1))
    if len(own):
        yo = d["yend"][own]
        ax.text(x_c + 12, float(yo.mean()), f"its {'one reading' if len(own) == 1 else 'readings'}: "
                + ", ".join(f"{np.expm1(v):,.0f}" for v in yo) + " µm", color=GRAY, fontsize=11, va="center")
    if near.any():
        ax.text(T[0] + 10, 7.2, f"gray dots: readings taken near this line ({int(near.sum())})", color=GRAY,
                fontsize=11, va="top")
    ax.set_xlim(T[0], T[-1] + 230)
    ax.set_xticks([t for t in ax.get_xticks() if T[0] - 1e-9 <= t <= T[-1] + 1e-9])
    ax.set_xlabel("Preheat temperature (°C), every other input at the best recipe tested")
    ax.set_ylabel("ln(height in µm + 1)")
    ax.set_title(wrap(title), loc="left")
    tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "slice.png", dpi=150)
    plt.close(fig)
    return dict(seed=diag_seed["seed"], T_ceiling=float(x_c), mu_at=float(mu[np.argmin(np.abs(T - x_c))]),
                ey_at=float(ey[np.argmin(np.abs(T - x_c))]), T_mu_max=float(T[j_end]), n_near=int(near.sum()))


def pool_online(parts, day="365.25"):
    """summarize.py's online tables of several seed sets in one (seeds and recommendations joined per arm)."""
    tab = {}
    for on in parts:
        for a, e in on[day].items():
            t = tab.setdefault(a, {"seeds": [], "rec": []})
            t["seeds"] += list(e["seeds"])
            t["rec"] += list(e["rec"])
    return {day: tab}


def fig_online(online, arms, labels, title, out, day="365.25", name="online.png"):
    tab = online[day]
    seeds = tab[arms[0]]["seeds"]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    xs = np.arange(len(arms))
    vals = {a: dict(zip(tab[a]["seeds"], tab[a]["rec"])) for a in arms if a in tab}
    for s in seeds:
        ys = [100 * vals[a].get(s, np.nan) for a in arms]
        ax.plot(xs, ys, color=LIGHT, lw=1, zorder=1)
    for k, a in enumerate(arms):
        ys = np.array([100 * vals[a].get(s, np.nan) for s in seeds])
        col = EMPH if k == len(arms) - 1 else ("black" if k == len(arms) - 2 else GRAY)
        ax.scatter(np.full(len(ys), k), ys, s=30, color=col, zorder=3)
        m = np.nanmedian(ys)
        ax.hlines(m, k - 0.22, k + 0.22, color=col, lw=3, zorder=4)
        ax.text(k + 0.26, m, f"{m:.1f} %", color=col, fontsize=12, va="center")
    ax.axhline(95, color=GRAY, lw=0.8, ls=":")
    ax.text(-0.45, 95.3, "within 5 %", color=GRAY, fontsize=11, va="bottom")
    ax.set_xticks(xs)
    ax.set_xticklabels([labels.get(a, a) for a in arms], fontsize=11)
    ax.set_xlim(-0.5, len(arms) - 0.3)
    ax.set_ylabel("Recommended recipe's true height at year one,\n% of the tallest (one line per seed)")
    ax.set_title(wrap(title), loc="left")
    tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / name, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT / "fig"))
    ap.add_argument("--src", default=str(OUT))
    ap.add_argument("--logs", default="/tmp/rec/rebuilt_full")
    ap.add_argument("--rule", default="sp_lead")
    ap.add_argument("--rule-label", default="sparse GP with inducing points at the leaders")
    ap.add_argument("--gap-title", default="")
    ap.add_argument("--slice-seed", type=int, default=9)
    ap.add_argument("--slice-title", default="")
    ap.add_argument("--online-arms", default="ofat,s30_sweep_rp,rp_c8m_top2")
    ap.add_argument("--online-labels", default="{}")
    ap.add_argument("--online-title", default="")
    ap.add_argument("--online-src", default="online_s4-15.json", help="online tables to pool, comma-separated")
    ap.add_argument("--online-name", default="online.png")
    ap.add_argument("--which", default="gap,slice,online")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    which = a.which.split(",")
    if "gap" in which:
        diag = json.loads((src / "diagnosis.json").read_text())
        rt = json.loads((src / "replay_table.json").read_text())
        arm = next(k for k in rt if k.startswith("s30_sweep_rp_rebuilt"))
        fig_gap(diag, rt[arm], a.rule, a.rule_label, a.gap_title, out)
    if "slice" in which:
        diag = {d["seed"]: d for d in json.loads((src / "diagnosis.json").read_text())}
        info = fig_slice(Path(a.logs) / f"s30_sweep_rp_rebuilt_y1_s{a.slice_seed}.npz", diag[a.slice_seed],
                         a.slice_title, out)
        (out / "slice.json").write_text(json.dumps(info, indent=1) + "\n")
        print(info)
    if "online" in which:
        on = pool_online([json.loads((src / f).read_text()) for f in a.online_src.split(",")])
        fig_online(on, a.online_arms.split(","), json.loads(a.online_labels), a.online_title, out,
                   name=a.online_name)
