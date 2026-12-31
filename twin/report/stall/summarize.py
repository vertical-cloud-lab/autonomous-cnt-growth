#!/usr/bin/env python3
"""Tables for the stall study (issue 72, 2026-12-31): every fix against the unchanged arm on the same seeds.

    python twin/report/stall/summarize.py --rows /tmp/w72/rows_screen --seeds 0-3 --days 365 \
        --out twin/report/out_stall/screen.json

Reads the rows ``run_fix.py`` wrote (``<variant>_y<years>_s<seed>.json``) and, for the arms that are not rerun here,
the ORC rows of PR 111 (``twin/report/out_engine_fix/rows_orc``: the old list, one factor at a time, random search
and the unchanged arm, made on ORC's AMD EPYC 7763 nodes). At each day asked for it reports, per arm, the true height
of the recommended recipe as a share of the tallest (median and interquartile range over seeds), the seeds whose
recommendation came within 5 % of the tallest by that day (as the report's tables count it),
the best recipe tested (rows made here only; judged by the truth, which the campaign cannot see), and the paired change against ``base`` (mean of the per-seed
differences with a paired-bootstrap 95 % interval, and how many seeds improved). ``base`` is rerun on this runner from
the same decision logs, so fixes are paired with rows from the same CPU; the ORC arms come from another CPU and are
reported beside them, not paired.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORC = ROOT / "twin" / "report" / "out_engine_fix" / "rows_orc"
ORC_ARMS = {"orc_list": "auto~list", "orc_ofat": "auto_ofat", "orc_random": "auto_random", "orc_auto": "auto"}


def at(curve, day):
    """The curve's value at the last decision on or before ``day`` (NaN if the row does not reach that day)."""
    c = [v for d, v in curve if d <= day + 1e-9]
    return float(c[-1]) if c else float("nan")


def reaches(row, day):
    return float(row.get("horizon_days", 0.0)) >= day - 1e-6


def load(rows: Path, seeds):
    out = {}
    for p in sorted(rows.glob("*_y*_s*.json")):
        m = re.match(r"(.+)_y([0-9.]+)_s(\d+)\.json$", p.name)
        if not m or int(m.group(3)) not in seeds:
            continue
        name, seed = m.group(1), int(m.group(3))
        d = json.loads(p.read_text())
        prev = out.setdefault(name, {}).get(seed)
        if prev is None or d["horizon_days"] > prev["horizon_days"]:
            out[name][seed] = d
    return out


def load_orc(seeds):
    out = {}
    for name, arm in ORC_ARMS.items():
        for p in sorted(ORC.glob(f"{arm}_y*_s*.json")):
            m = re.match(re.escape(arm) + r"_y([0-9.]+)_s(\d+)\.json$", p.name)
            if m and int(m.group(2)) in seeds:
                out.setdefault(name, {})[int(m.group(2))] = json.loads(p.read_text())
    return out


def boot(diff, n=10000, seed=0):
    diff = np.asarray(diff, float)
    if len(diff) < 2:
        return [float("nan"), float("nan")]
    r = np.random.default_rng(seed)
    m = diff[r.integers(0, len(diff), (n, len(diff)))].mean(1)
    return [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


def summarize(arms: dict, days, base="base"):
    res = {}
    for day in days:
        tab = {}
        for name, rows in arms.items():
            seeds = sorted(s for s, r in rows.items() if reaches(r, day))
            if not seeds:
                continue
            rec = np.array([at(rows[s]["best_curve"], day) for s in seeds])
            bt = [at(rows[s]["best_tested_curve"], day) for s in seeds if "best_tested_curve" in rows[s]]
            # "within 5 %" as the report's tables count it: the recommendation reached 95 % of the tallest at some
            # decision by this day (the row's first hit, ``hits["5"]``); "now" is at this day's decision only
            ever = [s for s in seeds if (rows[s].get("hits") or {}).get("5") is not None
                    and float(rows[s]["hits"]["5"]) <= day + 1e-9]
            e = dict(seeds=seeds, rec=rec.round(4).tolist(), rec_median=float(np.median(rec)),
                     rec_iqr=[float(np.quantile(rec, 0.25)), float(np.quantile(rec, 0.75))],
                     within5=len(ever), within5_seeds=ever, within5_now=int((rec >= 0.95).sum()), n=len(seeds))
            if bt:
                bt = np.array(bt)
                e.update(best_tested=bt.round(4).tolist(), best_tested_median=float(np.median(bt)),
                         gap_median=float(np.median(bt - rec[:len(bt)])))
            if name != base and base in arms:
                both = [s for s in seeds if s in arms[base] and reaches(arms[base][s], day)]
                if both:
                    d = np.array([at(rows[s]["best_curve"], day) - at(arms[base][s]["best_curve"], day) for s in both])
                    e["paired_vs_base"] = dict(seeds=both, mean_points=float(100 * d.mean()),
                                               ci95_points=[100 * x for x in boot(d)],
                                               better=int((d > 1e-9).sum()), worse=int((d < -1e-9).sum()))
            tab[name] = e
        res[str(day)] = tab
    return res


def md(res, order=None):
    L = []
    for day, tab in res.items():
        L += [f"Day {float(day):g} (year {float(day) / 365.25:.2f})", "",
              "| Arm | Seeds | Best recipe (recommended), median (IQR) | Within 5 % by then | Best tested, median | "
              "Paired change vs base, points (95 % interval) | Seeds better / worse |", "|---|---|---|---|---|---|---|"]
        for name in (order or tab):
            if name not in tab:
                continue
            e = tab[name]
            p = e.get("paired_vs_base")
            L.append(f"| {name} | {e['n']} | {100 * e['rec_median']:.1f} % ({100 * e['rec_iqr'][0]:.1f} to "
                     f"{100 * e['rec_iqr'][1]:.1f}) | {e['within5']} of {e['n']} | "
                     + (f"{100 * e['best_tested_median']:.1f} %" if "best_tested_median" in e else "") + " | "
                     + (f"{p['mean_points']:+.1f} ({p['ci95_points'][0]:+.1f} to {p['ci95_points'][1]:+.1f})"
                        if p else "") + " | " + (f"{p['better']} / {p['worse']}" if p else "") + " |")
        L.append("")
    return "\n".join(L)


def parse_seeds(s):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", nargs="+", required=True)
    ap.add_argument("--seeds", default="0-3")
    ap.add_argument("--days", default="365")
    ap.add_argument("--orc", action="store_true", help="add the ORC rows of the old list, sweeps, random and auto")
    ap.add_argument("--out")
    a = ap.parse_args()
    seeds = parse_seeds(a.seeds)
    arms = {}
    for r in a.rows:
        for k, v in load(Path(r), seeds).items():
            arms.setdefault(k, {}).update(v)
    if a.orc:
        arms.update(load_orc(seeds))
    res = summarize(arms, [float(x) for x in a.days.split(",")])
    text = md(res)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
        Path(a.out).with_suffix(".md").write_text(text + "\n")
