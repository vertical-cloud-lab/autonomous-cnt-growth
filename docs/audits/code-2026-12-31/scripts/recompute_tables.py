"""Recompute the stall study's year-one comparison from the committed rows, independently of summarize.py, and put
t intervals and exact sign/Wilcoxon tests beside its paired-bootstrap percentile intervals."""
import json, os, re, sys
from pathlib import Path
import numpy as np
from scipy import stats
REPO = Path(os.environ.get("AUDIT_REPO") or Path(__file__).resolve().parents[4])
ST = REPO / "twin/report/out_stall/rows"; ORC = REPO / "twin/report/out_engine_fix/rows_orc"
DAY = 365.25

def at(curve, day):
    v = [x for d, x in curve if d <= day + 1e-9]
    return v[-1] if v else float("nan")

def load(folder, name, seeds, pat="{name}_y*_s{seed}.json"):
    out = {}
    for s in seeds:
        fs = sorted(folder.glob(pat.format(name=name, seed=s)))
        fs = [f for f in fs if re.fullmatch(re.escape(name) + r"_y[0-9.]+_s%d\.json" % s, f.name)]
        if fs:
            rows = [json.loads(f.read_text()) for f in fs]
            out[s] = max(rows, key=lambda r: r["horizon_days"])
    return out

def boot(d, n=10000, seed=0):
    r = np.random.default_rng(seed); d = np.asarray(d, float)
    m = d[r.integers(0, len(d), (n, len(d)))].mean(1)
    return np.quantile(m, [0.025, 0.975])

def tint(d):
    d = np.asarray(d, float); n = len(d)
    h = stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n)
    return d.mean() - h, d.mean() + h

def line(label, a, b, seeds):
    both = [s for s in seeds if s in a and s in b]
    d = 100 * np.array([at(a[s]["best_curve"], DAY) - at(b[s]["best_curve"], DAY) for s in both])
    lo, hi = boot(d); tl, th = tint(d)
    w = stats.wilcoxon(d).pvalue if len(d) >= 6 else float("nan")
    sg = stats.binomtest(int((d > 0).sum()), int((d != 0).sum()), 0.5).pvalue
    print(f"  {label:38s} n={len(d):2d} mean {d.mean():+5.1f}  bootstrap ({lo:+.1f} to {hi:+.1f})  t ({tl:+.1f} to {th:+.1f})  "
          f"better/worse {int((d>0).sum())}/{int((d<0).sum())}  sign p={sg:.3f}  Wilcoxon p={w:.3f}")

for title, sub, seeds in (("confirmation seeds 4 to 15", "confirm", range(4, 16)), ("tuning seeds 0 to 3", "screen", range(0, 4))):
    print(title)
    arms = {n: load(ST / sub, n, seeds) for n in ("s30_sweep_rp", "repel", "base", "switch30", "ind_top", "s30_sweep", "nei", "sweep")}
    orc = {k: load(ORC, v, seeds) for k, v in dict(orc_auto="auto", orc_list="auto~list", orc_ofat="auto_ofat", orc_random="auto_random").items()}
    for n, rows in {**arms, **orc}.items():
        if rows:
            rec = np.array([at(rows[s]["best_curve"], DAY) for s in sorted(rows)])
            hit = sum(1 for s in rows if rows[s]["hits"].get("5") is not None and rows[s]["hits"]["5"] <= DAY)
            print(f"  {n:14s} n={len(rec):2d} median {100*np.median(rec):5.1f} %  IQR {100*np.quantile(rec,.25):.1f} to {100*np.quantile(rec,.75):.1f}  within 5 %: {hit}  now: {int((rec>=0.95).sum())}")
    if sub == "confirm":
        line("three fixes - unchanged cell (ORC)", arms["s30_sweep_rp"], orc["orc_auto"], seeds)
        line("three fixes - one factor at a time", arms["s30_sweep_rp"], orc["orc_ofat"], seeds)
        line("three fixes - old list", arms["s30_sweep_rp"], orc["orc_list"], seeds)
        line("repel - unchanged cell (ORC)", arms["repel"], orc["orc_auto"], seeds)
        line("repel - one factor at a time", arms["repel"], orc["orc_ofat"], seeds)
        line("unchanged cell - one factor at a time", orc["orc_auto"], orc["orc_ofat"], seeds)
    else:
        for n in ("switch30", "repel", "nei", "ind_top", "sweep", "s30_sweep", "s30_sweep_rp"):
            line(f"{n} - base", arms[n], arms["base"], seeds)

# coverage of the paired-bootstrap percentile interval of a mean, normal data
print("coverage of a nominal 95 % paired-bootstrap percentile interval for the mean (20,000 normal samples each):")
r = np.random.default_rng(1)
for n in (4, 12, 16):
    X = r.normal(0, 1, (20000, n)); cov_b = cov_t = 0
    idx = r.integers(0, n, (2000, n))
    for x in X[:4000]:
        m = x[idx].mean(1); lo, hi = np.quantile(m, [0.025, 0.975]); cov_b += lo <= 0 <= hi
        tl, th = tint(x); cov_t += tl <= 0 <= th
    print(f"  n={n:2d}: bootstrap {cov_b/4000:.3f}, t interval {cov_t/4000:.3f}")
