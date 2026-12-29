#!/usr/bin/env python3
"""Tables for the per-coupon against lots study (issue 84): reads ``out/rows.jsonl`` and ``out/ceiling.json``,
writes ``out/summary.json`` and ``out/tables.md``.

* Per arm, the median and 25th to 75th percentile over the 12 paired seeds of ``rec_frac`` (the true expected height
  of the stripe the common recommender names, as a fraction of the landscape's true maximum) and ``obs_frac`` (the
  same for the best single observed stripe) at 35, 70 and 140 runs.
* Paired per-seed differences, per-coupon minus lots, for qLogNEI and for random search: median, quartiles, seeds
  where per-coupon wins, and the two-sided Wilcoxon signed-rank p-value.
* The films the qLogNEI per-coupon arm chose (its runs after the seven-recipe common start, and the run behind its
  final recommendation) against the lot grid and the landscapes' best films (child 2's oracle ``x_star``).
* The lots' ceiling (``ceiling.py``): median and range over the landscapes, and how close the lots arms came to it.

    python design/substrate/catalyst-module/twin-lots/analyze.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
ARMS = ["qlognei_percoupon", "qlognei_lots", "random_percoupon", "random_lots"]
LABEL = {"qlognei_percoupon": "qLogNEI, per-coupon", "qlognei_lots": "qLogNEI, lots",
         "random_percoupon": "random, per-coupon", "random_lots": "random, lots"}
AT = (35, 70, 140)
N_INIT = 7
LOTS_FE, LOTS_AL = (0.5, 1.0, 2.0, 3.0, 4.5), (10.0, 30.0)


def load_rows(path=None):
    path = path or OUT / "rows.jsonl"
    rows = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[(r["arm"], int(r["seed"]))] = r          # a rerun of the same campaign replaces the older line
    return rows


def at(r, n, key):
    for c in r["curve"]:
        if c["n_runs"] == n:
            return c[key]
    raise KeyError(f"{r['arm']} s{r['seed']}: no curve point at {n} runs")


def q(v):
    v = np.asarray(v, float)
    return dict(median=float(np.median(v)), q25=float(np.percentile(v, 25)), q75=float(np.percentile(v, 75)),
                min=float(v.min()), max=float(v.max()), n=int(len(v)))


def paired(rows, a, b, seeds, n, key="rec_frac"):
    d = np.array([at(rows[(a, s)], n, key) - at(rows[(b, s)], n, key) for s in seeds])
    nz = d[d != 0]
    p = float(wilcoxon(nz).pvalue) if len(nz) >= 1 else float("nan")
    half = float(student_t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else float("nan")
    return dict(q(d), mean=float(d.mean()), mean_ci95=[float(d.mean() - half), float(d.mean() + half)],
                sd=float(d.std(ddof=1)) if len(d) > 1 else None, wins=int((d > 0).sum()), losses=int((d < 0).sum()),
                ties=int((d == 0).sum()), wilcoxon_p=p, diffs=[float(x) for x in d])


def runs_to(r, thr):
    """First run count at which the recommended forest reaches ``thr`` of the tallest (None if never in the run)."""
    for c in r["curve"]:
        if c["rec_frac"] >= thr:
            return c["n_runs"]
    return None


def runs_to_summary(rows, arm, seeds, thr):
    v = [runs_to(rows[(arm, s)], thr) for s in seeds]
    reached = [x for x in v if x is not None]
    filled = np.array([x if x is not None else np.inf for x in v], float)
    med = float(np.median(filled))
    return dict(thr=thr, per_seed=v, reached=len(reached), n=len(v),
                median_runs=None if not np.isfinite(med) else med,
                text=f"{med:.0f}" if np.isfinite(med) else ">140")


def nearest_lot_log(fe, al):
    """Log distance (nats) from a film to the nearest lot's Fe and the nearest lot's Al2O3."""
    return (min(abs(math.log(fe / f)) for f in LOTS_FE), min(abs(math.log(al / a)) for a in LOTS_AL))


def films(rows, arm, seeds):
    fe_all, al_all, fe_rec, al_rec, fe_rec_stripe, near_fe, near_al = [], [], [], [], [], [], []
    for s in seeds:
        r = rows[(arm, s)]
        F = r["films"][N_INIT:]                           # after the common seven-recipe start
        fe_all += [f[1] for f in F]
        al_all += [f[2] for f in F]
        c = r["curve"][-1]
        fe_rec.append(c["rec_run_Fe"])
        al_rec.append(c["rec_run_AlOx"])
        fe_rec_stripe.append(c["rec_x"][1])
        dfe, dal = nearest_lot_log(c["rec_run_Fe"], c["rec_run_AlOx"])
        near_fe.append(dfe)
        near_al.append(dal)
    fe_all, al_all = np.array(fe_all), np.array(al_all)
    between = (al_all > 10.0 * 1.25) & (al_all < 30.0 / 1.25)
    return dict(
        runs=dict(n=int(len(fe_all)), Fe=dict(q(fe_all), p10=float(np.percentile(fe_all, 10)),
                                               p90=float(np.percentile(fe_all, 90))),
                  AlOx=dict(q(al_all), p10=float(np.percentile(al_all, 10)), p90=float(np.percentile(al_all, 90))),
                  frac_AlOx_12p5_to_24nm=float(between.mean()),
                  frac_AlOx_over_30nm=float((al_all > 30.0).mean()), frac_AlOx_under_10nm=float((al_all < 10.0).mean())),
        final_recommendation=dict(run_Fe=q(fe_rec), run_AlOx=q(al_rec), stripe_Fe=q(fe_rec_stripe),
                                  per_seed=[dict(seed=s, run_Fe=a, run_AlOx=b, stripe_Fe=c)
                                            for s, a, b, c in zip(seeds, fe_rec, al_rec, fe_rec_stripe)],
                                  log_dist_to_nearest_lot_Fe=q(near_fe), log_dist_to_nearest_lot_AlOx=q(near_al)))


def film_check(rows):
    """Every grown recipe's film in every campaign: on a lot (to 1e-9 relative) or not. The lots arms must grow only
    lot films; the per-coupon arms none."""
    lots = np.array([(f, a) for a in LOTS_AL for f in LOTS_FE], float)
    out = {}
    for a in ARMS:
        F = np.array([[f[1], f[2]] for (x, _), r in rows.items() if x == a for f in r["films"]], float)
        if not len(F):
            continue
        on = np.array([np.any(np.all(np.isclose(f[None], lots, rtol=1e-9, atol=0), axis=1)) for f in F])
        out[a] = dict(runs=int(len(F)), on_a_lot=int(on.sum()),
                      ok=bool(on.all()) if a.endswith("_lots") else bool(not on.any()))
    return out


def lot_use(rows, arm, seeds):
    from collections import Counter
    cnt, rec = Counter(), Counter()
    for s in seeds:
        r = rows[(arm, s)]
        for f in r["films"][N_INIT:]:
            cnt[(round(f[1], 3), round(f[2], 3))] += 1
        c = r["curve"][-1]
        rec[(round(c["rec_run_Fe"], 3), round(c["rec_run_AlOx"], 3))] += 1
    tot = sum(cnt.values())
    return dict(runs={f"{k[0]}/{k[1]}": round(v / tot, 4) for k, v in sorted(cnt.items())},
                final_recommendation={f"{k[0]}/{k[1]}": v for k, v in sorted(rec.items())})


def fmt(d, pct=True):
    f = (lambda x: f"{100 * x:.0f}") if pct else (lambda x: f"{x:.2f}")
    return f"{f(d['median'])} ({f(d['q25'])} to {f(d['q75'])})"


def main():
    rows = load_rows()
    ceil = json.loads((OUT / "ceiling.json").read_text()) if (OUT / "ceiling.json").exists() else None
    oracle = json.loads((ROOT / "twin" / "out" / "truth" / "oracle.json").read_text())["seeds"]
    have = {a: sorted(s for (x, s) in rows if x == a) for a in ARMS}
    seeds = sorted(set.intersection(*[set(v) for v in have.values()])) if all(have.values()) else []
    out = dict(note="Per-coupon catalyst films against the ten default cleanroom lots, on the twin's closed loop "
                    "(twin/policy_loop.py's loop, lab truth2, 140 runs, batch 7). rec_frac: true expected height of "
                    "the common recommender's stripe over the landscape's true maximum; obs_frac: the best observed "
                    "stripe's. Quartiles over paired seeds (seed s plays landscape s mod 16).",
               seeds_per_arm={a: v for a, v in have.items()}, paired_seeds=seeds, arms={}, paired={}, films={},
               lot_use={})
    for a in ARMS:
        ss = have[a]
        if not ss:
            continue
        out["arms"][a] = {str(n): dict(rec_frac=q([at(rows[(a, s)], n, "rec_frac") for s in ss]),
                                       obs_frac=q([at(rows[(a, s)], n, "obs_frac") for s in ss]),
                                       rmse=q([at(rows[(a, s)], n, "rmse") for s in ss])) for n in AT}
        out["arms"][a]["timing"] = dict(wall_s=q([rows[(a, s)]["timing"]["total_s"] for s in ss]),
                                        cpu_s_total=float(sum(rows[(a, s)]["timing"]["cpu_s"] for s in ss)))
    for pol in ("qlognei", "random"):
        a, b = f"{pol}_percoupon", f"{pol}_lots"
        if seeds:
            out["paired"][pol] = {str(n): dict(rec_frac=paired(rows, a, b, seeds, n),
                                               obs_frac=paired(rows, a, b, seeds, n, "obs_frac")) for n in AT}
    if seeds:
        out["runs_to"] = {a: {f"{int(100 * t)}pct": runs_to_summary(rows, a, seeds, t) for t in (0.5, 0.6, 0.7)}
                          for a in ARMS}
        out["per_seed_140"] = [dict(seed=s, truth_seed=int(rows[("qlognei_percoupon", s)]["truth_seed"]),
                                    **{a: at(rows[(a, s)], 140, "rec_frac") for a in ARMS}) for s in seeds]
        out["films"]["qlognei_percoupon"] = films(rows, "qlognei_percoupon", seeds)
        out["films"]["random_percoupon"] = films(rows, "random_percoupon", seeds)
        out["lot_use"]["qlognei_lots"] = lot_use(rows, "qlognei_lots", seeds)
        out["lot_use"]["random_lots"] = lot_use(rows, "random_lots", seeds)
        tsd = sorted({int(rows[("qlognei_percoupon", s)]["truth_seed"]) for s in seeds})
        xs_fe = [oracle[str(t)]["H"]["x_star"]["Fe"] for t in tsd]
        xs_al = [oracle[str(t)]["H"]["x_star"]["AlOx"] for t in tsd]
        out["films"]["x_star"] = dict(truth_seeds=tsd, Fe=q(xs_fe), AlOx=q(xs_al),
                                      per_seed=[dict(truth_seed=t, Fe=f, AlOx=al) for t, f, al in zip(tsd, xs_fe, xs_al)])
    if ceil:
        cs = {int(l["seed"]): l for l in ceil["landscapes"]}
        out["ceiling"] = dict(ceil["summary"], method=ceil["method"],
                              per_seed=[dict(seed=s, ceiling_frac=l["ceiling_frac"], lot=l["ceiling_lot"],
                                             film=l["ceiling_film"], nominal=l["nominal_ceiling_frac"],
                                             control=l["control_x_star_frac"], x_star_Fe=l["x_star_Fe"],
                                             x_star_AlOx=l["x_star_AlOx"]) for s, l in sorted(cs.items())])
        if seeds and all(s in cs for s in seeds):
            for a in ("qlognei_lots", "random_lots"):
                g = [at(rows[(a, s)], 140, "rec_frac") / cs[s]["ceiling_frac"] for s in seeds]
                out["ceiling"][f"{a}_rec_frac_over_ceiling_140"] = q(g)
    out["film_check"] = film_check(rows)
    tot_cpu = sum(r["timing"]["cpu_s"] for r in rows.values())
    out["cpu_hours_campaigns"] = tot_cpu / 3600.0
    out["cpu_hours_ceiling"] = sum(l["seconds"] for l in ceil["landscapes"]) / 3600.0 if ceil else None
    out["versions"] = next(iter(rows.values()))["versions"] if rows else None
    out["pin"] = next(iter(rows.values()))["pin"] if rows else None
    out["code"] = sorted({json.dumps(r["code"], sort_keys=True) for r in rows.values()})
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    (OUT / "tables.md").write_text(tables(out))
    print(tables(out))
    return out


def tables(o):
    L = ["# Per-coupon films against cleanroom lots: tables", "",
         "Made by `analyze.py` from `rows.jsonl` and `ceiling.json`. SIMULATED (the twin, child 2's truth). Values "
         "are % of each landscape's tallest possible forest; median (25th to 75th percentile) over "
         f"{len(o['paired_seeds'])} paired seeds.", ""]
    L += ["## The recommended forest (rec_frac) and the best observed stripe (obs_frac)", "",
          "| Arm | Seeds | rec_frac 35 runs | rec_frac 70 runs | rec_frac 140 runs | obs_frac 35 | obs_frac 70 | "
          "obs_frac 140 |", "|---|---|---|---|---|---|---|---|"]
    for a, d in o["arms"].items():
        L.append(f"| {LABEL[a]} | {d['140']['rec_frac']['n']} | " +
                 " | ".join(fmt(d[str(n)]["rec_frac"]) for n in AT) + " | " +
                 " | ".join(fmt(d[str(n)]["obs_frac"]) for n in AT) + " |")
    if o["paired"]:
        L += ["", "## Paired gap, per-coupon minus lots (percentage points of the tallest forest)", "",
              "| Policy | Runs | Median gap (25th to 75th) | Mean gap (95 % CI) | Per-coupon wins | "
              "Wilcoxon p (two-sided) |", "|---|---|---|---|---|---|"]
        for pol, d in o["paired"].items():
            for n in AT:
                e = d[str(n)]["rec_frac"]
                L.append(f"| {pol} | {n} | {100 * e['median']:+.1f} ({100 * e['q25']:+.1f} to {100 * e['q75']:+.1f}) "
                         f"| {100 * e['mean']:+.1f} ({100 * e['mean_ci95'][0]:+.1f} to {100 * e['mean_ci95'][1]:+.1f}) "
                         f"| {e['wins']} of {e['n']} | {e['wilcoxon_p']:.3f} |")
        L += ["", "Same for the best observed stripe (obs_frac):", "",
              "| Policy | Runs | Median gap (25th to 75th) | Per-coupon wins | Wilcoxon p |", "|---|---|---|---|---|"]
        for pol, d in o["paired"].items():
            for n in AT:
                e = d[str(n)]["obs_frac"]
                L.append(f"| {pol} | {n} | {100 * e['median']:+.1f} ({100 * e['q25']:+.1f} to {100 * e['q75']:+.1f}) "
                         f"| {e['wins']} of {e['n']} | {e['wilcoxon_p']:.3f} |")
    if o.get("runs_to"):
        L += ["", "## Runs until the recommended forest first reaches 50, 60 and 70 % of the tallest", "",
              "Median over the paired seeds (a seed that never reaches it counts as more than 140); in brackets, the "
              "seeds that reach it within 140 runs.", "",
              "| Arm | 50 % | 60 % | 70 % |", "|---|---|---|---|"]
        for a, d in o["runs_to"].items():
            L.append(f"| {LABEL[a]} | " + " | ".join(f"{d[k]['text']} ({d[k]['reached']} of {d[k]['n']})"
                                                    for k in ("50pct", "60pct", "70pct")) + " |")
    if o.get("per_seed_140"):
        cs = {p["seed"]: p["ceiling_frac"] for p in o.get("ceiling", {}).get("per_seed", [])}
        L += ["", "## Each seed at 140 runs (rec_frac, %)", "",
              "| Seed (landscape) | qLogNEI any film | qLogNEI lots | Gap | Random any film | Random lots | Gap | "
              "Lots' ceiling |", "|---|---|---|---|---|---|---|---|"]
        for p in o["per_seed_140"]:
            c = f"{100 * cs[p['seed']]:.0f}" if p["seed"] in cs else ""
            L.append(f"| {p['seed']} | {100 * p['qlognei_percoupon']:.0f} | {100 * p['qlognei_lots']:.0f} | "
                     f"{100 * (p['qlognei_percoupon'] - p['qlognei_lots']):+.0f} | {100 * p['random_percoupon']:.0f} | "
                     f"{100 * p['random_lots']:.0f} | {100 * (p['random_percoupon'] - p['random_lots']):+.0f} | {c} |")
    if o["films"]:
        f = o["films"]["qlognei_percoupon"]
        x = o["films"]["x_star"]
        L += ["", "## Films the qLogNEI per-coupon arm chose (nm)", "",
              "| What | Fe median (25th to 75th; range) | Al2O3 median (25th to 75th; range) |", "|---|---|---|",
              f"| Its runs after the common start ({f['runs']['n']} runs) | {fmt(f['runs']['Fe'], False)}; "
              f"{f['runs']['Fe']['min']:.2f} to {f['runs']['Fe']['max']:.2f} | {fmt(f['runs']['AlOx'], False)}; "
              f"{f['runs']['AlOx']['min']:.1f} to {f['runs']['AlOx']['max']:.1f} |",
              f"| The run behind its final recommendation ({len(f['final_recommendation']['per_seed'])} seeds) | "
              f"{fmt(f['final_recommendation']['run_Fe'], False)}; {f['final_recommendation']['run_Fe']['min']:.2f} "
              f"to {f['final_recommendation']['run_Fe']['max']:.2f} | {fmt(f['final_recommendation']['run_AlOx'], False)};"
              f" {f['final_recommendation']['run_AlOx']['min']:.1f} to {f['final_recommendation']['run_AlOx']['max']:.1f} |",
              f"| The recommended stripe's own Fe (wedge x 1/1.5, 1, 1.5) | "
              f"{fmt(f['final_recommendation']['stripe_Fe'], False)}; {f['final_recommendation']['stripe_Fe']['min']:.2f}"
              f" to {f['final_recommendation']['stripe_Fe']['max']:.2f} | |",
              f"| The landscapes' best films (oracle x_star, {len(x['truth_seeds'])} landscapes) | {fmt(x['Fe'], False)}; "
              f"{x['Fe']['min']:.2f} to {x['Fe']['max']:.2f} | {fmt(x['AlOx'], False)}; {x['AlOx']['min']:.1f} to "
              f"{x['AlOx']['max']:.1f} |",
              "| The lot grid | 0.5, 1, 2, 3, 4.5 | 10, 30 |", "",
              f"Share of its runs with Al2O3 between the lots (12.5 to 24 nm): {100 * f['runs']['frac_AlOx_12p5_to_24nm']:.0f} %; "
              f"over 30 nm: {100 * f['runs']['frac_AlOx_over_30nm']:.0f} %; under 10 nm: "
              f"{100 * f['runs']['frac_AlOx_under_10nm']:.0f} %."]
        lu = o["lot_use"]["qlognei_lots"]
        top = sorted(lu["runs"].items(), key=lambda kv: -kv[1])[:4]
        L += ["", "The qLogNEI lots arm's most-used lots (Fe/Al2O3 nm, share of its runs after the common start): " +
              ", ".join(f"{k} {100 * v:.0f} %" for k, v in top) + "; its final recommendations came from " +
              ", ".join(f"{k} ({v})" for k, v in sorted(lu["final_recommendation"].items(), key=lambda kv: -kv[1])) + "."]
    if o.get("ceiling"):
        c = o["ceiling"]
        L += ["", "## The lots' ceiling (ceiling.py)", "",
              "The tallest forest the ten lots can grow with the other eight inputs ideal, as % of each landscape's "
              "tallest. The search covers every film a lot puts under a stripe (the lot's Fe and the wedge's Fe x 1/1.5 "
              "and 1.5); the control is the same search at the oracle's own best film.", "",
              "| Landscape | Lots' ceiling % | Best lot film (Fe/Al2O3 nm) | Lot's own Fe only % | "
              "Oracle's best film (Fe/Al2O3 nm) | Control % |", "|---|---|---|---|---|---|"]
        for p in c["per_seed"]:
            L.append(f"| {p['seed']} | {100 * p['ceiling_frac']:.1f} | {p['film'][0]:g}/{p['film'][1]:g} | "
                     f"{100 * p['nominal']:.1f} | {p['x_star_Fe']:.2f}/{p['x_star_AlOx']:.1f} | "
                     f"{100 * p['control']:.2f} |")
        L += ["", f"Median ceiling {100 * c['ceiling_median']:.1f} % (range {100 * c['ceiling_min']:.1f} to "
              f"{100 * c['ceiling_max']:.1f} %); with each lot's own Fe only, {100 * c['nominal_median']:.1f} % "
              f"({100 * c['nominal_min']:.1f} to {100 * c['nominal_max']:.1f} %): the best film is a lot's own film "
              "on every landscape, so the wedge's outer stripes add nothing to the ceiling."]
        for a in ("qlognei_lots", "random_lots"):
            k = f"{a}_rec_frac_over_ceiling_140"
            if k in c:
                L.append(f"{LABEL[a]} at 140 runs reached {fmt(c[k])} % of the lots' ceiling.")
    if o.get("film_check"):
        L += ["", "Film check over every run: " + "; ".join(
            f"{LABEL[a]} {d['on_a_lot']} of {d['runs']} runs on a lot's film ({'as required' if d['ok'] else 'FAILED'})"
            for a, d in o["film_check"].items()) + "."]
    L += ["", f"CPU time: campaigns {o['cpu_hours_campaigns']:.2f} h" +
          (f", ceiling {o['cpu_hours_ceiling']:.2f} h" if o.get("cpu_hours_ceiling") else "")
          + "."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(OUT), help="folder with rows.jsonl and ceiling.json (default: out/)")
    OUT = Path(ap.parse_args().out)
    sys.exit(0 if main() else 1)
