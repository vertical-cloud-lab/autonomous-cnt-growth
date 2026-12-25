#!/usr/bin/env python3
"""Step 3 of the issue 72 fix (2026-12-25): does the new acquisition search beat the old candidate list on the same
fitted model, has it converged, and what does a decision cost? Reads the raw outputs this folder's scripts wrote and
writes the summary and two figures.

    python twin/out/checks/acqopt/summarize.py

Inputs (this folder, data/):
- search_check_*.jsonl (search_check.py): one line per arm and seed at decision K, with the old list's values, the
  new search's picks, the restart and iteration sweeps and the batch's joint value;
- cost_*.json (decision_cost.py): one decision's CPU seconds by part at k results and m runs in flight;
- variants_*.json (variants.py): the four modes' row hashes per arm.

Outputs: summary.json, summary.md, search_vs_list.png, decision_cost.png.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
NAMES = {"qnipv": "qNIPV", "ucb": "UCB", "qlognei": "qLogNEI", "pigp_qlognei": "PI-GP qLogNEI",
         "cost_aware": "EI per minute", "hybrid_ucb": "hybrid UCB", "mf_qnipv": "MF qNIPV",
         "sparse_qnipv": "sparse qNIPV", "sparse_ucb": "sparse UCB", "sparse_ei": "sparse EI"}
ORDER = list(NAMES)
TOL = 1e-2       # "converged": within 1 % of the gain over the old list of the best value the sweep found


def load_checks():
    rows = []
    for p in sorted(DATA.glob("search_check_*.jsonl")):
        rows += [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    seen, out = set(), []
    for r in rows:                                 # one line per (lab, k, arm, seed)
        key = (r["lab"], r["k"], r["arm"], r["seed"])
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def rel_close(v, best, scale):
    return abs(best - v) <= TOL * max(abs(scale), 1e-12)


def check_summary(r):
    old, new, sw = r.get("old"), r["new"], r["sweep"]
    first_old = old["values"][0] if old and old.get("values") else new["raw_best"][0]
    first_new = new["values"][0]
    starts = [s for s in sw if s["maxiter"] == 80]
    iters = [s for s in sw if s["n_starts"] == 8]
    best = max(s["value"] for s in sw)
    scale = best - first_old if best != first_old else best
    conv_starts = next((s["n_starts"] for s in sorted(starts, key=lambda s: s["n_starts"])
                        if rel_close(s["value"], best, scale)), None)
    conv_iters = next((s["maxiter"] for s in sorted(iters, key=lambda s: s["maxiter"])
                       if rel_close(s["value"], best, scale)), None)
    return dict(arm=r["arm"], seed=r["seed"], lab=r["lab"], k=r["k"], n_stripes=r["n_stripes"],
                first_pick_old=first_old, first_pick_new=first_new,
                first_pick_raw_best=new["raw_best"][0], every_pick_at_least_list=all(
                    v >= rb - 1e-12 * max(1.0, abs(rb)) for v, rb in zip(new["values"], new["raw_best"])),
                picks_optimized=sum(bool(o) for o in new["optimized"]), picks=len(new["values"]),
                batch_old=(r.get("joint") or {}).get("old"), batch_new=(r.get("joint") or {}).get("new"),
                best_in_sweep=best, converged_at_starts=conv_starts, converged_at_iterations=conv_iters,
                default_within_tol=rel_close(first_new, best, scale),
                cpu_s_new=new["cpu_s"], cpu_s_old=(old or {}).get("cpu_s"), wall_s=r.get("wall_s"))


def load_costs():
    out = {}
    for p in sorted(DATA.glob("cost_*.json")):
        d = json.loads(p.read_text())
        pts = d if isinstance(d, list) else d.get("points", [])
        for r in pts:
            out[(r["arm"], r["k"], r["m"])] = r
    return out


def figure_checks(summ, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    arms = [a for a in ORDER if any(s["arm"] == a for s in summ)]
    n = len(arms)
    cols = 5 if n > 4 else n
    rows_ = (n + cols - 1) // cols
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(rows_, cols, figsize=(3.1 * cols, 2.9 * rows_ + 0.9), squeeze=False)
    checks = {(r["arm"], r["seed"]): r for r in load_checks()}
    for i, arm in enumerate(arms):
        ax = axes[i // cols][i % cols]
        for seed in (0, 1):
            r = checks.get((arm, seed))
            if r is None:
                continue
            st = sorted([s for s in r["sweep"] if s["maxiter"] == 80], key=lambda s: s["n_starts"])
            x = [s["n_starts"] for s in st]
            y = [s["value"] for s in st]
            col = "#2166ac" if seed == 0 else "#888888"
            ax.plot(x, y, "-o", color=col, ms=3.5, lw=1.4)
            old = (r["old"]["values"][0] if r.get("old") and r["old"].get("values")
                   else r["new"]["raw_best"][0])
            ax.axhline(old, color=col, lw=1, ls=":")
            ax.text(32, y[-1], f" s{seed}", color=col, va="center", fontsize=9)
        ax.set_xscale("log", base=2)
        ax.set_xticks([1, 4, 8, 32])
        ax.set_xticklabels(["1", "4", "8", "32"])
        ax.set_title(NAMES.get(arm, arm), fontsize=11)
        ax.tick_params(labelsize=9)
        if i % cols == 0:
            ax.set_ylabel("first pick's acquisition value", fontsize=9)
        if i // cols == rows_ - 1:
            ax.set_xlabel("starts", fontsize=10)
    for j in range(n, rows_ * cols):
        axes[j // cols][j % cols].axis("off")
    fig.suptitle("On the same fitted model, the search beats the old list (dotted) in every check", fontsize=13)
    fig.text(0.005, 0.005, "SIMULATED", color="#888888", fontsize=9)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_costs(costs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    styles = {"qnipv": ("#2166ac", "-"), "qnipv~list": ("#2166ac", ":"), "ucb": ("#b2182b", "-"),
              "ucb~list": ("#b2182b", ":")}
    labels = {"qnipv": "qNIPV, new search", "qnipv~list": "qNIPV, old list", "ucb": "UCB, new search",
              "ucb~list": "UCB, old list"}
    for arm, (col, ls) in styles.items():
        pts = sorted([(k, r["cpu_s"]) for (a, k, m), r in costs.items() if a == arm and m == 0])
        if not pts:
            continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=col, marker="o", ms=4, lw=1.5)
        ax.text(pts[-1][0] * 1.03, pts[-1][1], labels[arm], color=col, va="center", fontsize=10)
    ax.set_xlabel("results the model has seen")
    ax.set_ylabel("CPU-s for one decision (16 runs)")
    ax.set_xlim(0, max([k for (_, k, _) in costs] + [400]) * 1.45)
    ax.set_ylim(0, None)
    ax.set_title("A 16-run decision costs more with the new search, mostly at 400 results", fontsize=12)
    fig.text(0.005, 0.005, "SIMULATED", color="#888888", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> int:
    checks = load_checks()
    summ = [check_summary(r) for r in checks]
    costs = load_costs()
    variants = {}
    for p in sorted(DATA.glob("variants_*.json")):
        variants[p.stem] = json.loads(p.read_text())
    out = dict(tolerance=TOL, checks=summ,
               costs=[dict(arm=a, k=k, m=m, cpu_s=r["cpu_s"], parts=r["parts"], maxrss_mb=r.get("maxrss_mb"),
                           readings=r.get("readings"), search_nit_median=r.get("search_nit_median"))
                      for (a, k, m), r in sorted(costs.items())],
               variants=variants)
    (HERE / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    lines = ["| Arm | Seed | First pick: old list → new search | Batch: old → new | Converged at (starts, "
             "iterations) | CPU-s: list → search |", "|---|---|---|---|---|---|"]
    for s in sorted(summ, key=lambda s: (ORDER.index(s["arm"]) if s["arm"] in ORDER else 99, s["seed"])):
        b = (f"{s['batch_old']:.4g} → {s['batch_new']:.4g}" if s["batch_old"] is not None else "n/a")
        lines.append(f"| {NAMES.get(s['arm'], s['arm'])} | {s['seed']} | {s['first_pick_old']:.4g} → "
                     f"{s['first_pick_new']:.4g} | {b} | {s['converged_at_starts']}, {s['converged_at_iterations']} | "
                     f"{(format(s['cpu_s_old'], '.1f') if s['cpu_s_old'] is not None else 'n/a')} → {s['cpu_s_new']:.1f} |")
    lines += ["", "| Arm | Results | In flight | CPU-s | Fit | Search or list | Peak memory, MB |", "|---|---|---|---|---|---|---|"]
    for c in out["costs"]:
        sl = c["parts"].get("search", c["parts"].get("list_qnipv", sum(v for k, v in c["parts"].items() if k != "fit")))
        lines.append(f"| {c['arm']} | {c['k']} | {c['m']} | {c['cpu_s']:.0f} | {c['parts'].get('fit', 0):.0f} | "
                     f"{sl:.0f} | {c['maxrss_mb']:.0f} |")
    (HERE / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    try:
        if summ:
            figure_checks(summ, HERE / "search_vs_list.png")
        if costs:
            figure_costs(costs, HERE / "decision_cost.png")
    except ImportError as e:
        print(f"no figures: {e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
