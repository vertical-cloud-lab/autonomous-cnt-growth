"""Each fix alone in child 1's facility, paired by seed (issue 72, 2026-12-25).

    python twin/out/checks/acqopt/facility_effect.py ROWS_DIR OUT_DIR [--boot 4000]

ROWS_DIR is facility_modes.py's folder: one ``summary.jsonl`` line and one ``.calls.jsonl`` per row, each row an arm in
one of four modes on the same seed and the same operating window (the seed's ready day plus N days):

- ``both``: both fixes; ``~list``: the pending fix alone (the old candidate list); ``~recipe``: the search fix alone
  (the old pending matching); ``~old``: both faults, the code as on main at ade0b72.

Writes OUT_DIR/facility_effect.json and .md (per comparison, the paired change new minus old, seed by seed, in the
true height of the model's recommendation, the held-out model error and coverage, the best tested recipe, forests
tested, the pending set, decisions and policy CPU: median, mean, a bootstrap 95 % interval of the mean change, seeds
better), and facility_pending.png (the pending set the policy conditioned on at each decision, against operating
days, every seed and mode, with the facility's own open requests for reference).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

MODES = ("both", "list", "recipe", "old")
NAME = {"both": "both fixes", "list": "pending fix alone (old list)", "recipe": "search fix alone (old pending)",
        "old": "both faults (main at ade0b72)"}
# (new, old, what the difference isolates)
PAIRS = (("list", "old", "the pending fix, with the old candidate list"),
         ("both", "recipe", "the pending fix, with the new search"),
         ("recipe", "old", "the search fix, with the old pending matching"),
         ("both", "list", "the search fix, with the pending fix"),
         ("both", "old", "both fixes together"))
# key, getter, scale, label, better
METRICS = (("rec", lambda r: (r["quality"] or {}).get("rec_frac"), 100.0, "model's recommendation, % of max", "higher"),
           ("rmse", lambda r: (r["quality"] or {}).get("rmse_logH"), 1.0, "held-out RMSE of ln H", "lower"),
           ("cover", lambda r: (r["quality"] or {}).get("cover90"), 1.0, "90 % interval coverage", "closer to 0.90"),
           ("best", lambda r: r.get("best_tested_frac"), 100.0, "best recipe tested, % of max", "higher"),
           ("tested", lambda r: (r.get("counts") or {}).get("forests_tested"), 1.0, "forests tested", "higher"),
           ("pending", lambda r: r.get("pending_mean"), 1.0, "runs pending at a decision (mean)", "info"),
           ("decisions", lambda r: r.get("decisions"), 1.0, "decisions", "info"),
           ("cpu", lambda r: r.get("cpu_s"), 1.0, "row CPU s", "info"))


REFS = ("random", "sobol")       # non-BO arms run on the same seeds and window: reference rows, no pairs


def is_ref(base: str) -> bool:
    return base.split("+")[-1] in REFS


EXCLUDED = []          # rows with no measured stripe (nothing grew in the window): no model, nothing to compare


def load(d: Path) -> dict:
    rows = {}
    for line in (d / "summary.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if not (r.get("quality") or {}).get("n_stripes"):
                EXCLUDED.append(dict(run_id=r["run_id"], mode=r["mode"], seed=int(r["seed"]),
                                     why=", ".join(f"{k} {v}" for k, v in (r.get("counts") or {}).items()
                                                   if k in ("gas_out_argon", "gas_out_hydrogen", "gas_out_ethylene",
                                                            "runs_aborted", "results"))))
                continue
            base = r["arm"].split("~")[0].split("-w")[0]
            rows.setdefault(base, {}).setdefault(r["mode"], {})[int(r["seed"])] = r
    return rows


def boot_ci(d, rng, n_boot):
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if len(d) < 2:
        return [None, None]
    idx = rng.integers(len(d), size=(n_boot, len(d)))
    m = d[idx].mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def val(r, m):
    v = m[1](r)
    return np.nan if v is None else float(v) * m[2]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("rows")
    ap.add_argument("out")
    ap.add_argument("--boot", type=int, default=4000)
    a = ap.parse_args(argv)
    rows = load(Path(a.rows))
    rng = np.random.default_rng(72)
    out = dict(arms={}, refs={}, boot=a.boot, excluded=EXCLUDED)
    for base, by_mode in rows.items():
        if is_ref(base):
            g = by_mode.get("both", {})
            out["refs"][base] = dict(seeds=sorted(g), by_metric={
                k[0]: dict(median=float(np.nanmedian([val(r, k) for r in g.values()])) if g else None, n=len(g),
                           values=[val(g[s_], k) for s_ in sorted(g)]) for k in METRICS})
            continue
        o = dict(seeds={m: sorted(by_mode.get(m, {})) for m in MODES}, pairs={}, by_mode={})
        for m in MODES:
            g = by_mode.get(m, {})
            o["by_mode"][m] = {k[0]: dict(median=float(np.nanmedian([val(r, k) for r in g.values()])) if g else None,
                                          n=len(g)) for k in METRICS}
        for new, old, what in PAIRS:
            S_ = sorted(set(by_mode.get(new, {})) & set(by_mode.get(old, {})))
            if not S_:
                continue
            p = dict(what=what, new=new, old=old, seeds=S_, metrics={})
            for k in METRICS:
                vn = np.array([val(by_mode[new][s], k) for s in S_])
                vo = np.array([val(by_mode[old][s], k) for s in S_])
                d = vn - vo
                better = None
                if k[4] == "higher":
                    better = int(np.sum(d > 0))
                elif k[4] == "lower":
                    better = int(np.sum(d < 0))
                elif k[4].startswith("closer"):
                    better = int(np.sum(np.abs(vn - 0.9) < np.abs(vo - 0.9)))
                p["metrics"][k[0]] = dict(old_median=float(np.nanmedian(vo)), new_median=float(np.nanmedian(vn)),
                                          delta_median=float(np.nanmedian(d)), delta_mean=float(np.nanmean(d)),
                                          ci95=boot_ci(d, rng, a.boot), seeds_better=better, n=len(S_),
                                          old=vo.tolist(), new=vn.tolist())
            o["pairs"][f"{new}-vs-{old}"] = p
        out["arms"][base] = o
    od = Path(a.out)
    od.mkdir(parents=True, exist_ok=True)
    (od / "facility_effect.json").write_text(json.dumps(out, indent=1))
    md = markdown(out, rows)
    (od / "facility_effect.md").write_text(md)
    print(md)
    figure(Path(a.rows), rows, od / "facility_pending.png")
    return out


def _f(v, nd=1):
    return "n/a" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{nd}f}"


def markdown(o, rows):
    L = []
    nd = {"rec": 1, "rmse": 3, "cover": 3, "best": 1, "tested": 0, "pending": 0, "decisions": 0, "cpu": 0}
    for base, a in o["arms"].items():
        win = next(iter(next(iter(rows[base].values())).values()))["window_days"]
        L += [f"### Each fix alone in the facility: `{base}`, daily plan, the seed's ready day + {win:g} operating days",
              "", "Rows per mode (seeds): " + "; ".join(f"{NAME[m]} {len(a['seeds'][m])} ({_seeds(a['seeds'][m])})"
                                                       for m in MODES) + ".", "",
              *([("Left out, no stripe measured in the window (nothing to model): " + "; ".join(
                  f"`{e['run_id']}` ({e['why']})" for e in o.get("excluded", [])) + "."), ""]
                if o.get("excluded") else []),
              "| Mode | " + " | ".join(k[3] for k in METRICS) + " |", "|---|" + "---|" * len(METRICS)]
        for m in MODES:
            bm = a["by_mode"][m]
            if not bm[METRICS[0][0]]["n"]:
                continue
            L.append(f"| {NAME[m]} | " + " | ".join(_f(bm[k[0]]["median"], nd[k[0]]) for k in METRICS) + " |")
        for rb, ref in o.get("refs", {}).items():
            if ref["seeds"]:
                L.append(f"| reference: {rb.split('+')[-1]} search ({len(ref['seeds'])} seeds) | " +
                         " | ".join(_f(ref["by_metric"][k[0]]["median"], nd[k[0]]) for k in METRICS) + " |")
        L += ["", "Medians over each mode's seeds. Paired changes (new minus old, on the seeds both have; the interval "
              "is a bootstrap 95 % interval of the mean change):", "",
              "| What the pair isolates | Seeds | Recommendation, % of max | Model error (RMSE ln H) | Coverage | "
              "Best tested, % of max | Forests tested | Runs pending (mean) |", "|---|---|---|---|---|---|---|---|"]
        for key, p in a["pairs"].items():
            cells = []
            for k, nd in (("rec", 1), ("rmse", 3), ("cover", 3), ("best", 1), ("tested", 0), ("pending", 0)):
                m = p["metrics"][k]
                ci = m["ci95"]
                b = "" if m["seeds_better"] is None else f"; better in {m['seeds_better']} of {m['n']}"
                cells.append(f"{m['delta_mean']:+.{nd}f} [{_f(ci[0], nd)}, {_f(ci[1], nd)}]{b}")
            L.append(f"| {p['what']} ({p['new']} − {p['old']}) | {len(p['seeds'])} | " + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


def _seeds(s):
    if not s:
        return "none"
    return f"{s[0]} to {s[-1]}" if s == list(range(s[0], s[-1] + 1)) and len(s) > 2 else ", ".join(map(str, s))


def figure(rows_dir: Path, rows: dict, path: Path):
    """The pending set at each decision against operating days: old matching (gray) against request ids (black)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ymax, xmax = 0, 0
    ends = {}
    for base, by_mode in rows.items():
        if is_ref(base):
            continue
        for m in MODES:
            for s, r in sorted(by_mode.get(m, {}).items()):
                f = rows_dir / f"{r['run_id']}.calls.jsonl"
                if not f.exists():
                    continue
                c = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
                c = [x for x in c if x["decided"] and x["n_pending"] is not None]
                if not c:
                    continue
                x = np.array([x["day"] for x in c]) - r["ready_day"]
                y = np.array([x["n_pending"] for x in c])
                old = m in ("recipe", "old")
                ax.plot(x, y, color="#9a9a9a" if old else "#111111", lw=1.0, alpha=0.8)
                ymax, xmax = max(ymax, y.max()), max(xmax, x.max())
                ends.setdefault(old, []).append((x[-1], y[-1]))
                if not old:
                    lab = np.array([x["n_open_lab"] for x in c])
                    ax.plot(x, lab, color="#2166ac", lw=0.8, ls=":", alpha=0.7)
    if ends.get(True):
        xe, ye = np.median([e[0] for e in ends[True]]), np.median([e[1] for e in ends[True]])
        ax.text(xe + 0.3, ye, "old matching by recipe:\nlanded runs never clear", color="#666666", va="center")
    if ends.get(False):
        xe, ye = np.median([e[0] for e in ends[False]]), np.median([e[1] for e in ends[False]])
        ax.text(xe + 0.3, ye + 0.03 * ymax, "cleared by request id", color="#111111", va="bottom")
    ax.text(0.3, 0.97 * ymax, "dotted: requests the facility still holds", color="#2166ac", fontsize=10, va="top")
    ax.set_xlabel("operating days (days since the facility was ready)")
    ax.set_ylabel("runs the policy treats as pending")
    ax.set_xlim(left=0, right=xmax * 1.35 if xmax else 1)
    ax.set_ylim(bottom=0)
    fig.suptitle("Matched by request id, the pending set stays at what the facility holds", fontsize=13)
    fig.text(0.005, 0.005, "SIMULATED", color="#888888", fontsize=9)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    fig.savefig(path, dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
