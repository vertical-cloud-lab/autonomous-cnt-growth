#!/usr/bin/env python3
"""Tables for the recommendation study (issue 72, 2026-12-31, twin/report/out_rec/).

    python twin/report/rec/summarize.py --rows /tmp/rec/rows --rebuilt /tmp/rec/rebuilt_rows \
        --replay twin/report/out_rec/replay.json --diagnosis twin/report/out_rec/diagnosis.json \
        --out twin/report/out_rec

* ``rebuild``: each rebuilt ``s30_sweep_rp`` row (twin/report/rec/rebuild.py) against the kept row it rebuilds: the
  runs, the best recipe tested along the year, and the recommendation curve, split into the replayed first 30
  operating days (this runner's own model fit) and the fix's part (the shadow model synced to the kept snapshots).
* ``replay``: every rule replayed on the full data logs (twin/report/rec/replay.py), per arm: the recommended
  recipe's true height at year one (median and IQR over seeds), the seeds within 5 % at year one, the paired change
  against the arm's own default (the highest sparse-GP mean) with a paired-bootstrap 95 % interval, how many times the
  recommendation changed in the last quarter of the year, and the repeats behind the year-one pick.
* ``online``: the rows run with the rule and the confirmation runs, beside the fix as kept, one factor at a time and
  random search (this runner's rows; their data streams are those of the ORC rows), at day 182.6 and 365.25, in the
  stall study's table format (twin/report/stall/summarize.py), plus the late-year changes from each row's
  ``rec_track``.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))


def _stall_summarize():
    """twin/report/stall/summarize.py, loaded by path under its own name (this file has the same name)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("stall_summarize", HERE.parent / "stall" / "summarize.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SS = _stall_summarize()

KEPT = ROOT / "twin" / "report" / "out_stall" / "rows"
YEAR = 365.25
LATE = (273.9375, 365.25)


def load_rows(d: Path, seeds=None):
    out = {}
    for p in sorted(Path(d).glob("*_y*_s*.json")):
        m = re.match(r"(.+)_y([0-9.]+)_s(\d+)\.json$", p.name)
        if not m or (seeds is not None and int(m.group(3)) not in seeds):
            continue
        out.setdefault(m.group(1), {})[int(m.group(3))] = json.loads(p.read_text())
    return out


def kept_rows(variant="s30_sweep_rp"):
    out = {}
    for sub in ("screen", "confirm"):
        for p in sorted((KEPT / sub).glob(f"{variant}_y1_s*.json")):
            out[int(re.search(r"_s(\d+)\.json$", p.name).group(1))] = json.loads(p.read_text())
    return out


def rebuild_table(rebuilt: Path):
    import rebuild as RB
    kept = kept_rows()
    reb = load_rows(rebuilt).get("s30_sweep_rp_rebuilt", {})
    res = []
    for s in sorted(reb):
        r, k = reb[s], kept.get(s)
        if k is None:
            continue
        kk = int(r["replay"]["until_k"])
        res.append(dict(seed=s, n_runs=[r["n_runs"], k["n_runs"]],
                        replayed_part=RB.curve_cmp(r["best_curve"][:kk], k["best_curve"][:kk]),
                        fix_part=RB.curve_cmp(r["best_curve"], k["best_curve"], start=kk),
                        best_tested=RB.curve_cmp(r["best_tested_curve"], k["best_tested_curve"]),
                        year=[SS.at(r["best_curve"], YEAR), SS.at(k["best_curve"], YEAR)],
                        shadow=r.get("shadow")))
    return res


def rebuild_md(tab):
    L = ["| Seed | Runs (rebuilt / kept) | Best tested: points that differ | Recommendation, fix's part: points that "
         "differ (largest) | Recommendation, replayed first 30 days: points that differ | Year one (rebuilt / kept) |",
         "|---|---|---|---|---|---|"]
    for e in tab:
        fp, rp, bt = e["fix_part"], e["replayed_part"], e["best_tested"]
        dv = (e.get("shadow") or {}).get("diverged")
        if dv and not fp.get("same_days"):    # the shadow stopped; the row went on with its own model and picks
            mid = (f"diverged at decision {dv[0]} (inducing points moved); the row continued on its own model | "
                   f"same as before |")
        else:
            mid = (f"{bt.get('n_diff')} of {bt.get('n')} | {fp.get('n_diff')} of {fp.get('n')} "
                   f"({100 * fp.get('max_diff', 0):.2f} points{'; shadow stopped at decision %d' % dv[0] if dv else ''}) |")
        L.append(f"| {e['seed']} | {e['n_runs'][0]:,} / {e['n_runs'][1]:,} | {mid} "
                 f"{rp.get('n_diff')} of {rp.get('n')} | {100 * e['year'][0]:.2f} % / {100 * e['year'][1]:.2f} % |")
    return "\n".join(L)


def diagnosis_md(diag):
    """Two tables from diagnose.py: the gap split per seed, and the issue's near-peak table."""
    import math
    dg = sorted(diag, key=lambda d: d["seed"])
    L = ["| Seed | Best tested | Ceiling (infinite repeats) | Recommended | Gap: noise floor + a rule's part, points | "
         "Ceiling recipe: readings, model mean minus expected reading, rank by model mean | Recommended: readings | "
         "Readings apart (z) | Repeats of each to tell them apart |", "|---|---|---|---|---|---|---|---|---|"]
    for d in dg:
        c, r, v = d["ceiling"], d["recommended"], d["ceiling_vs_rec"]
        rd = lambda x: ", ".join(f"{h:,.0f}" for h in x["readings_um"])  # noqa: E731
        L.append(f"| {d['seed']} | {100 * d['best_tested']['frac']:.1f} % | {100 * c['frac']:.1f} % | "
                 f"{100 * r['frac']:.1f} % | {100 * d['gap_noise_floor']:.1f} + {100 * d['gap_rule']:.1f} | "
                 f"{rd(c)} µm, {c['mu'] - c['Ey']:+.2f}, {c['rank_mu']:,} of {d['n_recipes']:,} | {rd(r)} µm | "
                 + ("" if v["verdict"] == "chosen" else f"{v['z']:+.1f}") + " | "
                 + ("chosen" if v["verdict"] == "chosen" else str(v.get("repeats_needed_each") or "")) + " |")
    L += ["", "Each seed with a recipe tested within 5 % of the tallest possible: the best such recipe beside the "
          "recommended one (heights in µm; model mean and sd, and the expected reading, in ln(H + 1)).", "",
          "| Seed | Recipes tested within 5 % | Best of them: true height, readings (repeats), model mean ± sd, "
          "corrected mean ± sd, expected reading | Recommended: true height, readings (repeats), model mean ± sd, "
          "expected reading |", "|---|---|---|---|"]
    for d in dg:
        if not d["near"]:
            continue
        b, r = d["near"][0], d["recommended"]
        L.append(f"| {d['seed']} | {d['n_near']} | {100 * b['frac']:.1f} %, "
                 f"{', '.join(f'{h:,.0f}' for h in b['readings_um'])} ({b['n']}), {b['mu']:.2f} ± {b['sd']:.2f}, "
                 f"{b['corr_mean']:.2f} ± {b['corr_sd']:.2f}, {b['Ey']:.2f} | {100 * r['frac']:.1f} %, "
                 f"{', '.join(f'{h:,.0f}' for h in r['readings_um'])} ({r['n']}), {r['mu']:.2f} ± {r['sd']:.2f}, "
                 f"{r['Ey']:.2f} |")
    return "\n".join(L)


def late_changes_track(track, lo=LATE[0], hi=LATE[1]):
    """Changes of the recommended recipe between consecutive decisions in [lo, hi] (``rec_track`` rows:
    [day, stripe, recipe...])."""
    t = [r for r in (track or []) if lo <= r[0] <= hi + 1e-9]
    return int(sum(1 for a, b in zip(t, t[1:]) if a[2:] != b[2:])), len(t)


def replay_table(rep, rules=None, day=YEAR):
    """Per arm (the log's tag) and rule: year-one stats over seeds, paired against the arm's default ("mean")."""
    by_arm = {}
    for r in rep:
        by_arm.setdefault(r["tag"] or r["path"], []).append(r)
    out = {}
    for arm, rs in by_arm.items():
        rs = sorted(rs, key=lambda r: r["seed"])
        names = rules or list(rs[0]["rules"])
        tab = {}
        base = np.array([r["rules"]["mean"][f"frac_{day:g}"] for r in rs], float)
        bt = np.array([at_list(r["days"], r["best_tested"], day) for r in rs], float)
        for name in names:
            if name not in rs[0]["rules"]:
                continue
            v = np.array([r["rules"][name][f"frac_{day:g}"] if r["rules"][name][f"frac_{day:g}"] is not None
                          else np.nan for r in rs], float)
            ok = np.isfinite(v)
            d = v[ok] - base[ok]
            late = [r["rules"][name]["late_changes"] for r in rs]
            lated = [r["rules"][name]["late_decisions"] for r in rs]
            ever = [r["rules"][name]["first_within5_day"] is not None and r["rules"][name]["first_within5_day"]
                    <= day + 1e-9 for r in rs]
            nrep = [r["rules"][name].get(f"n_rep_{day:g}") for r in rs]
            tab[name] = dict(seeds=[r["seed"] for r in rs], frac=v.round(5).tolist(),
                             median=float(np.nanmedian(v)), iqr=[float(np.nanquantile(v, 0.25)),
                                                                 float(np.nanquantile(v, 0.75))],
                             within5_now=int(np.sum(v[ok] >= 0.95)), within5_ever=int(sum(ever)), n=int(ok.sum()),
                             paired_vs_mean=dict(mean_points=float(100 * d.mean()) if len(d) else None,
                                                 ci95_points=[100 * x for x in SS.boot(d)],
                                                 better=int((d > 1e-9).sum()), worse=int((d < -1e-9).sum())),
                             late_changes_median=float(np.median(late)), late_decisions_median=float(np.median(lated)),
                             n_rep_median=float(np.median([x for x in nrep if x is not None])) if any(
                                 x is not None for x in nrep) else None)
        out[arm] = dict(rules=tab, best_tested=bt.round(5).tolist(), best_tested_median=float(np.median(bt)),
                        tested5=int(np.sum(bt >= 0.95)), n=len(rs))
    return out


def at_list(days, vals, day):
    v = [x for d, x in zip(days, vals) if d <= day + 1e-9]
    return float(v[-1]) if v else float("nan")


RULE_WORDS = {
    "mean": "highest sparse-GP mean (the default)",
    "lcb1": "highest sparse-GP lower bound, mean - 1 sd",
    "lcb2": "highest sparse-GP lower bound, mean - 2 sd",
    "corr": "corrected mean (own repeats, model noise)",
    "corr_lcb1": "corrected mean - 1 sd (model noise)",
    "corr_lcb2": "corrected mean - 2 sd (model noise)",
    "corr_min2": "corrected mean among recipes read at least twice",
    "corr_min3": "corrected mean among recipes read at least 3 times",
    "corrP": "corrected mean (pooled noise)",
    "corrP_lcb1": "corrected mean - 1 sd (pooled noise)",
    "corrP_lcb2": "corrected mean - 2 sd (pooled noise)",
    "meas_max": "tallest single reading",
    "loc8": "exact GP around each of 8 leaders, best local mean - 1 sd",
    "lrec": "local exact GP on the 300 readings nearest the leaders (the stall study's)",
    "sp_lead": "sparse GP refitted with 64 inducing points at the leaders",
}


def replay_md(tab, arm, order=None, ceiling=None):
    t = tab[arm]
    L = [f"Best recipe tested (true height, which no rule sees): median {100 * t['best_tested_median']:.1f} %, "
         f"{t['tested5']} of {t['n']} seeds within 5 %."
         + (f" The ceiling for a rule that reads only measurements (the tested recipe with the highest expected "
            f"reading, Monte Carlo): median {100 * ceiling[0]:.1f} %, {ceiling[1]} of {t['n']} within 5 %."
            if ceiling else ""), "",
         "| Rule | Recommended recipe at year one, median (IQR) | Within 5 % at year one (ever by then) | Paired change "
         "vs the default, points (95 % interval), seeds better / worse | Changes in the last quarter, median (of "
         "decisions) | Repeats behind the pick, median |", "|---|---|---|---|---|---|"]
    for name in (order or t["rules"]):
        e = t["rules"].get(name)
        if e is None:
            continue
        p = e["paired_vs_mean"]
        pc = "" if name == "mean" or p["mean_points"] is None else (
            f"{p['mean_points']:+.1f} ({p['ci95_points'][0]:+.1f} to {p['ci95_points'][1]:+.1f}), "
            f"{p['better']} / {p['worse']}")
        L.append(f"| {RULE_WORDS.get(name, name)} (`{name}`) | {100 * e['median']:.1f} % ({100 * e['iqr'][0]:.1f} to "
                 f"{100 * e['iqr'][1]:.1f}) | {e['within5_now']} of {e['n']} ({e['within5_ever']}) | {pc} | "
                 f"{e['late_changes_median']:g} ({e['late_decisions_median']:g}) | "
                 f"{'' if e['n_rep_median'] is None else format(e['n_rep_median'], 'g')} |")
    return "\n".join(L)


def online(arms, days=(182.625, YEAR), base="s30_sweep_rp", vs=("ofat", "random")):
    res = SS.summarize(arms, days, base=base, vs=vs)
    for name, rows in arms.items():
        ch = [late_changes_track(r.get("rec_track")) for r in rows.values() if r.get("rec_track")]
        conf = [r.get("n_confirm_runs") for r in rows.values() if r.get("n_confirm_runs") is not None]
        runs = [r["n_runs"] for r in rows.values()]
        tab = res[str(YEAR)].get(name)
        if tab is not None:
            tab["late_changes"] = [c for c, _ in ch]
            tab["late_changes_median"] = float(np.median([c for c, _ in ch])) if ch else None
            tab["late_decisions_median"] = float(np.median([n for _, n in ch])) if ch else None
            tab["confirm_runs_median"] = float(np.median(conf)) if conf else None
            tab["runs_median"] = float(np.median(runs))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="/tmp/rec/rows")
    ap.add_argument("--rebuilt", default="/tmp/rec/rebuilt_rows")
    ap.add_argument("--replay", default=None)
    ap.add_argument("--diagnosis", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", default="4-15")
    ap.add_argument("--arms", default="")
    ap.add_argument("--vs", default="ofat,random", help="arms every arm is paired against, besides s30_sweep_rp")
    ap.add_argument("--kept-base", action="store_true", help="the fix as kept (ORC's or the runner's committed rows, "
                    "with the rebuilt rec_track) as s30_sweep_rp even when this runner has rows of it")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if Path(a.rebuilt).exists():
        tab = rebuild_table(Path(a.rebuilt))
        (out / "rebuild.json").write_text(json.dumps(tab, indent=1) + "\n")
        (out / "rebuild.md").write_text(rebuild_md(tab) + "\n")
    if a.replay and Path(a.replay).exists():
        rep = json.loads(Path(a.replay).read_text())
        tab = replay_table(rep)
        ceil = None
        if a.diagnosis and Path(a.diagnosis).exists():
            dg = json.loads(Path(a.diagnosis).read_text())
            cf = np.array([d["ceiling"]["frac"] for d in dg])
            ceil = (float(np.median(cf)), int(np.sum(cf >= 0.95)))
        (out / "replay_table.json").write_text(json.dumps(tab, indent=1) + "\n")
        md = []
        for arm in tab:
            md += [f"### `{arm}`", "", replay_md(tab, arm, ceiling=ceil if "s30_sweep_rp" in arm else None), ""]
        (out / "replay.md").write_text("\n".join(md) + "\n")
    if a.diagnosis and Path(a.diagnosis).exists():
        (out / "diagnosis.md").write_text(diagnosis_md(json.loads(Path(a.diagnosis).read_text())) + "\n")
    seeds = set(SS.parse_seeds(a.seeds))
    rows = load_rows(Path(a.rows), seeds)
    arms = {k: v for k, v in rows.items() if not a.arms or k in a.arms.split(",")}
    if a.kept_base:
        arms.pop("s30_sweep_rp", None)
    if "s30_sweep_rp" not in arms or set(arms["s30_sweep_rp"]) != seeds:
        kept = {s: r for s, r in kept_rows().items() if s in seeds}
        reb = load_rows(Path(a.rebuilt), seeds).get("s30_sweep_rp_rebuilt", {})
        for s, r in kept.items():             # the kept rows, with the rebuilt row's rec_track (same fix part)
            if s in reb:
                r = dict(r, rec_track=reb[s].get("rec_track"))
            arms.setdefault("s30_sweep_rp", {})[s] = r
    vs = tuple(x for x in a.vs.split(",") if x)
    res = online(arms, vs=vs)
    (out / f"online_s{a.seeds}.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / f"online_s{a.seeds}.md").write_text(SS.md(res, base="s30_sweep_rp", vs=vs) + "\n")
    print((out / f"online_s{a.seeds}.md").read_text()[:3000])


if __name__ == "__main__":
    main()
